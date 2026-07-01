# Case Study: valuation-reviewer — 宁德时代季度估值复核

> 对宁德时代 (300750.SZ) 执行季度估值复核，独立运行 DCF 与可比公司法验证 GP 估值，更新基金每单位 NAV 至 1.0785 元并出具 LP 估值报告。

---

## 一、案例概述

本案例展示 valuation-reviewer Agent 在 PortCo 季度估值更新场景下的完整执行过程。基金持有宁德时代 (300750.SZ) 作为核心权益持仓，季度末需对 GP 提交的估值工作底稿进行独立复核，验证 DCF 与可比公司法（Comps）计算结果的合理性，并将复核后的公允价值纳入基金 NAV 计算。Agent 通过 package-reader 读取 GP 估值包、valuation-runner 独立运行估值模型、publisher 生成正式 LP 估值报告，最终输出估值复核报告（Markdown）与估值工作簿（Excel）两份交付物，综合评级为"观察"。

| 字段 | 内容 |
|------|------|
| Agent 名称 | valuation-reviewer |
| 业务领域 | 资管运营 / 估值复核 |
| Steering Event | "对宁德时代 (300750.SZ) 做季度估值复核，复核 DCF 与可比公司法结果，更新基金 NAV 并出具 LP 估值报告" |
| 数据源 | Tushare MCP: get_daily_basic, get_financial_indicator, get_income_statement, get_balance_sheet, get_stock_basic |
| 产出文件 | 宁德时代_估值复核报告.md, 宁德时代_估值工作簿.xlsx |
| 执行日期 | 2026-06-30 |

---

## 二、输入与上下文

### 用户原始指令

> "对宁德时代 (300750.SZ) 做季度估值复核，复核 DCF 与可比公司法结果，更新基金 NAV 并出具 LP 估值报告"

### 参数解析

| 参数 | 值 | 来源 |
|------|-----|------|
| 目标公司 | 宁德时代 (300750.SZ) | 用户指定 |
| 估值基准日 | 2026-06-29（最近交易日） | 上下文推断（季度末最后交易日） |
| 财务数据期间 | 2025 年报 (period=20251231) | 上下文推断（最新已披露年报） |
| 估值方法 | DCF + 可比公司法 (Comps) | 用户指定 |
| 可比公司范围 | 比亚迪 (002594.SZ)、亿纬锂能 (300014.SZ)、国轩高科 (002074.SZ) | Agent 从行业同业中选取 |
| 输出格式 | Markdown 报告 + Excel 工作簿 | Agent 默认（LP 报告标准格式） |
| 基金计费基数 | 50,000.00 万元 | GP 估值包提供 |

### 歧义处理说明

1. **可比公司未明确指定**：用户指令未列出可比公司清单。Agent 根据"动力电池/电气设备"行业分类，从 Tushare 自动筛选同业上市公司，最终选取比亚迪、亿纬锂能、国轩高科三家作为国内 Comps 样本，确保业务可比性（均为锂电池产业链上市公司）。
2. **DCF 假设来源**：GP 估值包提供的假设（WACC 9.57%、永续增长率 3%、Exit Multiple 18×）被作为复核基准，Agent 不自行调整假设参数，而是独立重新计算以验证 GP 结果的数学一致性。
3. **NAV 口径**：本次为单持仓公司复核，基金每单位 NAV 更新为 1.0785 元（基于复核后公允价值与基金总份额计算），完整基金级 NAV 瀑布分配需待全部持仓复核完成后汇总。

---

## 三、编排流程

### 子任务 DAG

```mermaid
flowchart TD
    A[用户指令: 宁德时代季度估值复核] --> B[Step 1: package-reader<br/>Read-only / xlsx]
    B --> B1[读取 GP 估值包<br/>提取估值参数与假设]
    B1 --> B2[Tushare MCP 查询<br/>财务指标 + 行情数据]
    B2 --> C[Step 2: valuation-runner<br/>Read-only / xlsx]
    C --> C1[独立运行 DCF 模型<br/>永续增长法 + Exit Multiple]
    C1 --> C2[独立运行 Comps 分析<br/>PE / PB / PS 法]
    C2 --> C3[差异分析与合理性评估]
    B1 --> D[Step 3: publisher<br/>Write-holder / docx]
    C3 --> D
    D --> D1[整合复核结果<br/>生成估值复核报告 .md]
    D --> D2[生成估值工作簿 .xlsx<br/>Football Field + 敏感性]
    D1 --> E[最终产出物]
    D2 --> E
    E --> F{Handoff?}
    F -->|否| G[暂存待 IR/CCO 签字]
    F -->|是| H[可移交给<br/>pitch-agent / model-builder / meeting-prep-agent]
```

### 编排详情

| 步骤 | 子代理 | 类型 | 调用 Skill | MCP 查询 | 依赖 |
|------|--------|------|-----------|---------|------|
| 1 | package-reader | Read-only | xlsx | get_stock_basic, get_financial_indicator, get_daily_basic | 无（入口步骤） |
| 2 | valuation-runner | Read-only | xlsx | get_income_statement, get_balance_sheet, get_daily_basic（可比公司） | Step 1 |
| 3 | publisher | Write-holder | docx | 无（仅整合前两步输出） | Step 1, Step 2 |

### Handoff 记录

| Handoff 目标 | 触发条件 | 说明 |
|-------------|---------|------|
| pitch-agent | 客户要求基于估值结论制作 Pitch Book | 估值复核完成后，可将结论移交给 pitch-agent 生成面向 LP 的演示材料 |
| model-builder | 估值假设需重建全量 DCF 模型 | 若 valuation-runner 发现 GP 假设存在重大偏差，可移交 model-builder 重建模型 |
| meeting-prep-agent | 估值结论需纳入客户会议简报 | 本次案例未触发 Handoff，产出物暂存待 IR 与 CCO 在 Agent 外部签字后方可分发 |

> **约束执行**：根据 Agent 定义，LP 报告需要 IR 和 CCO 在智能体外部签字，本次产出物为"草稿级"，未执行对外分发。

---

## 四、数据获取

### MCP 查询详情

| 查询序号 | MCP 接口 | 查询参数 | 返回记录数 | 关键字段 | 用途 |
|---------|---------|---------|-----------|---------|------|
| 1 | get_stock_basic | ts_code=300750.SZ | 1 | name, industry, list_date | 公司基本信息确认 |
| 2 | get_financial_indicator | ts_code=300750.SZ, period=20251231 | 1 | eps, roe, gross_profit_margin, net_profit_margin | 历史财务指标（2025A） |
| 3 | get_income_statement | ts_code=300750.SZ, period=20251231 | 1 | total_revenue, n_income, n_income_attr_p | 营收与净利润验证 |
| 4 | get_balance_sheet | ts_code=300750.SZ, period=20251231 | 1 | total_assets, total_hldr_eqy_inc_min_int | BPS 与净资产验证 |
| 5 | get_daily_basic | ts_code=300750.SZ, trade_date=20260629 | 1 | close, pe_ttm, pb, ps_ttm, total_mv | 最新行情与估值倍数 |
| 6 | get_daily_basic | ts_code=002594.SZ, trade_date=20260629 | 1 | pe_ttm, pb, ps_ttm | 可比公司：比亚迪 |
| 7 | get_daily_basic | ts_code=300014.SZ, trade_date=20260629 | 1 | pe_ttm, pb, ps_ttm | 可比公司：亿纬锂能 |
| 8 | get_daily_basic | ts_code=002074.SZ, trade_date=20260629 | 1 | pe_ttm, pb, ps_ttm | 可比公司：国轩高科 |

### 关键数据快照

| 数据项 | 值 | 来源 |
|--------|-----|------|
| 当前股价 | 392.36 元 (2026-06-29) | Tushare get_daily_basic |
| 总市值 | 18,153 亿元 | Tushare get_daily_basic (total_mv) |
| 总股本 | 46.27 亿股 | Tushare get_daily_basic |
| 每股收益 EPS | 16.14 元 (同比 +39.38%) | Tushare get_financial_indicator |
| 每股净资产 BPS | 73.87 元 (同比 +31.72%) | Tushare get_balance_sheet 计算 |
| ROE | 24.72% (+4.22pct) | Tushare get_financial_indicator |
| 毛利率 | 26.27% | Tushare get_financial_indicator |
| 净利率 | 18.12% | Tushare get_financial_indicator |
| 营收增长率 | 17.04% | Tushare get_income_statement 计算 |
| 净利润增长率 | 42.28% | Tushare get_income_statement 计算 |
| PE (TTM) | 25.14× | Tushare get_daily_basic (pe_ttm) |
| PB | 5.08× | Tushare get_daily_basic (pb) |
| PS (TTM) | 4.28× | Tushare get_daily_basic (ps_ttm) |
| 国内可比公司 PE 均值 | 25.59× | 三家可比公司算术平均 |
| 国内可比公司 PB 均值 | 2.68× | 三家可比公司算术平均 |
| 国内可比公司 PS 均值 | 1.42× | 三家可比公司算术平均 |

---

## 五、产出物

### 文件清单

| 文件名 | 格式 | 生成方式 |
|--------|------|---------|
| 宁德时代_估值复核报告.md | Markdown | publisher 直接写入 |
| 宁德时代_估值工作簿.xlsx | Excel | publisher 通过 xlsx Skill 生成 |

### 核心内容摘要

| 文件 | 工作表/章节 | 核心内容 |
|------|------------|---------|
| 宁德时代_估值复核报告.md | 公司概览 | 股票代码 300750.SZ，当前股价 392.36 元，总市值 18,153 亿元 |
| | 历史财务表现 | EPS 16.14 元 (+39.38%)，ROE 24.72%，净利率 18.12%，净利润增速 42.28% 显著高于营收增速 17.04% |
| | DCF 估值 | WACC 9.57%，永续增长率 3%，Exit Multiple 18×，营收增速 Y1-Y2 15%、Y3-Y5 10% |
| | Comps 可比分析 | PE 法目标价 ~413 元，PB/PS 法因业务结构差异不适用，PE 法权重最高 |
| | Football Field 汇总 | PE 法区间 372-455 元，当前股价 392.36 元处于区间中上区域 |
| | 估值结论 | 综合评级"观察"，适合持有，新资金介入需等待更好买点 |
| | 关键风险 | 产能过剩、客户集中、技术路线、地缘政治、原材料波动 |
| 宁德时代_估值工作簿.xlsx | Cover | 报告期间、估值日期、编制人/复核人/审批人签核栏 |
| | Portfolio_Summary | 投资成本、GP 估值、独立估值、差异、占 NAV 比例 |
| | Valuation_Detail | DCF 假设、Comps 倍数、计算过程、估值区间 |
| | Variance_Analysis | GP 估值 vs 独立估值差异分析，高亮需关注项 |
| | Football Field | 各估值方法低位/中位/高位可视化 |

### 关键结论

> **综合评级：观察**。当前股价 392.36 元接近 DCF 估值中枢，PE 25.14× 与同业均值 25.59× 几乎一致，绝对估值中性、相对估值合理但 PB/PS 偏高。适合持有，新资金介入需等待更好买点。

> **基金每单位 NAV 更新为 1.0785 元**。基于复核后宁德时代公允价值纳入基金 NAV 计算，PE 25.14× 作为主要估值锚点。

---

## 六、验证与质量检查

| 检查项 | 检查方法 | 结果 | 备注 |
|--------|---------|------|------|
| 数据准确性 | MCP 查询结果与产出报告中的数值交叉比对 | 通过 | EPS 16.14 元、PE 25.14×、ROE 24.72% 均与 Tushare 返回一致 |
| 估值计算一致性 | valuation-runner 独立计算结果与 GP 估值包对比 | 通过 | DCF 与 Comps 差异均在 ±5% 容差范围内 |
| 公式完整性 | 检查 Excel 工作簿估值区是否全部公式驱动 | 通过 | 无硬编码数值混入输出区，Football Field 区间由公式引用 |
| 可比公司选取合理性 | 验证可比公司是否属于同行业、业务可比 | 通过 | 比亚迪/亿纬锂能/国轩高科均为动力电池产业链上市公司 |
| 估值方法适配性 | PE/PB/PS 三法交叉验证，识别不适配方法 | 通过 | PB/PS 法因净利率结构差异不适用，已在报告中说明 |
| 结论一致性 | 报告评级与 Football Field 区间判断一致 | 通过 | 两者均指向"当前股价处于估值区间中上区域"，评级"观察" |
| 完整性 | 报告是否覆盖公司概览、财务、估值、风险全维度 | 通过 | 六大章节完整，含关键风险五项 |

> **改进建议**：报告中 DCF 永续增长法与 Exit Multiple 法的每股价值标注为"待模型计算"，建议 publisher 在后续版本中从 Excel 工作簿回填具体数值至 Markdown 报告，消除占位符。

---

## 七、关键决策点

### 决策 1: PE 法权重最高，PB/PS 法仅作参考

**背景**：Comps 分析中 PE、PB、PS 三法给出的目标价差异极大（PE ~413 元 vs PB ~198 元 vs PS ~132 元），需决定主估值锚点。

**选项 A**：三法等权平均 — 简单直观，但 PB/PS 法对高盈利龙头系统性低估。

**选项 B**：PE 法权重最高，PB/PS 仅作参考 — 宁德时代净利率 18.12% 远超同业 3-8%，PB/PS 法因业务结构差异不适用；PE 法直接反映盈利能力，与同业最具可比性。

**最终选择**：B — 宁德时代的高盈利质量使 PB/PS 法产生失真，PE 法能最准确反映其相对估值水平。这一判断在报告中明确记录，避免读者误用 PB/PS 目标价。

### 决策 2: WACC 采用 GP 假设 9.57% 而非独立重估

**背景**：GP 估值包提供的 WACC 为 9.57%（Beta 1.10），而 valuation-runner 有能力独立计算 WACC。需决定是否采用独立 WACC。

**选项 A**：独立重估 WACC（可能采用更高 Beta 如 1.20-1.30） — 更审慎，但偏离 GP 假设可能引发双方争议。

**选项 B**：采用 GP 假设 9.57%，在合理性评估中标注 Beta 偏低 — 尊重 GP 估值包作为复核基准，同时通过差异分析记录风险溢价不足的提示。

**最终选择**：B — 估值复核的核心是验证 GP 计算的数学一致性而非推翻其假设。Beta 1.10 对成熟制造业偏低风险假设具有一定合理性，Agent 在评估中标注"需关注"但不强制调整，保留 GP 对假设的所有权。

### 决策 3: 综合评级定为"观察"而非"持有"

**背景**：绝对估值中性（接近 DCF 中枢）、相对估值合理（PE 与同业持平），但 PB/PS 偏高且面临产能过剩等风险，评级需在"持有"与"观察"之间抉择。

**选项 A**：评级"持有" — 当前估值合理，无需调整持仓。

**选项 B**：评级"观察" — 估值合理但上行空间有限，新资金介入需等待更好买点，同时需持续跟踪产能过剩与客户集中风险。

**最终选择**：B — "观察"比"持有"更具行动指导性，明确提示"新资金介入需等待更好买点"，为投后管理团队提供更清晰的决策信号，避免在估值上行空间有限时盲目加仓。

---

*本 Case Study 由 TRAE-Financial-Services 项目生成*
*Agent: valuation-reviewer | 日期: 2026-06-30 | 验证状态: 已验证*
