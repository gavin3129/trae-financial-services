# investment-proposal

## 描述
根据客户风险偏好与投资需求生成定制化投资建议书PPT，包含宏观分析、资产配置与产品推荐。

## 适用场景
- 新客户首次投资方案提案
- 存量客户策略升级或转换
- 高净值客户专项产品路演

## 输入
| 字段 | 类型 | 说明 |
|------|------|------|
| client_id | string | 客户唯一标识 |
| risk_profile | string | 风险偏好，如"保守/稳健/均衡/积极/激进" |
| investment_amount | float | 拟投资金额（万元） |
| investment_horizon | int | 投资期限（年） |
| restrictions | list[str] | 投资限制，如["不涉及烟草","ESG优先"] |
| currency | string | 主要投资币种，如"CNY/USD" |

## 输出
| 字段 | 类型 | 说明 |
|------|------|------|
| proposal_file | string | 生成的PPT文件路径 |
| macro_outlook | dict | 宏观经济与市场展望摘要 |
| asset_allocation | dict | 战略与战术资产配置方案 |
| product_list | list[dict] | 推荐产品列表及权重 |
| risk_warnings | list[str] | 风险提示要点 |

## 工作流
1. 根据客户风险偏好与投资期限，确定战略资产配置（SAA）中枢（股票/债券/现金/另类比例）。
2. 结合当前宏观经济指标与市场估值，生成战术资产配置（TAA）偏离建议。
3. 通过Tushare或产品数据库筛选符合限制条件的具体产品（基金、股票、债券、结构化产品等）。
4. 构建推荐产品组合，计算预期收益、波动率及情景分析（乐观/基准/悲观）。
5. 汇总风险提示：流动性风险、市场风险、汇率风险、集中度风险等。
6. 将宏观经济分析、资产配置方案、产品推荐、风险提示写入标准PPT模板（标题页、目录、宏观、配置、产品、风险、结尾）。
7. 返回PPT路径及方案摘要。

## 数据源
- Tushare（市场数据、宏观经济指标）
- 本地模板/计算（PPT模板、资产配置模型）

## 示例
### 示例1
输入:
```json
{
  "client_id": "C2026001",
  "risk_profile": "稳健",
  "investment_amount": 300,
  "investment_horizon": 5,
  "restrictions": ["ESG优先"],
  "currency": "CNY"
}
```
输出:
```json
{
  "proposal_file": "/proposals/C2026001_proposal_2026.pptx",
  "macro_outlook": {"gdp_growth": "4.5%-5.0%", "inflation": "温和", "policy": "宽松趋稳"},
  "asset_allocation": {"stock": 35, "bond": 50, "cash": 10, "alternative": 5},
  "product_list": [
    {"name": "XX稳健混合", "type": "基金", "weight": 25},
    {"name": "XX中高等级债", "type": "基金", "weight": 30}
  ],
  "risk_warnings": ["市场波动可能导致短期回撤", "单一基金经理变更风险"]
}
```
