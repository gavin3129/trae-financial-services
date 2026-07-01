# unit-economics

## 描述
基于核心运营指标生成单位经济模型 Excel 分析文件，含 LTV/CAC 比率、回收期及敏感性分析。

## 适用场景
- SaaS/订阅制/平台型企业的单笔客户经济健康度评估
- 投资前验证商业模式可持续性
- 投后追踪单位经济指标变化趋势

## 输入
| 字段 | 类型 | 说明 |
|------|------|------|
| arpu | number | 客均收入（月度/年度，需统一单位） |
| cac | number | 客户获取成本 |
| ltv | number | 客户生命周期价值（如未提供，可由系统按 ARPU/Churn 推算） |
| churn_rate | number | 月度/年度流失率（小数，如 0.05 表示 5%） |
| gross_margin | number | 毛利率（小数，如 0.75 表示 75%） |
| period_type | string | 周期类型：monthly / annual，默认 monthly |

## 输出
| 字段 | 类型 | 说明 |
|------|------|------|
| analysis_xlsx | file | 单位经济分析 Excel 文件 |
| summary_md | markdown | 核心指标摘要与投资建议 |

## 工作流
1. 校验输入参数单位一致性，自动换算为统一周期
2. 计算核心指标：LTV、LTV/CAC Ratio、CAC 回收期（Months to Recover CAC）、Gross Margin Adjusted LTV
3. 构建敏感性分析矩阵：LTV/CAC 对 Churn Rate 与 ARPU 的双变量敏感表
4. 使用 Python openpyxl 生成 Excel，采用蓝/黑/绿配色方案（输入区蓝色、计算区黑色、健康指标绿色、风险指标红色）
5. 输出 Excel 文件及摘要 Markdown

## 数据源
- 本地模板/计算（Python openpyxl 动态生成）

## 示例
### 示例1
输入:
```json
{
  "arpu": 5000,
  "cac": 15000,
  "ltv": 75000,
  "churn_rate": 0.02,
  "gross_margin": 0.80,
  "period_type": "annual"
}
```
输出:
```markdown
核心指标摘要
- ARPU（年度）：¥5,000
- CAC：¥15,000
- Churn Rate（年度）：2.0%
- Gross Margin：80.0%
- LTV：¥75,000（输入值）/ 推算值 ¥100,000（按 1/Churn × ARPU × GM）
- LTV/CAC Ratio：5.0x（健康阈值 >3x）
- CAC 回收期：3.8 年（按 ARPU × GM 回收，年度视角）
- 敏感性：若 Churn 上升至 5%，LTV/CAC 降至 2.0x，进入风险区间

投资建议：单位经济指标健康，客户获取模型具备可持续扩张基础。建议关注流失率控制与 ARPU 提升路径。
```

Excel 文件内容结构：
- Sheet1「Dashboard」：核心指标可视化摘要
- Sheet2「Unit Economics」：ARPU、CAC、LTV、Churn、GM 输入区及计算区
- Sheet3「Sensitivity」：Churn Rate × ARPU 双变量 LTV/CAC 敏感表
- Sheet4「Payback」：分月/分季度 CAC 回收曲线
```
