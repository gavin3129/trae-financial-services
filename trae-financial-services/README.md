# Trae-Financial-Services

基于 TRAE 平台构建的金融服务 AI 工作流系统，灵感来源于 Anthropic 的 Claude for Financial Services，底层采用国产大模型，数据层对接国内金融数据源。

> **当前版本**：v0.3.0（2026-07-01）
> **免责声明**：本项目中所有智能体输出的内容均为草稿，不构成投资、法律、税务或会计建议。所有输出均需经合格专业人员审核后方可使用。

---

## 项目简介

Trae-Financial-Services 是一套面向中国金融市场的 AI 驱动工作流系统，旨在将 Anthropic 提出的"Claude for Financial Services"理念适配到国内生态。项目以 TRAE IDE/TRAE Work 为运行平台，通过自定义 Skill、Agent 和 MCP Server，实现从数据获取、财务建模到报告生成的全链路自动化。

**核心能力**：
- **数据层**：对接 Tushare 等国内金融数据接口，获取 A 股行情、财务数据、宏观指标
- **分析层**：56 个 TRAE Skill 覆盖财务分析、股票研究、投资银行、基金运营、私募股权、财富管理六大领域
- **智能体层**：10 个编排型 Agent 实现复杂任务的子代理分解与协同
- **输出层**：自动生成 Excel 估值模型、PPT 推介材料、Markdown 研究报告等可交付物

---

## 完整目录结构

```
trae-financial-services/
├── .trae/
│   └── skills/                  # TRAE 技能目录（与 skills/ 保持同步）
│       ├── equity-research/     # 股票研究技能（9个）
│       ├── financial-analysis/  # 核心财务分析技能（13个）
│       ├── fund-admin/          # 基金运营技能（7个）
│       ├── investment-banking/  # 投资银行技能（9个）
│       ├── operations/          # 运营合规技能（2个）
│       ├── orchestrator/        # 编排器技能（1个）
│       ├── private-equity/      # 私募股权技能（10个）
│       └── wealth-management/   # 财富管理技能（6个）
├── agents/                      # TRAE 自定义智能体配置（10个）
│   ├── earnings-reviewer.md
│   ├── gl-reconciler.md
│   ├── kyc-screener.md
│   ├── market-researcher.md
│   ├── meeting-prep-agent.md
│   ├── model-builder.md
│   ├── month-end-closer.md
│   ├── pitch-agent.md
│   ├── statement-auditor.md
│   └── valuation-reviewer.md
├── docs/                        # 项目文档
│   ├── ARCHITECTURE.md          # 系统架构文档
│   ├── CHANGELOG.md             # 版本变更日志
│   ├── COMPLETION_PLAN_v2.md    # 补全与验证计划
│   ├── EVALUATION_WHITEPAPER_v1.md  # 多模型评测白皮书
│   ├── MODEL_EVALUATION_FRAMEWORK.md # 评测框架设计
│   ├── mcp-setup.md             # MCP 配置指南
│   └── USER_GUIDE.md            # 用户使用手册
├── logs/                        # 编排器执行日志
├── mcp-servers/                 # 自建 MCP Server
│   ├── tushare/                 # Tushare 金融数据 MCP（已实现）
│   │   ├── README.md
│   │   └── server.py
│   ├── eastmoney-news/          # 东方财富新闻 MCP（已实现）
│   │   ├── README.md
│   │   ├── server.py
│   │   └── test_server.py
│   ├── flow-data/               # 龙虎榜与北向资金 MCP（已实现）
│   │   ├── README.md
│   │   ├── server.py
│   │   └── test_server.py
│   └── global-markets/          # 港股/美股 MCP（已实现）
│       ├── README.md
│       ├── server.py
│       └── test_server.py
├── orchestrator/                # 子智能体编排层
│   ├── configs/                 # 10 个 Agent 的编排配置（YAML）
│   ├── schemas/                 # 子代理输出校验 JSON Schema
│   ├── subagents/               # 子代理 prompt 文件
│   ├── README.md
│   └── ...
├── out/                         # 输出文件目录（示例交付物）
├── scripts/                     # 工具脚本
│   ├── demo_comps.py            # 可比分析演示脚本
│   ├── demo_gl_recon.py         # 对账演示脚本
│   ├── orchestrator.py          # Python 编排引擎
│   ├── check_manifest.py        # 项目完整性校验脚本
│   ├── validate_output.py       # 输出校验脚本
│   └── evaluation/              # 多模型评测工具
│       ├── run_evaluation.py    # 评测辅助脚本
│       └── evaluation_template.xlsx  # 评分模板
├── skills/                      # TRAE 技能目录（主副本）
│   ├── equity-research/         # 股票研究技能
│   ├── financial-analysis/      # 核心财务分析技能
│   ├── fund-admin/              # 基金运营技能
│   ├── investment-banking/      # 投资银行技能
│   ├── operations/              # 运营合规技能
│   ├── orchestrator/            # 编排器技能
│   ├── private-equity/          # 私募股权技能
│   └── wealth-management/       # 财富管理技能
├── .env                         # 环境变量（本地配置，不提交）
├── .env.example                 # 环境变量模板
├── README.md                    # 本文件
└── requirements.txt             # Python 依赖
```

---

## 与原 Anthropic 项目的详细对应表

| 原项目组件 | 本项目实现 | 状态 |
|-----------|-----------|------|
| `plugins/vertical-plugins/financial-analysis/` | `skills/financial-analysis/`（11个技能） | 已完成 |
| `plugins/vertical-plugins/equity-research/` | `skills/equity-research/`（9个技能） | 已完成 |
| `plugins/vertical-plugins/investment-banking/` | `skills/investment-banking/`（9个技能） | 已完成 |
| `plugins/vertical-plugins/fund-admin/` | `skills/fund-admin/`（7个技能） | 已完成 |
| `plugins/agent-plugins/` | `agents/`（10个自定义智能体） | 已完成 |
| `.mcp.json` 国外数据源 | `mcp-servers/tushare/` 国内数据源 | 已实现 |
| `commands/*.md` 斜杠命令 | 各 Skill 内定义的命令别名 | 已完成 |
| `managed-agent-cookbooks/` | `orchestrator/` 编排层 | 已实现 |
| `schemas/output-schema/` | `orchestrator/schemas/` JSON Schema | 已完成 |
| `templates/excel/` | `skills/*/SKILL.md` 内嵌模板规范 | 已完成 |
| `templates/pptx/` | `skills/pptx-author/` + `pitch-deck/` | 已完成 |

---

## 快速开始指南

### 1. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 Tushare Token

**步骤一：获取 Token**
- 前往 [Tushare Pro](https://tushare.pro/) 注册账号
- 在"个人主页"获取 API Token

**步骤二：配置环境变量**

推荐方式 — 在项目根目录创建 `.env` 文件：

```bash
# 复制模板
cp .env.example .env

# 编辑 .env 文件，填入你的 Token
TUSHARE_TOKEN=your_actual_token_here
```

或使用系统环境变量：

```powershell
# Windows PowerShell（当前会话）
$env:TUSHARE_TOKEN="your_token"

# Windows PowerShell（永久生效）
[Environment]::SetEnvironmentVariable("TUSHARE_TOKEN", "your_token", "User")
```

```bash
# macOS / Linux
export TUSHARE_TOKEN=your_token
```

### 3. 启动 MCP Server

```bash
# 启动 Tushare MCP Server（stdio 模式）
python mcp-servers/tushare/server.py
```

### 4. 在 TRAE 中添加 MCP Server

**TRAE IDE**：
1. 打开 **设置**（Ctrl+,）
2. 找到 **MCP Server** 选项
3. 点击 **添加 MCP Server**
4. 填写配置：
   - 名称：`tushare`
   - 类型：`stdio`
   - 命令：`python "你的完整路径\trae-financial-services\mcp-servers\tushare\server.py"`
5. 点击 **保存**

**TRAE Work**：
1. 打开 **设置**
2. 找到 **MCP** 选项
3. 点击 **添加 MCP Server**
4. 同样配置为 `stdio` 类型，指向 `server.py`

### 5. 导入 Skill

1. 打开 TRAE IDE → 设置 → 技能与命令
2. 导入 `skills/` 或 `.trae/skills/` 目录下各子目录中的 `SKILL.md` 文件
3. 建议一次性导入整个 `skills/` 目录

### 6. 验证运行

在 TRAE 中创建新对话，发送：

> 请搜索一下贵州茅台的股票代码

如 MCP 工作正常，智能体会返回搜索结果。

---

## 完整的 Skill 清单（56个）

### financial-analysis（核心财务分析，13个）

| 技能 | 命令 | 说明 | 状态 |
|------|------|------|------|
| comps-analysis | `/comps` | 可比公司分析 | 已完成 |
| dcf-model | `/dcf` | DCF 估值模型 | 已完成 |
| lbo-model | `/lbo` | 杠杆收购模型 | 已完成 |
| 3-statement-model | `/3-statement` | 三张表财务模型 | 已完成 |
| audit-xls | `/audit-xls` | Excel 模型审计 | 已完成 |
| xlsx-author | — | 生成 `.xlsx` 文件 | 已完成 |
| pptx-author | — | 生成 `.pptx` 文件 | 已完成 |
| competitive-analysis | `/competitive` | 竞争格局分析 | 已完成 |
| clean-data-xls | `/clean-xls` | Excel 数据清洗 | 已完成 |
| deck-refresh | `/refresh-deck` | 演示文稿更新 | 已完成 |
| ib-check-deck | `/qc-deck` | 投行材料质量检查 | 已完成 |
| skill-creator | — | Skill 自动生成工具 | 已完成 |
| ppt-template-creator | — | PPT 模板创建器 | 已完成 |

### equity-research（股票研究，9个）

| 技能 | 命令 | 说明 | 状态 |
|------|------|------|------|
| earnings-analysis | `/earnings` | 业绩点评 | 已完成 |
| sector-overview | `/sector` | 行业综述 | 已完成 |
| morning-note | `/morning` | 晨会纪要 | 已完成 |
| idea-generation | `/screen` | 股票筛选 | 已完成 |
| initiating-coverage | `/initiate` | 首次覆盖报告 | 已完成 |
| model-update | `/update-model` | 模型更新 | 已完成 |
| earnings-preview | `/preview` | 业绩前瞻 | 已完成 |
| catalyst-calendar | `/catalyst` | 催化剂日历 | 已完成 |
| thesis-tracker | `/track` | 投资论点跟踪 | 已完成 |

### investment-banking（投资银行，9个）

| 技能 | 命令 | 说明 | 状态 |
|------|------|------|------|
| pitch-deck | `/pitch` | Pitch Book 生成 | 已完成 |
| cim-builder | `/cim` | 保密信息备忘录 | 已完成 |
| teaser | `/teaser` | 项目 teaser 文档 | 已完成 |
| buyer-list | `/buyers` | 买家名单构建 | 已完成 |
| merger-model | `/merger` | 并购模型 | 已完成 |
| datapack-builder | `/datapack` | 数据包构建 | 已完成 |
| process-letter | `/process-letter` | 流程信函 | 已完成 |
| strip-profile | `/strip` | 公司简介 strip | 已完成 |
| deal-tracker | `/deal-track` | 交易跟踪 | 已完成 |

### fund-admin（基金运营，7个）

| 技能 | 命令 | 说明 | 状态 |
|------|------|------|------|
| gl-recon | `/gl-recon` | 总账对账 | 已完成 |
| month-end-close | `/month-end` | 月末关账 | 已完成 |
| nav-tieout | `/nav` | NAV 核对 | 已完成 |
| roll-forward | `/rollforward` | 余额滚动 | 已完成 |
| variance-commentary | `/variance` | 差异分析 | 已完成 |
| accrual-schedule | `/accrual` | 应计计算表 | 已完成 |
| break-trace | `/break-trace` | 差异追踪 | 已完成 |

### private-equity（私募股权，10个）

| 技能 | 命令 | 说明 | 状态 |
|------|------|------|------|
| ic-memo | `/ic-memo` | IC 投资备忘录 | 已完成 |
| returns-analysis | `/returns` | IRR/MOIC/TVPI 收益分析 | 已完成 |
| portfolio-monitoring | `/portfolio` | 投资组合监控 | 已完成 |
| deal-screening | `/screen-deals` | 交易筛选漏斗 | 已完成 |
| deal-sourcing | `/sourcing` | 项目搜寻与评级 | 已完成 |
| dd-checklist | `/dd-checklist` | 尽职调查清单 | 已完成 |
| dd-meeting-prep | `/dd-prep` | 尽调会议准备 | 已完成 |
| unit-economics | `/unit-econ` | 单位经济模型 | 已完成 |
| value-creation-plan | `/vcp` | 价值创造规划 | 已完成 |
| ai-readiness | `/ai-ready` | AI 适配评估 | 已完成 |

### wealth-management（财富管理，6个）

| 技能 | 命令 | 说明 | 状态 |
|------|------|------|------|
| client-report | `/client-report` | 客户持仓报告 | 已完成 |
| client-review | `/client-review` | 客户回顾分析 | 已完成 |
| financial-plan | `/financial-plan` | 财务规划 | 已完成 |
| investment-proposal | `/proposal` | 投资建议书 | 已完成 |
| portfolio-rebalance | `/rebalance` | 组合再平衡 | 已完成 |
| tax-loss-harvesting | `/tax-harvest` | 税损收割 | 已完成 |

### operations（运营合规，2个）

| 技能 | 命令 | 说明 | 状态 |
|------|------|------|------|
| kyc-doc-parse | `/kyc-parse` | KYC 文档解析 | 已完成 |
| kyc-rules | `/kyc-rules` | KYC 规则引擎 | 已完成 |

### orchestrator（编排层，1个）

| 技能 | 命令 | 说明 | 状态 |
|------|------|------|------|
| orchestrator | — | 子智能体编排与任务调度 | 已完成 |

---

## 完整的 Agent 清单（10个）

| 智能体 | 触发关键词 | 子代理构成 | 核心技能 | 状态 |
|--------|-----------|-----------|---------|------|
| **pitch-agent** | pitch book、推介材料、路演 | researcher · modeler · deck-writer | sector-overview, comps-analysis, lbo-model, dcf-model, 3-statement-model, pitch-deck, ib-check-deck | 已实现 |
| **model-builder** | 建模型、DCF、LBO、三表 | data-puller · builder · auditor | dcf-model, lbo-model, 3-statement-model, audit-xls, xlsx-author | 已实现 |
| **earnings-reviewer** | 财报、业绩、季报更新 | transcript-reader · model-updater · note-writer | earnings-analysis, model-update, morning-note, earnings-preview | 已实现 |
| **gl-reconciler** | 对账、reconcile、差异 | reader · critic · resolver | gl-recon, break-trace, audit-xls, xlsx-author | 已实现 |
| **market-researcher** | 行业研究、primer、深度报告 | sector-reader · comps-spreader · note-writer | sector-overview, competitive-analysis, comps-analysis, pptx-author | 已实现 |
| **month-end-closer** | 关账、月末、月结 | ledger-reader · rollforward · poster | accrual-schedule, roll-forward, variance-commentary, audit-xls | 已实现 |
| **statement-auditor** | 账单审计、NAV核对、statement | statement-reader · reconciler · flagger | nav-tieout, audit-xls, xlsx-author | 已实现 |
| **valuation-reviewer** | 估值复核、portco、LP报告 | package-reader · valuation-runner · publisher | dcf-model, comps-analysis, xlsx-author | 已实现 |
| **meeting-prep-agent** | 会前准备、briefing、客户会议 | profiler · news-reader · pack-writer | sector-overview, morning-note, pptx-author | 已实现 |
| **kyc-screener** | KYC、开户、AML、合规筛查 | doc-reader · rules-engine · escalator | xlsx-author | 已实现 |

---

## MCP 数据源说明

| 数据源 | 覆盖范围 | 状态 |
|--------|---------|------|
| **Tushare** | A股行情、财务数据（三表）、财务指标、宏观数据、股票搜索 | 已实现 |
| **东方财富新闻** | A股个股新闻、行业新闻、财经头条 | 已实现 |
| **龙虎榜/北向资金** | 龙虎榜详情、北向资金持仓/流向、大宗交易 | 已实现 |
| **港股/美股** | 港股实时行情、美股实时行情、全球主要股指 | 已实现 |
| **Wind** | 机构级全量金融数据（债券、基金、衍生品、宏观） | 预留接口 |

### Tushare MCP 提供的能力

- `search_stock` — 按名称或关键词搜索股票代码
- `stock_basic` — 获取股票基本信息
- `daily_quote` — 获取日线行情数据
- `income_statement` — 获取利润表
- `balance_sheet` — 获取资产负债表
- `cash_flow` — 获取现金流量表
- `financial_indicators` — 获取财务指标（ROE、毛利率、净利率、PE、PB 等）

### 东方财富新闻 MCP 提供的能力

- `get_stock_news` — 获取指定股票最近 N 天新闻
- `get_industry_news` — 按关键词获取行业新闻
- `get_top_news` — 获取财经头条

### 龙虎榜与北向资金 MCP 提供的能力

- `get_longhubang` — 获取龙虎榜数据
- `get_north_money` — 获取北向资金持仓/流向
- `get_big_deals` — 获取大宗交易数据

### 港股/美股 MCP 提供的能力

- `get_hk_quote` — 港股实时行情（支持 00700/0700 等格式自动转换）
- `get_us_quote` — 美股实时行情
- `get_global_index` — 全球主要股指（标普500、纳指、恒生、日经等）

---

## 模型配置建议

> v0.3.0 基于实测数据更新推荐。4 模型 × 3 任务盲测结果：DeepSeek-V4-Pro 27/30（冠军）、GLM-5.2 26/30、Kimi-K2.7-Code 25.33/30、Doubao-Seed-2.1-Pro 21/30。

| 场景 | 推荐模型 | 实测得分 | 理由 |
|------|---------|---------|------|
| **主力模型（通用）** | DeepSeek-V4-Pro | 27/30 | 三项任务均分最高，数据准确性满分，无短板 |
| **快速响应场景** | GLM-5.2 | 26/30 | Task A 仅 1m50s，速度最快，准确度也高 |
| **DCF 建模场景** | Kimi-K2.7-Code | 25.33/30 | Task C（DCF）得分 26/30，建模能力突出 |
| **轻量任务** | GLM-5.2 / Kimi-K2.7-Code | — | 响应速度可接受，成本更低 |
| **复杂推理/估值分析** | DeepSeek-V4-Pro | 27/30 | 分析深度 4.67/5，结论可执行性 4.33/5 |

### TRAE 中的配置方式

1. 打开 TRAE 设置 → 模型配置
2. 设置"默认模型"为 DeepSeek-V3 或 Qwen-Max
3. 为特定 Agent 指定专用模型（在 `agents/*.md` 头部声明）

---

## 开发规范

1. **技能编辑原则**：所有技能在 `skills/<vertical>/` 中编辑，保持单一可信来源；`.trae/skills/` 为同步副本
2. **MCP 开发**：遵循 [MCP 协议规范](https://modelcontextprotocol.io/introduction)，使用 `mcp` Python SDK
3. **文件生成**：Excel/PPT 生成统一通过 Python 脚本实现，确保输出可复现
4. **安全优先**：所有金融分析输出标注为"草稿-待人工审核"
5. **Schema 校验**：子代理输出必须经过 `orchestrator/schemas/` 下的 JSON Schema 校验
6. **版本控制**：Skill 和 Agent 的变更需同步更新对应的 `.md` 和 `.yaml` 文件

---

## 项目里程碑

| 阶段 | 内容 | 状态 |
|------|------|------|
| **阶段 1：项目初始化** | 创建项目骨架、目录结构、基础配置 | 已完成 |
| **阶段 2：Skill 迁移（financial-analysis）** | 完成 11 个核心财务分析 Skill | 已完成 |
| **阶段 3：Skill 迁移（equity-research）** | 完成 9 个股票研究 Skill | 已完成 |
| **阶段 4：Skill 迁移（investment-banking）** | 完成 9 个投资银行 Skill | 已完成 |
| **阶段 5：Skill 迁移（fund-admin）** | 完成 7 个基金运营 Skill | 已完成 |
| **阶段 6：MCP Server 开发** | 实现 Tushare MCP Server（Python stdio） | 已完成 |
| **阶段 7：Agent 定义** | 完成 10 个自定义智能体的系统提示词 | 已完成 |
| **阶段 8：编排层构建** | 实现 orchestrator 配置、子代理、Schema、Python 引擎 | 已完成 |
| **阶段 9：演示与验证** | 完成 demo_comps.py、demo_gl_recon.py 及示例输出 | 已完成 |
| **阶段 10：文档完善** | 完成 README、用户手册、架构文档 | 已完成 |

### v0.2.0 里程碑（2026-06-30）

| 阶段 | 内容 | 状态 |
|------|------|------|
| **Phase 1：Skill 补全** | 补齐 20 个缺失 Skill（PE 10 + WM 6 + 元工具 2 + 运营 2） | 已完成 |
| **Phase 2：编排补全 + 实战** | 10 个 steering-examples + 校验脚本 + 5 个高频 Agent 端到端验证 | 已完成 |
| **Phase 3：MCP 扩展** | 新增 eastmoney-news、flow-data、global-markets 3 个 MCP | 已完成 |
| **Phase 4：剩余 Agent 实战** | 完成剩余 5 个长尾 Agent 端到端验证 | 已完成 |
| **Phase 5：多模型评测** | 建立 6 维度评测框架，发布评测白皮书 v1 | 已完成 |
| **Phase 6：v0.2 发布** | 更新 CHANGELOG、README、ARCHITECTURE，完成版本发布 | 已完成 |

**v0.2.0 核心指标**：
- 56 个 Skill（100% 覆盖原 Anthropic 项目）
- 10 个 Agent（全部通过端到端验证）
- 4 个 MCP Server（Tushare + 东方财富 + 龙虎榜 + 港股美股）
- 30 个子代理 prompt + 30 个 JSON Schema
- 10 个 Agent 实战交付物（Excel/PPT/Markdown）

### v0.3.0 里程碑（2026-07-01）

| 阶段 | 内容 | 状态 |
|------|------|------|
| **Stage A.2** | 4 模型（DeepSeek-V4-Pro / GLM-5.2 / Kimi-K2.7-Code / Doubao-Seed-2.1）× 3 任务实测 | 已完成 |
| **Stage A.3** | 评测白皮书 v2（9 章，12 条详细记录，5 条关键发现） | 已完成 |
| **Stage C.1** | Case Study 7 章标准化模板设计 | 已完成 |
| **Stage C.2** | 10 篇 Agent Case Study 撰写（含 Mermaid DAG + MCP 查询表 + 关键决策） | 已完成 |
| **Stage D.1** | Skill 复用机制设计文档（manifest.yaml + Registry + Bundle + 兼容性矩阵） | 已完成 |
| **Stage E.1** | 公众号文章（HTML，含 ECharts 可视化） | 已完成 |
| **Stage F.1** | GitHub v0.3 Release 准备 | 已完成 |

**v0.3.0 核心指标**：
- 4 模型实测，DeepSeek-V4-Pro 以 27/30 获得冠军
- 10 篇 Case Study，覆盖全部 Agent
- 1 份 Skill 复用机制设计文档（4 个核心机制）
- 1 份 HTML 公众号文章（2 个 ECharts 图表）
- 1 份评测白皮书 v2 + 1 份 HTML 可视化评测报告

---

## 许可证

Apache License 2.0
