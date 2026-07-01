# client-review

## 描述
基于客户历史交易数据生成投资回顾分析PPT，评估目标达成度并提供调整建议。

## 适用场景
- 年度/半年度客户投资回顾会议
- 投资顾问复盘客户账户表现
- 高净值客户资产配置再评估

## 输入
| 字段 | 类型 | 说明 |
|------|------|------|
| client_id | string | 客户唯一标识 |
| transactions | list[dict] | 历史交易记录，含代码、方向、数量、价格、日期 |
| target_return | float | 客户目标年化收益率（%） |
| risk_tolerance | string | 风险承受能力，如"保守/稳健/积极" |
| review_period | string | 回顾周期，如"2025-01至2026-06" |

## 输出
| 字段 | 类型 | 说明 |
|------|------|------|
| ppt_file | string | 生成的PPT文件路径 |
| return_attribution | dict | 收益归因（行业/个股/择时贡献） |
| goal_achievement | float | 目标达成度（%） |
| adjustment_suggestions | list[str] | 调仓或策略调整建议 |

## 工作流
1. 导入客户历史交易记录，按时间序列重建持仓与现金流。
2. 通过Tushare获取对应期间行情数据，计算账户资金曲线与收益率。
3. 进行收益归因分析：拆解行业配置、个股选择、择时交易的各自贡献。
4. 对比客户目标收益与实际收益，计算目标达成度；结合最大回撤评估风险承受匹配度。
5. 根据归因结果与风险偏差，生成具体的调仓或策略调整建议。
6. 将结果写入标准PPT模板，含执行摘要、收益回顾、归因分析、目标达成度、调整建议页。
7. 返回PPT路径及关键分析结论。

## 数据源
- Tushare（行情、行业分类数据）
- 本地模板/计算（PPT模板与归因模型）

## 示例
### 示例1
输入:
```json
{
  "client_id": "C2026001",
  "transactions": [
    {"code": "600519.SH", "side": "buy", "quantity": 100, "price": 1500, "date": "2025-01-15"},
    {"code": "600519.SH", "side": "sell", "quantity": 50, "price": 1700, "date": "2025-06-20"}
  ],
  "target_return": 10.0,
  "risk_tolerance": "稳健",
  "review_period": "2025-01至2026-06"
}
```
输出:
```json
{
  "ppt_file": "/reports/C2026001_review_2025-2026.pptx",
  "return_attribution": {"industry": 5.2, "stock_selection": 3.1, "timing": -0.8},
  "goal_achievement": 75.0,
  "adjustment_suggestions": ["增配科技板块以提升成长性", "降低单一白酒个股集中度"]
}
```
