# Release v0.3.0 — 评测、Case Study 与 Skill 复用

**发布日期**：2026-07-01
**版本**：v0.3.0
**前序版本**：v0.2.0（2026-06-30）

---

## 概述

v0.3.0 是 TRAE-Financial-Services 的第三个主要版本。本次发布的核心是**验证**和**工程化**——通过 4 模型实测验证 Agent 能力，通过 10 篇 Case Study 标准化 Agent 文档，通过 Skill 复用机制设计解决组件化难题。

---

## 核心更新

### 1. 四模型实测评测

在 TRAE 平台上对 4 个国产大模型进行 3 任务盲测，所有数据来自 Tushare Pro 实时接口：

| 模型 | Task A 财报 | Task B 可比 | Task C DCF | 均分 | 用时 |
|------|-----------|-----------|-----------|------|------|
| **DeepSeek-V4-Pro** | 27 | 27 | 27 | **27.00** | 14m56s |
| GLM-5.2 | 26 | 26 | 26 | 26.00 | 18m07s |
| Kimi-K2.7-Code | 25 | 25 | 26 | 25.33 | 21m40s |
| Doubao-Seed-2.1-Pro | 23 | 20 | 20 | 21.00 | 29m35s |

6 评分维度：数据准确性、分析深度、结论可执行性、工程化产出、响应速度、自我诚实度（等权重，各 5 分，满分 30）。

**产出**：
- `docs/EVALUATION_WHITEPAPER_v2.md` — 9 章白皮书（含 12 条详细记录 + 5 条关键发现）
- `model-eval-v2/` — HTML 可视化报告（雷达图、散点图、热力图）
- `out/eval/{model}/` — 4 模型 × 3 任务的完整输出和评分元数据

### 2. 10 篇 Agent Case Study

为全部 10 个 Agent 编写标准化 Case Study 文档，每篇包含 7 章：

| Agent | 场景 | 关键结论 |
|-------|------|---------|
| pitch-agent | AI 芯片产业链 Pitch | football-field 估值 52-185 元 |
| model-builder | 海光信息 DCF | 内在价值 65.47 元，6 项审计全通过 |
| earnings-reviewer | 茅台 2026Q1 点评 | 业绩符合预期偏乐观 |
| market-researcher | 白酒行业研究 | 茅台 ROE 34.46% 领先 |
| valuation-reviewer | 宁德时代估值复核 | PE 25.14x，评级"观察" |
| meeting-prep-agent | AI 芯片会议准备 | TOP10 客户提问应答策略 |
| month-end-closer | 基金月末关账 | NAV 53,500→54,000 万 |
| gl-reconciler | 总账对账 | 100 笔交易 5 笔差异 |
| statement-auditor | 报表审计 | 发现 10,000 元 NAV 差异 |
| kyc-screener | KYC 筛查 | 风险 3.10 中高风险，条件通过 |

每篇包含：Mermaid DAG 流程图、MCP 查询参数表、子代理编排详情、验证检查项表、2-3 个关键业务决策记录。

**产出**：`docs/case-studies/01-pitch-agent.md` 至 `10-kyc-screener.md` + 模板设计文档

### 3. Skill 复用机制设计

解决 56 个 Skill 的跨 Agent 复用问题，设计 4 层机制：

| 机制 | 文件 | 作用 |
|------|------|------|
| manifest.yaml | 每个 Skill 目录 | SemVer 版本 + 输入输出 + 依赖声明 |
| SKILL_REGISTRY.yaml | skills/ 根目录 | 56 个 Skill 中心化索引 |
| Skill Bundle | skills/bundles/ | 4 个预定义组合（估值三件套等） |
| compatibility.yaml | 高频 Skill 目录 | 版本升级消费者影响追踪 |

**产出**：`docs/SKILL_REUSE_DESIGN.md` — 7 章设计文档

### 4. 公众号文章

HTML 格式公众号文章，深色金融科技主题，含 2 个 ECharts 可视化图表。

**产出**：`trae-financial-article/trae-financial-article.html`

---

## 文件变更清单

### 新增文件

| 路径 | 说明 |
|------|------|
| `docs/EVALUATION_WHITEPAPER_v2.md` | 评测白皮书 v2 |
| `docs/SKILL_REUSE_DESIGN.md` | Skill 复用机制设计文档 |
| `docs/case-studies/CASE_STUDY_TEMPLATE.md` | Case Study 模板设计 |
| `docs/case-studies/case-study-template.md` | 空白模板 |
| `docs/case-studies/01-pitch-agent.md` | pitch-agent Case Study |
| `docs/case-studies/02-model-builder.md` | model-builder Case Study |
| `docs/case-studies/03-earnings-reviewer.md` | earnings-reviewer Case Study |
| `docs/case-studies/04-market-researcher.md` | market-researcher Case Study |
| `docs/case-studies/05-valuation-reviewer.md` | valuation-reviewer Case Study |
| `docs/case-studies/06-meeting-prep-agent.md` | meeting-prep-agent Case Study |
| `docs/case-studies/07-month-end-closer.md` | month-end-closer Case Study |
| `docs/case-studies/08-gl-reconciler.md` | gl-reconciler Case Study |
| `docs/case-studies/09-statement-auditor.md` | statement-auditor Case Study |
| `docs/case-studies/10-kyc-screener.md` | kyc-screener Case Study |
| `docs/RELEASE_NOTES_v0.3.md` | Release Notes（本文件） |
| `model-eval-v2/model-eval-v2.html` | HTML 评测报告 |
| `model-eval-v2/assets/charts.js` | 评测图表 JS |
| `trae-financial-article/trae-financial-article.html` | 公众号文章 |
| `out/eval/deepseek-v4-pro/` | DeepSeek 评测输出 |
| `out/eval/glm-5.2/` | GLM-5.2 评测输出 |
| `out/eval/kimi-k2.7-code/` | Kimi 评测输出 |
| `out/eval/doubao-seed-2.1-pro/` | Doubao 评测输出 |

### 变更文件

| 路径 | 变更内容 |
|------|---------|
| `CHANGELOG.md` | 新增 v0.3.0 变更记录 |
| `README.md` | 版本号更新、模型配置建议更新、v0.3 里程碑 |
| `docs/ARCHITECTURE.md` | 版本更新为 v1.2、新增第 7 章 Skill 复用架构 |

---

## 关键数据

| 指标 | v0.2.0 | v0.3.0 | 增量 |
|------|--------|--------|------|
| Skill 数量 | 56 | 56 | — |
| Agent 数量 | 10 | 10 | — |
| MCP Server | 4 | 4 | — |
| 评测模型数 | 0 | 4 | +4 |
| Case Study 文档 | 0 | 10 | +10 |
| 设计文档 | 5 | 8 | +3 |
| HTML 可视化 | 0 | 2 | +2 |

---

## 升级指南

v0.3.0 为纯文档和评测增量版本，不涉及代码变更，无需迁移。直接拉取最新代码即可获取全部新增文档。

如果需要复现评测：
1. 在 TRAE 中配置目标模型（推荐 DeepSeek-V4-Pro）
2. 确认 Tushare MCP Server 正常运行
3. 按白皮书第 9 章的复现指南执行 3 道标准任务

---

*TRAE-Financial-Services v0.3.0 | 2026-07-01*
