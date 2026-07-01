---
title: TRAE-Financial-Services 补全与验证计划 v2.0
created: 2026-06-30
based_on: Claude 评审文档 + 原始项目逐文件差距分析
goal: 从"框架完整"提升到"真实业务可用"
duration: 6 周（每周约 8-15 小时投入）
---

# TRAE-Financial-Services 补全与验证计划 v2.0

> 基于 Claude 对项目的评审意见，以及与原始 Anthropic CFS 项目的逐文件对比分析，制定本计划。
> 聚焦 3 个目标：**Skill 层补齐到 100%、10 个 Agent 全部端到端验证、MCP 数据源扩展覆盖**。

---

## 一、CFS 功能补全差距清单

### 1.1 Skill 层缺失（20 个 Skill）

| 垂直领域 | 缺失数量 | 缺失 Skill 列表 |
|---------|---------|----------------|
| private-equity | 10 | ic-memo, returns-analysis, portfolio-monitoring, deal-screening, deal-sourcing, dd-checklist, dd-meeting-prep, unit-economics, value-creation-plan, ai-readiness |
| wealth-management | 6 | client-report, client-review, financial-plan, investment-proposal, portfolio-rebalance, tax-loss-harvesting |
| financial-analysis | 2 | skill-creator, ppt-template-creator |
| operations | 2 | kyc-doc-parse, kyc-rules（需从 Agent 中提取为独立 Skill） |

### 1.2 编排层缺失

| 缺失项 | 数量 | 说明 |
|--------|------|------|
| steering-examples.json | 10 | 每个 Agent 的标准触发事件格式 |
| 校验脚本 | 3 | validate.py, check.py, sync-agent-skills.py |

### 1.3 MCP 数据源缺失

| 缺失维度 | 严重度 | 对应 Agent |
|---------|--------|-----------|
| 新闻/事件面 | 高 | earnings-reviewer, morning-note, catalyst-calendar |
| 资金流向 | 高 | idea-generation, competitive-analysis |
| 港股/美股 | 中 | valuation-reviewer |

### 1.4 Partner 插件（远期）

- LSEG plugin（8 Skill + 7 Command）
- S&P Global plugin（3 Skill）

---

## 二、6 周分阶段计划

### Phase 1：Skill 补全（Week 1）

**Day 1-2：私募股权 (private-equity) — 10 个 Skill**

| 序号 | Skill | 关键能力 | 数据源 |
|------|-------|---------|--------|
| 1 | ic-memo | IC 备忘录模板 | 本地模板 |
| 2 | returns-analysis | IRR/MOIC/TVPI | Tushare + 本地 |
| 3 | portfolio-monitoring | 组合监控 | Tushare |
| 4 | deal-screening | 交易筛选漏斗 | Tushare industry/concept |
| 5 | deal-sourcing | 项目搜寻与评级 | Tushare + 新闻 |
| 6 | dd-checklist | 尽调清单 | 本地模板 |
| 7 | dd-meeting-prep | 尽调会议准备 | 本地模板 |
| 8 | unit-economics | 单位经济模型 | 本地计算 |
| 9 | value-creation-plan | 价值创造规划 | 本地模板 |
| 10 | ai-readiness | AI 适配评估 | 本地模板 |

**Day 3：财富管理 (wealth-management) — 6 个 Skill**

| 序号 | Skill | 关键能力 | 数据源 |
|------|-------|---------|--------|
| 1 | client-report | 客户持仓报告 | Tushare |
| 2 | client-review | 客户回顾分析 | Tushare |
| 3 | financial-plan | 财务规划 | 本地 |
| 4 | investment-proposal | 投资建议书 | Tushare |
| 5 | portfolio-rebalance | 组合再平衡 | Tushare |
| 6 | tax-loss-harvesting | 税损收割 | Tushare |

**Day 4：元工具 + KYC 独立 Skill**

- skill-creator, ppt-template-creator
- kyc-doc-parse, kyc-rules（独立化）

**验收**：Skill 36 → 56，覆盖全部垂直领域

---

### Phase 2：编排补全 + 5 Agent 端到端（Week 2）

**Day 1：Steering Examples**
- 10 个 Agent 各创建 steering-examples.json
- 更新 YAML 配置触发关键词

**Day 2：校验脚本**
- 移植 validate.py → scripts/validate_output.py
- 移植 check.py → scripts/check_manifest.py

**Day 3-5：5 个高频 Agent 实战**

| # | Agent | 场景 | 标的 | 验收 |
|---|-------|------|------|------|
| 1 | earnings-reviewer | Q1 财报点评 | 贵州茅台 | 3 文件齐全，数据 >=95% |
| 2 | market-researcher | 行业深度研究 | 白酒 5 家 | Comps 双维度，PPT>=8 页 |
| 3 | model-builder | DCF 估值 | 海光信息 | 5 sheet，公式驱动 |
| 4 | valuation-reviewer | 估值复核 | 宁德时代 | DCF+Comps 双方法 |
| 5 | meeting-prep-agent | 会前简报 | AI 芯片 | 5-8 页 PPT，TOP10 提问 |

---

### Phase 3：MCP 扩展（Week 3）

| 新 MCP | 工具数 | 数据源 | 优先级 |
|--------|-------|--------|--------|
| eastmoney-news | 3 | akshare stock_news_em | P1 |
| flow-data | 3 | akshare stock_lhb_detail_em | P1 |
| global-markets | 3 | akshare + yfinance | P2 |

---

### Phase 4：剩余 5 Agent 实战（Week 4）

| # | Agent | 场景 | 验收 |
|---|-------|------|------|
| 6 | gl-reconciler | GL 对账（含 5 笔差异） | 全检出，修正方案合理 |
| 7 | month-end-closer | 月末关账 | 4 步全跑通 |
| 8 | statement-auditor | NAV 核对 | 勾稽+Flag 标记 |
| 9 | kyc-screener | KYC 筛查（模拟 PE） | 风险评分合理 |
| 10 | pitch-agent | AI 芯片 Pitch Book | >=10 页 PPT |

---

### Phase 5：多模型评测（Week 5）

- 4 模型 x 3 任务 = 12 次评测运行
- 6 维度评分（数据准确性/分析深度/结论可执行性/工程化产出/响应速度/自我诚实度）
- 输出《国产大模型金融场景评测白皮书 v1》

---

### Phase 6：发布（Week 6）

- 更新全部文档
- GitHub v0.2 release
- 公众号文章

---

## 三、优先级

| 阶段 | 优先级 | 耗时 |
|------|--------|------|
| Phase 1-2 | P0 必做 | 20-24h |
| Phase 3-4 | P1 强烈推荐 | 22-27h |
| Phase 5-6 | P2 可选 | 16-18h |

**时间有限时**：优先完成 Phase 1 + Phase 2（2 周），即可达到"真实业务可用"。

---

## 四、风险与应对

| 风险 | 应对 |
|------|------|
| 某个 Agent 实战失败 | 简化任务，分步执行 |
| Tushare 数据缺失 | fallback 到 akshare |
| akshare 接口不稳定 | 加 TTL 缓存 + 重试机制 |
| 时间不足 | 优先 P0（Phase 1-2） |

---

*基于 Claude 评审 + 逐文件对比分析 | 2026-06-30*
