# returns-analysis

## 描述
基金回报分析工具，基于基金现金流与LP出资数据，自动计算IRR、MOIC、TVPI、DPI、RVPI等核心回报指标，并生成含公式的Excel分析表及趋势图。

## 适用场景
- 基金季度/年度业绩报告
- LP汇报材料中的回报测算
- 基金间业绩横向对比
- 投资期/退出期回报跟踪

## 输入
| 字段 | 类型 | 说明 |
|------|------|------|
| fund_name | string | 基金名称 |
| vintage_year | number | 基金成立年份 |
| cashflows | array[object] | 现金流记录，含字段：date（日期）、type（Call/Distribution/NAV）、amount（金额，万元） |
| lp_contributions | array[object] | LP出资记录，含字段：date（日期）、lp_name（LP名称）、amount（金额，万元） |
| nav_snapshot | number | 最新NAV（万元） |
| report_date | string | 报告截止日期（YYYY-MM-DD） |
| benchmark_irr | number | 可比基准IRR（%，可选） |

## 输出
| 字段 | 类型 | 说明 |
|------|------|------|
| returns_excel | string | Excel文件路径（含公式与图表） |
| irr | number | 内部收益率（%） |
| moic | number | 投资资本回报倍数 |
| tvpi | number | 总价值倍数（Total Value to Paid-In） |
| dpi | number | 实缴资本分配倍数（Distributed to Paid-In） |
| rvpi | number | 剩余价值倍数（Residual Value to Paid-In） |
| trend_chart_path | string | 趋势图文件路径（PNG） |

## 工作流
1. 接收并校验现金流与出资数据格式。
2. 使用XIRR算法计算基金IRR（基于Python openpyxl或numpy-financial）。
3. 计算MOIC = (累计分配 + NAV) / 累计出资。
4. 计算TVPI = (累计分配 + NAV) / 累计出资。
5. 计算DPI = 累计分配 / 累计出资。
6. 计算RVPI = NAV / 累计出资。
7. 使用openpyxl生成Excel：含现金流明细表、回报指标汇总表、LP出资明细表。
8. 在Excel中嵌入公式（如SUM、XIRR引用单元格），并生成回报指标趋势图。
9. 输出Excel文件路径及各指标数值。

## 数据源
- 本地模板/计算
- 输入的基金现金流与LP出资数据

## 示例
### 示例1
输入:
```json
{
  "fund_name": "XX成长基金一期",
  "vintage_year": 2020,
  "cashflows": [
    {"date": "2020-06-15", "type": "Call", "amount": 5000},
    {"date": "2021-03-10", "type": "Call", "amount": 3000},
    {"date": "2022-09-20", "type": "Distribution", "amount": 2000},
    {"date": "2023-12-05", "type": "Distribution", "amount": 4500}
  ],
  "lp_contributions": [
    {"date": "2020-06-15", "lp_name": "LP-A", "amount": 2500},
    {"date": "2020-06-15", "lp_name": "LP-B", "amount": 2500},
    {"date": "2021-03-10", "lp_name": "LP-A", "amount": 1500},
    {"date": "2021-03-10", "lp_name": "LP-B", "amount": 1500}
  ],
  "nav_snapshot": 12000,
  "report_date": "2024-12-31",
  "benchmark_irr": 15
}
```
输出:
```json
{
  "returns_excel": "XX成长基金一期_回报分析_20241231.xlsx",
  "irr": 22.5,
  "moic": 1.86,
  "tvpi": 1.86,
  "dpi": 0.81,
  "rvpi": 1.05,
  "trend_chart_path": "XX成长基金一期_回报趋势.png"
}
```
