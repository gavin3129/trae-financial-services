# ic-memo

## 描述
投资委员会（IC）备忘录自动生成，基于项目关键信息输出标准结构化Memo，适配国内PE/VC语境。

## 适用场景
- 拟投项目内部立项汇报
- 投决会前材料准备
- 基金合伙人沟通材料

## 输入
| 字段 | 类型 | 说明 |
|------|------|------|
| project_name | string | 项目名称/标的简称 |
| industry | string | 所属行业/赛道 |
| investment_amount | number | 投资金额（人民币万元） |
| valuation | number | 投前/投后估值（人民币万元） |
| irr_forecast | number | 预测IRR（%） |
| risk_points | array[string] | 核心风险点列表 |
| stage | string | 投资阶段（天使/A/B/C/Pre-IPO） |
| lead_investor | string | 领投方（如有） |
| co_investors | array[string] | 跟投方列表（如有） |
| business_highlight | string | 核心投资亮点（一句话） |
| exit_path | string | 预期退出路径（IPO/并购/股权转让等） |

## 输出
| 字段 | 类型 | 说明 |
|------|------|------|
| memo_markdown | string | 标准IC备忘录Markdown全文 |
| exec_summary | string | 执行摘要（自动生成） |
| risk_summary | string | 风险提示汇总 |
| recommendation | string | 决策建议（通过/有条件通过/否决） |

## 工作流
1. 接收并校验输入字段完整性。
2. 自动计算投资占比（投资金额/投后估值）。
3. 生成执行摘要（含投资逻辑、金额、估值、预测回报）。
4. 梳理投资亮点（行业地位、商业模式、财务表现、团队背景）。
5. 逐条分析风险点并给出缓释措施。
6. 综合评估输出决策建议。
7. 拼接为完整Markdown格式IC备忘录。

## 数据源
- 本地模板/计算

## 示例
### 示例1
输入:
```json
{
  "project_name": "某新能源电池材料公司",
  "industry": "新能源/锂电池材料",
  "investment_amount": 5000,
  "valuation": 50000,
  "irr_forecast": 25,
  "risk_points": ["技术路线迭代风险", "原材料价格波动", "客户集中度较高"],
  "stage": "B轮",
  "lead_investor": "某头部VC",
  "business_highlight": "国内少数实现硅碳负极量产的企业，客户涵盖Top5动力电池厂",
  "exit_path": "科创板IPO"
}
```
输出:
```markdown
# 投资委员会备忘录

## 执行摘要
拟以人民币5,000万元参与某新能源电池材料公司B轮融资，投后估值5亿元，持股10%。预测IRR约25%，预期退出路径为科创板IPO。核心亮点为硅碳负极量产稀缺性与头部客户覆盖。

## 投资亮点
- 技术壁垒：国内少数实现硅碳负极量产...
- 客户质量：覆盖Top5动力电池厂...

## 风险提示
- 技术路线迭代风险：建议关注...
- 原材料价格波动：建议锁价...

## 决策建议
建议有条件通过，附加完成客户分散度改善及技术尽调。
```
