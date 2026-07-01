# 子智能体编排层 (Sub-Agent Orchestration Layer)

本目录实现 Anthropic "Claude for Financial Services" 项目中 Managed Agent Cookbooks 的编排能力平移，适配 TRAE 平台约束。

## 架构概述

```
Steering Event → Orchestrator → Sub-Agent Dispatch → Output Validation → Aggregation → Final Deliverable
                    ↑                                              ↓
                    └────────────── Handoff / Retry ←─────────────┘
```

## 核心概念

| 概念 | 说明 |
|------|------|
| **Steering Event** | 触发编排的用户请求，如 `"Build pitch book: 贵州茅台 / 五粮液, thesis: 白酒行业整合"` |
| **Orchestrator** | 任务分解与调度中心，决定调用哪些子代理、以什么顺序、传递什么上下文 |
| **Sub-Agent (Leaf Worker)** | 只执行单一任务的子代理，分为 **Read-only** 和 **Write-holder** 两类 |
| **Handoff** | 跨 Agent 的任务移交，如 Pitch Agent 完成模型后 handoff 给 Model Builder 进行深度估值 |
| **Output Schema** | 子代理输出的结构化校验规则，防止 prompt injection 和格式错误 |

## 安全模型

- **最小权限原则**：每个子代理只拥有完成其任务所需的最小工具集
- **单一 Write 持有者**：每个编排流程中，通常只有一个子代理拥有 Write 权限
- **不可信文档隔离**：处理外部文档的子代理仅拥有 Read/Grep，无 MCP 连接，无 Write
- **输出校验**：所有子代理输出必须经过 JSON Schema 校验后才可传递给 Orchestrator

## 目录结构

```
orchestrator/
├── README.md                 # 本文件
├── configs/                  # 每个 Agent 的编排配置
│   ├── pitch-agent.yaml
│   ├── model-builder.yaml
│   ├── earnings-reviewer.yaml
│   ├── gl-reconciler.yaml
│   ├── market-researcher.yaml
│   ├── month-end-closer.yaml
│   ├── statement-auditor.yaml
│   ├── valuation-reviewer.yaml
│   ├── meeting-prep-agent.yaml
│   └── kyc-screener.yaml
├── subagents/                # 子代理 prompt 文件
│   ├── pitch-agent/
│   │   ├── researcher.md     # 数据拉取（只读）
│   │   ├── modeler.md        # 模型构建（只读）
│   │   └── deck-writer.md    # 材料撰写（唯一 Write）
│   ├── model-builder/
│   │   ├── data-puller.md
│   │   ├── builder.md
│   │   └── auditor.md
│   └── ...
└── schemas/                  # 输出校验 JSON Schema
    ├── pitch-agent/
    └── ...
```

## 在 TRAE 中使用

### 方式一：Skill 驱动编排（推荐）

TRAE 主 Assistant 加载 `orchestrator` Skill 后，会自动：

1. 解析 Steering Event，识别目标 Agent
2. 读取对应 `configs/<agent>.yaml` 获取子代理清单
3. 按 workflow 顺序生成子任务指令
4. 调用子代理 Skill 或 Agent 执行
5. 校验输出、聚合结果、触发 Handoff

### 方式二：Python 脚本编排

```bash
python scripts/orchestrator.py --config orchestrator/configs/pitch-agent.yaml \
  --event "Build pitch book: 贵州茅台, thesis: 探索战略替代方案"
```

### 方式三：手动分步执行

参考 `configs/<agent>.yaml` 中的 `workflow` 章节，按步骤手动调用对应 Skill。

## 与原始 Anthropic 项目的差异

| 维度 | Anthropic CMA | TRAE 编排层 |
|------|---------------|-------------|
| 调用机制 | `callable_agents` + `sessions.steer()` | Skill 调用 + Task 子代理 + Python 脚本 |
| 权限控制 | `agent_toolset` + `mcp_toolset` 显式开关 | 通过子代理 prompt 中 `tools:` 声明约束 |
| 输出校验 | `output_schema` + `jsonschema` | 同左 + Python 校验脚本 |
| Handoff | `handoff_request` JSON blob | 结构化 handoff 指令 + Python 事件循环 |
| 部署方式 | `POST /v1/agents` | 本地文件 + Skill 自动发现 |

## 状态

- [x] 10 个 Agent 的 Orchestrator 配置
- [x] 子代理 prompt 文件
- [x] 输出校验 Schema
- [x] Python 编排引擎
- [ ] Wind MCP 集成（预留）
