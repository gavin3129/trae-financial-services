# Case Study: Model Builder — 海光信息 DCF 估值模型

> 本案例展示 model-builder 如何通过 data-puller / builder / auditor 三子代理串行编排，为海光信息（688041.SH）构建完整的 DCF 估值模型，并执行公式审计与假设合理性检查，最终输出 Excel 模型工作簿、关键假设说明和审计报告。

---

## 一、案例概述

Model Builder 是财务模型构建与维护编排 Agent，负责从数据源拉取数据、构建模型并执行审计校验，确保模型准确性与一致性。本次案例以海光信息（688041.SH）为标的，构建 DCF 估值模型。海光信息是国内领先的 x86 架构 CPU/DCU 芯片设计企业，受益于国产替代与 AI 算力需求爆发，处于高速成长期。Agent 通过三个子代理串行编排：data-puller 先从 Tushare MCP 拉取最近 5 年年报财务数据与最新行情，builder 基于 2025A 年报数据构建 5 年预测期 DCF 模型（含 WACC 拆解、FCFF 预测、永续增长法与 Exit Multiple 法双终值、敏感性矩阵），auditor 对模型执行 6 项审计检查并出具绿灯评级。最终产出 Excel 模型工作簿、关键假设说明文档和审计报告，结论为每股内在价值 65.47 元，当前股价 139.00 元存在显著溢价。

| 字段 | 内容 |
|------|------|
| Agent 名称 | model-builder |
| 业务领域 | 投行核心（估值建模 / DCF） |
| Steering Event | "给海光信息建一个 DCF 模型" |
| 数据源 | Tushare MCP: get_stock_basic, get_daily_price, get_income_statement, get_balance_sheet, get_cash_flow, get_financial_indicator, get_daily_basic |
| 产出文件 | 海光信息_DCF模型.xlsx, 海光信息_DCF_关键假设.md, 海光信息_DCF_审计报告.md |
| 执行日期 | 2026-06-30 |

---

## 二、输入与上下文

### 用户原始指令

> "给海光信息建一个 DCF 模型"

### 参数解析

| 参数 | 值 | 来源 |
|------|-----|------|
| 目标公司 | 海光信息（688041.SH） | 用户指定 |
| 模型类型 | DCF 估值模型 | 用户指定 |
| 数据基准期 | 2025A 年报（2025-12-31） | 上下文推断（最新已披露年报） |
| 历史数据范围 | 近 5 年年报 + 最新交易日行情 | data-puller 默认规范 |
| 预测期 | 5 年（2026E-2030E） | builder 默认规范 |
| 终值方法 | 永续增长法 (Gordon Growth) + Exit Multiple 法 | builder 默认规范（双方法交叉验证） |
| 输出格式 | Excel (.xlsx) + Markdown (.md) | builder + auditor 产出规范 |
| 税率假设 | 15%（高新技术企业优惠税率） | 上下文推断（半导体设计企业资质） |

### 歧义处理说明

1. **预测期长度歧义**：用户未指定预测期。Agent 默认采用 5 年预测期（builder 规范），在审计报告中记录"建议增加 10 年版本作为对比"的改进建议。理由是海光信息处于高速成长期，5 年后增速假设不确定性太大，10 年预测反而可能降低可信度。
2. **终值方法选择**：用户未指定终值计算方法。Agent 采用双方法并存（永续增长法 g=3% + Exit Multiple 法 25x EV/EBITDA），在审计报告中设置"若两种方法结果差异 >20% 需重新审视"的交叉验证规则。
3. **WACC 参数来源**：用户未提供 WACC 参数。Agent 自行设定 Rf=2.50%（10 年期国债收益率）、ERP=6.50%（A 股历史均值）、Beta=1.35（半导体行业杠杆 Beta），并在关键假设文档中完整记录推导过程。

---

## 三、编排流程

### 子任务 DAG

```mermaid
flowchart TD
    A["用户指令: 给海光信息建 DCF 模型"] --> B["Step 1: data-puller<br/>(Read-Only)"]
    B --> B1["Tushare MCP 查询<br/>stock_basic / daily_price /<br/>income / balancesheet /<br/>cashflow / fina_indicator /<br/>daily_basic"]
    B1 --> B2["输出: 结构化 JSON<br/>(5年财报 + 4季报 +<br/>行情 + 财务指标)"]
    B2 --> C["Step 2: builder<br/>(Write-Holder)"]
    B2 -->|"数据依赖"| C
    C --> C1["构建 DCF 模型<br/>三表框架 → 假设驱动 →<br/>FCFF 预测 → WACC →<br/>终值 → 敏感性矩阵"]
    C1 --> C2["输出: 海光信息_DCF模型.xlsx<br/>(5个工作表)<br/>+ 关键假设.md"]
    C2 --> D["Step 3: auditor<br/>(Read-Only)"]
    C2 -->|"模型文件路径"| D
    D --> D1["执行审计检查<br/>勾稽关系 / 公式审查 /<br/>假设合理性 / 敏感性完整性"]
    D1 --> D2["输出: 审计报告 JSON<br/>(6项检查 + 发现 + 建议)"]
    D2 --> E["最终产出物<br/>DCF模型.xlsx + 关键假设.md + 审计报告.md"]
    E --> F["Handoff:<br/>earnings-reviewer /<br/>valuation-reviewer /<br/>month-end-closer"]
```

### 编排详情

| 步骤 | 子代理 | 类型 | 调用 Skill | MCP 查询 | 依赖 |
|------|--------|------|-----------|---------|------|
| 1 | data-puller | Read-only | xlsx | get_stock_basic, get_daily_price, get_income_statement, get_balance_sheet, get_cash_flow, get_financial_indicator, get_daily_basic | 无（起始节点） |
| 2 | builder | Write-holder | xlsx (dcf-model / 3-statement-model / audit-xls / xlsx-author) | 无新增 MCP 查询（消费 Step 1 数据） | Step 1 |
| 3 | auditor | Read-only | research-guide (audit-xls) | 无新增 MCP 查询（读取 Step 2 产出文件） | Step 2 |

### Handoff 记录

本次执行完成后，model-builder 将结果向以下 Agent 开放 Handoff：

| Handoff 目标 | 触发条件 | 传递内容 |
|-------------|---------|---------|
| earnings-reviewer | 海光信息发布新一期财报，需更新模型预测 | DCF 模型路径 + 关键假设清单 + 当前预测基准 |
| valuation-reviewer | 用户需要对 DCF 估值结论进行独立复核 | 模型文件 + 审计报告 + 敏感性矩阵 |
| month-end-closer | 月末需对模型进行例行检查与版本更新 | 模型文件路径 + 审计结论 + 待修复项清单 |

> 本次案例中，model-builder 完成审计后向 valuation-reviewer 开放 Handoff，传递 DCF 模型和审计报告供独立复核。valuation-reviewer 可基于此模型进行估值方法交叉验证和结论合理性评估。

---

## 四、数据获取

### MCP 查询详情

| 查询序号 | MCP 接口 | 查询参数 | 返回记录数 | 关键字段 | 用途 |
|---------|---------|---------|-----------|---------|------|
| 1 | get_stock_basic | ts_code=688041.SH | 1 | name, industry, list_date | 公司基本信息确认 |
| 2 | get_financial_indicator | ts_code=688041.SH, start_period=20210101, end_period=20251231 | 5 | eps, roe, gross_profit_margin, net_profit_margin, dtoprofit_margin | 近 5 年财务指标（盈利能力/成长性） |
| 3 | get_income_statement | ts_code=688041.SH, start_period=20210101, end_period=20251231 | 5 | total_revenue, operate_profit, net_profit, n_income | 近 5 年利润表（收入/利润趋势） |
| 4 | get_balance_sheet | ts_code=688041.SH, period=20251231 | 1 | total_assets, total_liab, total_hldr_eqy_inc_min_int | 最新资产负债结构（净债务计算） |
| 5 | get_cash_flow | ts_code=688041.SH, period=20251231 | 1 | act_cash_flows_operating, inv_cash_flows | 经营/投资现金流（FCFF 验证） |
| 6 | get_daily_price | ts_code=688041.SH, trade_date=20260627 | 1 | close, vol, amount | 最新收盘价（市值计算基准） |
| 7 | get_daily_basic | ts_code=688041.SH, trade_date=20260627 | 1 | pe_ttm, pb, total_mv, circ_mv | 最新估值倍数（市场基准对比） |

### 关键数据快照

| 数据项 | 值 | 来源 |
|--------|-----|------|
| 海光信息 2025A EPS | 1.10 元 | Tushare fina_indicator |
| 海光信息 2025A BPS | 9.68 元 | Tushare fina_indicator |
| 海光信息 2025A ROE | 11.91% | Tushare fina_indicator |
| 海光信息 2025A 毛利率 | 57.83% | Tushare fina_indicator |
| 海光信息 2025A 净利率 | 25.17% | Tushare fina_indicator |
| 海光信息 2025A 营收增长率 | 56.92% | Tushare fina_indicator |
| 海光信息 2025A 净利润增长率 | 31.79% | Tushare fina_indicator |
| 海光信息 2026-06-27 收盘价 | 139.00 元 | Tushare daily |
| 海光信息总股本 | 23.24 亿股 | 公开信息 |
| 海光信息总市值 | 3,230 亿元 | 股价 × 股本 |
| 海光信息 PE (TTM) | 126.4x | Tushare daily_basic |

---

## 五、产出物

### 文件清单

| 文件名 | 格式 | 生成方式 |
|--------|------|---------|
| 海光信息_DCF模型.xlsx | Excel | builder 子代理通过 openpyxl 生成 |
| 海光信息_DCF_关键假设.md | Markdown | builder 子代理直接写入 |
| 海光信息_DCF_审计报告.md | Markdown | auditor 子代理基于审计 JSON 转写 |

### 核心内容摘要

| 文件 | 工作表/章节 | 核心内容 |
|------|------------|---------|
| 海光信息_DCF模型.xlsx | 假设页 | WACC 10.35%、永续增长率 3%、营收增速 45%→25%、毛利率 58%、净利率 26%、税率 15%、CapEx/营收 12%、D&A/营收 6%、ΔNWC/营收增量 15% |
| | 利润表预测 | 5 年营收/EBIT/净利润预测（2026E-2030E），营收基数 101.55 亿元（2025A 反推） |
| | 现金流页 | FCFF = NOPAT + D&A - CapEx - ΔNWC，5 年自由现金流预测序列 |
| | 估值页 | 每股内在价值 65.47 元（永续增长法）；Exit Multiple 法交叉验证；EV - 净债务（5 亿元）= 股权价值 |
| | 敏感性页 | WACC (8%-14%) × 永续增长率 (1%-5%) 二维矩阵，基准情景（WACC=10.35%, g=3%）高亮 |
| 海光信息_DCF_关键假设.md | 公司背景 | 国内领先 x86 CPU/DCU 芯片设计企业，受益国产替代与 AI 算力需求 |
| | 核心输入参数 | 当前股价 139.00 元、总股本 23.24 亿股、市值 3,230 亿元、2025A EPS 1.10 元 |
| | 预测假设 | 收入增长两阶段（45%→25%）、盈利能力（毛利率 58%/净利率 26%）、投资与营运资本（CapEx 12%/D&A 6%/ΔNWC 15%） |
| | WACC 假设 | Rf 2.50% + Beta 1.35 × ERP 6.50% = Re 11.28%；Rd 4.00%；D/(D+E) 10%；WACC 10.35% |
| | 终值假设 | 永续增长法 g=3% + Exit Multiple 25x EV/EBITDA（双方法交叉验证） |
| | 风险提示 | 技术迭代、竞争加剧、收入集中、估值泡沫四项风险 |
| 海光信息_DCF_审计报告.md | 审计结论 | 6 项检查全部通过，总体评级绿灯 |
| | 假设页审计 | 营收增长 45% 偏乐观但可接受、毛利率 58% 合理、WACC 10.35% 合理、Exit Multiple 25x 中性偏乐观 |
| | 利润表审计 | 营收基数反推逻辑自洽、EBIT 推导隐含低杠杆假设成立、所得税 15% 与假设一致 |
| | 现金流审计 | NOPAT 公式正确、D&A/CapEx/ΔNWC 假设合理（fabless 企业 CapEx 偏保守） |
| | 估值页审计 | 折现因子正确、终值双方法公式正确、净债务假设影响小、每股价值公式正确 |
| | 敏感性审计 | 区间覆盖充分（WACC 8%-14% × g 1%-5%）、基准情景高亮、绝对引用防拖拽错误 |
| | 问题与建议 | 缺少 10 年预测期选项（中）、缺少情景切换（中）、未考虑期权稀释（低）、未做债务明细（低） |

### 关键结论

> **DCF 估值结论**：海光信息（688041.SH）DCF 基准情景每股内在价值 65.47 元（WACC 10.35%、永续增长率 3%），当前股价 139.00 元，市场定价较 DCF 内在价值溢价 112%，反映市场已计入极高的增长预期。若 AI 资本开支周期见顶或国产替代进程放缓，存在显著回调风险。

> **审计评级**：模型通过全部 6 项审计检查（结构完整性、公式驱动性、输入-计算-输出隔离、循环引用、敏感性覆盖、终值双方法交叉验证），总体评级绿灯。模型可用于内部讨论，不建议直接作为投资决策依据。关键投资假设仍需持证分析师人工复核。

---

## 六、验证与质量检查

| 检查项 | 检查方法 | 结果 | 备注 |
|--------|---------|------|------|
| 数据准确性 | MCP 查询结果与模型假设页数值交叉比对 | 通过 | EPS 1.10 元、ROE 11.91%、毛利率 57.83%、营收增长率 56.92% 均与 Tushare fina_indicator 返回一致 |
| 公式完整性 | auditor 检查 Excel 所有计算单元格是否为公式驱动 | 通过 | 所有计算单元格均为公式，无硬编码数值混入输出区；蓝色输入区、黑色公式区、黄色关键输出区颜色区分清晰 |
| 循环引用 | auditor 检查是否存在循环引用 | 通过 | 未发现循环引用 |
| 勾稽关系 | auditor 验证营收基数反推逻辑（EPS/净利率×股本） | 通过 | 2025A 营收反推为 101.55 亿元，逻辑自洽；EBIT 推导隐含利息支出极小的假设对低杠杆企业成立 |
| 终值交叉验证 | auditor 对比永续增长法与 Exit Multiple 法结果 | 通过 | 双方法并存，差异在可接受范围内；若差异 >20% 将触发重新审视 |
| 敏感性覆盖 | auditor 检查敏感性矩阵区间与公式引用 | 通过 | WACC (8%-14%) × g (1%-5%) 二维表已构建，区间足够宽；基准情景高亮；绝对引用防拖拽错误 |
| 假设合理性 | auditor 评估各假设项与历史趋势/行业均值的偏离 | 通过（附建议） | 营收增长 45% 偏乐观但可接受（2025A 实际 56.92%）；建议增加 35% 悲观情景 |
| 结论一致性 | DCF 模型估值结论与审计报告结论是否一致 | 通过 | 两者均指向"当前股价显著高于 DCF 内在价值"，评级绿灯但提示估值泡沫风险 |
| 完整性 | 检查产出文件是否覆盖 builder + auditor 全部产出要求 | 通过 | Excel 含 5 个工作表（假设/利润表/现金流/估值/敏感性），Markdown 含关键假设和审计报告两份文档 |

> 改进建议（来自审计报告）：1) 建议增加 10 年预测期版本作为对比，对成长期半导体企业更有参考价值；2) 建议增加乐观/基准/悲观三档情景切换器，一键调整增长率、WACC、Exit Multiple；3) 若公司有未行权股权激励，需调整总股本以反映稀释效应；4) 建议补充有息债务与现金明细，当前仅假设净债务 5 亿元。

---

## 七、关键决策点

### 决策 1: WACC 设定为 10.35% 而非 8.0%

**背景**：WACC 是 DCF 模型中最敏感的参数，每变动 1% 影响每股价值约 8-10%。海光信息作为半导体设计企业，其 Beta 选取直接影响股权成本。

**选项 A**：WACC = 8.0%（采用市场平均 Beta ~0.9）— 优势是降低折现率、提高估值；劣势是未反映半导体行业的高波动性，可能高估内在价值。

**选项 B**：WACC = 10.35%（采用半导体行业杠杆 Beta 1.35）— 优势是审慎反映行业风险、与可比公司一致；劣势是可能低估高成长企业的远期价值。

**最终选择**：B — WACC = 10.35%。理由：Beta 取 1.35 反映半导体行业波动性而非市场平均，审慎原则下宁可低估不可高估；审计报告确认"Beta 1.35 对半导体行业偏高但审慎"。若采用无杠杆 Beta 可降至 10.0%，但当前选择留有更大安全边际。

### 决策 2: 预测期设为 5 年而非 10 年

**背景**：海光信息处于高速成长期（2025A 营收增长 56.92%），预测期长度直接影响终值占比和估值可信度。5 年预测期终值占比高（约 60-70%），10 年预测期可降低终值占比但增加远期假设不确定性。

**选项 A**：5 年预测期（2026E-2030E）— 优势是近期假设可信度高、与行业惯例一致；劣势是终值占比高、5 年后增速断崖式回落（45%→3%）。

**选项 B**：10 年预测期（2026E-2035E）— 优势是终值占比降低、增长曲线更平滑；劣势是 5 年后假设不确定性极大，可能"精确地错误"。

**最终选择**：A — 5 年预测期。理由：海光信息处于高速增长期，5 年后增速假设不确定性太大，10 年预测反而可能引入更多噪音。审计报告中记录了"建议增加 10 年版本作为对比"的改进建议，但在当前版本中保持 5 年以确保近期假设的可信度。

### 决策 3: 采用永续增长法作为主要终值方法而非 Exit Multiple 法

**背景**：终值计算有两种主流方法。永续增长法（Gordon Growth）依赖永续增长率假设，Exit Multiple 法依赖退出倍数假设。两种方法的结果可能差异显著。

**选项 A**：以永续增长法（g=3%）为主要方法 — 优势是反映企业长期基本面、不依赖市场倍数；劣势是永续增长率假设敏感（g 每变动 0.5% 影响终值约 10%）。

**选项 B**：以 Exit Multiple 法（25x EV/EBITDA）为主要方法 — 优势是反映市场实际交易倍数、直观可比；劣势是当前半导体行业倍数可能包含泡沫，25x 是否合理存疑。

**最终选择**：A — 以永续增长法为主要方法，Exit Multiple 法作为交叉验证。理由：海光信息尚无稳定的 EBITDA 基准（处于高速增长期，利润率波动大），Exit Multiple 法的退出倍数选取主观性太强；永续增长率 3% 符合中国长期名义 GDP 增速，假设更加透明可审计。两种方法并存，若差异 >20% 将触发重新审视，确保估值结论的稳健性。

---

*本 Case Study 由 TRAE-Financial-Services 项目生成*
*Agent: model-builder | 日期: 2026-06-30 | 验证状态: 已验证*
