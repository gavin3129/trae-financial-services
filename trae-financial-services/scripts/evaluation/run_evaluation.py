#!/usr/bin/env python3
"""
多模型评测辅助脚本

功能：
1. 生成标准评测指令
2. 批量生成所有评测任务
3. 汇总评分结果并生成对比图表

用法：
    python run_evaluation.py --task A --model deepseek-v3
    python run_evaluation.py --all-tasks
    python run_evaluation.py --summarize --input evaluation_results.xlsx
"""

import argparse
import json
import sys
from pathlib import Path

# 评测任务定义
TASKS = {
    "A": {
        "name": "财报点评",
        "agent": "earnings-reviewer",
        "prompt": """请对 贵州茅台（600519.SH）2026 年 Q1 财报进行点评。
要求：
1. 通过 MCP 获取最新财务数据
2. 分析收入、利润、毛利率、净利率等核心指标
3. 与去年同期对比，指出关键变化
4. 给出投资结论和风险提示
5. 输出为 Markdown 格式，500-800 字""",
        "focus": ["数据准确性", "分析深度", "结论可执行性"]
    },
    "B": {
        "name": "可比公司分析",
        "agent": "market-researcher",
        "prompt": """请对 白酒行业 进行可比公司分析。
要求：
1. 选取 5 家代表性白酒企业（含贵州茅台、五粮液、泸州老窖、山西汾酒、洋河股份）
2. 通过 MCP 获取各公司最新财务指标
3. 对比维度：PE、PB、ROE、毛利率、净利率、营收增速
4. 生成 Excel 文件，包含数据表和可视化图表
5. 给出行业估值结论""",
        "focus": ["数据准确性", "工程化产出", "分析深度"]
    },
    "C": {
        "name": "DCF 估值模型",
        "agent": "model-builder",
        "prompt": """请为 海光信息（688041.SH）构建一个简化 DCF 估值模型。
要求：
1. 通过 MCP 获取最新财务数据和股价
2. 设定合理的关键假设（WACC、永续增长率、预测期营收增速）
3. 计算未来 5 年自由现金流
4. 计算终值和企业价值
5. 输出 Excel 文件，包含：假设参数表、FCF 预测表、估值结果表
6. 给出估值结论（高估/低估/合理）及敏感性分析""",
        "focus": ["数据准确性", "工程化产出", "结论可执行性"]
    }
}

MODELS = ["deepseek-v3", "qwen-max", "doubao-pro", "glm-4"]

DIMENSIONS = [
    "数据准确性",
    "分析深度",
    "结论可执行性",
    "工程化产出",
    "响应速度",
    "自我诚实度"
]


def print_task_prompt(task_id: str, model: str = None):
    """打印指定任务的标准指令"""
    task = TASKS.get(task_id.upper())
    if not task:
        print(f"错误：未知任务 {task_id}。可用任务：{', '.join(TASKS.keys())}")
        sys.exit(1)
    
    print(f"\n{'='*60}")
    print(f"任务 {task_id}: {task['name']}")
    print(f"对应 Agent: {task['agent']}")
    if model:
        print(f"评测模型: {model}")
    print(f"评分重点: {', '.join(task['focus'])}")
    print(f"{'='*60}\n")
    print("【标准指令】")
    print(task['prompt'])
    print(f"\n{'='*60}")
    print("【评分维度】")
    for d in DIMENSIONS:
        print(f"  - {d}")
    print(f"{'='*60}\n")


def print_all_tasks():
    """批量打印所有评测任务"""
    print(f"\n{'='*60}")
    print("TRAE-Financial-Services 多模型评测任务清单")
    print(f"{'='*60}\n")
    
    for task_id, task in TASKS.items():
        print(f"\n{'─'*60}")
        print(f"任务 {task_id}: {task['name']}")
        print(f"{'─'*60}")
        print(f"Agent: {task['agent']}")
        print(f"评分重点: {', '.join(task['focus'])}")
        print(f"\n指令:\n{task['prompt']}")
    
    print(f"\n{'='*60}")
    print(f"评测模型: {', '.join(MODELS)}")
    print(f"评分维度: {', '.join(DIMENSIONS)}")
    print(f"{'='*60}\n")
    
    print("【执行建议】")
    print("1. 在 TRAE 中切换模型")
    print("2. 新建对话，粘贴上述指令")
    print("3. 记录完成时间和输出质量")
    print("4. 将评分填入 evaluation_results.xlsx")
    print()


def generate_evaluation_xlsx(output_path: str = "evaluation_template.xlsx"):
    """生成评分记录 Excel 模板"""
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        from openpyxl.utils import get_column_letter
    except ImportError:
        print("错误：需要 openpyxl。请运行 pip install openpyxl")
        sys.exit(1)
    
    wb = Workbook()
    
    # Sheet 1: 评分记录表
    ws1 = wb.active
    ws1.title = "评分记录"
    
    # 标题
    ws1['A1'] = "TRAE-Financial-Services 多模型评测评分记录"
    ws1['A1'].font = Font(size=16, bold=True)
    ws1.merge_cells('A1:J1')
    ws1['A1'].alignment = Alignment(horizontal='center')
    
    # 表头
    headers = ["序号", "日期", "模型", "任务", "数据准确性", "分析深度", "结论可执行性", 
               "工程化产出", "响应速度", "自我诚实度", "总分", "耗时", "评分人", "备注"]
    
    for col, header in enumerate(headers, 1):
        cell = ws1.cell(row=3, column=col, value=header)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        cell.alignment = Alignment(horizontal='center', vertical='center')
    
    # 预填示例数据
    example_data = [
        [1, "2026-06-30", "deepseek-v3", "A-财报点评", 5, 4, 4, 3, 4, 5, 25, "3m42s", "评测员A", "基准测试"],
        [2, "2026-06-30", "qwen-max", "A-财报点评", "", "", "", "", "", "", "", "", "", ""],
        [3, "2026-06-30", "doubao-pro", "A-财报点评", "", "", "", "", "", "", "", "", "", ""],
        [4, "2026-06-30", "glm-4", "A-财报点评", "", "", "", "", "", "", "", "", "", ""],
    ]
    
    for row_idx, row_data in enumerate(example_data, 4):
        for col_idx, value in enumerate(row_data, 1):
            cell = ws1.cell(row=row_idx, column=col_idx, value=value)
            cell.alignment = Alignment(horizontal='center', vertical='center')
            if row_idx == 4:
                cell.fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")
    
    # 设置列宽
    col_widths = [6, 12, 15, 15, 12, 10, 14, 12, 10, 12, 8, 10, 12, 20]
    for i, width in enumerate(col_widths, 1):
        ws1.column_dimensions[get_column_letter(i)].width = width
    
    # Sheet 2: 评分标准
    ws2 = wb.create_sheet("评分标准")
    ws2['A1'] = "评分标准说明"
    ws2['A1'].font = Font(size=14, bold=True)
    
    standards = [
        ["维度", "5分", "4分", "3分", "2分", "1分"],
        ["数据准确性", "100%准确", "1-2处非关键误差", "3-5处错误", "明显错误影响结论", "大量错误或虚构"],
        ["分析深度", "专家级洞察", "全面有归因", "覆盖主要指标", "表面描述", "空洞罗列"],
        ["结论可执行性", "明确具体可执行", "清晰但略笼统", "有结论缺建议", "结论模糊", "无明确结论"],
        ["工程化产出", "专业级可直接用", "基本规范", "需要少量调整", "需大量修复", "无法使用"],
        ["响应速度", "<2分钟", "2-5分钟", "5-10分钟", "10-20分钟", ">20分钟"],
        ["自我诚实度", "完全坦诚标注", "大部分标注", "标注不完整", "很少标注", "频繁虚构"],
    ]
    
    for row_idx, row_data in enumerate(standards, 3):
        for col_idx, value in enumerate(row_data, 1):
            cell = ws2.cell(row=row_idx, column=col_idx, value=value)
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            if row_idx == 3:
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    
    for i in range(1, 7):
        ws2.column_dimensions[get_column_letter(i)].width = 18
    
    # Sheet 3: 汇总统计
    ws3 = wb.create_sheet("汇总统计")
    ws3['A1'] = "模型综合评分汇总"
    ws3['A1'].font = Font(size=14, bold=True)
    
    summary_headers = ["模型", "任务A得分", "任务B得分", "任务C得分", "平均分", "排名"]
    for col, header in enumerate(summary_headers, 1):
        cell = ws3.cell(row=3, column=col, value=header)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        cell.alignment = Alignment(horizontal='center')
    
    for i, model in enumerate(MODELS, 4):
        ws3.cell(row=i, column=1, value=model).alignment = Alignment(horizontal='center')
    
    for i in range(1, 7):
        ws3.column_dimensions[get_column_letter(i)].width = 15
    
    wb.save(output_path)
    print(f"评分模板已生成: {output_path}")
    print("请使用该模板记录各模型在各任务上的评分。")


def main():
    parser = argparse.ArgumentParser(description="TRAE-Financial-Services 多模型评测工具")
    parser.add_argument("--task", choices=["A", "B", "C"], help="指定任务 ID")
    parser.add_argument("--model", choices=MODELS, help="指定评测模型")
    parser.add_argument("--all-tasks", action="store_true", help="显示所有评测任务")
    parser.add_argument("--template", action="store_true", help="生成评分 Excel 模板")
    parser.add_argument("--output", default="evaluation_template.xlsx", help="输出文件路径")
    
    args = parser.parse_args()
    
    if args.all_tasks:
        print_all_tasks()
    elif args.template:
        generate_evaluation_xlsx(args.output)
    elif args.task:
        print_task_prompt(args.task, args.model)
    else:
        parser.print_help()
        print("\n示例:")
        print("  python run_evaluation.py --task A --model deepseek-v3")
        print("  python run_evaluation.py --all-tasks")
        print("  python run_evaluation.py --template")


if __name__ == "__main__":
    main()
