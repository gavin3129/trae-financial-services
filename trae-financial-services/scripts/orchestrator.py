#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
TRAE 金融服务编排引擎 (OrchestratorEngine)
================================================================================
用途说明：
    本脚本为 TRAE 金融服务系统的核心编排引擎，负责根据 YAML 配置文件解析
    Steering Event，匹配目标 Agent，构建任务 DAG（有向无环图），并调度子代理
    按拓扑顺序执行。支持并行执行无依赖子任务、输出校验、Handoff 路由、
    结果聚合及执行报告生成。

核心能力：
    1. 读取 orchestrator/configs/*.yaml 配置文件
    2. 解析 Steering Event 并匹配目标 Agent
    3. 根据 workflow dependencies 构建任务 DAG
    4. 拓扑排序后按顺序执行子任务
    5. 支持并行执行无依赖的子任务（通过 ThreadPoolExecutor）
    6. 模拟子代理调用（当前版本用 print 模拟，后续可集成真实调用）
    7. 输出校验：读取对应 schema JSON，用 jsonschema 库验证子代理输出
    8. Handoff 处理：检测 handoff 请求，路由到目标 Agent
    9. 结果聚合：将各子任务输出汇总为最终交付物描述
    10. 支持 --config, --event, --output-dir 命令行参数
    11. 详细的日志输出（使用 logging 模块）

技术依赖：
    - Python 3.10+
    - pyyaml, jsonschema, networkx

作者：TRAE Financial Services Team
================================================================================
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

import networkx as nx
import yaml
from jsonschema import ValidationError, validate


# ==============================================================================
# 日志配置
# ==============================================================================
def setup_logging(level: int = logging.INFO) -> logging.Logger:
    """配置并返回全局 logger，输出到控制台及文件。"""
    logger = logging.getLogger("orchestrator")
    logger.setLevel(level)
    if logger.handlers:
        return logger

    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(level)
    ch.setFormatter(fmt)
    logger.addHandler(ch)

    log_dir = Path("./logs")
    log_dir.mkdir(exist_ok=True)
    fh = logging.FileHandler(
        log_dir / f"orchestrator_{datetime.now():%Y%m%d_%H%M%S}.log",
        encoding="utf-8",
    )
    fh.setLevel(level)
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    return logger


# ==============================================================================
# 数据模型
# ==============================================================================
@dataclass
class SubTask:
    """工作流中的单个子任务。"""

    step: int
    subagent: str
    skill: str
    description: str
    dependencies: list[int] = field(default_factory=list)
    output: Any = None
    status: str = "pending"  # pending / running / success / failed / retried
    retries: int = 0
    error: str | None = None
    started_at: float | None = None
    finished_at: float | None = None


@dataclass
class AgentConfig:
    """单个 Agent 的 YAML 配置封装。"""

    name: str
    description: str
    steering_events: list[str]
    workflow: list[SubTask]
    subagents: list[dict[str, Any]]
    handoff_targets: list[str]
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass
class ExecutionReport:
    """最终执行报告。"""

    execution_id: str
    event: str
    matched_agent: str
    start_time: str
    end_time: str
    duration_sec: float
    tasks: list[dict[str, Any]]
    handoffs: list[dict[str, Any]]
    final_deliverable: dict[str, Any]
    status: str  # success / partial / failed


# ==============================================================================
# 核心编排引擎
# ==============================================================================
class OrchestratorEngine:
    """TRAE 金融服务编排引擎。

    职责：
        - 加载并管理所有 Agent 配置
        - 接收 Steering Event，匹配最优 Agent
        - 将 workflow 解析为 DAG，拓扑排序后调度执行
        - 支持并行执行无依赖子任务
        - 模拟子代理调用，校验输出 schema
        - 处理 Handoff，聚合最终结果
        - 生成 JSON 执行报告
    """

    MAX_RETRIES: int = 3
    PARALLEL_WORKERS: int = 4

    def __init__(
        self,
        configs_dir: str | Path,
        schemas_dir: str | Path | None = None,
        output_dir: str | Path = "./out",
        logger: logging.Logger | None = None,
    ) -> None:
        self.configs_dir = Path(configs_dir)
        self.schemas_dir = Path(schemas_dir) if schemas_dir else self.configs_dir.parent / "schemas"
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logger or setup_logging()
        self._configs: dict[str, AgentConfig] = {}
        self._execution_id: str = str(uuid.uuid4())[:8]
        self._handoff_log: list[dict[str, Any]] = []

    # ------------------------------------------------------------------
    # 配置加载
    # ------------------------------------------------------------------
    def load_configs(self) -> None:
        """扫描 configs_dir 下的所有 *.yaml 文件并解析。"""
        self.logger.info(f"[Config] 开始加载配置文件，目录: {self.configs_dir}")
        if not self.configs_dir.exists():
            raise FileNotFoundError(f"配置目录不存在: {self.configs_dir}")

        for path in sorted(self.configs_dir.glob("*.yaml")):
            self.logger.info(f"[Config] 读取: {path.name}")
            with open(path, "r", encoding="utf-8") as f:
                raw = yaml.safe_load(f)

            workflow = []
            for item in raw.get("workflow", []):
                deps = item.get("dependencies", [])
                # YAML 中 dependencies 可能为 [{"step": 1}, {"step": 2}] 或 [1, 2]
                parsed_deps: list[int] = []
                for d in deps:
                    if isinstance(d, dict):
                        parsed_deps.append(int(d["step"]))
                    else:
                        parsed_deps.append(int(d))
                workflow.append(
                    SubTask(
                        step=item["step"],
                        subagent=item["subagent"],
                        skill=item["skill"],
                        description=item.get("description", ""),
                        dependencies=parsed_deps,
                    )
                )

            cfg = AgentConfig(
                name=raw["name"],
                description=raw.get("description", ""),
                steering_events=raw.get("steering_events", []),
                workflow=workflow,
                subagents=raw.get("subagents", []),
                handoff_targets=raw.get("handoff_targets", []),
                raw=raw,
            )
            self._configs[cfg.name] = cfg

        self.logger.info(f"[Config] 共加载 {len(self._configs)} 个 Agent 配置")

    # ------------------------------------------------------------------
    # Agent 匹配
    # ------------------------------------------------------------------
    def match_agent(self, event: str) -> AgentConfig:
        """根据 Steering Event 字符串匹配最相关的 Agent。

        匹配策略（按优先级）：
            1. 精确匹配 steering_events 列表中的某一项
            2. 模糊匹配：event 包含 steering_events 中的关键词
            3. 若仍无匹配，默认返回第一个 Agent（并记录警告）
        """
        self.logger.info(f"[Match] 开始匹配事件: {event}")
        best: AgentConfig | None = None
        best_score = 0

        for cfg in self._configs.values():
            for ev in cfg.steering_events:
                if event == ev:
                    self.logger.info(f"[Match] 精确命中 Agent: {cfg.name}")
                    return cfg
                # 简单模糊匹配
                score = 0
                if ev in event:
                    score += len(ev)
                elif event in ev:
                    score += len(event)
                if score > best_score:
                    best_score = score
                    best = cfg

        if best is not None:
            self.logger.info(f"[Match] 模糊命中 Agent: {best.name} (score={best_score})")
            return best

        # fallback
        fallback = next(iter(self._configs.values()))
        self.logger.warning(f"[Match] 无匹配，使用默认 Agent: {fallback.name}")
        return fallback

    # ------------------------------------------------------------------
    # DAG 构建与拓扑排序
    # ------------------------------------------------------------------
    def build_dag(self, cfg: AgentConfig) -> nx.DiGraph:
        """根据 workflow 的 dependencies 构建有向无环图。"""
        g = nx.DiGraph()
        for task in cfg.workflow:
            g.add_node(task.step, task=task)
        for task in cfg.workflow:
            for dep in task.dependencies:
                if dep not in g:
                    raise ValueError(f"依赖步骤 {dep} 不存在于 workflow 中")
                g.add_edge(dep, task.step)

        if not nx.is_directed_acyclic_graph(g):
            raise ValueError("workflow 中存在循环依赖，无法构建 DAG")

        self.logger.info(f"[DAG] 构建完成，节点数: {g.number_of_nodes()}, 边数: {g.number_of_edges()}")
        return g

    def topo_sort(self, g: nx.DiGraph) -> list[list[int]]:
        """返回按层划分的拓扑排序结果，每一层内的任务可并行执行。"""
        levels: list[list[int]] = []
        in_degree = {n: g.in_degree(n) for n in g.nodes()}
        remaining = set(g.nodes())

        while remaining:
            layer = [n for n in remaining if in_degree[n] == 0]
            if not layer:
                raise RuntimeError("DAG 中存在环，无法完成拓扑排序")
            levels.append(sorted(layer))
            for n in layer:
                remaining.remove(n)
                for succ in g.successors(n):
                    in_degree[succ] -= 1

        self.logger.info(f"[DAG] 拓扑排序完成，共 {len(levels)} 层")
        for i, layer in enumerate(levels, 1):
            self.logger.info(f"[DAG]   第 {i} 层: {layer}")
        return levels

    # ------------------------------------------------------------------
    # 子代理调用（模拟）
    # ------------------------------------------------------------------
    def invoke_subagent(self, task: SubTask, cfg: AgentConfig) -> dict[str, Any]:
        """模拟调用子代理，返回结构化输出。

        后续可替换为真实 RPC / HTTP / MCP 调用。
        """
        self.logger.info(f"[Invoke] 调用子代理 '{task.subagent}' (skill={task.skill})")
        # 查找 subagent 元数据
        meta = next(
            (s for s in cfg.subagents if s["name"] == task.subagent),
            {},
        )
        # 模拟输出
        simulated_output = {
            "subagent": task.subagent,
            "skill": task.skill,
            "step": task.step,
            "status": "ok",
            "summary": f"[{task.subagent}] 已执行: {task.description}",
            "data": {
                "processed_at": datetime.now().isoformat(),
                "tools_used": meta.get("tools", []),
                "mcp_servers": meta.get("mcp_servers", []),
            },
        }
        self.logger.info(f"[Invoke] 子代理 '{task.subagent}' 返回成功")
        return simulated_output

    # ------------------------------------------------------------------
    # 输出校验
    # ------------------------------------------------------------------
    def validate_output(self, task: SubTask, cfg: AgentConfig) -> bool:
        """读取对应 JSON schema 并校验子代理输出。"""
        meta = next(
            (s for s in cfg.subagents if s["name"] == task.subagent),
            {},
        )
        schema_file = meta.get("output_schema_file")
        if not schema_file:
            self.logger.warning(f"[Validate] {task.subagent} 未配置 schema，跳过校验")
            return True

        schema_path = self.schemas_dir.parent / schema_file
        if not schema_path.exists():
            self.logger.warning(f"[Validate] schema 文件不存在: {schema_path}")
            return True

        try:
            with open(schema_path, "r", encoding="utf-8") as f:
                schema = json.load(f)
            validate(instance=task.output, schema=schema)
            self.logger.info(f"[Validate] {task.subagent} 输出校验通过")
            return True
        except ValidationError as e:
            self.logger.error(f"[Validate] {task.subagent} 输出校验失败: {e.message}")
            task.error = f"schema validation: {e.message}"
            return False
        except Exception as e:
            self.logger.error(f"[Validate] {task.subagent} 校验异常: {e}")
            task.error = str(e)
            return False

    # ------------------------------------------------------------------
    # 单任务执行（含重试）
    # ------------------------------------------------------------------
    def execute_single_task(self, task: SubTask, cfg: AgentConfig) -> SubTask:
        """执行单个子任务，失败时自动重试（最多 MAX_RETRIES 次）。"""
        task.status = "running"
        task.started_at = time.time()
        self.logger.info(f"[Execute] 开始步骤 {task.step}: {task.subagent}")

        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                output = self.invoke_subagent(task, cfg)
                task.output = output
                # 校验输出
                if not self.validate_output(task, cfg):
                    raise RuntimeError(task.error or "输出校验失败")
                task.status = "success"
                task.finished_at = time.time()
                self.logger.info(
                    f"[Execute] 步骤 {task.step} 成功 (尝试 {attempt}/{self.MAX_RETRIES})"
                )
                return task
            except Exception as e:
                task.retries += 1
                task.error = str(e)
                self.logger.warning(
                    f"[Execute] 步骤 {task.step} 失败 (尝试 {attempt}/{self.MAX_RETRIES}): {e}"
                )
                if attempt < self.MAX_RETRIES:
                    backoff = 2 ** (attempt - 1)
                    self.logger.info(f"[Execute] 等待 {backoff}s 后重试...")
                    time.sleep(backoff)
                else:
                    task.status = "failed"
                    task.finished_at = time.time()
                    self.logger.error(f"[Execute] 步骤 {task.step} 最终失败")
        return task

    # ------------------------------------------------------------------
    # Handoff 处理
    # ------------------------------------------------------------------
    def check_handoff(self, task: SubTask, cfg: AgentConfig) -> AgentConfig | None:
        """检测子代理输出是否包含 handoff 请求，并返回目标 AgentConfig（若有）。"""
        if not isinstance(task.output, dict):
            return None
        handoff_target = task.output.get("handoff_to")
        if not handoff_target:
            return None
        if handoff_target not in self._configs:
            self.logger.error(f"[Handoff] 目标 Agent '{handoff_target}' 不存在")
            return None
        target_cfg = self._configs[handoff_target]
        self.logger.info(f"[Handoff] 步骤 {task.step} 请求路由到 Agent: {handoff_target}")
        self._handoff_log.append(
            {
                "from_agent": cfg.name,
                "from_step": task.step,
                "to_agent": handoff_target,
                "reason": task.output.get("handoff_reason", "未说明"),
                "timestamp": datetime.now().isoformat(),
            }
        )
        return target_cfg

    # ------------------------------------------------------------------
    # 完整工作流执行
    # ------------------------------------------------------------------
    def run_workflow(self, cfg: AgentConfig) -> list[SubTask]:
        """按 DAG 拓扑顺序调度执行所有子任务。"""
        g = self.build_dag(cfg)
        layers = self.topo_sort(g)
        task_map: dict[int, SubTask] = {t.step: t for t in cfg.workflow}
        completed: dict[int, SubTask] = {}

        for layer_idx, layer in enumerate(layers, 1):
            self.logger.info(f"[Workflow] 执行第 {layer_idx}/{len(layers)} 层，任务: {layer}")

            if len(layer) == 1:
                # 单层单任务，串行执行
                step = layer[0]
                task = task_map[step]
                result = self.execute_single_task(task, cfg)
                completed[step] = result
                # handoff 检测
                handoff_cfg = self.check_handoff(result, cfg)
                if handoff_cfg:
                    self.logger.info(f"[Workflow] 执行 Handoff 到 {handoff_cfg.name}")
                    return self.run_workflow(handoff_cfg)
            else:
                # 单层多任务，并行执行
                with ThreadPoolExecutor(max_workers=self.PARALLEL_WORKERS) as executor:
                    future_to_step: dict[Any, int] = {}
                    for step in layer:
                        task = task_map[step]
                        future = executor.submit(self.execute_single_task, task, cfg)
                        future_to_step[future] = step

                    for future in as_completed(future_to_step):
                        step = future_to_step[future]
                        try:
                            result = future.result()
                            completed[step] = result
                            handoff_cfg = self.check_handoff(result, cfg)
                            if handoff_cfg:
                                self.logger.info(
                                    f"[Workflow] 检测到 Handoff，取消剩余任务并切换至 {handoff_cfg.name}"
                                )
                                executor.shutdown(wait=False, cancel_futures=True)
                                return self.run_workflow(handoff_cfg)
                        except Exception as e:
                            self.logger.error(f"[Workflow] 步骤 {step} 执行异常: {e}")
                            task_map[step].status = "failed"
                            task_map[step].error = str(e)
                            completed[step] = task_map[step]

        self.logger.info("[Workflow] 所有层级执行完毕")
        return list(completed.values())

    # ------------------------------------------------------------------
    # 结果聚合
    # ------------------------------------------------------------------
    def aggregate_results(self, tasks: list[SubTask], cfg: AgentConfig) -> dict[str, Any]:
        """将各子任务输出汇总为最终交付物描述。"""
        successful = [t for t in tasks if t.status == "success"]
        failed = [t for t in tasks if t.status == "failed"]

        deliverable = {
            "agent": cfg.name,
            "description": cfg.description,
            "execution_id": self._execution_id,
            "generated_at": datetime.now().isoformat(),
            "task_count": len(tasks),
            "success_count": len(successful),
            "failure_count": len(failed),
            "subtask_outputs": {},
            "handoffs": self._handoff_log,
        }

        for t in successful:
            deliverable["subtask_outputs"][t.subagent] = {
                "step": t.step,
                "skill": t.skill,
                "summary": t.output.get("summary", "") if isinstance(t.output, dict) else "",
                "data": t.output.get("data", {}) if isinstance(t.output, dict) else {},
            }

        if failed:
            deliverable["failures"] = [
                {
                    "step": t.step,
                    "subagent": t.subagent,
                    "error": t.error,
                    "retries": t.retries,
                }
                for t in failed
            ]

        self.logger.info(f"[Aggregate] 结果聚合完成: {len(successful)} 成功, {len(failed)} 失败")
        return deliverable

    # ------------------------------------------------------------------
    # 执行报告
    # ------------------------------------------------------------------
    def generate_report(
        self,
        event: str,
        cfg: AgentConfig,
        tasks: list[SubTask],
        deliverable: dict[str, Any],
        start_time: datetime,
        end_time: datetime,
    ) -> ExecutionReport:
        """生成结构化执行报告。"""
        status = "success"
        if any(t.status == "failed" for t in tasks):
            status = "partial" if any(t.status == "success" for t in tasks) else "failed"

        report = ExecutionReport(
            execution_id=self._execution_id,
            event=event,
            matched_agent=cfg.name,
            start_time=start_time.isoformat(),
            end_time=end_time.isoformat(),
            duration_sec=(end_time - start_time).total_seconds(),
            tasks=[
                {
                    "step": t.step,
                    "subagent": t.subagent,
                    "skill": t.skill,
                    "status": t.status,
                    "retries": t.retries,
                    "duration_sec": (
                        (t.finished_at - t.started_at)
                        if t.finished_at and t.started_at
                        else None
                    ),
                    "error": t.error,
                }
                for t in sorted(tasks, key=lambda x: x.step)
            ],
            handoffs=self._handoff_log,
            final_deliverable=deliverable,
            status=status,
        )
        return report

    def save_report(self, report: ExecutionReport) -> Path:
        """将执行报告保存为 JSON 文件到 output_dir。"""
        filename = f"execution_report_{self._execution_id}_{datetime.now():%Y%m%d_%H%M%S}.json"
        path = self.output_dir / filename
        with open(path, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "execution_id": report.execution_id,
                    "event": report.event,
                    "matched_agent": report.matched_agent,
                    "start_time": report.start_time,
                    "end_time": report.end_time,
                    "duration_sec": report.duration_sec,
                    "status": report.status,
                    "tasks": report.tasks,
                    "handoffs": report.handoffs,
                    "final_deliverable": report.final_deliverable,
                },
                f,
                ensure_ascii=False,
                indent=2,
            )
        self.logger.info(f"[Report] 执行报告已保存: {path}")
        return path

    # ------------------------------------------------------------------
    # 主入口
    # ------------------------------------------------------------------
    def run(self, event: str) -> ExecutionReport:
        """编排引擎主入口：接收 Steering Event，返回执行报告。"""
        self.logger.info("=" * 60)
        self.logger.info(f"[Run] 编排引擎启动 | execution_id={self._execution_id}")
        self.logger.info(f"[Run] Steering Event: {event}")
        self.logger.info("=" * 60)

        start_time = datetime.now()
        cfg = self.match_agent(event)
        tasks = self.run_workflow(cfg)
        deliverable = self.aggregate_results(tasks, cfg)
        end_time = datetime.now()

        report = self.generate_report(event, cfg, tasks, deliverable, start_time, end_time)
        self.save_report(report)

        self.logger.info("=" * 60)
        self.logger.info(f"[Run] 编排完成 | 总耗时: {report.duration_sec:.2f}s | 状态: {report.status}")
        self.logger.info("=" * 60)
        return report


# ==============================================================================
# 命令行入口
# ==============================================================================
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="TRAE 金融服务编排引擎",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python orchestrator.py --event "月末总账对账任务启动"
  python orchestrator.py --config ./orchestrator/configs --event "模型需要基于最新业绩数据更新" --output-dir ./out
        """,
    )
    parser.add_argument(
        "--config",
        type=str,
        default="./orchestrator/configs",
        help="Agent 配置文件目录 (默认: ./orchestrator/configs)",
    )
    parser.add_argument(
        "--event",
        type=str,
        required=True,
        help="Steering Event 描述字符串",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="./out",
        help="执行报告输出目录 (默认: ./out)",
    )
    parser.add_argument(
        "--schemas",
        type=str,
        default=None,
        help="JSON Schema 目录 (默认: 与 configs 同级的 schemas 目录)",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="并行工作线程数 (默认: 4)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="输出 DEBUG 级别日志",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    logger = setup_logging(level=logging.DEBUG if args.verbose else logging.INFO)

    engine = OrchestratorEngine(
        configs_dir=args.config,
        schemas_dir=args.schemas,
        output_dir=args.output_dir,
        logger=logger,
    )
    engine.PARALLEL_WORKERS = args.workers
    engine.load_configs()
    report = engine.run(args.event)

    # 简要终端输出
    print("\n" + "=" * 60)
    print("编排执行摘要")
    print("=" * 60)
    print(f"事件        : {report.event}")
    print(f"匹配 Agent  : {report.matched_agent}")
    print(f"执行状态    : {report.status}")
    print(f"总耗时      : {report.duration_sec:.2f}s")
    print(f"子任务      : {len(report.tasks)} 个")
    print(f"  - 成功    : {sum(1 for t in report.tasks if t['status'] == 'success')}")
    print(f"  - 失败    : {sum(1 for t in report.tasks if t['status'] == 'failed')}")
    if report.handoffs:
        print(f"Handoff 次数: {len(report.handoffs)}")
    print(f"报告文件    : 见 {args.output_dir}/execution_report_*.json")
    print("=" * 60)
    return 0 if report.status == "success" else 1


if __name__ == "__main__":
    sys.exit(main())
