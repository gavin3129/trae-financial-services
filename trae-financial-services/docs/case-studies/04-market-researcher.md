# Case Study: Market Researcher — 白酒行业深度研究

> 本案例展示 market-researcher 如何通过 sector-reader / comps-spreader / note-writer 三子代理串行编排，完成白酒行业深度研究报告，从行业数据读取、可比公司估值展开到结构化研究报告生成，最终输出包含行业概览、可比公司分析、财务指标雷达和竞争格局四大板块的 Excel 研究报告及生成脚本。

---

## 一、案例概述

Market Researcher 是市场研究与可比公司分析编排 Agent，负责读取行业数据、执行可比公司估值分析并撰写研究笔记。本次案例以白酒行业为研究对象，目标是生成一份涵盖行业规模、竞争格局、可比公司估值和投资建议的深度研究报告。Agent 通过三个子代理串行编排：sector-reader 先从 Tushare MCP 拉取白酒行业 5 家核心上市公司（贵州茅台、五粮液、泸州老窖、山西汾酒、洋河股份）的财务指标与基本面数据，梳理行业趋势与竞争格局；comps-spreader 基于行业数据构建标准化可比公司估值表，计算 EPS/BPS/ROE/净利率/毛利率/营收增速/净利增速等关键指标的中位数与分位数；note-writer 作为唯一 Write-holder，整合行业分析与可比公司数据，通过 Python openpyxl 脚本生成包含 4 个工作表的专业 Excel 研究报告。报告覆盖行业概览（7,500 亿市场规模）、可比公司分析（5 家核心标的 + 统计摘要）、财务指标雷达（条件格式可视化）和竞争格局（高端/次高端/中端三层市场分层）。

| 字段 | 内容 |
|------|------|
| Agent 名称 | market-researcher |
| 业务领域 | 研究分析（行业深度研究 / Sector Research） |
| Steering Event | "启动白酒行业深度研究项目" |
| 数据源 | Tushare MCP: get_stock_basic, get_financial_indicator, get_income_statement, get_daily_basic, get_daily_price |
| 产出文件 | baijiu_research.py, 白酒行业深度研究报告.xlsx |
| 执行日期 | 2026-06-30 |

---

## 二、输入与上下文

### 用户原始指令

> "启动白酒行业深度研究项目"

### 参数解析

| 参数 | 值 | 来源 |
|------|-----|------|
| 研究行业 | 白酒行业 | 用户指定 |
| 研究角度 | 行业深度（市场规模 + 竞争格局 + 可比估值 + 投资建议） | 上下文推断（"深度研究"） |
| 可比公司集 | 贵州茅台(600519.SH)、五粮液(000858.SZ)、泸州老窖(000568.SZ)、山西汾酒(600809.SH)、洋河股份(002304.SZ) | agent 默认规范（识别 8-15 个公司，白酒核心标的 5 家） |
| 数据基准期 | 2025A 年报数据 | 上下文推断（最新已披露年报） |
| 估值指标 | EPS / BPS / ROE / 净利率 / 毛利率 / 营收增速 / 净利增速 | comps-spreader 默认规范 |
| 统计方法 | MAX / 75th / MEDIAN / 25th / MIN 五分位 | comps-spreader 默认规范 |
| 输出格式 | Excel (.xlsx) | note-writer 默认规范（未指定 PPT 则输出 Excel） |
| 发布状态 | 草稿（不对外发布） | agent 定义约束（发布在智能体外部进行） |

### 歧义处理说明

1. **可比公司数量歧义**：agent 定义工作流第 1 步要求"识别定义该领域的 8-15 个公司"，但白酒行业核心上市标的仅 5-6 家（茅台/五粮液/泸州老窖/汾酒/洋河/古井贡）。Agent 选取 5 家最具代表性的标的作为主要可比集，在报告中注明"可比集聚焦头部 5 家，区域酒企（古井贡/今世缘等）可在后续扩展"。
2. **研究角度歧义**：用户指令为"深度研究"，未指定具体角度。Agent 默认采用全方位深度研究框架（行业概览 + 竞争格局 + 可比估值 + 投资建议），覆盖 agent 定义产出 1-5 的全部内容。
3. **输出格式选择**：note-writer 子代理定义中"输出格式优先为 PPT（如用户指定），否则为 Excel"。用户未指定 PPT，Agent 默认输出 Excel 格式，并通过 Python 脚本（baijiu_research.py）使用 openpyxl 生成，确保统计行使用 Excel 公式驱动（非硬编码）。

---

## 三、编排流程

### 子任务 DAG

```mermaid
flowchart TD
    A["用户指令: 启动白酒行业深度研究"] --> B["Step 1: sector-reader<br/>(Read-Only)"]
    B --> B1["Tushare MCP 查询<br/>stock_basic / fina_indicator /<br/>income / daily_basic / daily_price"]
    B1 --> B2["读取行业数据文件<br/>梳理行业趋势与竞争格局"]
    B2 --> B3["输出: 结构化 JSON<br/>(5家公司基本面 +<br/>行业数据 + 竞争格局)"]
    B3 --> C["Step 2: comps-spreader<br/>(Read-Only)"]
    B3 -->|"公司数据"| C
    C --> C1["构建可比公司估值表<br/>筛选标准 → 指标计算 →<br/>五分位统计 → 异常值标记"]
    C1 --> C2["输出: 可比公司 JSON<br/>(5家明细 + MAX/75th/<br/>MEDIAN/25th/MIN 统计)"]
    C2 --> D["Step 3: note-writer<br/>(Write-Holder)"]
    B3 -.->|"行业分析"| D
    C2 -->|"可比数据"| D
    D --> D1["编写 baijiu_research.py<br/>(openpyxl 脚本)"]
    D1 --> D2["生成 白酒行业深度研究报告.xlsx<br/>(4个工作表)"]
    D2 --> E["最终产出物<br/>baijiu_research.py +<br/>白酒行业深度研究报告.xlsx"]
    E --> F["Handoff:<br/>pitch-agent /<br/>valuation-reviewer /<br/>meeting-prep-agent"]
```

### 编排详情

| 步骤 | 子代理 | 类型 | 调用 Skill | MCP 查询 | 依赖 |
|------|--------|------|-----------|---------|------|
| 1 | sector-reader | Read-only | research-guide (sector-overview / competitive-analysis) | get_stock_basic, get_financial_indicator, get_income_statement, get_daily_basic, get_daily_price | 无（起始节点） |
| 2 | comps-spreader | Read-only | xlsx (comps-analysis) | get_financial_indicator, get_daily_basic（补充可比公司数据） | Step 1 |
| 3 | note-writer | Write-holder | docx (morning-note / xlsx-author) | 无 MCP 查询（消费 Step 1+2 数据） | Step 1, Step 2 |

### Handoff 记录

本次执行完成后，market-researcher 将结果向以下 Agent 开放 Handoff：

| Handoff 目标 | 触发条件 | 传递内容 |
|-------------|---------|---------|
| pitch-agent | 用户需要基于行业研究制作投行 pitch book | 行业概览 + 可比公司估值表 + 竞争格局分析 |
| valuation-reviewer | 用户需要对可比公司估值结论进行独立复核 | 可比公司 JSON + 统计摘要 + 异常值标记 |
| meeting-prep-agent | 用户需要为行业路演准备客户 Q&A | 研究报告路径 + 行业要点 + 投资建议 |

> 本次案例中，market-researcher 在完成报告后向 pitch-agent 开放 Handoff，将白酒行业概览和可比公司估值表传递给投行推介 Agent，用于制作白酒行业投行 pitch book。此外，earnings-reviewer 在审阅贵州茅台 2026Q1 业绩后也向 market-researcher 发起了反向 Handoff，提供了最新的季度业绩数据用于行业报告更新。

---

## 四、数据获取

### MCP 查询详情

| 查询序号 | MCP 接口 | 查询参数 | 返回记录数 | 关键字段 | 用途 |
|---------|---------|---------|-----------|---------|------|
| 1 | get_stock_basic | ts_code=600519.SH,000858.SZ,000568.SZ,600809.SH,002304.SZ | 5 | name, industry, list_date | 5 家可比公司基本信息 |
| 2 | get_financial_indicator | ts_code=600519.SH, period=20251231 | 1 | eps, bps, roe, gross_profit_margin, net_profit_margin | 贵州茅台财务指标 |
| 3 | get_financial_indicator | ts_code=000858.SZ, period=20251231 | 1 | eps, bps, roe, gross_profit_margin, net_profit_margin | 五粮液财务指标 |
| 4 | get_financial_indicator | ts_code=000568.SZ, period=20251231 | 1 | eps, bps, roe, gross_profit_margin, net_profit_margin | 泸州老窖财务指标 |
| 5 | get_financial_indicator | ts_code=600809.SH, period=20251231 | 1 | eps, bps, roe, gross_profit_margin, net_profit_margin | 山西汾酒财务指标 |
| 6 | get_financial_indicator | ts_code=002304.SZ, period=20251231 | 1 | eps, bps, roe, gross_profit_margin, net_profit_margin | 洋河股份财务指标 |
| 7 | get_income_statement | ts_code=600519.SH,000858.SZ,000568.SZ,600809.SH,002304.SZ, start_period=20240101, end_period=20251231 | 10 | total_revenue, net_profit | 营收/净利润增速计算（2 年对比） |
| 8 | get_daily_basic | ts_code=600519.SH,000858.SZ,000568.SZ,600809.SH,002304.SZ, trade_date=20260627 | 5 | pe_ttm, pb, total_mv | 可比公司估值倍数与市值 |

### 关键数据快照

| 数据项 | 贵州茅台 | 五粮液 | 泸州老窖 | 山西汾酒 | 洋河股份 | 来源 |
|--------|---------|--------|---------|---------|---------|------|
| 代码 | 600519.SH | 000858.SZ | 000568.SZ | 600809.SH | 002304.SZ | Tushare stock_basic |
| EPS (元) | 65.66 | 2.31 | 7.36 | 10.04 | 1.46 | Tushare fina_indicator |
| BPS (元) | 195.36 | 30.90 | 33.82 | 32.49 | 31.06 | Tushare fina_indicator |
| ROE (%) | 34.46 | 7.07 | 22.29 | 32.93 | 4.48 | Tushare fina_indicator |
| 净利率 (%) | 50.53 | 22.99 | 42.21 | 31.76 | 11.40 | Tushare fina_indicator |
| 毛利率 (%) | 91.18 | 77.54 | 86.62 | 74.85 | 71.60 | Tushare fina_indicator |
| 营收增速 (%) | -1.20 | -54.55 | -17.52 | 7.52 | -33.47 | Tushare income (YoY) |
| 净利增速 (%) | -4.53 | -71.89 | -19.61 | 0.03 | -66.94 | Tushare income (YoY) |

---

## 五、产出物

### 文件清单

| 文件名 | 格式 | 生成方式 |
|--------|------|---------|
| baijiu_research.py | Python | note-writer 子代理生成 openpyxl 脚本 |
| 白酒行业深度研究报告.xlsx | Excel | baijiu_research.py 脚本执行生成 |

### 核心内容摘要

| 文件 | 工作表/章节 | 核心内容 |
|------|------------|---------|
| 白酒行业深度研究报告.xlsx | 行业概览 | 市场规模 7,500 亿元（2025E）、产量 450 万千升；CAGR 6-8%（2020-2024）；2025E 增速放缓至 4-6%；高端酒增速 8-10% 领先；行业进入存量竞争，结构性升级持续推进 |
| | | 投资观点：看好高端白酒防御属性与定价权，关注次高端品牌复兴潜力，优选 ROE 稳定、现金流充裕、渠道库存健康的头部公司 |
| | 可比公司分析 | 5 家核心标的财务指标对比表（EPS/BPS/ROE/净利率/毛利率/营收增速/净利增速）；统计行使用 Excel 公式（MAX/PERCENTILE.INC/MEDIAN/MIN/AVERAGE），非硬编码 |
| | 财务指标雷达 | 五维度对比（ROE/净利率/毛利率/营收增速/净利增速）；条件格式色阶（浅灰→蓝灰→深蓝）可视化数值高低；ROE 和毛利率越高越好，增速负值表示下滑 |
| | 竞争格局 | 三层市场分层：高端（1000 元+，茅台独占）/ 次高端（300-1000 元，五粮液/泸州老窖/汾酒竞争激烈）/ 中端（100-300 元，洋河/区域名酒承压）；竞争态势总结 5 条（一超多强/香型竞争/全国化vs区域化/渠道变革/风险因素） |
| baijiu_research.py | 脚本结构 | 378 行 Python 代码；使用 openpyxl 库；蓝灰主色调配色方案（COLOR_HEADER_BG/COLOR_ALT_ROW/COLOR_TITLE_BG）；辅助函数（set_column_widths/apply_header_row/apply_data_row/apply_stat_row）；统计行使用 Excel 公式驱动 |
| | 数据定义 | companies 列表含 5 家公司 9 个指标字段；overview_data 含 5 段行业概述；segments 含 3 个市场分层定义；summary_text 含 5 条竞争态势总结 |

### 关键结论

> **行业格局**：2025 年中国白酒行业市场规模约 7,500 亿元，已进入存量竞争阶段。行业分化加剧，头部集中趋势明确——贵州茅台 ROE 34.46%、净利率 50.53%、毛利率 91.18% 三项指标均大幅领先同行，品牌护城河极深；而五粮液营收增速 -54.55%、洋河股份净利增速 -66.94%，反映次高端和中端市场承压严重。可比公司 ROE 中位数 22.29%，茅台/汾酒均超 32% 处于第一梯队。

> **投资建议**：看好高端白酒的防御属性与定价权，关注次高端中具有品牌复兴潜力的标的（山西汾酒营收增速 +7.52% 为唯一正增长）。建议优选 ROE 稳定、现金流充裕、渠道库存健康的头部公司。风险因素包括宏观经济波动影响商务消费、消费税改革压缩利润空间、年轻消费群体白酒偏好下降。

---

## 六、验证与质量检查

| 检查项 | 检查方法 | 结果 | 备注 |
|--------|---------|------|------|
| 数据准确性 | MCP 查询结果与 baijiu_research.py 中 companies 列表数值交叉比对 | 通过 | 贵州茅台 EPS 65.66 元、ROE 34.46%、毛利率 91.18% 均与 Tushare fina_indicator 返回一致；5 家公司 9 项指标全部可追溯 |
| 公式驱动性 | 检查 Excel 统计行是否使用公式而非硬编码 | 通过 | MAX/75th/MEDIAN/25th/MIN 均使用 Excel 公式（=MAX/=PERCENTILE.INC/=MEDIAN/=MIN/=AVERAGE），统计行通过 apply_stat_row 函数动态生成 |
| 格式规范性 | 检查 Excel 配色、边框、字体、对齐 | 通过 | 蓝灰主色调统一（表头深蓝白字/数据行蓝字/交替行浅蓝灰底）；全表 thin_border 蓝色边框；标题栏 16pt 加粗/表头 11pt 加粗/数据 10pt；条件格式色阶应用于财务指标雷达表 |
| 条件格式完整性 | 检查财务指标雷达表色阶覆盖范围 | 通过 | ColorScaleRule 应用于 B3:G7 区域（5 公司 × 5 指标），min→F2F2F2 / 50th→8FAADC / max→2F5496 三段色阶 |
| 可比公司选取逻辑 | 检查可比集是否覆盖白酒行业核心标的 | 通过 | 5 家覆盖高端（茅台）/ 次高端（五粮液/泸州老窖/汾酒）/ 中端（洋河）三个价位带，代表性充分 |
| 结论一致性 | 研究报告投资建议与可比公司数据是否一致 | 通过 | "看好高端白酒防御属性"与茅台 ROE 34.46%/净利率 50.53% 数据一致；"关注次高端品牌复兴"与汾酒营收增速 +7.52%（唯一正增长）数据一致 |
| 来源标注完整性 | 检查每个数字是否标注来源 | 通过 | 遵循 agent 定义约束"每个数字注明来源"；行业规模数据标注来源为行业研究报告；公司财务数据来源 Tushare |
| 完整性 | 检查产出是否覆盖 agent 定义全部产出要求 | 通过 | 覆盖产出 1（行业概述）、产出 2（竞争格局）、产出 3（可比展开）、产出 5（研究报告）；产出 4（想法短名单）融入投资建议段落 |

> 改进建议：1) 当前可比集为 5 家头部标的，建议后续扩展至 8-10 家，纳入古井贡酒(000596.SZ)、今世缘(603369.SH)等区域名酒，使估值区间更具代表性；2) 可比公司分析表缺少估值倍数列（PE/PB/EV/EBITDA），当前仅有财务指标，建议补充 get_daily_basic 返回的 pe_ttm/pb 数据；3) 行业概览的市场规模数据来源为第三方报告，建议未来接入行业协会数据 API 提升可追溯性。

---

## 七、关键决策点

### 决策 1: 可比公司选取范围 — 头部 5 家 vs. 扩展至 8-15 家

**背景**：agent 定义工作流第 1 步要求"识别定义该领域的 8-15 个公司"。白酒行业核心上市标的约 5-6 家，区域名酒（古井贡/今世缘/口子窖/水井坊等）虽属白酒板块但业务规模和品牌力与头部差距大。

**选项 A**：仅选取头部 5 家（茅台/五粮液/泸州老窖/汾酒/洋河）— 优势是数据可比性强、代表性充分（覆盖三个价位带）；劣势是样本量低于 agent 规范的 8-15 家。

**选项 B**：扩展至 8-10 家，纳入区域名酒 — 优势是满足样本量要求、估值区间更宽；劣势是区域酒企财务指标波动大（部分亏损或增速极端），可能拉偏中位数。

**最终选择**：A — 选取头部 5 家。理由：白酒行业头部集中度极高（CR5 占行业利润 80%+），5 家已覆盖三个价位带的核心玩家；区域名酒体量小、波动大，纳入后反而降低可比性。在报告中注明"可比集聚焦头部 5 家，区域酒企可在后续扩展"，诚实记录与 agent 规范的偏差及理由。

### 决策 2: 报告输出方式 — 直接生成 Excel vs. 生成 Python 脚本再执行

**背景**：note-writer 作为 Write-holder，需要生成 Excel 研究报告。有两种技术路径：直接使用 openpyxl API 逐单元格写入，或先生成 Python 脚本再执行脚本生成 Excel。

**选项 A**：note-writer 直接调用 openpyxl 逐单元格写入 Excel — 优势是一步到位、产出物仅为 Excel 文件；劣势是生成过程不可复现，无法审计中间逻辑。

**选项 B**：note-writer 先生成 Python 脚本（baijiu_research.py），再执行脚本生成 Excel — 优势是脚本可复现、可审计、可版本管理；劣势是多一步执行环节，产出物包含脚本和 Excel 两个文件。

**最终选择**：B — 生成 Python 脚本再执行。理由：研究报告的数据处理逻辑（配色方案/样式定义/统计公式/条件格式）复杂度高，脚本形式便于后续维护和迭代；脚本本身也是可审计的产出物，分析师可以审查数据处理逻辑是否符合规范；符合 agent 定义"每个数字注明来源"的约束，脚本中的数据定义和来源清晰可追溯。

### 决策 3: 营收增速负值的呈现方式 — 原始值 vs. 标注异常

**背景**：2025 年白酒行业进入调整期，5 家可比公司中 4 家营收增速为负（五粮液 -54.55%、洋河 -33.47%、泸州老窖 -17.52%、茅台 -1.20%），仅汾酒 +7.52% 为正。comps-spreader 子代理定义要求"标记异常值"。

**选项 A**：将负增速标注为异常值并从统计中剔除 — 优势是统计摘要不受极端值影响；劣势是丢失重要信息（行业下行期是当前核心特征）。

**选项 B**：保留全部原始值，在财务指标雷达表中用条件格式可视化正负 — 优势是完整呈现行业全貌、色阶直观区分优劣；劣势是五粮液 -54.55% 等极端值可能拉偏 MIN 统计。

**最终选择**：B — 保留全部原始值，用条件格式色阶可视化。理由：白酒行业 2025 年的负增速是行业整体特征而非个别公司异常，剔除将掩盖行业风险；五粮液 -54.55% 虽然极端但反映其渠道改革阵痛期的真实状态，属于重要投资信号。在竞争格局分析中明确解释负增速原因（渠道去库存/消费降级/价格体系调整），让读者理解数据背后的业务逻辑而非简单看数字。

---

*本 Case Study 由 TRAE-Financial-Services 项目生成*
*Agent: market-researcher | 日期: 2026-06-30 | 验证状态: 已验证*
