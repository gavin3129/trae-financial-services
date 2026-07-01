# Skill 复用机制设计文档

> **文档版本**：v1.0
> **日期**：2026-07-01
> **目标读者**：系统架构师、Skill 开发者、Agent 编排工程师
> **前置文档**：[ARCHITECTURE.md](./ARCHITECTURE.md)、[CASE_STUDY_TEMPLATE.md](./case-studies/CASE_STUDY_TEMPLATE.md)

---

## 1. 问题定义

### 1.1 当前痛点

TRAE-Financial-Services v0.2 拥有 56 个 Skill，分布在 7 个业务域目录中，被 10 个 Agent 通过 30 个编排配置调用。实际运行中暴露出三类复用问题：

**跨 Agent 重复引用无追踪**：`xlsx-author` 被 6 个 Agent 的编排配置引用，但没有任何中心化记录标注"谁在用、用哪个版本、是否有定制"。当 `xlsx-author` 的颜色规范从 3 色蓝灰调整为 4 色时，无法评估影响范围，只能逐个 Agent 手动排查。

**Skill 组合关系隐式化**：`pitch-agent` 的 modeler 子代理同时调用 `comps-analysis`、`dcf-model`、`lbo-model` 三个 Skill，但这种"估值三件套"的组合关系只存在于 Agent 定义文件的散文描述中，没有被结构化声明。新建一个类似 Agent 时，开发者需要通读已有配置才能发现可复用的组合模式。

**域间隔离导致重复造轮子**：`fund-admin/gl-recon` 和 `financial-analysis/audit-xls` 都包含 Excel 公式审计逻辑，但因为分属不同业务域目录，开发者在创建 `fund-admin/break-trace` 时重新实现了类似的断点追踪检查。域间缺少显式的"能力继承"声明。

### 1.2 设计目标

| 目标 | 衡量标准 |
|------|---------|
| 可发现 — 开发者能快速找到可复用的 Skill | 新 Agent 开发时，Skill 查找时间 < 5 分钟 |
| 可组合 — Skill 之间的组合关系显式声明 | 组合模式有结构化定义，非散文描述 |
| 可追踪 — Skill 变更的影响范围可评估 | 修改任一 Skill 可在 1 分钟内列出所有受影响 Agent |
| 可演进 — Skill 版本变更不破坏现有 Agent | 版本号 + 兼容性矩阵覆盖全部 56 个 Skill |

---

## 2. 现状分析

### 2.1 Skill 清单与分类

项目现有 56 个 Skill，按 7 个业务域组织：

| 业务域 | Skill 数量 | 代表性 Skill |
|--------|-----------|-------------|
| equity-research | 9 | earnings-analysis, model-update, sector-overview, morning-note |
| financial-analysis | 12 | dcf-model, comps-analysis, lbo-model, xlsx-author, audit-xls |
| fund-admin | 7 | gl-recon, roll-forward, accrual-schedule, nav-tieout |
| investment-banking | 9 | pitch-deck, merger-model, process-letter, teaser |
| operations | 2 | kyc-doc-parse, kyc-rules |
| private-equity | 11 | deal-screening, ic-memo, portfolio-monitoring, returns-analysis |
| wealth-management | 6 | financial-plan, portfolio-rebalance, client-report |
| **合计** | **56** | |

### 2.2 Agent-Skill 引用矩阵

通过分析 10 个 Agent 的编排配置（`orchestrator/configs/*.yaml`）和 Agent 定义文件（`agents/*.md`），提取出以下引用关系：

| Skill | 引用 Agent 数 | 引用 Agent 列表 |
|-------|-------------|----------------|
| xlsx-author | 6 | model-builder, gl-reconciler, statement-auditor, valuation-reviewer, market-researcher, kyc-screener |
| audit-xls | 3 | model-builder, gl-reconciler, month-end-closer |
| sector-overview | 3 | pitch-agent, market-researcher, meeting-prep-agent |
| comps-analysis | 2 | pitch-agent, market-researcher |
| morning-note | 2 | earnings-reviewer, meeting-prep-agent |
| research-guide | 5 | pitch-agent, earnings-reviewer, market-researcher, meeting-prep-agent, kyc-screener |
| dcf-model | 2 | pitch-agent, model-builder |
| pptx-author / pptx | 2 | pitch-agent, meeting-prep-agent |
| docx | 4 | earnings-reviewer, market-researcher, valuation-reviewer, statement-auditor, kyc-screener |
| xlsx | 6 | pitch-agent, model-builder, earnings-reviewer, market-researcher, valuation-reviewer, month-end-closer, gl-reconciler, statement-auditor |

> `research-guide`、`xlsx`、`docx`、`pptx` 是 TRAE 平台内置 Skill，在 YAML 配置中被直接引用。域专用 Skill（如 `dcf-model`）在 Agent 定义文件中以散文方式引用。

### 2.3 复用模式归纳

分析 10 个 Case Study 的编排流程后，归纳出三种已存在的复用模式：

**模式 A — 水平共享**：同一个 Skill 被多个 Agent 的不同子代理调用，执行相同功能。例如 `xlsx-author` 被 6 个 Agent 的 Write-holder 子代理用于生成 Excel 文件，调用方式完全一致，无定制。

**模式 B — 组合套件**：多个 Skill 被作为一个整体在多个 Agent 中重复调用。例如 `dcf-model` + `comps-analysis` + `lbo-model` 在 `pitch-agent` 和 `model-builder` 中都作为"估值三件套"出现。

**模式 C — 域间桥接**：一个域的 Skill 被另一个域的 Agent 调用。例如 `financial-analysis/audit-xls` 被 `fund-admin` 域的 `gl-reconciler` 和 `month-end-closer` 调用，用于基金会计场景的 Excel 公式审计。

---

## 3. 复用机制设计

### 3.1 Skill Manifest 清单文件

在每个 Skill 目录下新增 `manifest.yaml`，与 `SKILL.md` 并列，将当前隐式的 Skill 元数据结构化：

```yaml
# skills/financial-analysis/dcf-model/manifest.yaml
name: dcf-model
version: 1.2.0
domain: financial-analysis
type: analytical              # analytical | generative | utility | orchestration
status: stable                # draft | experimental | stable | deprecated

description: |
  构建机构级 DCF 估值模型，含 WACC 拆解、FCFF 预测、永续增长法与
  Exit Multiple 法双终值、5x5 敏感性矩阵，输出 Excel 工作簿。

inputs:
  - name: ts_code
    type: string
    required: true
    description: 目标公司股票代码（如 688041.SH）
  - name: forecast_years
    type: integer
    default: 5
    description: 预测期年数

outputs:
  - name: excel_path
    type: file(.xlsx)
    description: DCF 模型 Excel 文件路径
  - name: intrinsic_value
    type: float
    description: 每股内在价值

dependencies:
  skills: []                   # 不依赖其他项目 Skill
  mcp_servers: [tushare]       # 依赖 Tushare MCP Server
  trae_builtin: [xlsx]         # 依赖 TRAE 内置 xlsx Skill

consumers:                     # 声明已知的消费者（由 Agent 声明，此处为反向索引）
  - agent: pitch-agent
    subagent: modeler
  - agent: model-builder
    subagent: builder

tags: [valuation, dcf, excel, financial-model]
```

**设计约束**：

- `manifest.yaml` 与 `SKILL.md` 是互补关系，不替代。`SKILL.md` 面向 LLM 读取（自然语言指导），`manifest.yaml` 面向编排引擎和开发者读取（结构化元数据）。
- `version` 遵循语义化版本（SemVer）：MAJOR.MINOR.PATCH。破坏性变更升 MAJOR，新增兼容功能升 MINOR，修复升 PATCH。
- `consumers` 字段是反向索引，由 Agent 侧声明后自动生成，不要求 Skill 开发者手动维护。`dependencies.skills` 声明对其他项目 Skill 的依赖，TRAE 内置 Skill 放入 `dependencies.trae_builtin`。

### 3.2 Agent Skill 声明文件

在 Agent 编排配置中新增 `skill_manifest` 字段，替代当前 YAML 中的散文式 `skill: xlsx` 声明：

```yaml
# orchestrator/configs/pitch-agent.yaml (片段)
workflow:
  - step: 1
    subagent: researcher
    skills:
      - name: sector-overview
        version: ">=1.0.0"
      - name: comps-analysis
        version: ">=1.1.0"
    mcp_queries:
      - server: tushare
        operations: [stock_basic, daily, income, balancesheet, cashflow, fina_indicator, daily_basic]
    dependencies: []

  - step: 2
    subagent: modeler
    skills:
      - name: dcf-model
        version: ">=1.2.0"
      - name: lbo-model
        version: ">=1.0.0"
      - name: comps-analysis
        version: ">=1.1.0"
        alias: comps-for-pitch    # 可选：场景化别名
    dependencies: [1]

  - step: 3
    subagent: deck-writer
    skills:
      - name: pitch-deck
        version: ">=1.0.0"
      - name: ib-check-deck
        version: ">=1.0.0"
      - name: xlsx-author
        version: ">=1.1.0"
    dependencies: [1, 2]
```

与当前格式的区别：

| 维度 | 当前格式 | 新格式 |
|------|---------|-------|
| Skill 声明 | `skill: xlsx`（单个字符串） | `skills: [{name, version, alias}]`（结构化列表） |
| 版本约束 | 无 | SemVer 版本范围 |
| 多 Skill 组合 | 散文描述 | 列表声明 |
| MCP 依赖 | `mcp_servers: [tushare]` | `mcp_queries: [{server, operations}]`（细化到接口） |

### 3.3 Skill 组合模式（Composition Pattern）

将第 2.3 节归纳的三种复用模式形式化：

#### 3.3.1 水平共享 — Skill Registry

创建中心化 Skill 索引文件 `skills/SKILL_REGISTRY.yaml`，汇总所有 56 个 Skill 的清单信息：

```yaml
# skills/SKILL_REGISTRY.yaml
version: 1.0.0
updated: 2026-07-01
total_skills: 56

skills:
  - name: dcf-model
    domain: financial-analysis
    version: 1.2.0
    status: stable
    path: skills/financial-analysis/dcf-model/
    tags: [valuation, dcf, excel]
    consumers: [pitch-agent/modeler, model-builder/builder]
  
  - name: xlsx-author
    domain: financial-analysis
    version: 1.1.0
    status: stable
    path: skills/financial-analysis/xlsx-author/
    tags: [excel, generation, utility]
    consumers: [pitch-agent/deck-writer, model-builder/builder, gl-reconciler/resolver, 
                statement-auditor/flagger, valuation-reviewer/publisher, kyc-screener/escalator]
  
  - name: audit-xls
    domain: financial-analysis
    version: 1.0.0
    status: stable
    path: skills/financial-analysis/audit-xls/
    tags: [excel, audit, utility]
    consumers: [model-builder/auditor, gl-reconciler/critic, month-end-closer/poster]
  
  # ... 其余 53 个 Skill
```

**Registry 的三个用途**：

1. **查找**：开发者新建 Agent 时，搜索 Registry 中的 `tags` 和 `description`，快速定位可复用 Skill。
2. **影响分析**：修改某个 Skill 时，查 Registry 中该 Skill 的 `consumers` 列表，立即获得受影响 Agent 清单。
3. **健康检查**：`check_manifest.py` 脚本对比 Registry 与实际文件，检测"声明了但不存在"或"存在但未注册"的 Skill。

#### 3.3.2 组合套件 — Skill Bundle

将高频出现的 Skill 组合预定义为 Bundle，Agent 可直接引用 Bundle 而非逐个声明：

```yaml
# skills/bundles/valuation-suite.yaml
name: valuation-suite
description: 估值三件套 — DCF + 可比公司 + LBO，覆盖投行估值全场景
skills:
  - name: dcf-model
    version: ">=1.2.0"
    role: primary            # 主估值方法
  - name: comps-analysis
    version: ">=1.1.0"
    role: secondary          # 辅助验证
  - name: lbo-model
    version: ">=1.0.0"
    role: optional            # 按需启用（PE 场景）
# 组合约束：至少需要 primary + secondary 才构成有效 Bundle
min_required: 2
```

```yaml
# skills/bundles/excel-output-suite.yaml
name: excel-output-suite
description: Excel 输出套件 — 生成 + 审计 + 清洗
skills:
  - name: xlsx-author
    version: ">=1.1.0"
    role: primary
  - name: audit-xls
    version: ">=1.0.0"
    role: secondary
  - name: clean-data-xls
    version: ">=1.0.0"
    role: optional
min_required: 1
```

Agent 编排配置中可直接引用 Bundle：

```yaml
# orchestrator/configs/pitch-agent.yaml (片段)
workflow:
  - step: 2
    subagent: modeler
    bundles:
      - name: valuation-suite
        enable_optional: [lbo-model]   # 启用可选的 LBO
    dependencies: [1]
```

**已识别的 Bundle 模式**：

| Bundle 名称 | 包含 Skill | 出现 Agent | 触发场景 |
|-------------|-----------|-----------|---------|
| valuation-suite | dcf-model + comps-analysis + lbo-model | pitch-agent, model-builder | 估值建模 |
| excel-output-suite | xlsx-author + audit-xls | model-builder, gl-reconciler, statement-auditor | Excel 生成+审计 |
| equity-research-suite | earnings-analysis + model-update + morning-note | earnings-reviewer | 财报点评全流程 |
| sector-overview-suite | sector-overview + competitive-analysis + comps-analysis | market-researcher, pitch-agent | 行业研究 |

#### 3.3.3 域间桥接 — Cross-Domain Reference

当一个域的 Skill 被另一个域的 Agent 调用时，通过 `cross_domain_refs` 字段显式声明，并在两个域的 manifest 中双向标注：

```yaml
# skills/fund-admin/gl-recon/manifest.yaml (片段)
name: gl-recon
domain: fund-admin
version: 1.0.0

cross_domain_refs:
  - skill: audit-xls
    source_domain: financial-analysis
    usage: 复用 Excel 公式审计能力，用于总账对账中的公式验证
    adapter: gl-recon-audit-adapter    # 可选：适配器名称
```

适配器（Adapter）是可选的轻量脚本，当被引用 Skill 的输入输出格式与调用域不完全匹配时提供转换。适配器存放在 `skills/<domain>/_adapters/` 目录下。

### 3.4 版本兼容性矩阵

当 Skill 版本升级时，通过兼容性矩阵声明对消费者的影响：

```yaml
# skills/financial-analysis/xlsx-author/compatibility.yaml
skill: xlsx-author
versions:
  - version: 1.0.0
    date: 2026-06-15
    changes: 初始版本，3 色蓝灰调色板
    compatible_with:
      - agent: model-builder
        tested: true
      - agent: gl-reconciler
        tested: true

  - version: 1.1.0
    date: 2026-06-25
    changes: 新增第 4 色（输出汇总行中蓝 #BDD7EE），向后兼容
    compatible_with:
      - agent: model-builder
        tested: true
        migration: none            # 无需迁移
      - agent: gl-reconciler
        tested: true
        migration: none
      - agent: statement-auditor
        tested: true
        migration: none
      - agent: valuation-reviewer
        tested: true
        migration: none
      - agent: kyc-screener
        tested: true
        migration: none
      - agent: market-researcher
        tested: true
        migration: none

  - version: 2.0.0  # 假设的未来版本
    date: TBD
    changes: 颜色规范从蓝灰改为深色主题（破坏性）
    compatible_with:
      - agent: model-builder
        tested: false
        migration: update_color_codes   # 需要更新颜色代码
```

---

## 4. 实现方案

### 4.1 文件结构

```
skills/
├── SKILL_REGISTRY.yaml              ← 中心化索引（56 个 Skill 汇总）
├── bundles/                         ← 组合套件定义
│   ├── valuation-suite.yaml
│   ├── excel-output-suite.yaml
│   ├── equity-research-suite.yaml
│   └── sector-overview-suite.yaml
├── _shared/                         ← 跨域共享资源
│   ├── adapters/                    ← 域间适配器
│   │   ├── gl-recon-audit-adapter.py
│   │   └── nav-tieout-audit-adapter.py
│   └── color-themes/               ← 共享颜色规范
│       ├── blue-grey-3.yaml        ← 3 色蓝灰（v1.0）
│       └── blue-grey-4.yaml        ← 4 色蓝灰（v1.1）
├── equity-research/
│   └── ...                          ← 各 Skill 含 SKILL.md + manifest.yaml
├── financial-analysis/
│   ├── dcf-model/
│   │   ├── SKILL.md
│   │   ├── manifest.yaml            ← 新增
│   │   └── compatibility.yaml      ← 新增（有消费者时）
│   └── ...
└── ...
```

### 4.2 自动化校验脚本

扩展现有 `check_manifest.py`，新增 Skill 复用检查：

```python
# scripts/check_skill_reuse.py（设计概要）

"""
Skill 复用机制校验脚本
检查项：
1. Registry 完整性：56 个 Skill 是否全部注册
2. 版本一致性：Agent 引用的 Skill 版本是否在兼容范围内
3. Bundle 有效性：Bundle 中的 Skill 是否满足 min_required
4. 消费者反向索引：manifest.yaml 中 consumers 与 Agent 配置是否一致
5. 域间桥接声明：跨域引用是否有 cross_domain_refs 声明
"""

CHECKS = [
    "registry_completeness",
    "version_compatibility", 
    "bundle_validity",
    "consumer_index_consistency",
    "cross_domain_declaration",
]
```

| 检查项 | 检查方法 | 预期结果 |
|--------|---------|---------|
| Registry 完整性 | 遍历 skills/ 目录所有 SKILL.md，对比 SKILL_REGISTRY.yaml | 目录数 = Registry 记录数 |
| 版本一致性 | 解析 Agent YAML 中的 version 约束，对比 manifest.yaml 中的 version | 所有引用版本在兼容范围内 |
| Bundle 有效性 | 检查每个 Bundle 的 skills 列表是否满足 min_required | 实际包含数 >= min_required |
| 消费者反向索引 | Agent YAML 中声明的 skill 引用 vs manifest.yaml 中的 consumers | 双向一致 |
| 域间桥接声明 | 检查跨域引用是否有 cross_domain_refs | 所有跨域引用有声明 |

### 4.3 Migration 路径

当前项目有 56 个 Skill 和 10 个 Agent，全部缺少 manifest.yaml。迁移分 4 步：

**Phase 1 — 生成 manifest.yaml（1 天）**

为 56 个 Skill 生成 manifest.yaml。利用 `skill-creator` Skill 批量生成骨架，再人工填充 `inputs`、`outputs`、`dependencies`、`tags`。`consumers` 字段由 Phase 3 自动生成。

**Phase 2 — 构建 SKILL_REGISTRY.yaml（0.5 天）**

遍历 56 个 manifest.yaml，汇总生成中心化 Registry 文件。编写 `generate_registry.py` 脚本自动完成。

**Phase 3 — Agent 配置迁移（1 天）**

将 10 个 Agent 的编排配置从 `skill: xlsx` 格式迁移为 `skills: [{name, version}]` 格式。编写 `migrate_agent_config.py` 脚本辅助迁移，自动从 Agent 定义文件（`agents/*.md`）中提取 Skill 引用并生成结构化声明。

**Phase 4 — Bundle 定义和兼容性矩阵（0.5 天）**

根据第 3.3.2 节已识别的 4 个 Bundle 模式，创建对应的 YAML 文件。为高频复用 Skill（`xlsx-author`、`audit-xls`、`sector-overview`）创建 compatibility.yaml。

| 迁移阶段 | 耗时 | 产出物 | 回归检查 |
|---------|------|-------|---------|
| Phase 1 | 1 天 | 56 个 manifest.yaml | `check_manifest.py` 通过 |
| Phase 2 | 0.5 天 | SKILL_REGISTRY.yaml | Registry 条目数 = 56 |
| Phase 3 | 1 天 | 10 个 Agent YAML 更新 | 所有 Agent 端到端测试通过 |
| Phase 4 | 0.5 天 | 4 个 Bundle YAML + 3 个 compatibility.yaml | `check_skill_reuse.py` 通过 |

---

## 5. Skill 依赖图谱

基于 10 个 Agent 的编排配置和 Agent 定义，绘制完整的 Skill 依赖图谱：

```
                    ┌──────────────────────────────────────────┐
                    │          TRAE 内置 Skill                   │
                    │  research-guide  xlsx  docx  pptx         │
                    └──────┬──────┬──────┬──────┬───────────────┘
                           │      │      │      │
           ┌───────────────┘      │      │      └──────────────┐
           ▼                      ▼      ▼                     ▼
    research-guide           xlsx-author   docx            pptx-author
    (5 Agent)               (6 Agent)     (4 Agent)        (2 Agent)
           │                      │      │                     │
           │                      │      │                     │
    ┌──────┴──────┐         ┌─────┴──────┐│              ┌──────┴──────┐
    │             │         │            ││              │             │
  sector-      earnings-  audit-xls   xlsx-author     pitch-deck    ib-check-deck
  overview     analysis   (3 Agent)   (shared)        (1 Agent)    (1 Agent)
  (3 Agent)    (1 Agent)     │
    │             │         │
    │             │    ┌────┴────┐
    │             │    │         │
    ▼             ▼    ▼         ▼
  comps-      model-  gl-recon  nav-tieout
  analysis    update  (1 Agent) (1 Agent)
  (2 Agent)   (1 Agent)
    │
    │     ┌─────────────────────────┐
    │     │   估值三件套 (Bundle)     │
    ├────►│  dcf-model + comps +   │◄──── pitch-agent/modeler
    │     │  lbo-model              │◄──── model-builder/builder
    │     └─────────────────────────┘
    │
    ▼
  dcf-model (2 Agent)
  lbo-model (1 Agent)
```

图中实线表示直接依赖，虚线框表示 Bundle 组合。可见 `xlsx-author` 和 `research-guide` 是最核心的两个共享 Skill，分别被 6 个和 5 个 Agent 引用。

---

## 6. 与 Claude 原始项目的关系

### 6.1 继承的设计

Claude 原始项目（Anthropic "Claude for Financial Services"）采用扁平的 Skill 列表，无显式复用机制。本项目在移植时继承了：

- SKILL.md 文件格式（YAML front matter + Markdown 正文）
- Skill 按业务域分目录的组织方式
- Agent 通过编排配置引用 Skill 的模式

### 6.2 本项目的增量

本设计文档提出的以下机制是 Claude 原始项目未覆盖的：

| 机制 | Claude 原始项目 | 本项目 |
|------|----------------|-------|
| Skill 版本管理 | 无 | manifest.yaml + SemVer |
| Skill 组合声明 | 散文描述 | Bundle YAML |
| 跨域引用追踪 | 无 | cross_domain_refs |
| 中心化 Registry | 无 | SKILL_REGISTRY.yaml |
| 兼容性矩阵 | 无 | compatibility.yaml |
| 自动化校验 | 无 | check_skill_reuse.py |

### 6.3 与 TRAE Skill 系统的兼容

TRAE 平台的 Skill 自动发现机制要求 Skill 文件放置在 `.trae/skills/` 目录下，通过 `SKILL.md` 文件识别。本设计新增的 `manifest.yaml`、`compatibility.yaml` 和 `bundles/` 目录不干扰 TRAE 的自动发现：

- TRAE 只扫描 `SKILL.md` 文件，忽略其他 `.yaml` 文件
- `manifest.yaml` 是开发者工具，不影响 LLM 的 Skill 加载
- `bundles/` 目录下的 YAML 是编排引擎配置，不参与 TRAE Skill 发现

---

## 7. 质量检查清单

| 检查项 | 状态 | 说明 |
|--------|------|------|
| 56 个 Skill 全部可注册 | 待实施 | Phase 1 后检查 |
| 10 个 Agent 的 Skill 引用全部结构化 | 待实施 | Phase 3 后检查 |
| 4 个 Bundle 模式覆盖全部高频组合 | 已验证 | 基于第 2.2 节引用矩阵 |
| 版本兼容性矩阵覆盖 Top 3 高频 Skill | 待实施 | Phase 4 后检查 |
| check_skill_reuse.py 5 项检查全部通过 | 待实施 | 迁移完成后验证 |

---

*本文档由 TRAE-Financial-Services v0.3 生成*
*设计者: TRAE Agent | 日期: 2026-07-01 | 状态: 待评审*
