# Case Study 标准模板设计文档

> TRAE-Financial-Services v0.3
>
> 文档版本：1.0 | 日期：2026-06-30

---

## 设计目标

10 个 Agent 的已有产出物在结构上差异显著：model-builder 输出审计报告，gl-reconciler 输出差异分析，kyc-screener 输出合规报告，meeting-prep-agent 输出 Q&A 清单。Case Study 模板需要在这些差异之上建立统一框架，使每个 Agent 的案例都能回答以下五个核心问题：

1. 这个 Agent 解决什么业务问题？
2. 用户给了什么输入？
3. Agent 内部如何编排执行？
4. 产出了什么文件和结论？
5. 产出物如何验证？

## 模板结构

每个 Agent 的 Case Study 包含 7 个章节，按以下顺序组织：

### 第一章：案例概述

一段话说明业务场景、Agent 角色、本次案例的标的和产出物。读者读完这段话就能判断这个案例是否与自己要解决的问题相关。

包含一个元数据表格：

| 字段 | 说明 | 示例 |
|------|------|------|
| Agent 名称 | 对应 10 个 Agent 之一 | model-builder |
| 业务领域 | 投行/资管/合规/运营 | 估值建模 |
| Steering Event | 触发本案例的用户指令 | "给海光信息建一个 DCF 模型" |
| 数据源 | MCP Server 及接口 | Tushare: fina_indicator, daily_basic |
| 产出文件 | 文件名及格式 | 海光信息_DCF模型.xlsx |
| 执行日期 | YYYY-MM-DD | 2026-06-30 |

### 第二章：输入与上下文

记录用户原始指令（Steering Event），以及 Agent 在解析指令时提取的关键参数：目标公司、模型类型、数据时间范围、输出格式要求。

如果用户指令有歧义或缺少必要参数，记录 Agent 如何处理（询问用户 / 使用默认值 / 从上下文推断）。

### 第三章：编排流程

这是 Case Study 的核心章节。用流程图展示 Agent 的子任务 DAG，标注：

- 每个子代理（sub-agent）的名称和类型（Read-only / Write-holder）
- 每个子代理调用的 Skill
- 子代理之间的依赖关系（哪些可以并行，哪些必须串行）
- MCP 数据查询发生在哪个环节
- 是否触发了 Handoff

使用 Mermaid flowchart 语法绘制流程图，确保在 Markdown 中可渲染。

### 第四章：数据获取

记录所有 MCP 数据查询的详情：

| 查询序号 | MCP 接口 | 查询参数 | 返回记录数 | 关键字段 | 用途 |
|---------|---------|---------|-----------|---------|------|
| 1 | fina_indicator | ts_code=688041.SH, period=20251231 | 1 | eps, roe, gross_margin | 历史财务指标 |
| 2 | daily_basic | ts_code=688041.SH, trade_date=20260629 | 1 | close, pe_ttm, pb | 最新行情 |

这一章确保案例可复现——读者可以按表中的查询参数重新执行，验证数据一致性。

### 第五章：产出物

列出所有生成的文件，并用表格展示每个文件的核心内容摘要：

| 文件名 | 格式 | 工作表/章节 | 核心内容 |
|--------|------|------------|---------|
| 海光信息_DCF模型.xlsx | Excel | 假设页 | WACC 10.35%, 永续增长率 3%, 营收增速 45%→12% |
| | | 利润表预测 | 5 年营收/EBIT/净利润预测 |
| | | 估值页 | 每股内在价值 65.47 元 |
| 海光信息_DCF_审计报告.md | Markdown | 审计结论 | 6 项检查全部通过，评级绿灯 |

对于关键结论，用 callout 形式突出展示（如"每股内在价值 65.47 元，当前股价 354.84 元，溢价 442%"）。

### 第六章：验证与质量检查

记录对产出物的验证过程：

| 检查项 | 检查方法 | 结果 | 备注 |
|--------|---------|------|------|
| 数据准确性 | MCP 查询结果与产出物中的数值交叉比对 | 通过 | EPS 1.10 元与 Tushare 返回一致 |
| 公式完整性 | 检查 Excel 公式是否全部为公式驱动 | 通过 | 无硬编码数值混入输出区 |
| 格式规范性 | 检查颜色编码（蓝=输入/黑=公式/绿=跨表） | 通过 | 符合建模规范 |
| 结论一致性 | DCF 结论与审计报告结论是否一致 | 通过 | 两者均指向"严重高估" |

如果检查发现问题，如实记录并标注改进建议。

### 第七章：关键决策点

记录执行过程中的 2-3 个关键决策，说明为什么选择了 A 而非 B：

例如：
- WACC 设定为 10.35% 而非 8.0%：Beta 取 1.35 反映半导体行业波动性，而非市场平均
- 预测期设为 5 年而非 10 年：海光信息处于高速增长期，5 年后增速假设不确定性太大
- 采用永续增长法而非 Exit Multiple 法作为主要估值方法：公司尚无稳定的 EBITDA 基准

这一章体现 Agent 的"思考过程"，是区别于简单工具调用的关键。

## 模板文件

标准空白模板保存在 `docs/case-study-template.md`，Stage C.2 将基于此模板逐个规范化 10 个 Agent 的 Case Study。

## 分类适配

10 个 Agent 按业务领域分为 4 类，模板在各章节的侧重点有所不同：

| 类别 | Agent | 第三章重点 | 第四章重点 | 第六章重点 |
|------|-------|-----------|-----------|-----------|
| 投行核心 | pitch-agent, model-builder | DAG 编排（3 sub-agents） | Tushare 财务+行情 | 模型审计+公式检查 |
| 研究分析 | earnings-reviewer, market-researcher, meeting-prep-agent | 数据获取→分析→报告 | Tushare 多接口 | 数据一致+结论完整 |
| 资管运营 | valuation-reviewer, month-end-closer, gl-reconciler | 多源数据对账 | Tushare + 本地文件 | 差异追踪+对账验证 |
| 合规审计 | statement-auditor, kyc-screener | 规则引擎+人工判断 | 外部名单+内部文件 | 合规检查+风险评级 |

## 质量标准

每个 Case Study 必须满足：

- 可复现：读者按第四章的查询参数能重新获取相同数据
- 可验证：第六章的检查项有明确的通过/不通过结论
- 可追溯：第三章的编排流程与 `orchestrator/configs/<agent>.yaml` 一致
- 有洞察：第七章的关键决策点体现了业务判断而非机械执行
- 诚实：如有问题或局限，如实记录，不掩盖

## 文件组织

```
docs/case-studies/
├── CASE_STUDY_TEMPLATE.md      ← 本文件（设计文档）
├── case-study-template.md      ← 空白模板
├── 01-pitch-agent.md
├── 02-model-builder.md
├── 03-earnings-reviewer.md
├── 04-market-researcher.md
├── 05-valuation-reviewer.md
├── 06-meeting-prep-agent.md
├── 07-month-end-closer.md
├── 08-gl-reconciler.md
├── 09-statement-auditor.md
└── 10-kyc-screener.md
```
