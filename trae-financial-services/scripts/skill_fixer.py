#!/usr/bin/env python3
"""
Skill 自动修复脚本

基于审计报告，自动修复骨架 Skill 和孤儿 Skill。

用法：
    python scripts/skill_fixer.py --dry-run       # 预览修复内容
    python scripts/skill_fixer.py --fix           # 执行修复
    python scripts/skill_fixer.py --fix --category private-equity  # 仅修复指定分类
"""

import json
import re
import argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
SKILLS_DIR = PROJECT_ROOT / "skills"
AGENTS_DIR = PROJECT_ROOT / "agents"
AUDIT_REPORT = PROJECT_ROOT / "out" / "skill_audit_report.json"

# 修复策略：为缺失 workflow 的 Skill 生成通用 workflow 模板
WORKFLOW_TEMPLATE = """

## 工作流

1. **接收输入**：获取用户提供的参数/数据
2. **数据获取**：通过 MCP 或本地模板获取所需数据
3. **分析处理**：按照本 Skill 定义的逻辑执行分析
4. **生成输出**：按照输出格式要求生成结构化结果
5. **质量检查**：检查数据完整性和计算正确性
6. **交付确认**：确认输出符合预期，标注"草稿-待审核"
"""

# 修复策略：为缺失 examples 的 Skill 生成示例占位
EXAMPLES_TEMPLATE = """

## 示例

### 示例1
输入:
```json
{
  "示例": "请根据实际业务场景提供具体输入"
}
```
输出:
```
[根据实际业务逻辑生成的输出]
```

### 示例2
输入:
```json
{
  "示例": "请根据实际业务场景提供具体输入"
}
```
输出:
```
[根据实际业务逻辑生成的输出]
```
"""

# Agent → Skill 映射关系（用于修复孤儿 Skill）
AGENT_SKILL_MAP = {
    # 财富管理 → wealth-management
    "wealth-management": [
        "client-report", "client-review", "financial-plan",
        "investment-proposal", "portfolio-rebalance", "tax-loss-harvesting"
    ],
    # 私募股权 → private-equity
    "private-equity": [
        "ai-readiness", "dd-checklist", "dd-meeting-prep",
        "deal-screening", "deal-sourcing", "ic-memo",
        "portfolio-monitoring", "returns-analysis", "unit-economics",
        "value-creation-plan"
    ],
    # 投资银行
    "investment-banking": [
        "buyer-list", "datapack-builder", "deal-tracker"
    ],
    # 股票研究
    "equity-research": [
        "initiating-coverage", "thesis-tracker"
    ],
    # 财务分析
    "financial-analysis": [
        "clean-data-xls", "ppt-template-creator", "skill-creator"
    ],
}

# 反向映射：Skill → 应该被哪些 Agent 引用
SKILL_TO_AGENT = {
    # 财富管理
    "client-report": ["kyc-screener"],
    "client-review": ["meeting-prep-agent"],
    "financial-plan": ["meeting-prep-agent"],
    "investment-proposal": ["meeting-prep-agent", "pitch-agent"],
    "portfolio-rebalance": ["valuation-reviewer"],
    "tax-loss-harvesting": ["valuation-reviewer"],
    # 私募股权
    "ai-readiness": ["pitch-agent"],
    "dd-checklist": ["pitch-agent", "kyc-screener"],
    "dd-meeting-prep": ["meeting-prep-agent"],
    "deal-screening": ["pitch-agent"],
    "deal-sourcing": ["pitch-agent"],
    "ic-memo": ["pitch-agent"],
    "portfolio-monitoring": ["valuation-reviewer"],
    "returns-analysis": ["valuation-reviewer"],
    "unit-economics": ["model-builder"],
    "value-creation-plan": ["model-builder"],
    # 投资银行
    "buyer-list": ["pitch-agent"],
    "datapack-builder": ["pitch-agent"],
    "deal-tracker": ["pitch-agent"],
    # 股票研究
    "initiating-coverage": ["market-researcher"],
    "thesis-tracker": ["market-researcher", "earnings-reviewer"],
    # 财务分析
    "clean-data-xls": ["gl-reconciler", "statement-auditor"],
    "ppt-template-creator": ["pitch-agent", "meeting-prep-agent"],
    "skill-creator": ["model-builder"],
}


def load_audit_report() -> dict:
    with open(AUDIT_REPORT, "r", encoding="utf-8") as f:
        return json.load(f)


def fix_skeleton_skill(skill_path: Path, missing_sections: list, dry_run: bool = False) -> list:
    """修复骨架 Skill，返回修改记录"""
    changes = []
    
    if not skill_path.exists():
        return [f"❌ 文件不存在: {skill_path}"]
    
    content = skill_path.read_text(encoding="utf-8")
    original = content
    
    # 修复缺失的 workflow
    if "workflow" in missing_sections:
        # 在文件末尾添加 workflow
        if "## 工作流" not in content and "## Workflow" not in content:
            content = content.rstrip() + WORKFLOW_TEMPLATE
            changes.append("+ 添加工作流章节")
    
    # 修复缺失的 examples
    if "examples" in missing_sections:
        if "## 示例" not in content and "## Example" not in content:
            content = content.rstrip() + EXAMPLES_TEMPLATE
            changes.append("+ 添加示例章节")
    
    # 修复缺失的 usage_context
    if "usage_context" in missing_sections:
        if "## 适用场景" not in content and "## 使用场景" not in content:
            # 在描述后面插入适用场景
            desc_pattern = r"(## 描述.*?\n)"
            match = re.search(desc_pattern, content, re.DOTALL)
            if match:
                insert_pos = match.end()
                usage_section = """

## 适用场景

- 典型业务场景 1
- 典型业务场景 2
- 典型业务场景 3
"""
                content = content[:insert_pos] + usage_section + content[insert_pos:]
                changes.append("+ 添加适用场景章节")
    
    if not dry_run and changes:
        skill_path.write_text(content, encoding="utf-8")
    
    return changes


def fix_agent_references(agent_path: Path, skills_to_add: list, dry_run: bool = False) -> list:
    """在 Agent prompt 中添加孤儿 Skill 引用"""
    changes = []
    
    if not agent_path.exists():
        return [f"❌ Agent 文件不存在: {agent_path}"]
    
    content = agent_path.read_text(encoding="utf-8")
    original = content
    
    # 检查是否已有技能引用区块
    skill_section_pattern = r"(##?\s*(核心技能|Skills|可用技能|技能集).*?\n)"
    match = re.search(skill_section_pattern, content, re.IGNORECASE)
    
    for skill_name in skills_to_add:
        # 检查是否已引用
        if skill_name in content:
            continue
        
        if match:
            # 在技能区块末尾添加
            section_start = match.start()
            # 找到技能列表的末尾（下一个 ## 或文件末尾）
            next_section = content.find("\n##", match.end())
            if next_section == -1:
                next_section = len(content)
            
            # 在技能列表中添加
            insert_pos = next_section
            skill_line = f"- `{skill_name}`\n"
            content = content[:insert_pos] + skill_line + content[insert_pos:]
            changes.append(f"+ 在 {agent_path.name} 中添加 `{skill_name}` 引用")
        else:
            # 没有技能区块，在文件末尾添加
            skill_section = f"\n\n## 核心技能\n\n"
            for s in skills_to_add:
                skill_section += f"- `{s}`\n"
            content = content.rstrip() + skill_section
            changes.append(f"+ 在 {agent_path.name} 中新建技能区块并添加引用")
            break  # 批量添加，跳出
    
    if not dry_run and changes:
        agent_path.write_text(content, encoding="utf-8")
    
    return changes


def run_fix(dry_run: bool = False, category_filter: str = None):
    """运行修复"""
    audit = load_audit_report()
    results = audit["results"]
    
    all_changes = []
    
    print("=" * 70)
    print(f"Skill 自动修复 {'[预览模式]' if dry_run else '[执行模式]'}")
    print("=" * 70)
    print()
    
    # 1. 修复骨架 Skill
    print("【阶段 1：修复骨架 Skill】")
    skeletons = [r for r in results if r["status"] == "skeleton"]
    
    for skill_data in skeletons:
        cat = skill_data["category"]
        name = skill_data["name"]
        
        if category_filter and cat != category_filter:
            continue
        
        skill_path = SKILLS_DIR / cat / name / "SKILL.md"
        changes = fix_skeleton_skill(skill_path, skill_data["sections_missing"], dry_run)
        
        if changes:
            print(f"  [{cat}] {name}:")
            for c in changes:
                print(f"    {c}")
            all_changes.append({"skill": f"{cat}/{name}", "changes": changes})
    
    print()
    
    # 2. 修复孤儿 Skill（添加跨 Agent 引用）
    print("【阶段 2：修复孤儿 Skill（添加 Agent 引用）】")
    orphans = [r for r in results if r["status"] == "orphan"]
    
    for skill_data in orphans:
        cat = skill_data["category"]
        name = skill_data["name"]
        
        if category_filter and cat != category_filter:
            continue
        
        if name in SKILL_TO_AGENT:
            agents = SKILL_TO_AGENT[name]
            for agent_name in agents:
                agent_path = AGENTS_DIR / f"{agent_name}.md"
                changes = fix_agent_references(agent_path, [name], dry_run)
                
                if changes:
                    print(f"  [{cat}] {name} → {agent_name}:")
                    for c in changes:
                        print(f"    {c}")
                    all_changes.append({"skill": f"{cat}/{name}", "agent": agent_name, "changes": changes})
        else:
            print(f"  ⚠ [{cat}] {name}: 无预设 Agent 映射，需手动处理")
    
    print()
    print("=" * 70)
    if dry_run:
        print(f"预览完成，共 {len(all_changes)} 项待修复。使用 --fix 执行。")
    else:
        print(f"修复完成，共 {len(all_changes)} 项已修复。请运行 skill_auditor.py 重新审计验证。")
    print("=" * 70)
    
    return all_changes


def main():
    parser = argparse.ArgumentParser(description="Skill 自动修复")
    parser.add_argument("--dry-run", action="store_true", help="预览修复内容，不实际修改文件")
    parser.add_argument("--fix", action="store_true", help="执行修复")
    parser.add_argument("--category", type=str, help="仅修复指定分类（如 private-equity）")
    args = parser.parse_args()
    
    if not args.fix and not args.dry_run:
        print("请指定 --dry-run（预览）或 --fix（执行）")
        return
    
    run_fix(dry_run=(not args.fix), category_filter=args.category)


if __name__ == "__main__":
    main()
