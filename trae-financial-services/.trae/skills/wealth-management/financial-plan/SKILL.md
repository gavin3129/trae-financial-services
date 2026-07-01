# financial-plan

## 描述
根据客户财务信息生成长期财务规划Excel，涵盖现金流预测、资产配置建议与保险缺口分析。

## 适用场景
- 新客户 onboarding 时的全面财务规划
- 人生阶段转换时的财务复盘（如结婚、生育、退休前）
- 高净值客户家族财富规划

## 输入
| 字段 | 类型 | 说明 |
|------|------|------|
| client_id | string | 客户唯一标识 |
| age | int | 客户当前年龄 |
| annual_income | float | 年收入（万元） |
| annual_expense | float | 年支出（万元） |
| current_assets | dict | 现有资产分类，如{"现金":50,"股票":100,"房产":300} |
| goals | list[dict] | 财务目标列表，每项含目标类型、目标金额、目标年限 |
| risk_tolerance | string | 风险承受能力，如"保守/稳健/积极" |

## 输出
| 字段 | 类型 | 说明 |
|------|------|------|
| plan_file | string | 生成的Excel文件路径 |
| cash_flow_projection | list[dict] | 逐年现金流预测（收入-支出-储蓄） |
| asset_allocation | dict | 建议资产配置比例及金额 |
| insurance_gap | dict | 保险缺口分析（寿险/重疾/医疗） |
| goal_feasibility | dict | 各目标可行性评估与调整建议 |

## 工作流
1. 汇总客户收入、支出与现有资产，计算年净储蓄率与资产结构。
2. 根据客户年龄、风险偏好及目标年限，设定长期资产配置假设（股票/债券/现金/其他预期收益率）。
3. 构建逐年现金流预测模型，模拟储蓄积累与目标支出对资产的消耗。
4. 评估各财务目标（退休/教育/购房等）的可行性：计算目标达成概率，识别资金缺口。
5. 进行保险缺口分析：基于收入替代法与支出覆盖法估算寿险、重疾险、医疗险建议保额。
6. 将现金流预测、资产配置方案、保险缺口、目标可行性写入标准Excel模板。
7. 返回文件路径及核心规划结论。

## 数据源
- 本地模板/计算（财务预测模型、Excel模板）

## 示例
### 示例1
输入:
```json
{
  "client_id": "C2026001",
  "age": 35,
  "annual_income": 50,
  "annual_expense": 30,
  "current_assets": {"cash": 20, "stock": 80, "bond": 30, "property": 200},
  "goals": [
    {"type": "退休", "amount": 500, "years": 25},
    {"type": "教育", "amount": 50, "years": 10}
  ],
  "risk_tolerance": "稳健"
}
```
输出:
```json
{
  "plan_file": "/plans/C2026001_financial_plan.xlsx",
  "cash_flow_projection": [{"year": 2026, "income": 50, "expense": 30, "savings": 20}, ...],
  "asset_allocation": {"stock": 40, "bond": 40, "cash": 10, "alternative": 10},
  "insurance_gap": {"life": 100, "critical_illness": 50, "medical": 0},
  "goal_feasibility": {"退休": "可行，需保持年储蓄率≥30%", "教育": "可行，建议开立教育金专户"}
}
```
