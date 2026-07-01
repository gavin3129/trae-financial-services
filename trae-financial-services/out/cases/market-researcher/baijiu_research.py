# -*- coding: utf-8 -*-
"""
白酒行业深度研究 Excel 报告生成脚本
使用 openpyxl 生成专业财务分析报表
"""

import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, NamedStyle
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import ColorScaleRule

# ============================================================
# 路径配置
# ============================================================
OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "白酒行业深度研究报告.xlsx")

# ============================================================
# 配色方案（蓝灰主色调）
# ============================================================
COLOR_HEADER_BG = "4A6FA5"       # 深蓝灰表头背景
COLOR_HEADER_FONT = "FFFFFF"     # 表头白色字体
COLOR_INPUT_FONT = "1F4E79"      # 输入值蓝色字体
COLOR_FORMULA_FONT = "000000"    # 公式黑色字体
COLOR_ALT_ROW = "D6E3F0"         # 交替行浅蓝灰背景
COLOR_STAT_BG = "B0C4DE"         # 统计行背景
COLOR_BORDER = "8FAADC"          # 边框蓝色
COLOR_TITLE_BG = "2F5496"        # 标题栏深蓝背景

# ============================================================
# 基础样式定义
# ============================================================
thin_border = Border(
    left=Side(style='thin', color=COLOR_BORDER),
    right=Side(style='thin', color=COLOR_BORDER),
    top=Side(style='thin', color=COLOR_BORDER),
    bottom=Side(style='thin', color=COLOR_BORDER)
)

header_font = Font(name='微软雅黑', size=11, bold=True, color=COLOR_HEADER_FONT)
header_fill = PatternFill(start_color=COLOR_HEADER_BG, end_color=COLOR_HEADER_BG, fill_type='solid')
input_font = Font(name='微软雅黑', size=10, color=COLOR_INPUT_FONT)
formula_font = Font(name='微软雅黑', size=10, color=COLOR_FORMULA_FONT)
stat_font = Font(name='微软雅黑', size=10, bold=True, color=COLOR_FORMULA_FONT)
stat_fill = PatternFill(start_color=COLOR_STAT_BG, end_color=COLOR_STAT_BG, fill_type='solid')
title_font = Font(name='微软雅黑', size=16, bold=True, color=COLOR_HEADER_FONT)
title_fill = PatternFill(start_color=COLOR_TITLE_BG, end_color=COLOR_TITLE_BG, fill_type='solid')
subtitle_font = Font(name='微软雅黑', size=12, bold=True, color=COLOR_TITLE_BG)
normal_font = Font(name='微软雅黑', size=10, color="000000")
alt_fill = PatternFill(start_color=COLOR_ALT_ROW, end_color=COLOR_ALT_ROW, fill_type='solid')

center_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
left_align = Alignment(horizontal='left', vertical='center', wrap_text=True)
right_align = Alignment(horizontal='right', vertical='center')

# ============================================================
# 原始数据
# ============================================================
companies = [
    {"公司": "贵州茅台", "代码": "600519.SH", "EPS": 65.66, "BPS": 195.36, "ROE%": 34.46, "净利率%": 50.53, "毛利率%": 91.18, "营收增速%": -1.20, "净利增速%": -4.53},
    {"公司": "五粮液", "代码": "000858.SZ", "EPS": 2.31, "BPS": 30.90, "ROE%": 7.07, "净利率%": 22.99, "毛利率%": 77.54, "营收增速%": -54.55, "净利增速%": -71.89},
    {"公司": "泸州老窖", "代码": "000568.SZ", "EPS": 7.36, "BPS": 33.82, "ROE%": 22.29, "净利率%": 42.21, "毛利率%": 86.62, "营收增速%": -17.52, "净利增速%": -19.61},
    {"公司": "山西汾酒", "代码": "600809.SH", "EPS": 10.04, "BPS": 32.49, "ROE%": 32.93, "净利率%": 31.76, "毛利率%": 74.85, "营收增速%": 7.52, "净利增速%": 0.03},
    {"公司": "洋河股份", "代码": "002304.SZ", "EPS": 1.46, "BPS": 31.06, "ROE%": 4.48, "净利率%": 11.40, "毛利率%": 71.60, "营收增速%": -33.47, "净利增速%": -66.94},
]

headers = ["公司", "代码", "EPS", "BPS", "ROE%", "净利率%", "毛利率%", "营收增速%", "净利增速%"]

# ============================================================
# 辅助函数
# ============================================================
def set_column_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

def apply_header_row(ws, row_idx, cols):
    for c_idx, val in enumerate(cols, 1):
        cell = ws.cell(row=row_idx, column=c_idx, value=val)
        cell.font = header_font
        cell.fill = header_fill
        cell.border = thin_border
        cell.alignment = center_align

def apply_data_row(ws, row_idx, data_dict, is_alt=False):
    for c_idx, key in enumerate(headers, 1):
        cell = ws.cell(row=row_idx, column=c_idx, value=data_dict[key])
        cell.font = input_font
        cell.border = thin_border
        if key in ("公司", "代码"):
            cell.alignment = center_align
        else:
            cell.alignment = center_align
            cell.number_format = '0.00'
        if is_alt:
            cell.fill = alt_fill

def apply_stat_row(ws, row_idx, label, data_start_row, data_end_row, col_idx_start, is_alt=False):
    """应用统计行，使用 Excel 公式"""
    label_cell = ws.cell(row=row_idx, column=1, value=label)
    label_cell.font = stat_font
    label_cell.border = thin_border
    label_cell.alignment = center_align
    label_cell.fill = stat_fill if not is_alt else alt_fill

    # 代码列留空
    code_cell = ws.cell(row=row_idx, column=2)
    code_cell.border = thin_border
    code_cell.fill = stat_fill if not is_alt else alt_fill

    # 其余列使用公式
    for c_idx in range(col_idx_start, len(headers) + 1):
        col_letter = get_column_letter(c_idx)
        range_str = f"{col_letter}{data_start_row}:{col_letter}{data_end_row}"
        cell = ws.cell(row=row_idx, column=c_idx)
        cell.border = thin_border
        cell.alignment = center_align
        cell.font = formula_font
        cell.fill = stat_fill if not is_alt else alt_fill
        cell.number_format = '0.00'

        if label == "MAX":
            cell.value = f"=MAX({range_str})"
        elif label == "75th":
            cell.value = f"=PERCENTILE.INC({range_str},0.75)"
        elif label == "MEDIAN":
            cell.value = f"=MEDIAN({range_str})"
        elif label == "25th":
            cell.value = f"=PERCENTILE.INC({range_str},0.25)"
        elif label == "MIN":
            cell.value = f"=MIN({range_str})"
        elif label == "AVG":
            cell.value = f"=AVERAGE({range_str})"
        elif label == "STD":
            cell.value = f"=STDEV.S({range_str})"

# ============================================================
# 创建工作簿
# ============================================================
wb = Workbook()

# ============================================================
# Sheet 1: 行业概览
# ============================================================
ws1 = wb.active
ws1.title = "行业概览"
ws1.sheet_properties.tabColor = COLOR_HEADER_BG

set_column_widths(ws1, [4, 22, 60, 4])

# 标题
ws1.merge_cells('B2:C2')
title_cell = ws1['B2']
title_cell.value = "白酒行业深度研究 — 行业概览"
title_cell.font = title_font
title_cell.fill = title_fill
title_cell.alignment = center_align
ws1.row_dimensions[2].height = 35

# 概述段落
overview_data = [
    ("行业规模", "2025年中国白酒行业市场规模预计约 7,500 亿元，产量约 450 万千升。行业已进入存量竞争阶段，" \
                 "总量增长有限，但结构性升级持续推进，高端及次高端价位带仍具扩容空间。"),
    ("行业增速", "2020-2024年行业复合增速约 6-8%，2025年预计增速放缓至 4-6%。高端酒（千元以上）增速领先，" \
                 "预计维持 8-10% 增长；次高端（300-1000元）增速分化明显；中低端市场持续收缩。"),
    ("趋势判断", "2025年白酒行业分化加剧，头部集中趋势明确。茅台、五粮液等龙头凭借品牌护城河保持稳健，" \
                 "区域名酒和中小酒企承压明显。消费升级与消费降级并存，高端礼赠与大众自饮场景割裂加深。" \
                 "库存去化、价格体系维护成为行业核心挑战。"),
    ("政策环境", "消费税改革、反垄断监管趋严、禁酒令常态化预期，对行业利润空间形成一定压制。" \
                 "ESG 与可持续发展要求提升，头部企业加速绿色酿造与数字化供应链建设。"),
    ("投资观点", "看好高端白酒的防御属性与定价权，关注次高端中具有品牌复兴潜力的标的。" \
                 "建议优选 ROE 稳定、现金流充裕、渠道库存健康的头部公司。"),
]

start_row = 4
for i, (subtitle, content) in enumerate(overview_data):
    r = start_row + i * 3

    ws1.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
    sub_cell = ws1.cell(row=r, column=2, value=subtitle)
    sub_cell.font = subtitle_font
    sub_cell.alignment = left_align
    ws1.row_dimensions[r].height = 22

    ws1.merge_cells(start_row=r+1, start_column=2, end_row=r+2, end_column=3)
    content_cell = ws1.cell(row=r+1, column=2, value=content)
    content_cell.font = normal_font
    content_cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
    ws1.row_dimensions[r+1].height = 50

# ============================================================
# Sheet 2: 可比公司分析
# ============================================================
ws2 = wb.create_sheet("可比公司分析")
ws2.sheet_properties.tabColor = COLOR_HEADER_BG

set_column_widths(ws2, [14, 14, 12, 12, 12, 12, 12, 14, 14])

# 标题
ws2.merge_cells('A1:I1')
title_cell2 = ws2['A1']
title_cell2.value = "可比公司核心财务指标对比"
title_cell2.font = title_font
title_cell2.fill = title_fill
title_cell2.alignment = center_align
ws2.row_dimensions[1].height = 30

# 表头
apply_header_row(ws2, 2, headers)
ws2.row_dimensions[2].height = 25

# 数据行
data_start = 3
for i, comp in enumerate(companies):
    apply_data_row(ws2, data_start + i, comp, is_alt=(i % 2 == 1))
    ws2.row_dimensions[data_start + i].height = 22

data_end = data_start + len(companies) - 1

# 空行分隔
ws2.row_dimensions[data_end + 1].height = 8

# 统计行
stats = ["MAX", "75th", "MEDIAN", "25th", "MIN"]
stat_start = data_end + 2
for i, stat_label in enumerate(stats):
    apply_stat_row(ws2, stat_start + i, stat_label, data_start, data_end, 3, is_alt=(i % 2 == 1))
    ws2.row_dimensions[stat_start + i].height = 22

# ============================================================
# Sheet 3: 财务指标雷达
# ============================================================
ws3 = wb.create_sheet("财务指标雷达")
ws3.sheet_properties.tabColor = COLOR_HEADER_BG

radar_headers = ["公司", "ROE%", "净利率%", "毛利率%", "营收增速%", "净利增速%"]
set_column_widths(ws3, [14, 12, 12, 12, 14, 14])

# 标题
ws3.merge_cells('A1:F1')
title_cell3 = ws3['A1']
title_cell3.value = "财务指标雷达 — 五维度对比分析"
title_cell3.font = title_font
title_cell3.fill = title_fill
title_cell3.alignment = center_align
ws3.row_dimensions[1].height = 30

# 表头
apply_header_row(ws3, 2, radar_headers)
ws3.row_dimensions[2].height = 25

# 数据行
for i, comp in enumerate(companies):
    r = 3 + i
    values = [comp["公司"], comp["ROE%"], comp["净利率%"], comp["毛利率%"], comp["营收增速%"], comp["净利增速%"]]
    for c_idx, val in enumerate(values, 1):
        cell = ws3.cell(row=r, column=c_idx, value=val)
        cell.border = thin_border
        cell.alignment = center_align
        if c_idx == 1:
            cell.font = input_font
        else:
            cell.font = input_font
            cell.number_format = '0.00'
        if i % 2 == 1:
            cell.fill = alt_fill
    ws3.row_dimensions[r].height = 22

# 均值与排名说明
mean_row = 3 + len(companies) + 1
ws3.merge_cells(start_row=mean_row, start_column=1, end_row=mean_row, end_column=6)
note_cell = ws3.cell(row=mean_row, column=1, value="注：上表为原始指标值，颜色深浅代表数值高低（条件格式）。" \
                                                   "ROE、净利率、毛利率越高越好；增速反映成长性，负值表示下滑。")
note_cell.font = Font(name='微软雅黑', size=9, italic=True, color="666666")
note_cell.alignment = left_align

# 条件格式（颜色标尺）- 对每列数值应用
from openpyxl.formatting.rule import ColorScaleRule
color_scale = ColorScaleRule(
    start_type='min', start_color='F2F2F2',
    mid_type='percentile', mid_value=50, mid_color='8FAADC',
    end_type='max', end_color='2F5496'
)
for col_idx in range(2, 7):
    col_letter = get_column_letter(col_idx)
    ws3.conditional_formatting.add(f'{col_letter}3:{col_letter}7', color_scale)

# ============================================================
# Sheet 4: 竞争格局
# ============================================================
ws4 = wb.create_sheet("竞争格局")
ws4.sheet_properties.tabColor = COLOR_HEADER_BG

set_column_widths(ws4, [4, 18, 20, 60, 4])

# 标题
ws4.merge_cells('B2:D2')
title_cell4 = ws4['B2']
title_cell4.value = "白酒行业竞争格局分析"
title_cell4.font = title_font
title_cell4.fill = title_fill
title_cell4.alignment = center_align
ws4.row_dimensions[2].height = 30

# 市场分层
segments = [
    {
        "层级": "高端市场（1000元+）",
        "代表": "贵州茅台",
        "特征": "飞天茅台稳居价格天花板，品牌护城河极深。需求刚性（礼赠+收藏），直营化改革提升吨价。" \
                "2025年批价承压但韧性最强，产能释放有限维持稀缺性。"
    },
    {
        "层级": "次高端（300-1000元）",
        "代表": "五粮液、泸州老窖、山西汾酒",
        "特征": "竞争最为激烈的价位带。五粮液品牌力仅次于茅台，渠道改革推进中；泸州老窖国窖1573跟随高端策略；" \
                "山西汾酒青花系列全国化扩张迅猛，清香型差异化突围。此价位带受经济周期影响最大，库存与批价波动显著。"
    },
    {
        "层级": "中端市场（100-300元）",
        "代表": "洋河股份、区域名酒",
        "特征": "大众消费与宴席场景为主，价格敏感度高。洋河梦之蓝M1/M3定位此带，但面临省内今世缘、省外名酒下沉的竞争。" \
                "行业洗牌加速，中小品牌生存空间被压缩，渠道利润空间持续收窄。"
    },
]

seg_start = 4
for i, seg in enumerate(segments):
    r = seg_start + i * 4

    ws4.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
    level_cell = ws4.cell(row=r, column=2, value=seg["层级"])
    level_cell.font = subtitle_font
    level_cell.alignment = left_align
    ws4.row_dimensions[r].height = 22

    rep_cell = ws4.cell(row=r, column=4, value=f"代表企业：{seg['代表']}")
    rep_cell.font = Font(name='微软雅黑', size=10, bold=True, color=COLOR_TITLE_BG)
    rep_cell.alignment = left_align

    ws4.merge_cells(start_row=r+1, start_column=2, end_row=r+2, end_column=4)
    desc_cell = ws4.cell(row=r+1, column=2, value=seg["特征"])
    desc_cell.font = normal_font
    desc_cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
    ws4.row_dimensions[r+1].height = 60

    # 分隔线效果
    for c in range(2, 5):
        sep_cell = ws4.cell(row=r+3, column=c)
        sep_cell.border = Border(bottom=Side(style='thin', color=COLOR_BORDER))

# 竞争态势总结
summary_row = seg_start + len(segments) * 4 + 1
ws4.merge_cells(start_row=summary_row, start_column=2, end_row=summary_row, end_column=4)
sum_title = ws4.cell(row=summary_row, column=2, value="竞争态势总结")
sum_title.font = Font(name='微软雅黑', size=12, bold=True, color=COLOR_HEADER_FONT)
sum_title.fill = header_fill
sum_title.alignment = center_align
ws4.row_dimensions[summary_row].height = 25

summary_text = (
    "1. 一超多强格局稳固：茅台独占高端，五粮液、泸州老窖、汾酒构成第二梯队，洋河近年增长乏力。\n"
    "2. 香型竞争加剧：酱香（茅台）占据高端心智，浓香（五粮液/泸州老窖）受众最广，清香（汾酒）增速最快。\n"
    "3. 全国化 vs 区域化：头部品牌全国化渗透深化，区域酒企面临被挤压风险，并购整合预期升温。\n"
    "4. 渠道变革：直销占比提升、数字化控货、电商与新零售成为新战场，传统经销商体系面临重塑。\n"
    "5. 风险因素：宏观经济波动影响商务消费、政策监管趋严、年轻消费群体白酒偏好下降。"
)
ws4.merge_cells(start_row=summary_row+1, start_column=2, end_row=summary_row+3, end_column=4)
sum_content = ws4.cell(row=summary_row+1, column=2, value=summary_text)
sum_content.font = normal_font
sum_content.alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
ws4.row_dimensions[summary_row+1].height = 90

# ============================================================
# 保存文件
# ============================================================
wb.save(OUTPUT_FILE)
print(f"Excel 报告已生成: {OUTPUT_FILE}")
