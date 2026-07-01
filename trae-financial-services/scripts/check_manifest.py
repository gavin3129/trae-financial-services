#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_manifest.py
用途：检查整个项目的 manifest 引用完整性。

功能说明：
    1. 扫描 skills/ 下所有 SKILL.md，提取引用的其他 skill 名称并校验存在性
    2. 检查 orchestrator/configs/*.yaml 中引用的 subagents 是否存在对应的 .md 文件
    3. 检查 orchestrator/schemas/*.json 是否都有对应的 subagent
    4. 检查 agents/*.md 中引用的 skills 是否存在于 skills/ 目录
    5. 输出检查结果（通过/失败项列表），失败时给出修复建议
    6. 支持 --fix 自动修复简单问题（如大小写不一致）

用法示例：
    python check_manifest.py
    python check_manifest.py --fix
    python check_manifest.py --verbose
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple

try:
    import yaml
except ImportError:
    print("错误：未安装 PyYAML 库。请执行：pip install pyyaml")
    sys.exit(1)

# 项目根目录（本脚本位于 scripts/ 下）
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = PROJECT_ROOT / "skills"
AGENTS_DIR = PROJECT_ROOT / "agents"
CONFIGS_DIR = PROJECT_ROOT / "orchestrator" / "configs"
SCHEMAS_DIR = PROJECT_ROOT / "orchestrator" / "schemas"
SUBAGENTS_DIR = PROJECT_ROOT / "orchestrator" / "subagents"

# 正则：匹配 Markdown 反引号包裹的文本
BACKTICK_RE = re.compile(r"`([^`]+)`")
# 正则：匹配 frontmatter 中的 name 字段
FRONTMATTER_NAME_RE = re.compile(r"^name:\s*(.+)$", re.MULTILINE)


class CheckResult:
    """单项检查结果。"""

    def __init__(self, category: str, name: str, status: str, message: str = "", fix_suggestion: str = ""):
        self.category = category
        self.name = name
        self.status = status  # "PASS" | "FAIL" | "WARN"
        self.message = message
        self.fix_suggestion = fix_suggestion

    def __repr__(self):
        return f"[{self.status}] {self.category}/{self.name}: {self.message}"


def discover_all_skills() -> Set[str]:
    """
    发现 skills/ 目录下所有 skill 名称。

    Returns:
        所有 skill 目录名的小写集合
    """
    skills = set()
    if not SKILLS_DIR.exists():
        return skills
    for category_dir in SKILLS_DIR.iterdir():
        if category_dir.is_dir():
            for skill_dir in category_dir.iterdir():
                if skill_dir.is_dir() and (skill_dir / "SKILL.md").exists():
                    skills.add(skill_dir.name.lower())
    return skills


def extract_backtick_refs(text: str) -> Set[str]:
    """
    从 Markdown 文本中提取反引号包裹的引用。

    Args:
        text: Markdown 文本内容

    Returns:
        反引号内文本的集合
    """
    return set(BACKTICK_RE.findall(text))


def extract_skill_name_from_frontmatter(text: str) -> str:
    """
    从 SKILL.md frontmatter 中提取 name 字段。

    Args:
        text: 文件内容

    Returns:
        skill 名称，若未找到则返回空字符串
    """
    match = FRONTMATTER_NAME_RE.search(text)
    if match:
        return match.group(1).strip()
    return ""


def check_skill_cross_references(all_skills: Set[str], verbose: bool = False) -> List[CheckResult]:
    """
    检查 skills/ 下各 SKILL.md 中引用的其他 skill 是否存在。

    Args:
        all_skills: 所有已知 skill 名称集合
        verbose: 是否输出详细信息

    Returns:
        检查结果列表
    """
    results = []
    if not SKILLS_DIR.exists():
        results.append(CheckResult("skill-ref", "skills/", "FAIL", "skills/ 目录不存在"))
        return results

    for category_dir in sorted(SKILLS_DIR.iterdir()):
        if not category_dir.is_dir():
            continue
        for skill_dir in sorted(category_dir.iterdir()):
            if not skill_dir.is_dir():
                continue
            skill_md = skill_dir / "SKILL.md"
            if not skill_md.exists():
                continue

            self_name = skill_dir.name.lower()
            content = skill_md.read_text(encoding="utf-8")
            refs = extract_backtick_refs(content)

            # 过滤出可能是 skill 引用的项（与已知 skill 名大小写不敏感匹配）
            matched_refs = {r for r in refs if r.lower() in all_skills and r.lower() != self_name}

            for ref in matched_refs:
                ref_lower = ref.lower()
                if ref_lower in all_skills:
                    # 检查大小写是否一致
                    exact_match = any(s == ref for s in all_skills)
                    if not exact_match and ref_lower in all_skills:
                        correct = next(s for s in all_skills if s == ref_lower)
                        results.append(CheckResult(
                            "skill-ref",
                            f"{category_dir.name}/{skill_dir.name}",
                            "WARN",
                            f"SKILL.md 中引用 skill `{ref}` 大小写不一致，正确名称为 `{correct}`",
                            fix_suggestion=f"将 `{ref}` 改为 `{correct}`"
                        ))
                    else:
                        if verbose:
                            results.append(CheckResult(
                                "skill-ref",
                                f"{category_dir.name}/{skill_dir.name}",
                                "PASS",
                                f"引用 skill `{ref}` 存在"
                            ))

            # 检查是否存在引用但 skill 不存在的情况（理论上通过匹配过滤不会发生，但保留逻辑）
            unknown_refs = {r for r in refs if r.lower() not in all_skills and re.match(r"^[a-z0-9-]+$", r.lower())}
            # 这里 unknown_refs 是看起来像 skill 名但不在列表中的
            for ref in unknown_refs:
                # 排除常见的非 skill 引用（如 json, yaml, python, excel, tushare 接口名等）
                common_terms = {
                    # 文件格式与技术术语
                    "json", "yaml", "yml", "python", "excel", "ppt", "pptx", "docx",
                    "xlsx", "csv", "pdf", "html", "md", "sql", "mcp", "wind",
                    "tushare", "url", "api", "http", "https", "git", "ssh", "docker",
                    "npm", "node", "js", "ts", "tsx", "jsx", "css", "scss",
                    # Tushare 数据接口名
                    "income", "balancesheet", "cashflow", "daily", "moneyflow",
                    "fina_indicator", "daily_basic", "forecast", "concept", "industry",
                    "stock_basic", "trade_cal", "index_daily", "fund_nav",
                    # Excel 函数与公式
                    "average", "sum", "max", "min", "median", "quartile", "if",
                    "vlookup", "hlookup", "index", "match", "offset", "indirect",
                    "sumif", "countif", "sumifs", "countifs", "round", "roundup",
                    "rounddown", "abs", "power", "sqrt", "log", "exp",
                    # 金融常用缩写与术语
                    "ltm", "ebitda", "ev", "pe", "pb", "roe", "roa", "dcf",
                    "lbo", "ipo", "arr", "saas", "fcff", "fcfe", "nav",
                    "yoy", "qoq", "cagr", "eps", "bvps", "ps", "peg",
                    "wacc", "terminal", "npv", "irr", "moic", "dpi", "tvpi",
                    "lp", "gp", "spv", "q\&a", "qa", "md\&a", "esg", "kyc",
                    "aml", "gaap", "ifrs", "cas", "usgaap", "p\&l", "bs", "cf",
                    "ebit", "ebt", "ni", "capex", "opex", "sg\&a", "r\&d",
                    "rev", "gross", "margin", "markup", "leverage", "coverage",
                    "dy", "tdy", "fye", "fy", "tm", "dm", "em", "bm", "vm",
                    # 常见英文单词（非 skill 名）
                    "news", "usa", "us", "uk", "cn", "hk", "eu", "jp",
                    "yes", "no", "ok", "true", "false", "null", "none",
                    "na", "n/a", "tbd", "todo", "wip", "draft", "final",
                    "new", "old", "current", "previous", "next", "last",
                    "high", "low", "open", "close", "volume", "amount",
                    "buy", "sell", "hold", "overweight", "underweight", "neutral",
                    "long", "short", "bull", "bear", "long-term", "short-term",
                    # Python 包名与工具
                    "python-pptx", "openpyxl", "pandas", "numpy", "matplotlib",
                    "seaborn", "plotly", "jupyter", "conda", "pip", "venv",
                    # 其他常见引用
                    "id", "uuid", "guid", "key", "value", "name", "type",
                    "status", "code", "msg", "message", "data", "result",
                    "error", "warn", "info", "debug", "trace", "log",
                    "src", "dest", "source", "target", "path", "dir", "file",
                    "read", "write", "open", "close", "create", "delete",
                    "get", "post", "put", "patch", "delete",
                    "start", "end", "begin", "finish", "stop", "pause", "resume",
                    "init", "setup", "config", "settings", "options", "params",
                    "args", "kwargs", "input", "output", "in", "out",
                    "user", "admin", "root", "guest", "system", "public", "private",
                    "org", "team", "group", "role", "permission", "auth",
                    "login", "logout", "signin", "signout", "register",
                    "home", "main", "index", "default", "template", "example",
                    "demo", "test", "prod", "dev", "stg", "staging", "release",
                    "v1", "v2", "v3", "v0", "alpha", "beta", "rc", "ga",
                    # 日期时间相关
                    "date", "time", "datetime", "timestamp", "timezone", "utc",
                    "year", "month", "day", "hour", "minute", "second",
                    "mon", "tue", "wed", "thu", "fri", "sat", "sun",
                    "jan", "feb", "mar", "apr", "may", "jun",
                    "jul", "aug", "sep", "oct", "nov", "dec",
                }
                # 排除纯数字、日期格式、带单位的数字
                if re.match(r"^\d+$", ref) or re.match(r"^\d{4}-\d{2}-\d{2}$", ref) or re.match(r"^\d+[kmgtp]?$", ref, re.I):
                    continue
                if ref.lower() in common_terms:
                    continue
                results.append(CheckResult(
                    "skill-ref",
                    f"{category_dir.name}/{skill_dir.name}",
                    "WARN",
                    f"SKILL.md 中引用 `{ref}` 看起来像是 skill 但不在已知列表中",
                    fix_suggestion=f"确认 `{ref}` 是否为有效 skill 名称，或检查拼写"
                ))

    return results


def check_config_subagents(verbose: bool = False) -> List[CheckResult]:
    """
    检查 orchestrator/configs/*.yaml 中引用的 subagents 是否存在对应的 .md 文件。

    Args:
        verbose: 是否输出详细信息

    Returns:
        检查结果列表
    """
    results = []
    if not CONFIGS_DIR.exists():
        results.append(CheckResult("config-subagent", "configs/", "FAIL", "configs/ 目录不存在"))
        return results

    for config_file in sorted(CONFIGS_DIR.glob("*.yaml")):
        agent_name = config_file.stem
        try:
            with open(config_file, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
        except Exception as e:
            results.append(CheckResult("config-subagent", agent_name, "FAIL", f"YAML 解析失败：{e}"))
            continue

        if not data or "subagents" not in data:
            results.append(CheckResult("config-subagent", agent_name, "WARN", "未定义 subagents 列表"))
            continue

        for subagent in data["subagents"]:
            subagent_name = subagent.get("name", "")
            if not subagent_name:
                results.append(CheckResult("config-subagent", agent_name, "FAIL", "存在未命名的 subagent"))
                continue

            md_file = SUBAGENTS_DIR / agent_name / f"{subagent_name}.md"
            if md_file.exists():
                if verbose:
                    results.append(CheckResult(
                        "config-subagent",
                        f"{agent_name}/{subagent_name}",
                        "PASS",
                        f"subagent .md 文件存在：{md_file.relative_to(PROJECT_ROOT)}"
                    ))
            else:
                results.append(CheckResult(
                    "config-subagent",
                    f"{agent_name}/{subagent_name}",
                    "FAIL",
                    f"subagent .md 文件缺失：{md_file.relative_to(PROJECT_ROOT)}",
                    fix_suggestion=f"创建文件 {md_file.relative_to(PROJECT_ROOT)} 或从配置中移除该 subagent"
                ))

    return results


def check_schema_subagents(verbose: bool = False) -> List[CheckResult]:
    """
    检查 orchestrator/schemas/*.json 是否都有对应的 subagent .md 文件。

    Args:
        verbose: 是否输出详细信息

    Returns:
        检查结果列表
    """
    results = []
    if not SCHEMAS_DIR.exists():
        results.append(CheckResult("schema-subagent", "schemas/", "FAIL", "schemas/ 目录不存在"))
        return results

    for agent_dir in sorted(SCHEMAS_DIR.iterdir()):
        if not agent_dir.is_dir():
            continue
        agent_name = agent_dir.name

        for schema_file in sorted(agent_dir.glob("*.json")):
            subagent_name = schema_file.stem
            md_file = SUBAGENTS_DIR / agent_name / f"{subagent_name}.md"

            if md_file.exists():
                if verbose:
                    results.append(CheckResult(
                        "schema-subagent",
                        f"{agent_name}/{subagent_name}",
                        "PASS",
                        f"schema 对应 subagent .md 存在：{md_file.relative_to(PROJECT_ROOT)}"
                    ))
            else:
                results.append(CheckResult(
                    "schema-subagent",
                    f"{agent_name}/{subagent_name}",
                    "FAIL",
                    f"schema 文件 {schema_file.relative_to(PROJECT_ROOT)} 缺少对应 subagent .md：{md_file.relative_to(PROJECT_ROOT)}",
                    fix_suggestion=f"创建 subagent 文件 {md_file.relative_to(PROJECT_ROOT)} 或删除多余 schema"
                ))

    return results


def check_agent_skill_refs(all_skills: Set[str], verbose: bool = False) -> List[CheckResult]:
    """
    检查 agents/*.md 中引用的 skills 是否存在于 skills/ 目录。

    Args:
        all_skills: 所有已知 skill 名称集合
        verbose: 是否输出详细信息

    Returns:
        检查结果列表
    """
    results = []
    if not AGENTS_DIR.exists():
        results.append(CheckResult("agent-skill", "agents/", "FAIL", "agents/ 目录不存在"))
        return results

    for agent_file in sorted(AGENTS_DIR.glob("*.md")):
        agent_name = agent_file.stem
        content = agent_file.read_text(encoding="utf-8")
        refs = extract_backtick_refs(content)

        for ref in refs:
            ref_lower = ref.lower()
            if ref_lower in all_skills:
                # 检查大小写是否一致
                if ref_lower != ref and ref_lower in all_skills:
                    correct = ref_lower
                    results.append(CheckResult(
                        "agent-skill",
                        f"{agent_name}/{ref}",
                        "WARN",
                        f"Agent `{agent_name}` 中引用 skill `{ref}` 大小写不一致，正确名称为 `{correct}`",
                        fix_suggestion=f"将 `{ref}` 改为 `{correct}`"
                    ))
                else:
                    if verbose:
                        results.append(CheckResult(
                            "agent-skill",
                            f"{agent_name}/{ref}",
                            "PASS",
                            f"引用 skill `{ref}` 存在"
                        ))

    return results


def apply_fixes(results: List[CheckResult], verbose: bool = False) -> Tuple[int, int]:
    """
    自动修复简单问题（如大小写不一致）。

    Args:
        results: 检查结果列表
        verbose: 是否输出修复详情

    Returns:
        (修复成功数, 修复失败数)
    """
    fixed = 0
    failed = 0

    for result in results:
        if result.status != "WARN":
            continue

        # 处理 SKILL.md 中的大小写不一致
        if result.category == "skill-ref" and "大小写不一致" in result.message:
            # 提取正确名称
            match = re.search(r"正确名称为 `([^`]+)`", result.message)
            if not match:
                continue
            correct = match.group(1)
            # 提取错误名称
            wrong_match = re.search(r"引用 skill `([^`]+)`", result.message)
            if not wrong_match:
                continue
            wrong = wrong_match.group(1)

            parts = result.name.split("/")
            if len(parts) == 2:
                skill_md = SKILLS_DIR / parts[0] / parts[1] / "SKILL.md"
                if skill_md.exists():
                    try:
                        content = skill_md.read_text(encoding="utf-8")
                        # 只替换反引号包裹的精确匹配
                        new_content = content.replace(f"`{wrong}`", f"`{correct}`")
                        if new_content != content:
                            skill_md.write_text(new_content, encoding="utf-8")
                            fixed += 1
                            if verbose:
                                print(f"  [已修复] {skill_md.relative_to(PROJECT_ROOT)}: `{wrong}` -> `{correct}`")
                        else:
                            failed += 1
                    except Exception as e:
                        failed += 1
                        if verbose:
                            print(f"  [修复失败] {skill_md.relative_to(PROJECT_ROOT)}: {e}")

        # 处理 agents/*.md 中的大小写不一致
        elif result.category == "agent-skill" and "大小写不一致" in result.message:
            match = re.search(r"正确名称为 `([^`]+)`", result.message)
            if not match:
                continue
            correct = match.group(1)
            wrong_match = re.search(r"引用 skill `([^`]+)`", result.message)
            if not wrong_match:
                continue
            wrong = wrong_match.group(1)

            agent_name = result.name.split("/")[0]
            agent_file = AGENTS_DIR / f"{agent_name}.md"
            if agent_file.exists():
                try:
                    content = agent_file.read_text(encoding="utf-8")
                    new_content = content.replace(f"`{wrong}`", f"`{correct}`")
                    if new_content != content:
                        agent_file.write_text(new_content, encoding="utf-8")
                        fixed += 1
                        if verbose:
                            print(f"  [已修复] {agent_file.relative_to(PROJECT_ROOT)}: `{wrong}` -> `{correct}`")
                    else:
                        failed += 1
                except Exception as e:
                    failed += 1
                    if verbose:
                        print(f"  [修复失败] {agent_file.relative_to(PROJECT_ROOT)}: {e}")

    return fixed, failed


def print_report(results: List[CheckResult], verbose: bool = False) -> int:
    """
    打印检查报告。

    Args:
        results: 检查结果列表
        verbose: 是否显示通过项

    Returns:
        失败项数量（作为退出码）
    """
    categories = {}
    for r in results:
        categories.setdefault(r.category, []).append(r)

    fail_count = 0
    warn_count = 0
    pass_count = 0

    for cat_name, cat_results in sorted(categories.items()):
        cat_fails = [r for r in cat_results if r.status == "FAIL"]
        cat_warns = [r for r in cat_results if r.status == "WARN"]
        cat_passes = [r for r in cat_results if r.status == "PASS"]

        fail_count += len(cat_fails)
        warn_count += len(cat_warns)
        pass_count += len(cat_passes)

        print(f"\n{'='*60}")
        print(f" 检查类别: {cat_name}")
        print(f"{'='*60}")

        if cat_fails:
            print(f"\n  [失败] ({len(cat_fails)} 项)")
            for r in cat_fails:
                print(f"    - {r.name}: {r.message}")
                if r.fix_suggestion:
                    print(f"      修复建议: {r.fix_suggestion}")

        if cat_warns:
            print(f"\n  [警告] ({len(cat_warns)} 项)")
            for r in cat_warns:
                print(f"    - {r.name}: {r.message}")
                if r.fix_suggestion:
                    print(f"      修复建议: {r.fix_suggestion}")

        if verbose and cat_passes:
            print(f"\n  [通过] ({len(cat_passes)} 项)")
            for r in cat_passes:
                print(f"    - {r.name}: {r.message}")

        if not cat_fails and not cat_warns and not (verbose and cat_passes):
            print("  该类别下无异常项。")

    print(f"\n{'='*60}")
    print(f" 检查汇总")
    print(f"{'='*60}")
    print(f"  通过: {pass_count}")
    print(f"  警告: {warn_count}")
    print(f"  失败: {fail_count}")

    if fail_count == 0 and warn_count == 0:
        print(f"\n  MANIFEST CHECK PASSED")
        return 0
    elif fail_count == 0:
        print(f"\n  MANIFEST CHECK PASSED (含 {warn_count} 项警告)")
        return 0
    else:
        print(f"\n  MANIFEST CHECK FAILED ({fail_count} 项失败)")
        return fail_count


def main() -> int:
    """主入口函数。"""
    parser = argparse.ArgumentParser(
        description="检查项目 manifest 引用完整性。",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s
  %(prog)s --verbose
  %(prog)s --fix --verbose
        """
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        default=False,
        help="输出详细的通过项信息"
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        default=False,
        help="自动修复简单问题（如大小写不一致）"
    )
    args = parser.parse_args()

    all_skills = discover_all_skills()
    if args.verbose:
        print(f"发现 {len(all_skills)} 个 skill: {', '.join(sorted(all_skills))}")

    results = []
    results.extend(check_skill_cross_references(all_skills, verbose=args.verbose))
    results.extend(check_config_subagents(verbose=args.verbose))
    results.extend(check_schema_subagents(verbose=args.verbose))
    results.extend(check_agent_skill_refs(all_skills, verbose=args.verbose))

    if args.fix:
        print("\n" + "="*60)
        print(" 开始自动修复...")
        print("="*60)
        fixed, failed = apply_fixes(results, verbose=args.verbose)
        print(f" 修复完成：成功 {fixed} 项，失败 {failed} 项")
        if fixed > 0:
            # 修复后重新检查
            print("\n 重新运行检查...")
            results = []
            results.extend(check_skill_cross_references(all_skills, verbose=args.verbose))
            results.extend(check_config_subagents(verbose=args.verbose))
            results.extend(check_schema_subagents(verbose=args.verbose))
            results.extend(check_agent_skill_refs(all_skills, verbose=args.verbose))

    return print_report(results, verbose=args.verbose)


if __name__ == "__main__":
    sys.exit(main())
