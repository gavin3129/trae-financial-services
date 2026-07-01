# client-report

## 描述
根据客户持仓数据自动生成专业持仓分析报告Excel。

## 适用场景
- 月度/季度客户持仓回顾
- 客户资产健康度检查
- 投资顾问向客户汇报持仓状况

## 输入
| 字段 | 类型 | 说明 |
|------|------|------|
| client_id | string | 客户唯一标识 |
| holdings | list[dict] | 持仓股票列表，每项含股票代码、数量、成本价 |
| report_period | string | 报告周期，如"2026Q2"、"2026-06" |
| benchmark | string | 可选，业绩比较基准代码，如"000300.SH" |

## 输出
| 字段 | 类型 | 说明 |
|------|------|------|
| report_file | string | 生成的Excel文件路径 |
| total_return | float | 组合总收益率（%） |
| concentration_ratio | float | 前五大持仓集中度（%） |
| sector_distribution | dict | 行业分布占比 |
| risk_metrics | dict | 波动率、夏普比率、最大回撤等 |

## 工作流
1. 通过Tushare获取持仓股票的行情、财务及行业分类数据。
2. 计算每只股票的市值、盈亏、收益率及权重。
3. 汇总组合层面的总收益率、波动率、夏普比率、最大回撤等风险指标。
4. 统计行业分布与集中度（赫芬达尔指数或前五大权重）。
5. 若指定基准，计算相对收益与跟踪误差。
6. 将以上结果写入标准模板Excel，包含摘要页、持仓明细页、行业分布页、风险指标页。
7. 返回文件路径及关键指标摘要。

## 数据源
- Tushare（行情、行业分类、财务数据）
- 本地模板/计算（Excel模板与指标计算）

## 示例
### 示例1
输入:
```json
{
  "client_id": "C2026001",
  "holdings": [
    {"code": "600519.SH", "quantity": 100, "cost": 1500.0},
    {"code": "000858.SZ", "quantity": 200, "cost": 120.0}
  ],
  "report_period": "2026Q2",
  "benchmark": "000300.SH"
}
```
输出:
```json
{
  "report_file": "/reports/C2026001_2026Q2_holdings.xlsx",
  "total_return": 12.5,
  "concentration_ratio": 68.3,
  "sector_distribution": {"食品饮料": 45.2, "家用电器": 30.1, "其他": 24.7},
  "risk_metrics": {"volatility": 18.2, "sharpe_ratio": 0.85, "max_drawdown": -8.4}
}
```
