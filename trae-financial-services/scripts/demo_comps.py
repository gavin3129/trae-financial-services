#!/usr/bin/env python3
"""
端到端演示：白酒行业可比公司分析
数据来源：Tushare MCP
输出：Excel 分析报告
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils import get_column_letter
import os

# 数据：2026Q1 财务指标（来自 Tushare MCP）
data = [
    {
        "company": "贵州茅台",
        "ts_code": "600519.SH",
        "roe": 10.5687,
        "gross_profit_margin": 89.7592,
        "debt_to_assets": 12.1227,
        "asset_turnover": 0.1754,
        "eps": 21.76,
    },
    {
        "company": "五粮液",
        "ts_code": "000858.SZ",
        "roe": 6.5041,
        "gross_profit_margin": 81.4344,
        "debt_to_assets": 34.3133,
        "asset_turnover": 0.1175,
        "eps": 2.0772,
    },
    {
        "company": "泸州老窖",
        "ts_code": "000568.SZ",
        "roe": 7.3160,
        "gross_profit_margin": 85.8178,
        "debt_to_assets": 21.8137,
        "asset_turnover": 0.1226,
        "eps": 2.52,
    },
]

# 创建输出目录
os.makedirs("./out", exist_ok=True)

wb = Workbook()
ws = wb.active
ws.title = "白酒行业可比分析"

# 颜色定义
DARK_BLUE = "1F4E79"
LIGHT_BLUE = "D9E1F2"
MID_BLUE = "BDD7EE"
GRAY = "F2F2F2"
WHITE = "FFFFFF"

# 字体
font_title = Font(name="Times New Roman", size=12, bold=True, color=WHITE)
font_header = Font(name="Times New Roman", size=11, bold=True, color="000000")
font_input = Font(name="Times New Roman", size=11, color="0000FF")
font_formula = Font(name="Times New Roman", size=11, color="000000")
font_stat = Font(name="Times New Roman", size=11, color="000000")

# 填充
fill_title = PatternFill(start_color=DARK_BLUE, end_color=DARK_BLUE, fill_type="solid")
fill_header = PatternFill(start_color=LIGHT_BLUE, end_color=LIGHT_BLUE, fill_type="solid")
fill_input = PatternFill(start_color=GRAY, end_color=GRAY, fill_type="solid")
fill_white = PatternFill(start_color=WHITE, end_color=WHITE, fill_type="solid")
fill_stat = PatternFill(start_color=GRAY, end_color=GRAY, fill_type="solid")

# 边框
thin_border = Border(
    left=Side(style="thin", color="CCCCCC"),
    right=Side(style="thin", color="CCCCCC"),
    top=Side(style="thin", color="CCCCCC"),
    bottom=Side(style="thin", color="CCCCCC"),
)

# ===== 标题块 =====
ws["B2"] = "白酒行业可比公司分析"
ws["B2"].font = Font(name="Times New Roman", size=14, bold=True)

ws["B3"] = "贵州茅台 (600519.SH) • 五粮液 (000858.SZ) • 泸州老窖 (000568.SZ)"
ws["B3"].font = Font(name="Times New Roman", size=11, italic=True, color="666666")

ws["B4"] = "截至 2026-06-29 | 数据来源: Tushare Pro | 报告期: 2026Q1"
ws["B4"].font = Font(name="Times New Roman", size=10, color="999999")

# ===== 表头 =====
row_start = 6
headers = ["公司", "股票代码", "ROE (%)", "毛利率 (%)", "资产负债率 (%)", "资产周转率", "EPS (元)"]

for col, header in enumerate(headers, 2):  # 从 B 列开始
    cell = ws.cell(row=row_start, column=col, value=header)
    cell.font = font_header
    cell.fill = fill_header
    cell.alignment = Alignment(horizontal="center", vertical="center")
    cell.border = thin_border

# ===== 数据行 =====
for i, d in enumerate(data):
    row = row_start + 1 + i
    values = [
        d["company"],
        d["ts_code"],
        d["roe"] / 100,
        d["gross_profit_margin"] / 100,
        d["debt_to_assets"] / 100,
        d["asset_turnover"],
        d["eps"],
    ]
    for col, val in enumerate(values, 2):
        cell = ws.cell(row=row, column=col, value=val)
        cell.font = font_input
        cell.fill = fill_white
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border
        # 数字格式
        if col in [4, 5, 6]:  # ROE, 毛利率, 资产负债率
            cell.number_format = "0.00%"
        elif col == 8:  # EPS
            cell.number_format = "0.00"

# ===== 统计行 =====
stat_row = row_start + 1 + len(data) + 1
stats = [
    ("最大值", "MAX"),
    ("中位数", "MEDIAN"),
    ("最小值", "MIN"),
]

for stat_name, func in stats:
    row = stat_row
    ws.cell(row=row, column=2, value=stat_name).font = font_stat
    ws.cell(row=row, column=2).fill = fill_stat
    ws.cell(row=row, column=2).border = thin_border
    ws.cell(row=row, column=2).alignment = Alignment(horizontal="left")

    for col in range(4, 9):  # C 到 H 列（ROE 到 EPS）
        col_letter = get_column_letter(col)
        data_start = row_start + 1
        data_end = row_start + len(data)
        formula = f"={func}({col_letter}{data_start}:{col_letter}{data_end})"
        cell = ws.cell(row=row, column=col, value=formula)
        cell.font = font_formula
        cell.fill = fill_stat
        cell.border = thin_border
        cell.alignment = Alignment(horizontal="center")
        if col in [4, 5, 6]:
            cell.number_format = "0.00%"
        elif col == 8:
            cell.number_format = "0.00"

    stat_row += 1

# ===== 列宽 =====
column_widths = [3, 12, 16, 12, 12, 16, 12, 12]
for i, width in enumerate(column_widths, 1):
    ws.column_dimensions[get_column_letter(i)].width = width

# ===== 保存 =====
output_path = "./out/白酒行业可比分析_20260629.xlsx"
wb.save(output_path)
print(f"✅ Excel 文件已生成: {output_path}")
print(f"   包含 {len(data)} 家公司，{len(headers)} 个指标")
