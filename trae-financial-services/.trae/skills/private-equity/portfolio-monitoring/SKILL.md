# portfolio-monitoring

## 描述
私募投资组合监控仪表盘生成，基于被投公司列表及最新数据，输出含集中度分析、阶段分布、行业分布、估值变动的组合分析Excel。

## 适用场景
- 基金季度组合回顾会议
- 投后管理报告
- 合伙人层面组合健康度检查
- 风险集中度预警

## 输入
| 字段 | 类型 | 说明 |
|------|------|------|
| portfolio_list | array[object] | 被投公司列表，含字段：company_name（公司名称）、industry（行业）、stage（阶段）、investment_date（投资日期）、cost（投资成本，万元）、latest_valuation（最新估值，万元）、key_metrics（关键指标对象，可选） |
| report_date | string | 报告截止日期（YYYY-MM-DD） |
| fund_size | number | 基金总规模（万元，用于集中度计算） |
| nav_total | number | 组合总NAV（万元） |

## 输出
| 字段 | 类型 | 说明 |
|------|------|------|
| dashboard_excel | string | 组合仪表盘Excel文件路径 |
| concentration_report | object | 集中度分析结果：top5占比、单一最大占比、行业集中度 |
| stage_distribution | object | 阶段分布统计（天使/A/B/C/Pre-IPO/已退出） |
| industry_distribution | object | 行业分布统计及占比 |
| valuation_change | object | 估值变动分析：整体浮盈/浮亏、增值/减值公司数量 |
| risk_alerts | array[string] | 风险预警列表（如单一项目占比超20%等） |

## 工作流
1. 接收被投公司列表及关键数据，校验字段完整性。
2. 调用Tushare获取被投公司最新市场数据（如已上市部分）作为估值交叉验证。
3. 计算集中度指标：单一项目占比、Top3/Top5占比、行业集中度（赫芬达尔指数）。
4. 统计阶段分布：按天使、A、B、C、Pre-IPO、已退出分类计数及金额占比。
5. 统计行业分布：按一级/二级行业分类，输出项目数及金额占比。
6. 计算估值变动：(最新估值 - 投资成本) / 投资成本，按项目及整体汇总。
7. 风险预警：识别单一项目占比超阈值（如20%）、行业集中度过高、估值下滑超阈值等项目。
8. 使用openpyxl生成仪表盘Excel：含概览页、集中度分析页、阶段分布页、行业分布页、估值变动页、明细页。
9. 输出Excel文件路径及各分析结果。

## 数据源
- Tushare（已上市标的估值交叉验证、行业分类数据）
- 本地模板/计算

## 示例
### 示例1
输入:
```json
{
  "portfolio_list": [
    {"company_name": "A科技", "industry": "半导体", "stage": "B轮", "investment_date": "2022-03", "cost": 3000, "latest_valuation": 8000},
    {"company_name": "B生物", "industry": "创新药", "stage": "C轮", "investment_date": "2021-08", "cost": 5000, "latest_valuation": 15000},
    {"company_name": "C芯片", "industry": "半导体", "stage": "A轮", "investment_date": "2023-05", "cost": 2000, "latest_valuation": 2500}
  ],
  "report_date": "2024-12-31",
  "fund_size": 50000,
  "nav_total": 25500
}
```
输出:
```json
{
  "dashboard_excel": "组合监控仪表盘_20241231.xlsx",
  "concentration_report": {
    "top5_ratio": 1.0,
    "single_max_ratio": 0.294,
    "industry_hhi": 0.42
  },
  "stage_distribution": {"B轮": 1, "C轮": 1, "A轮": 1},
  "industry_distribution": {"半导体": 2, "创新药": 1},
  "valuation_change": {"overall_gain_pct": 71.4, "up_count": 3, "down_count": 0},
  "risk_alerts": ["半导体行业投资占比达50%，存在行业集中风险"]
}
```
