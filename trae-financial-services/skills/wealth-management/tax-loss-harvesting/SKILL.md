# tax-loss-harvesting

## 描述
基于持仓盈亏明细生成税损收割操作清单，优化税务效率并对比优化前后差异。

## 适用场景
- 年末税务优化筹划
- 高盈利年度降低资本利得税负担
- 客户大额变现前的税务预演

## 输入
| 字段 | 类型 | 说明 |
|------|------|------|
| client_id | string | 客户唯一标识 |
| holdings | list[dict] | 持仓明细，含代码、数量、成本价、当前价、持有天数 |
| annual_gain_target | float | 年度已实现收益目标（万元，用于抵扣） |
| tax_rates | dict | 税率，如{"short_term":0.20,"long_term":0.10,"loss_carryforward":0} |
| wash_sale_rule | bool | 是否启用洗售规则检查（默认真） |
| restricted_list | list[str] | 禁止卖出的标的代码 |

## 输出
| 字段 | 类型 | 说明 |
|------|------|
| trade_list | list[dict] | 税损收割操作清单（卖出+替代买入建议） |
| tax_savings | float | 预计节税金额（万元） |
| pre_optimization | dict | 优化前税务负担 |
| post_optimization | dict | 优化后税务负担 |
| wash_sale_alerts | list[str] | 洗售规则预警（如适用） |

## 工作流
1. 遍历持仓明细，计算每只标的的浮动盈亏与持有期限（短期/长期）。
2. 识别存在浮动亏损且可卖出的标的（排除限制名单）。
3. 根据年度已实现收益目标，计算需要收割的亏损额度。
4. 生成卖出清单：优先卖出短期亏损（税率更高，节税效果更明显），并控制卖出对组合权重的影响。
5. 若启用洗售规则，检查卖出后30天内是否计划买入相同或实质性相同证券，并给出替代标的建议。
6. 计算优化前税务负担（无操作）与优化后税务负担（执行收割）。
7. 汇总操作清单、节税金额、对比分析及洗售预警。

## 数据源
- Tushare（行情数据，用于计算浮动盈亏）
- 本地模板/计算（税损策略模型与洗售规则检查）

## 示例
### 示例1
输入:
```json
{
  "client_id": "C2026001",
  "holdings": [
    {"code": "600519.SH", "quantity": 100, "cost": 1800, "current_price": 1600, "days": 200},
    {"code": "000858.SZ", "quantity": 200, "cost": 100, "current_price": 130, "days": 400}
  ],
  "annual_gain_target": 20,
  "tax_rates": {"short_term": 0.20, "long_term": 0.10},
  "wash_sale_rule": true,
  "restricted_list": []
}
```
输出:
```json
{
  "trade_list": [
    {"code": "600519.SH", "side": "sell", "quantity": 100, "realized_loss": 2.0, "tax_savings": 0.2, "substitute": "000568.SZ"}
  ],
  "tax_savings": 0.2,
  "pre_optimization": {"taxable_gain": 20.0, "tax": 2.0},
  "post_optimization": {"taxable_gain": 18.0, "tax": 1.8},
  "wash_sale_alerts": ["卖出600519.SH后30天内避免买回或买入高度相关标的"]
}
```
