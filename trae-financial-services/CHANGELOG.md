# Changelog

> 所有 notable 变更均记录于此。格式遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)。

---

## [v0.3.0] - 2026-07-01

### 新增（Added）

#### 多模型评测 v2（4 模型 × 3 任务实测）
- **DeepSeek-V4-Pro** — 盲测均分 27/30（冠军），数据准确性满分
- **GLM-5.2** — 盲测均分 26/30，响应速度最快（Task A 仅 1m50s）
- **Kimi-K2.7-Code** — 盲测均分 25.33/30，DCF 建模任务表现突出
- **Doubao-Seed-2.1-Pro** — 盲测均分 21/30
- 评测数据目录：`out/eval/{model}/task_{a,b,c}/output.md` + `metadata.json`
- HTML 可视化报告：`model-eval-v2/` 目录（雷达图、散点图、热力图、柱状图）
- `docs/EVALUATION_WHITEPAPER_v2.md` — 评测白皮书 v2（9 章，含 12 条详细记录 + 5 条关键发现）

#### 10 个 Agent Case Study 文档
- `docs/case-studies/CASE_STUDY_TEMPLATE.md` — 7 章标准化模板设计文档
- `docs/case-studies/case-study-template.md` — 空白模板
- 10 篇完整 Case Study：
  - `01-pitch-agent.md` — AI 芯片产业链 Pitch Book（football-field 估值 52-185 元）
  - `02-model-builder.md` — 海光信息 DCF 模型（内在价值 65.47 元，6 项审计全通过）
  - `03-earnings-reviewer.md` — 贵州茅台 2026Q1 财报点评
  - `04-market-researcher.md` — 白酒行业深度研究（5 家可比公司）
  - `05-valuation-reviewer.md` — 宁德时代估值复核（PE 25.14x，NAV 1.0785 元）
  - `06-meeting-prep-agent.md` — AI 芯片会议准备（TOP10 客户提问应答）
  - `07-month-end-closer.md` — 基金月末关账（NAV 53,500→54,000 万）
  - `08-gl-reconciler.md` — 总账对账（100 笔交易 5 笔差异，5.0%）
  - `09-statement-auditor.md` — 报表审计（发现 10,000 元 NAV 差异）
  - `10-kyc-screener.md` — KYC 筛查（风险评分 3.10 中高风险，条件通过）

#### Skill 复用机制设计
- `docs/SKILL_REUSE_DESIGN.md` — 7 章设计文档，含 4 个核心机制：
  - `manifest.yaml` — Skill 结构化清单（SemVer 版本管理）
  - `SKILL_REGISTRY.yaml` — 中心化索引（56 个 Skill 汇总）
  - Skill Bundle — 4 个预定义组合（估值三件套、Excel 输出套件等）
  - 兼容性矩阵 — 版本升级影响追踪

#### 公众号文章
- `trae-financial-article/` — HTML 格式公众号文章（深色金融科技主题）
- 含 2 个 ECharts 图表（六维度雷达图、速度-质量散点图）
- 7 章内容：缘起、十个 Agent、编排引擎、四模型实测、实战案例、Skill 体系、展望

### 变更（Changed）

- README.md 更新为 v0.3 版本，新增模型评测结果和推荐配置
- ARCHITECTURE.md 更新为 v1.2 版本，新增 Skill 复用架构层
- 模型配置建议更新为基于实测数据的推荐（DeepSeek-V4-Pro 为主力）
- 评测白皮书从 v1 升级为 v2，修正 4 个诚信记录问题

### 文档（Documentation）

- 新增 `docs/EVALUATION_WHITEPAPER_v2.md` — 评测白皮书 v2（替代 v1）
- 新增 `docs/SKILL_REUSE_DESIGN.md` — Skill 复用机制设计文档
- 新增 `docs/case-studies/` 目录 — 10 篇 Agent Case Study + 模板
- 新增 `trae-financial-article/` — 公众号文章 HTML

---

## [v0.2.0] - 2026-06-30

### 新增（Added）

#### Skill 层补全（20 个新 Skill）
- **private-equity（私募股权）**：10 个全新 Skill
  - `ic-memo` — IC 投资备忘录模板
  - `returns-analysis` — IRR/MOIC/TVPI 收益分析
  - `portfolio-monitoring` — 投资组合监控
  - `deal-screening` — 交易筛选漏斗
  - `deal-sourcing` — 项目搜寻与评级
  - `dd-checklist` — 尽职调查清单
  - `dd-meeting-prep` — 尽调会议准备
  - `unit-economics` — 单位经济模型
  - `value-creation-plan` — 价值创造规划
  - `ai-readiness` — AI 适配评估
- **wealth-management（财富管理）**：6 个全新 Skill
  - `client-report` — 客户持仓报告
  - `client-review` — 客户回顾分析
  - `financial-plan` — 财务规划
  - `investment-proposal` — 投资建议书
  - `portfolio-rebalance` — 组合再平衡
  - `tax-loss-harvesting` — 税损收割
- **operations（运营合规）**：2 个全新 Skill
  - `kyc-doc-parse` — KYC 文档解析
  - `kyc-rules` — KYC 规则引擎
- **financial-analysis（元工具）**：2 个全新 Skill
  - `skill-creator` — Skill 自动生成工具
  - `ppt-template-creator` — PPT 模板创建器

#### MCP 数据源扩展（3 个新 MCP Server）
- `eastmoney-news` — 东方财富新闻 MCP（个股新闻、行业新闻、财经头条）
- `flow-data` — 龙虎榜与北向资金 MCP（龙虎榜、北向资金、大宗交易）
- `global-markets` — 港股/美股 MCP（港股行情、美股行情、全球股指）

#### 编排层增强
- 10 个 Agent 的 `steering-examples.json` 标准触发事件格式
- `scripts/validate_output.py` — 子代理输出 JSON Schema 校验脚本
- `scripts/check_manifest.py` — 项目完整性校验脚本（109 项检查全部通过）

#### 多模型评测体系
- `docs/MODEL_EVALUATION_FRAMEWORK.md` — 6 维度 × 5 分制评测框架
- `scripts/evaluation/run_evaluation.py` — 评测辅助脚本
- `scripts/evaluation/evaluation_template.xlsx` — 评分记录模板
- `docs/EVALUATION_WHITEPAPER_v1.md` — 《国产大模型金融场景评测白皮书 v1》

#### 10 个 Agent 端到端实战验证
全部 10 个 Agent 完成真实场景验证，产出专业级交付物：

| Agent | 场景 | 交付物 |
|-------|------|--------|
| earnings-reviewer | 贵州茅台 2026 Q1 财报点评 | Excel 财报点评 |
| market-researcher | 白酒行业深度研究 | Excel 行业研究报告 |
| model-builder | 海光信息 DCF 估值 | Excel DCF 模型 |
| valuation-reviewer | 宁德时代估值复核 | Excel 估值工作簿 + 复核报告 |
| meeting-prep-agent | AI 芯片产业链会前准备 | PPT 会议资料 + 演讲备注 |
| gl-reconciler | 总账对账（含差异） | 对账差异分析 + 修正方案 |
| month-end-closer | 月末关账流程 | 关账清单 + 应计明细表 |
| statement-auditor | NAV 核对 | NAV 核对报告 + 问题清单 |
| kyc-screener | KYC 合规筛查 | 合规风险评分 + Escalation 清单 |
| pitch-agent | AI 芯片产业链 Pitch | PPT Pitch Book + 估值工作簿 |

### 变更（Changed）

- Skill 总数从 37 个扩展到 **56 个**（覆盖 6 大垂直领域）
- MCP Server 从 1 个扩展到 **4 个**
- README.md 更新为 v0.2 版本，补充完整目录结构和模型配置建议
- docs/ 文档体系完善：USER_GUIDE.md、ARCHITECTURE.md、MODEL_EVALUATION_FRAMEWORK.md

### 文档（Documentation）

- 新增 `docs/MODEL_EVALUATION_FRAMEWORK.md` — 多模型评测框架设计
- 新增 `docs/EVALUATION_WHITEPAPER_v1.md` — 评测白皮书
- 更新 `docs/ARCHITECTURE.md` — 补充 MCP 扩展和评测架构
- 更新 `docs/USER_GUIDE.md` — 补充 v0.2 新功能说明
- 新增 `docs/COMPLETION_PLAN_v2.md` — 补全与验证总计划

---

## [v0.1.0] - 2026-06-20

### 新增（Added）

#### 项目骨架
- 完整目录结构（skills/、agents/、mcp-servers/、orchestrator/、scripts/、docs/）
- `.env.example` 环境变量模板
- `requirements.txt` Python 依赖清单

#### Skill 层（37 个）
- **financial-analysis（11 个）**：comps-analysis、dcf-model、lbo-model、3-statement-model、audit-xls、xlsx-author、pptx-author、competitive-analysis、clean-data-xls、deck-refresh、ib-check-deck
- **equity-research（9 个）**：earnings-analysis、sector-overview、morning-note、idea-generation、initiating-coverage、model-update、earnings-preview、catalyst-calendar、thesis-tracker
- **investment-banking（9 个）**：pitch-deck、cim-builder、teaser、buyer-list、merger-model、datapack-builder、process-letter、strip-profile、deal-tracker
- **fund-admin（7 个）**：gl-recon、month-end-close、nav-tieout、roll-forward、variance-commentary、accrual-schedule、break-trace
- **orchestrator（1 个）**：orchestrator

#### Agent 层（10 个）
pitch-agent、model-builder、earnings-reviewer、gl-reconciler、market-researcher、month-end-closer、statement-auditor、valuation-reviewer、meeting-prep-agent、kyc-screener

#### MCP 层
- `mcp-servers/tushare/server.py` — Tushare 金融数据 MCP Server（Python stdio）
- 支持工具：search_stock、stock_basic、daily_quote、income_statement、balance_sheet、cash_flow、financial_indicators

#### 编排层
- `orchestrator/configs/*.yaml` — 10 个 Agent 编排配置
- `orchestrator/subagents/*/*.md` — 30 个子代理 prompt 文件
- `orchestrator/schemas/*/*.json` — 30 个 JSON Schema 校验文件
- `scripts/orchestrator.py` — Python 编排引擎（DAG 构建、拓扑排序、并行执行、Handoff、重试）

#### 演示脚本
- `scripts/demo_comps.py` — 可比分析演示
- `scripts/demo_gl_recon.py` — 对账演示

#### 文档
- `README.md` — 项目概览、快速开始、Skill/Agent 清单
- `docs/USER_GUIDE.md` — 用户使用手册
- `docs/ARCHITECTURE.md` — 系统架构设计文档
- `docs/mcp-setup.md` — MCP 配置指南

---

## 版本说明

| 版本 | 日期 | 核心主题 |
|------|------|---------|
| v0.3.0 | 2026-07-01 | 4 模型实测 + 10 篇 Case Study + Skill 复用机制 + 公众号文章 |
| v0.2.0 | 2026-06-30 | 功能补全 + 多模型评测 + 实战验证 |
| v0.1.0 | 2026-06-20 | 项目初始化 + 核心框架搭建 |

---

*遵循 Semantic Versioning 规范：MAJOR.MINOR.PATCH*
