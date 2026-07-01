# portfolio-rebalance

## 描述
根据当前组合与目标权重生成再平衡交易清单，并模拟交易后组合与税费影响。

## 适用场景
- 定期组合再平衡（季度/半年度）
- 目标权重调整后的调仓执行
- 客户大额申赎后的组合修复

## 输入
| 字段 | 类型 | 说明 |
|------|------|------|
| client_id | string | 客户唯一标识 |
| current_weights | dict | 当前组合权重，如{"600519.SH":0.25,"000858.SZ":0.15} |
| target_weights | dict | 目标组合权重 |
| threshold | float | 再平衡阈值（%），如单个资产偏离超过5%时触发 |
| tax_rates | dict | 税率设置，如{"short_term":0.20,"long_term":0.10} |
| market_prices | dict | 当前市场价格，如{"600519.SH":1600} |
| portfolio_value | float | 组合总市值（万元） |

## 输出
| 字段 | 类型 | 说明 |
|------|------|------|
| trade_list | list[dict] | 交易清单（代码、方向、数量、金额、预计税费） |
| post_portfolio | dict | 交易后组合权重与市值模拟 |
| tax_impact | dict | 总税费估算及税前后收益对比 |
| rebalance_cost | float | 预计交易成本（佣金+税费） |

## 工作流
1. 对比当前权重与目标权重，识别偏离超过阈值的资产。
2. 计算每只标的需买入/卖出的金额与股数（考虑最小交易单位）。
3. 根据持仓成本与持有期限，分类计算卖出部分的资本利得税（短期/长期）。
4. 汇总交易清单，包括方向、数量、金额、预计税费。
5. 模拟交易后组合权重，验证是否收敛至目标区间。
6. 计算总交易成本（佣金、印花税、税费）及对组合净值的冲击。
7. 返回交易清单、交易后模拟组合及税费影响分析。

## 数据源
- Tushare（行情数据，用于获取最新价与成本计算）
- 本地模板/计算（再平衡算法与税费模型）

## 示例
### 示例1
输入:
```json
{
  "client_id": "C2026001",
  "current_weights": {"600519.SH": 0.30, "000858.SZ": 0.20, "510300.SH": 0.50},
  "target_weights": {"600519.SH": 0.25, "000858.SZ": 0.25, "510300.SH": 0.50},
  "threshold": 0.05,
  "tax_rates": {"short_term": 0.20, "long_term": 0.10},
  "market_prices": {"600519.SH": 1600, "000858.SZ": 130, "510300.SH": 4.0},
  "portfolio_value": 500
}
```
输出:
```json
{
  "trade_list": [
    {"code": "600519.SH", "side": "sell", "quantity": 156, "amount": 25.0, "tax": 1.2},
    {"code": "000858.SZ", "side": "buy", "quantity": 962, "amount": 25.0, "tax": 0}
  ],
  "post_portfolio": {"600519.SH": 0.25, "000858.SZ": 0.25, "510300.SH": 0.50},
  "tax_impact": {"total_tax": 1.2, "pre_tax_return": 12.0, "post_tax_return": 10.8},
  "rebalance_cost": 1.45
}
```
