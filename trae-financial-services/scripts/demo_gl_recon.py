#!/usr/bin/env python3
"""
GL Reconciliation 演示脚本
模拟总账(GL)和子账(Subledger)的对账流程
"""

import pandas as pd
import os
from datetime import datetime

# 创建输出目录
os.makedirs("./out", exist_ok=True)

# ========== 模拟数据 ==========

# GL 数据（总账）
gl_data = [
    {"security_id": "AAPL", "account": "1001", "trade_date": "2025-06-27", "quantity": 1000, "local_amount": 185000.00, "base_amount": 185000.00},
    {"security_id": "MSFT", "account": "1001", "trade_date": "2025-06-27", "quantity": 500, "local_amount": 210000.00, "base_amount": 210000.00},
    {"security_id": "GOOGL", "account": "1002", "trade_date": "2025-06-27", "quantity": 300, "local_amount": 135000.00, "base_amount": 135000.00},
    {"security_id": "TSLA", "account": "1001", "trade_date": "2025-06-27", "quantity": 800, "local_amount": 160000.00, "base_amount": 160000.00},
    {"security_id": "AMZN", "account": "1002", "trade_date": "2025-06-27", "quantity": 200, "local_amount": 76000.00, "base_amount": 76000.00},
    # GL 独有的记录
    {"security_id": "NVDA", "account": "1001", "trade_date": "2025-06-27", "quantity": 400, "local_amount": 168000.00, "base_amount": 168000.00},
    # 金额差异的记录
    {"security_id": "META", "account": "1001", "trade_date": "2025-06-27", "quantity": 150, "local_amount": 75500.00, "base_amount": 75500.00},
]

# Subledger 数据（子账）
sub_data = [
    {"security_id": "AAPL", "account": "1001", "trade_date": "2025-06-27", "quantity": 1000, "local_amount": 185000.00, "base_amount": 185000.00},
    {"security_id": "MSFT", "account": "1001", "trade_date": "2025-06-27", "quantity": 500, "local_amount": 210000.00, "base_amount": 210000.00},
    {"security_id": "GOOGL", "account": "1002", "trade_date": "2025-06-27", "quantity": 300, "local_amount": 135000.00, "base_amount": 135000.00},
    {"security_id": "TSLA", "account": "1001", "trade_date": "2025-06-27", "quantity": 800, "local_amount": 160000.00, "base_amount": 160000.00},
    {"security_id": "AMZN", "account": "1002", "trade_date": "2025-06-27", "quantity": 200, "local_amount": 76000.00, "base_amount": 76000.00},
    # 子账独有的记录
    {"security_id": "JPM", "account": "1001", "trade_date": "2025-06-27", "quantity": 600, "local_amount": 144000.00, "base_amount": 144000.00},
    # 金额差异的记录（子账金额不同）
    {"security_id": "META", "account": "1001", "trade_date": "2025-06-27", "quantity": 150, "local_amount": 75200.00, "base_amount": 75200.00},
    # 数量差异的记录
    {"security_id": "NFLX", "account": "1001", "trade_date": "2025-06-27", "quantity": 250, "local_amount": 125000.00, "base_amount": 125000.00},
]

gl_df = pd.DataFrame(gl_data)
sub_df = pd.DataFrame(sub_data)

print("=" * 60)
print("GL Reconciliation 演示")
print("=" * 60)
print(f"\nGL 记录数: {len(gl_df)}")
print(f"Subledger 记录数: {len(sub_df)}")

# ========== 步骤 1: 标准化 ==========
print("\n【步骤 1】数据标准化...")
for df in [gl_df, sub_df]:
    df["security_id"] = df["security_id"].str.upper().str.strip()
    df["account"] = df["account"].str.strip()
    df["trade_date"] = pd.to_datetime(df["trade_date"]).dt.strftime("%Y-%m-%d")
    df["local_amount"] = df["local_amount"].round(2)
    df["base_amount"] = df["base_amount"].round(2)

# ========== 步骤 2: 匹配 ==========
print("【步骤 2】全外连接匹配...")

# 创建键
gl_df["key"] = gl_df["security_id"] + "|" + gl_df["account"] + "|" + gl_df["trade_date"]
sub_df["key"] = sub_df["security_id"] + "|" + sub_df["account"] + "|" + sub_df["trade_date"]

# 全外连接
merged = gl_df.merge(sub_df, on="key", how="outer", suffixes=("_gl", "_sub"), indicator=True)

# 容差设置
AMOUNT_TOLERANCE = 0.01

results = []
for _, row in merged.iterrows():
    key = row["key"]
    
    # 解析键
    parts = key.split("|")
    security_id = parts[0]
    account = parts[1]
    trade_date = parts[2]
    
    # 判断类别
    if row["_merge"] == "both":
        # 键匹配，检查数值
        qty_match = abs(row["quantity_gl"] - row["quantity_sub"]) <= 0
        local_match = abs(row["local_amount_gl"] - row["local_amount_sub"]) <= AMOUNT_TOLERANCE
        base_match = abs(row["base_amount_gl"] - row["base_amount_sub"]) <= AMOUNT_TOLERANCE
        
        if qty_match and local_match and base_match:
            bucket = "匹配"
            cause = "N/A"
        elif qty_match and not local_match:
            bucket = "金额差异"
            cause = "数据质量" if abs(row["local_amount_gl"] - row["local_amount_sub"]) < 1000 else "费用/应计"
        elif not qty_match and local_match:
            bucket = "数量差异"
            cause = "数据质量"
        else:
            bucket = "金额差异"
            cause = "数据质量"
    elif row["_merge"] == "left_only":
        bucket = "仅 GL"
        cause = "重复/遗漏过账"
    else:  # right_only
        bucket = "仅子账"
        cause = "重复/遗漏过账"
    
    results.append({
        "key": key,
        "security_id": security_id,
        "account": account,
        "trade_date": trade_date,
        "bucket": bucket,
        "likely_cause": cause,
        "qty_gl": row.get("quantity_gl", None),
        "qty_sub": row.get("quantity_sub", None),
        "local_gl": row.get("local_amount_gl", None),
        "local_sub": row.get("local_amount_sub", None),
        "base_gl": row.get("base_amount_gl", None),
        "base_sub": row.get("base_amount_sub", None),
        "delta_base": abs(row.get("base_amount_gl", 0) - row.get("base_amount_sub", 0)) if row["_merge"] == "both" else (
            row.get("base_amount_gl", 0) or row.get("base_amount_sub", 0)
        ),
    })

results_df = pd.DataFrame(results)

# ========== 步骤 3: 输出差异报告 ==========
print("【步骤 3】生成差异报告...")

# 分离匹配和非匹配
matched = results_df[results_df["bucket"] == "匹配"]
breaks = results_df[results_df["bucket"] != "匹配"].sort_values("delta_base", ascending=False)

print(f"\n匹配记录: {len(matched)} 条")
print(f"差异记录: {len(breaks)} 条")

# ========== 步骤 4: 生成 Excel ==========
print("【步骤 4】生成 Excel 报告...")

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment

wb = Workbook()

# === 表 1: 差异报告 ===
ws1 = wb.active
ws1.title = "差异报告"

# 标题
ws1["A1"] = "GL ↔ Subledger 差异报告"
ws1["A1"].font = Font(size=14, bold=True)
ws1["A2"] = f"生成日期: {datetime.now().strftime('%Y-%m-%d %H:%M')} | 容差: {AMOUNT_TOLERANCE}"
ws1["A2"].font = Font(size=10, color="999999")

# 表头
headers = ["Security", "Account", "Trade Date", "类别", "可能原因", 
           "Qty (GL)", "Qty (Sub)", "Local (GL)", "Local (Sub)", "Base (GL)", "Base (Sub)", "差异额"]
for col, h in enumerate(headers, 1):
    cell = ws1.cell(row=4, column=col, value=h)
    cell.font = Font(bold=True)
    cell.fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
    cell.alignment = Alignment(horizontal="center")

# 颜色映射
color_map = {
    "匹配": "C6EFCE",
    "金额差异": "FFC7CE",
    "数量差异": "FFEB9C",
    "仅 GL": "B8CCE4",
    "仅子账": "E6B8B7",
}

# 数据
for i, row in breaks.iterrows():
    r = 5 + i
    values = [
        row["security_id"], row["account"], row["trade_date"], row["bucket"], row["likely_cause"],
        row["qty_gl"] if pd.notna(row["qty_gl"]) else "N/A",
        row["qty_sub"] if pd.notna(row["qty_sub"]) else "N/A",
        row["local_gl"] if pd.notna(row["local_gl"]) else "N/A",
        row["local_sub"] if pd.notna(row["local_sub"]) else "N/A",
        row["base_gl"] if pd.notna(row["base_gl"]) else "N/A",
        row["base_sub"] if pd.notna(row["base_sub"]) else "N/A",
        row["delta_base"],
    ]
    for col, v in enumerate(values, 1):
        cell = ws1.cell(row=r, column=col, value=v)
        cell.fill = PatternFill(start_color=color_map.get(row["bucket"], "FFFFFF"), 
                                end_color=color_map.get(row["bucket"], "FFFFFF"), fill_type="solid")
        if col in [8, 9, 10, 11, 12] and isinstance(v, (int, float)):
            cell.number_format = "#,##0.00"

# 列宽
for i, w in enumerate([12, 10, 12, 12, 14, 10, 10, 14, 14, 14, 14, 12], 1):
    ws1.column_dimensions[chr(64 + i)].width = w

# === 表 2: 汇总 ===
ws2 = wb.create_sheet("汇总")
ws2["A1"] = "对账汇总"
ws2["A1"].font = Font(size=14, bold=True)

# 按类别汇总
summary = results_df.groupby("bucket").agg(
    count=("key", "count"),
    total_delta=("delta_base", "sum"),
).reset_index()

ws2["A3"] = "类别"
ws2["B3"] = "数量"
ws2["C3"] = "差异总额"
for col in ["A", "B", "C"]:
    ws2[f"{col}3"].font = Font(bold=True)
    ws2[f"{col}3"].fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")

for i, row in summary.iterrows():
    r = 4 + i
    ws2.cell(row=r, column=1, value=row["bucket"])
    ws2.cell(row=r, column=2, value=row["count"])
    ws2.cell(row=r, column=3, value=row["total_delta"])
    ws2.cell(row=r, column=3).number_format = "#,##0.00"
    ws2.cell(row=r, column=1).fill = PatternFill(
        start_color=color_map.get(row["bucket"], "FFFFFF"),
        end_color=color_map.get(row["bucket"], "FFFFFF"), fill_type="solid"
    )

# 匹配率
total = len(results_df)
matched_count = len(matched)
match_rate = matched_count / total * 100

ws2[f"A{4 + len(summary) + 1}"] = "匹配率"
ws2[f"B{4 + len(summary) + 1}"] = f"{match_rate:.2f}%"
ws2[f"A{4 + len(summary) + 1}"].font = Font(bold=True)
ws2[f"B{4 + len(summary) + 1}"].font = Font(bold=True, color="006100")

# === 保存 ===
output_path = "./out/GL_Recon_Report_20260629.xlsx"
wb.save(output_path)

print(f"\n{'=' * 60}")
print(f"✅ 差异报告已生成: {output_path}")
print(f"{'=' * 60}")
print(f"\n汇总:")
print(f"  总记录数: {total}")
print(f"  匹配: {matched_count} ({match_rate:.1f}%)")
for _, row in summary.iterrows():
    if row["bucket"] != "匹配":
        print(f"  {row['bucket']}: {row['count']} 条 (差异额: {row['total_delta']:,.2f})")
