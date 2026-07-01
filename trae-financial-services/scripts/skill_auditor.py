#!/usr/bin/env python3
"""
Skill 真实性审计脚本

检查全部 56 个 Skill 的结构完整性、内容质量、调用关系。
输出分类报告："可用" / "骨架" / "孤儿"。

用法：
    python scripts/skill_auditor.py
    python scripts/skill_auditor.py --detail       # 输出每个 Skill 的详细审计
    python scripts/skill_auditor.py --fix-skeleton # 尝试自动修复骨架 Skill
"""

import os
import re
import json
import argparse
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict

PROJECT_ROOT = Path(__file__).parent.parent
SKILLS_DIR = PROJECT_ROOT / "skills"
AGENTS_DIR = PROJECT_ROOT / "agents"
ORCHESTRATOR_DIR = PROJECT_ROOT / "orchestrator"

# 关键章节模式（支持多种格式变体）
REQUIRED_SECTIONS = {
    "name": [r"^#\s+\S+", r"^name:\s*\S+"],  # 标题或 YAML name
    "description": [r"##?\s*(描述|Description|description)", r"description:\s*\|?"],
    "usage_context": [r"##?\s*(适用场景|使用场景|使用场景|Usage|使用场景)", r"适用场景|使用场景"],
    "workflow": [r"##?\s*(工作流|Workflow|工作流|工作流程|workflow)", r"工作流|workflow"],
    "examples": [r"##?\s*(示例|Example|示例|examples?)", r"示例|Example|示例"],
}

OPTIONAL_BUT_RECOMMENDED = {
    "data_source": [r"##?\s*(数据源|数据来源|数据获取|Data Source|数据源|数据来源)"],
    "output_format": [r"##?\s*(输出|Output|输出格式|output|Output)"],
    "input_schema": [r"##?\s*(输入|Input Schema|输入参数|input)"],
}

# 骨架检测关键词（AI 生成痕迹）
SKELETON_INDICATORS = [
    r"请根据实际情况填写",
    r"此处插入",
    r"TODO",
    r"FIXME",
    r"待补充",
    r"待完善",
    r"示例数据",
    r"占位符",
    r"<公司名称>",
    r"<股票代码>",
    r"<日期>",
    r"根据实际情况调整",
    r"请替换为",
    r"{{.*?}}",  # Jinja 模板占位符
]

# 孤儿检测：检查 Skill 是否被任何 Agent 引用
# 以下 Skill 为基础设施层，不通过 Agent prompt 引用，排除孤儿检测
INFRASTRUCTURE_SKILLS = {"orchestrator"}


@dataclass
class SkillAuditResult:
    path: Path
    name: str
    category: str  # 目录名
    sections_found: Dict[str, bool] = field(default_factory=dict)
    sections_missing: List[str] = field(default_factory=list)
    skeleton_score: int = 0  # 0-100，越高越像骨架
    skeleton_lines: List[str] = field(default_factory=list)
    referenced_by: List[str] = field(default_factory=list)
    status: str = "unknown"  # usable / skeleton / orphan
    word_count: int = 0
    has_yaml_frontmatter: bool = False
    line_count: int = 0


def find_all_skills() -> List[Path]:
    """递归查找所有 SKILL.md"""
    skills = []
    for skill_md in SKILLS_DIR.rglob("SKILL.md"):
        skills.append(skill_md)
    # 也检查 .trae/skills/
    trae_skills_dir = PROJECT_ROOT / ".trae" / "skills"
    if trae_skills_dir.exists():
        for skill_md in trae_skills_dir.rglob("SKILL.md"):
            skills.append(skill_md)
    return skills


def find_agent_files() -> List[Path]:
    """查找所有 Agent 文件"""
    agents = []
    for f in AGENTS_DIR.iterdir():
        if f.suffix == ".md":
            agents.append(f)
    return agents


def find_orchestrator_configs() -> List[Path]:
    """查找所有编排配置文件"""
    configs = []
    configs_dir = ORCHESTRATOR_DIR / "configs"
    if configs_dir.exists():
        for f in configs_dir.iterdir():
            if f.suffix in (".yaml", ".yml"):
                configs.append(f)
    return configs


def check_sections(content: str) -> Dict[str, bool]:
    """检查是否包含关键章节"""
    results = {}
    for section_name, patterns in REQUIRED_SECTIONS.items():
        found = False
        for pattern in patterns:
            if re.search(pattern, content, re.MULTILINE | re.IGNORECASE):
                found = True
                break
        results[section_name] = found
    return results


def check_recommended_sections(content: str) -> Dict[str, bool]:
    """检查推荐章节"""
    results = {}
    for section_name, patterns in OPTIONAL_BUT_RECOMMENDED.items():
        found = False
        for pattern in patterns:
            if re.search(pattern, content, re.MULTILINE | re.IGNORECASE):
                found = True
                break
        results[section_name] = found
    return results


def detect_skeleton(content: str) -> tuple:
    """检测骨架内容，返回 (分数, [问题行])"""
    lines = content.split("\n")
    skeleton_lines = []
    for i, line in enumerate(lines, 1):
        for pattern in SKELETON_INDICATORS:
            if re.search(pattern, line, re.IGNORECASE):
                skeleton_lines.append(f"行{i}: {line.strip()}")
                break
    
    # 计算骨架分数
    score = min(len(skeleton_lines) * 10, 100)
    
    # 额外检查：如果内容少于 500 字，增加骨架嫌疑
    word_count = len(content)
    if word_count < 500:
        score += 20
    if word_count < 300:
        score += 30
    
    score = min(score, 100)
    return score, skeleton_lines


def find_skill_references(skill_name: str) -> List[str]:
    """查找哪些 Agent 引用了这个 Skill"""
    refs = []
    
    # 在 Agent 文件中查找
    for agent_file in find_agent_files():
        try:
            content = agent_file.read_text(encoding="utf-8")
            # 多种引用方式
            patterns = [
                rf"\b{re.escape(skill_name)}\b",
                rf"`{re.escape(skill_name)}`",
            ]
            for pattern in patterns:
                if re.search(pattern, content, re.IGNORECASE):
                    refs.append(f"agents/{agent_file.name}")
                    break
        except Exception:
            pass
    
    # 在编排配置中查找
    for config_file in find_orchestrator_configs():
        try:
            content = config_file.read_text(encoding="utf-8")
            if re.search(rf"\b{re.escape(skill_name)}\b", content, re.IGNORECASE):
                refs.append(f"orchestrator/configs/{config_file.name}")
        except Exception:
            pass
    
    # 在其他 Skill 中查找（跨 Skill 引用）
    for skill_file in find_all_skills():
        if skill_file.name == "SKILL.md":
            rel_path = skill_file.parent.name
            if rel_path == skill_name:
                continue  # 跳过自己
            try:
                content = skill_file.read_text(encoding="utf-8")
                if re.search(rf"\b{re.escape(skill_name)}\b", content, re.IGNORECASE):
                    refs.append(f"skills/{rel_path}/SKILL.md")
            except Exception:
                pass
    
    return refs


def audit_skill(skill_path: Path) -> SkillAuditResult:
    """审计单个 Skill"""
    content = skill_path.read_text(encoding="utf-8")
    lines = content.split("\n")
    
    # 提取 Skill 名称
    skill_name = skill_path.parent.name
    category = skill_path.parent.parent.name
    
    # 检查 YAML Front Matter
    has_yaml = content.startswith("---")
    
    # 检查章节
    sections = check_sections(content)
    missing = [k for k, v in sections.items() if not v]
    
    # 检测骨架
    skeleton_score, skeleton_lines = detect_skeleton(content)
    
    # 查找引用
    refs = find_skill_references(skill_name)
    
    # 确定状态
    if skeleton_score >= 50:
        status = "skeleton"
    elif len(refs) == 0 and skill_name not in INFRASTRUCTURE_SKILLS:
        status = "orphan"
    else:
        status = "usable"
    
    # 如果缺失关键章节，降级为骨架
    critical_missing = [s for s in missing if s in ("description", "usage_context", "workflow", "examples")]
    if len(critical_missing) >= 2:
        status = "skeleton"
    
    return SkillAuditResult(
        path=skill_path,
        name=skill_name,
        category=category,
        sections_found=sections,
        sections_missing=missing,
        skeleton_score=skeleton_score,
        skeleton_lines=skeleton_lines,
        referenced_by=refs,
        status=status,
        word_count=len(content),
        has_yaml_frontmatter=has_yaml,
        line_count=len(lines),
    )


def run_audit(detail: bool = False) -> Dict:
    """运行完整审计"""
    skills = find_all_skills()
    
    # 去重（.trae/skills/ 和 skills/ 可能有重复）
    unique_skills = {}
    for s in skills:
        key = s.parent.name  # 用目录名去重
        if key not in unique_skills:
            unique_skills[key] = s
    
    results = []
    for skill_path in unique_skills.values():
        results.append(audit_skill(skill_path))
    
    # 统计
    stats = {
        "total": len(results),
        "usable": sum(1 for r in results if r.status == "usable"),
        "skeleton": sum(1 for r in results if r.status == "skeleton"),
        "orphan": sum(1 for r in results if r.status == "orphan"),
        "by_category": {},
    }
    
    for r in results:
        cat = r.category
        if cat not in stats["by_category"]:
            stats["by_category"][cat] = {"total": 0, "usable": 0, "skeleton": 0, "orphan": 0}
        stats["by_category"][cat]["total"] += 1
        stats["by_category"][cat][r.status] += 1
    
    return {"results": results, "stats": stats}


def print_report(audit_data: Dict, detail: bool = False):
    """打印审计报告"""
    results = audit_data["results"]
    stats = audit_data["stats"]
    
    print("=" * 70)
    print("TRAE-Financial-Services Skill 真实性审计报告")
    print("=" * 70)
    print()
    
    # 总览
    print(f"【总览】")
    print(f"  总计 Skill 数: {stats['total']}")
    print(f"  可用 (usable):   {stats['usable']} ({stats['usable']/stats['total']*100:.1f}%)")
    print(f"  骨架 (skeleton): {stats['skeleton']} ({stats['skeleton']/stats['total']*100:.1f}%)")
    print(f"  孤儿 (orphan):   {stats['orphan']} ({stats['orphan']/stats['total']*100:.1f}%)")
    print()
    
    # 按分类统计
    print(f"【按分类统计】")
    for cat, cat_stats in sorted(stats["by_category"].items()):
        print(f"  {cat:25s}: 总计{cat_stats['total']:2d} | 可用{cat_stats['usable']:2d} | 骨架{cat_stats['skeleton']:2d} | 孤儿{cat_stats['orphan']:2d}")
    print()
    
    # 问题 Skill 列表
    print("=" * 70)
    print("【骨架 Skill 列表】（需要修复）")
    print("=" * 70)
    skeletons = [r for r in results if r.status == "skeleton"]
    if not skeletons:
        print("  ✓ 未发现骨架 Skill")
    for r in sorted(skeletons, key=lambda x: x.skeleton_score, reverse=True):
        print(f"  ⚠ [{r.category}] {r.name}")
        print(f"    骨架分数: {r.skeleton_score}/100 | 字数: {r.word_count} | 行数: {r.line_count}")
        if r.sections_missing:
            print(f"    缺失章节: {', '.join(r.sections_missing)}")
        if detail and r.skeleton_lines:
            for line in r.skeleton_lines[:3]:
                print(f"      → {line}")
    print()
    
    print("=" * 70)
    print("【孤儿 Skill 列表】（未被任何 Agent 引用）")
    print("=" * 70)
    orphans = [r for r in results if r.status == "orphan"]
    if not orphans:
        print("  ✓ 未发现孤儿 Skill")
    for r in sorted(orphans, key=lambda x: x.name):
        print(f"  ⚠ [{r.category}] {r.name}")
        print(f"    字数: {r.word_count} | 行数: {r.line_count}")
        if r.sections_missing:
            print(f"    缺失章节: {', '.join(r.sections_missing)}")
    print()
    
    if detail:
        print("=" * 70)
        print("【可用 Skill 详细列表】")
        print("=" * 70)
        for r in sorted([r for r in results if r.status == "usable"], key=lambda x: (x.category, x.name)):
            print(f"  ✓ [{r.category}] {r.name} ({r.word_count}字, {r.line_count}行)")
            print(f"    被引用: {', '.join(r.referenced_by) if r.referenced_by else '（无外部引用）'}")
        print()


def export_json(audit_data: Dict, output_path: str):
    """导出 JSON 报告"""
    # 将 dataclass 转为 dict
    export = {
        "stats": audit_data["stats"],
        "results": []
    }
    for r in audit_data["results"]:
        export["results"].append({
            "name": r.name,
            "category": r.category,
            "status": r.status,
            "word_count": r.word_count,
            "line_count": r.line_count,
            "skeleton_score": r.skeleton_score,
            "sections_missing": r.sections_missing,
            "referenced_by": r.referenced_by,
            "skeleton_lines": r.skeleton_lines,
        })
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(export, f, ensure_ascii=False, indent=2)
    print(f"审计报告已导出: {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Skill 真实性审计")
    parser.add_argument("--detail", action="store_true", help="输出每个 Skill 的详细审计")
    parser.add_argument("--json", type=str, default="out/skill_audit_report.json", help="导出 JSON 报告路径")
    args = parser.parse_args()
    
    print("正在审计全部 Skill，请稍候...")
    audit_data = run_audit(detail=args.detail)
    print_report(audit_data, detail=args.detail)
    export_json(audit_data, args.json)


if __name__ == "__main__":
    main()
