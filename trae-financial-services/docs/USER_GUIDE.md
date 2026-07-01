# Trae-Financial-Services 用户使用手册

> **适用版本**：v1.0  
> **目标读者**：最终用户（分析师、投行人员、基金经理、运营人员）  
> **阅读前提**：已完成 README.md 中的快速开始配置

---

## 目录

1. [环境准备](#1-环境准备)
2. [TRAE 配置](#2-trae-配置)
3. [快速入门](#3-快速入门)
4. [常见问题（FAQ）](#4-常见问题faq)
5. [故障排查](#5-故障排查)

---

## 1. 环境准备

### 1.1 Python 环境

本项目需要 Python 3.10 或更高版本。

**检查 Python 版本**：

```bash
python --version
```

**安装依赖**：

```bash
pip install -r requirements.txt
```

`requirements.txt` 包含以下核心依赖：

| 包名 | 用途 | 版本要求 |
|------|------|---------|
| `tushare` | 获取 A 股金融数据 | >=1.3.0 |
| `pandas` | 数据处理与表格操作 | >=2.0.0 |
| `mcp` | MCP Server SDK | >=1.0.0 |
| `openpyxl` | Excel 文件读写 | >=3.1.0 |
| `python-pptx` | PPT 文件生成 | >=0.6.21 |
| `python-dotenv` | 环境变量管理 | >=1.0.0 |

### 1.2 Tushare Token 获取与配置

#### 步骤一：注册 Tushare Pro

1. 打开浏览器，访问 [https://tushare.pro/](https://tushare.pro/)
2. 点击右上角"注册"，使用手机号或邮箱完成注册
3. 登录后进入"个人主页"
4. 复制页面中的 **API Token**（一串 32 位字母数字组合）

#### 步骤二：配置 Token

**方式 A：.env 文件（推荐）**

在项目根目录执行：

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

编辑生成的 `.env` 文件：

```ini
TUSHARE_TOKEN=你的实际Token粘贴到这里
```

**方式 B：系统环境变量**

```powershell
# Windows PowerShell（永久生效）
[Environment]::SetEnvironmentVariable("TUSHARE_TOKEN", "你的Token", "User")
```

```bash
# macOS / Linux（写入 ~/.bashrc 或 ~/.zshrc）
export TUSHARE_TOKEN="你的Token"
```

#### 步骤三：验证 Token 有效性

```bash
python -c "import tushare as ts; ts.set_token('$env:TUSHARE_TOKEN'); pro = ts.pro_api(); print(pro.stock_basic(exchange='', list_status='L').head())"
```

如能返回股票列表，则 Token 配置正确。

---

## 2. TRAE 配置

### 2.1 MCP Server 添加方式

MCP Server 是连接 TRAE 与外部数据源（Tushare）的桥梁。配置完成后，TRAE 中的智能体可以直接查询 A 股数据。

#### TRAE IDE 配置步骤

1. 打开 TRAE IDE
2. 点击左下角 **设置**（齿轮图标，或按 `Ctrl + ,`）
3. 在左侧菜单找到 **MCP Server**（或"工具与服务"→"MCP Server"）
4. 点击 **添加 MCP Server** 按钮
5. 在弹出的表单中填写：

| 字段 | 填写内容 |
|------|---------|
| 名称 | `tushare` |
| 类型 | `stdio` |
| 命令 | `python "d:\Quant\financial-services-main-Trae-BP\trae-financial-services\mcp-servers\tushare\server.py"` |

> **注意**：请将命令中的路径替换为你本地项目的绝对路径。

6. 点击 **保存**
7. 等待状态变为"已连接"（绿色圆点）

#### TRAE Work 配置步骤

1. 打开 TRAE Work
2. 进入 **设置** → **MCP**
3. 点击 **添加 MCP Server**
4. 同样配置为 `stdio` 类型，命令指向 `server.py`
5. 保存并验证

#### 验证 MCP Server

配置完成后，在 TRAE 中新建对话，输入：

```
请查询贵州茅台（600519.SH）的最新财务指标
```

如果 MCP 正常工作，智能体会返回包含 ROE、毛利率、PE、PB 等数据的结果。

### 2.2 Skill 导入方式

Skill 是 TRAE 中预定义的技能模板，导入后可通过自然语言或斜杠命令调用。

#### 方式一：批量导入（推荐）

1. 打开 TRAE IDE → 设置 → 技能与命令
2. 点击 **导入 Skill**
3. 选择 `trae-financial-services/skills/` 目录
4. TRAE 会自动扫描所有子目录中的 `SKILL.md` 文件并导入
5. 导入完成后，在侧边栏"技能"面板中可查看全部 37 个技能

#### 方式二：按需导入

如果只需要部分功能，可以单独导入特定领域的 Skill：

- **财务分析**：导入 `skills/financial-analysis/` 下的所有 `SKILL.md`
- **股票研究**：导入 `skills/equity-research/` 下的所有 `SKILL.md`
- **投资银行**：导入 `skills/investment-banking/` 下的所有 `SKILL.md`
- **基金运营**：导入 `skills/fund-admin/` 下的所有 `SKILL.md`

#### 方式三：通过 .trae 目录自动发现

TRAE IDE 支持自动识别项目根目录下的 `.trae/skills/` 文件夹：

1. 在 TRAE 中打开 `trae-financial-services` 文件夹作为工作区
2. TRAE 会自动加载 `.trae/skills/` 下的所有 Skill
3. 无需手动导入，即开即用

#### 导入后的验证

导入完成后，在对话中输入斜杠命令测试：

```
/comps 请为白酒行业做一份可比公司分析，包含贵州茅台、五粮液、泸州老窖
```

如果 Skill 已正确加载，TRAE 会识别 `/comps` 命令并调用 `comps-analysis` 技能。

---

## 3. 快速入门

### 示例 1：做可比分析（Comps Analysis）

**场景**：你需要为白酒行业做一份可比公司分析，用于投委会汇报。

**操作步骤**：

1. 在 TRAE 中新建对话
2. 发送以下指令：

```
请使用 /comps 技能，为白酒行业做一份可比公司分析。
目标公司：贵州茅台（600519.SH）、五粮液（000858.SZ）、泸州老窖（000568.SZ）、山西汾酒（600809.SH）。
要求：
- 包含运营指标（营收、增速、毛利率、EBITDA 利润率）
- 包含估值倍数（EV/营收、EV/EBITDA、P/E）
- 输出为 Excel 文件，保存在 out/ 目录
- 格式遵循技能中的蓝灰配色规范
```

3. TRAE 会自动：
   - 通过 Tushare MCP 获取 4 家公司的财务数据
   - 构建可比分析表格
   - 计算统计指标（Max、75分位、中位数、25分位、Min）
   - 生成 `.xlsx` 文件并保存到 `out/` 目录

4. 检查生成的文件，确认数据准确性后，即可用于投委会演示。

**预期输出**：`out/白酒行业可比分析_YYYYMMDD.xlsx`

---

### 示例 2：更新财报模型（Model Update）

**场景**：贵州茅台发布了最新季报，你需要更新三张表模型和 DCF 假设。

**操作步骤**：

1. 在 TRAE 中新建对话，或直接使用 `earnings-reviewer` Agent
2. 发送指令：

```
贵州茅台发布了最新季报，请帮我：
1. 提取关键数据（营收、净利润、毛利率、EBITDA）
2. 更新三张表财务模型（income_statement、balance_sheet、cash_flow）
3. 调整 DCF 假设（营收增速、利润率、WACC）
4. 生成一份晨会点评（morning-note），500字以内
```

3. TRAE 会自动：
   - 通过 `transcript-reader` 子代理读取财报数据
   - 通过 `model-updater` 子代理更新 Excel 模型
   - 通过 `note-writer` 子代理撰写晨会点评

4. 检查模型中的假设调整是否合理，确认后保存。

**预期输出**：
- 更新后的 Excel 模型文件
- `out/` 目录下的晨会点评 Markdown 文件

---

### 示例 3：生成 Pitch Book

**场景**：你需要为贵州茅台制作一份投行 Pitch Book，买方背景，主题是"探索战略替代方案"。

**操作步骤**：

1. 在 TRAE 中新建对话，调用 `pitch-agent`：

```
请为贵州茅台（600519.SH）制作一份 Pitch Book。
背景：买方为产业投资者，主题是"探索战略替代方案"。
要求：
- 包含行业概览（白酒行业）
- 可比公司分析（五粮液、泸州老窖、山西汾酒）
- DCF 估值和 LBO 示意分析
- Football field 估值汇总
- 生成 Excel 估值工作簿 + PPT 推介材料
```

2. `pitch-agent` 会按以下编排流程执行：

| 步骤 | 子代理 | 任务 | 依赖 |
|------|--------|------|------|
| 1 | researcher | 获取行业数据、可比公司信息、先例交易 | 无 |
| 2 | modeler | 构建 DCF、可比、LBO 模型参数 | 步骤 1 |
| 3 | deck-writer | 生成 Excel 工作簿 + PPT 演示文稿 | 步骤 1、2 |

3. 每个步骤完成后，TRAE 会汇报进度和关键结论。

4. 最终交付物包括：
   - Excel 估值工作簿（含可比、先例、DCF、LBO 四个工作表）
   - PPT Pitch Book（8-12 页，含封面、公司概览、估值汇总、可比细节等）

**预期输出**：
- `out/贵州茅台_PitchBook_YYYYMMDD.xlsx`
- `out/贵州茅台_PitchBook_YYYYMMDD.pptx`

---

## 4. 常见问题（FAQ）

### Q1：Tushare 免费版够用吗？

**A**：Tushare 的免费接口对基础数据（日线行情、财务指标、股票基本信息）足够使用。但以下场景可能需要积分或付费权限：
- 实时行情数据
- 高频分钟级数据
- 详细的股东持股数据
- 宏观经济高频数据

建议先使用免费接口验证流程，如有需要再考虑升级。

### Q2：可以接入 Wind 数据吗？

**A**：项目预留了 Wind MCP Server 的接口（`mcp-servers/wind/` 目录），但需要你拥有 Wind 金融终端的账号和 API 权限。配置方式与 Tushare 类似：安装 `WindPy`，设置 `WIND_USER` 和 `WIND_PASSWORD` 环境变量，然后启动 Wind MCP Server。

### Q3：Skill 和 Agent 的区别是什么？

**A**：

| 维度 | Skill | Agent |
|------|-------|-------|
| 定位 | 单任务技能模板 | 复杂任务编排器 |
| 输入 | 具体指令 + 参数 | 自然语言描述的业务需求 |
| 输出 | 单一交付物（Excel / PPT / 文本） | 多步骤流程的最终成果 |
| 调用方式 | 斜杠命令（如 `/comps`）或自然语言 | 直接描述需求，自动匹配 Agent |
| 示例 | `comps-analysis` 生成可比表 | `pitch-agent` 完成研究→建模→出稿全流程 |

### Q4：生成的文件可以商用吗？

**A**：本项目采用 Apache License 2.0 开源协议，代码和模板可自由使用。但智能体生成的分析内容（财务模型、估值结论、投资建议）**均为草稿**，不构成任何投资、法律、税务或会计建议。所有输出必须经合格专业人员审核后方可用于商业决策。

### Q5：如何自定义 Skill 或 Agent？

**A**：

**自定义 Skill**：
1. 在 `skills/<vertical>/` 下新建文件夹
2. 创建 `SKILL.md`，遵循 Frontmatter + Markdown 格式
3. 同步复制到 `.trae/skills/<vertical>/`
4. 在 TRAE 中重新导入

**自定义 Agent**：
1. 在 `agents/` 下新建 `.md` 文件
2. 定义系统提示词、可用技能、约束条件
3. 如需编排能力，在 `orchestrator/configs/` 下创建对应的 `.yaml` 配置
4. 在 `orchestrator/subagents/` 和 `orchestrator/schemas/` 下补充子代理和校验规则

### Q6：数据隐私如何保证？

**A**：
- Tushare MCP Server 运行在本地，Token 存储在本地 `.env` 文件
- 所有数据查询通过本地 stdio 管道传输，不经过第三方中转
- 模型推理如使用本地部署的 DeepSeek/Qwen，数据不出境
- 如使用云端模型，请遵循对应服务商的数据处理协议

### Q7：支持港股和美股吗？

**A**：当前 Tushare MCP 主要覆盖 A 股市场。港股和美股支持取决于数据源：
- Tushare 部分接口支持港股（需积分）
- 如需美股数据，建议扩展 MCP Server，接入 Yahoo Finance、Alpha Vantage 等接口
- 模型层和 Skill 层本身不限定市场，只需替换数据层即可

---

## 5. 故障排查

### 问题 1：MCP Server 显示"未连接"或"连接失败"

**现象**：TRAE 中 MCP Server 状态为红色，或查询数据时提示无法连接。

**排查步骤**：

1. **检查 Python 环境**

```bash
python --version
python -c "import mcp; print(mcp.__version__)"
```

2. **检查依赖安装**

```bash
pip install tushare pandas mcp python-dotenv
```

3. **手动启动 Server 测试**

```bash
python mcp-servers/tushare/server.py
```

如手动启动报错，根据错误信息修复。

4. **检查路径是否正确**

TRAE 中配置的命令必须使用 `server.py` 的**绝对路径**，且路径中如有空格需用引号包裹。

5. **检查 Token 是否设置**

```bash
python -c "import os; print(os.getenv('TUSHARE_TOKEN'))"
```

如输出为 `None`，说明 `.env` 文件未加载或环境变量未设置。

### 问题 2：调用工具时返回"Token 无效"或"权限不足"

**现象**：MCP 已连接，但查询数据时返回错误。

**解决**：

1. 确认 `TUSHARE_TOKEN` 已正确设置（不是 `your_tushare_token_here`）
2. 登录 Tushare 官网，检查 Token 是否过期
3. 检查积分余额：部分接口需要积分 > 某个阈值
4. 确认股票代码格式正确：`000001.SZ`（深圳）或 `600000.SH`（上海）

### 问题 3：Skill 命令无响应（如 `/comps` 不生效）

**现象**：输入斜杠命令后，TRAE 没有调用对应 Skill。

**排查步骤**：

1. 确认 Skill 已正确导入（设置 → 技能与命令中可看到列表）
2. 尝试用自然语言描述代替斜杠命令：

```
请使用 comps-analysis 技能，为白酒行业做可比分析
```

3. 检查 `SKILL.md` 文件格式是否正确（必须包含 Frontmatter 的 `name` 和 `description`）
4. 重新导入 Skill：删除后重新添加

### 问题 4：生成的 Excel/PPT 文件损坏或无法打开

**现象**：`out/` 目录下生成的文件打开报错。

**解决**：

1. 确认已安装 `openpyxl` 和 `python-pptx`：

```bash
pip install openpyxl python-pptx
```

2. 检查磁盘空间是否充足
3. 检查文件是否被其他程序占用（如 Excel 已打开同名文件）
4. 查看 `logs/` 目录下的日志文件，定位生成过程中的异常

### 问题 5：编排器执行超时或卡住

**现象**：调用 Agent（如 `pitch-agent`）后长时间无响应。

**解决**：

1. 检查 `logs/orchestrator_*.log` 查看执行进度
2. 确认模型响应正常：简单的数据查询是否正常？
3. 复杂任务（如 Pitch Book）可能需要 5-15 分钟，请耐心等待
4. 如确实卡住，可终止当前任务，简化需求后重试（如减少可比公司数量）

### 问题 6：子代理输出 Schema 校验失败

**现象**：编排器日志中提示 `SchemaValidationError`。

**解决**：

1. 这是子代理输出格式不符合预期的表现
2. 在 TRAE 中查看详细的错误信息
3. 重试即可（编排器会自动重试最多 3 次）
4. 如持续失败，可手动检查 `orchestrator/schemas/<agent>/<subagent>.json` 的校验规则是否过于严格

### 问题 7：中文显示乱码

**现象**：生成的文件或日志中中文显示为乱码。

**解决**：

1. 确保 Python 文件和模板文件使用 UTF-8 编码
2. Windows PowerShell 中执行前设置编码：

```powershell
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONIOENCODING="utf-8"
```

3. Excel 生成时使用 `openpyxl` 的默认编码（已支持 UTF-8）

---

## 附录：常用命令速查表

| 操作 | 命令/路径 |
|------|----------|
| 安装依赖 | `pip install -r requirements.txt` |
| 启动 Tushare MCP | `python mcp-servers/tushare/server.py` |
| 运行可比分析演示 | `python scripts/demo_comps.py` |
| 运行对账演示 | `python scripts/demo_gl_recon.py` |
| 运行编排器 | `python scripts/orchestrator.py --config orchestrator/configs/pitch-agent.yaml --event "..."` |
| 查看日志 | `ls logs/` 或 `cat logs/orchestrator_*.log` |

---

> **文档维护**：本手册随项目版本迭代更新。如有疑问，请查阅 `README.md` 或 `docs/ARCHITECTURE.md`。
