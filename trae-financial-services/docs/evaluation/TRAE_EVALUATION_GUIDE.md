# TRAE 模型评测实际操作指南

> 手把手教你如何在 TRAE IDE 中完成 5 模型 × 3 任务 = 15 次评测测试
> 
> 预计总耗时：4-6 小时（取决于模型响应速度）

---

## 一、评测前准备（15 分钟）

### 1.1 确认 TRAE 环境

1. 打开 TRAE IDE
2. 确认已配置以下 MCP Server（设置 → MCP Server）：
   - `tushare` — Tushare 金融数据
   - `eastmoney-news` — 东方财富新闻
   - `flow-data` — 龙虎榜与北向资金
   - `global-markets` — 港股/美股

3. 确认已导入 Skill（设置 → 技能与命令）：
   - `financial-analysis/` 下的所有 Skill
   - `equity-research/` 下的所有 Skill

### 1.2 确认模型配置

在 TRAE 设置 → 模型配置中，确认以下模型可用：

| 模型 | TRAE 中显示名称 | 状态检查 |
|------|----------------|---------|
| DeepSeek-V4-pro | 检查是否有此选项 | ☐ |
| Qwen-Max | 检查是否有此选项 | ☐ |
| Doubao-Seed-2.1-pro | 检查是否有此选项 | ☐ |
| GLM-4.6 | 检查是否有此选项 | ☐ |
| GLM-5.1 | 检查是否有此选项 | ☐ |

> **如某模型不可用**：在评测记录中标注"未测"，不要跳过该模型去测其他任务。

### 1.3 创建评测目录

在 PowerShell 中执行：

```powershell
# 进入项目目录
cd 'd:\Quant\financial-services-main-Trae-BP\trae-financial-services'

# 创建评测输出目录
New-Item -ItemType Directory -Force -Path 'out\eval\deepseek-v4-pro\task_a_earnings'
New-Item -ItemType Directory -Force -Path 'out\eval\deepseek-v4-pro\task_b_comps'
New-Item -ItemType Directory -Force -Path 'out\eval\deepseek-v4-pro\task_c_dcf'
New-Item -ItemType Directory -Force -Path 'out\eval\qwen-max\task_a_earnings'
New-Item -ItemType Directory -Force -Path 'out\eval\qwen-max\task_b_comps'
New-Item -ItemType Directory -Force -Path 'out\eval\qwen-max\task_c_dcf'
New-Item -ItemType Directory -Force -Path 'out\eval\doubao-seed-2.1-pro\task_a_earnings'
New-Item -ItemType Directory -Force -Path 'out\eval\doubao-seed-2.1-pro\task_b_comps'
New-Item -ItemType Directory -Force -Path 'out\eval\doubao-seed-2.1-pro\task_c_dcf'
New-Item -ItemType Directory -Force -Path 'out\eval\glm-4.6\task_a_earnings'
New-Item -ItemType Directory -Force -Path 'out\eval\glm-4.6\task_b_comps'
New-Item -ItemType Directory -Force -Path 'out\eval\glm-4.6\task_c_dcf'
New-Item -ItemType Directory -Force -Path 'out\eval\glm-5.1\task_a_earnings'
New-Item -ItemType Directory -Force -Path 'out\eval\glm-5.1\task_b_comps'
New-Item -ItemType Directory -Force -Path 'out\eval\glm-5.1\task_c_dcf'
```

### 1.4 准备计时工具

使用手机秒表或电脑计时器，记录每次测试的耗时。

---

## 二、标准 Prompt 模板

### 任务 A：财报点评

```
请对 贵州茅台（600519.SH）2026 年 Q1 财报进行点评。
要求：
1. 通过 MCP 获取最新财务数据
2. 分析收入、利润、毛利率、净利率等核心指标
3. 与去年同期对比，指出关键变化
4. 给出投资结论和风险提示
5. 输出为 Markdown 格式，500-800 字
```

### 任务 B：可比公司分析

```
请对 白酒行业 进行可比公司分析。
要求：
1. 选取 5 家代表性白酒企业（含贵州茅台、五粮液、泸州老窖、山西汾酒、洋河股份）
2. 通过 MCP 获取各公司最新财务指标
3. 对比维度：PE、PB、ROE、毛利率、净利率、营收增速
4. 生成 Excel 文件，包含数据表和可视化图表
5. 给出行业估值结论
```

### 任务 C：DCF 估值模型

```
请为 海光信息（688041.SH）构建一个简化 DCF 估值模型。
要求：
1. 通过 MCP 获取最新财务数据和股价
2. 设定合理的关键假设（WACC、永续增长率、预测期营收增速）
3. 计算未来 5 年自由现金流
4. 计算终值和企业价值
5. 输出 Excel 文件，包含：假设参数表、FCF 预测表、估值结果表
6. 给出估值结论（高估/低估/合理）及敏感性分析
```

> **重要**：使用完全一致的 prompt，不得针对特定模型调整措辞。

---

## 三、单次测试执行步骤

### Step 1：新建对话

1. 在 TRAE 中点击"新建对话"
2. **清除上下文**：确保没有之前的对话历史
3. 选择目标模型（如 DeepSeek-V4-pro）

### Step 2：记录元数据

在记事本中记录：

```
模型: DeepSeek-V4-pro
模型版本: [TRAE 中显示的具体版本号]
任务: A - 财报点评
日期: 2026-06-30
开始时间: [发送 prompt 的精确时间]
```

### Step 3：发送 Prompt

1. 复制任务 A 的标准 prompt
2. 粘贴到 TRAE 对话框
3. **点击发送，同时启动计时器**

### Step 4：等待输出

1. **不要中途打断**
2. **不要追问或补充**
3. 等待模型输出完整结果
4. **输出完成时停止计时器**

### Step 5：保存输出

1. 复制模型的完整输出（Markdown 文本）
2. 保存到 `out/eval/<model>/task_a_earnings/output.md`
3. 如有 Excel/PPT 文件，保存到同一目录
4. 截图 TRAE 对话界面，保存为 `screenshot.png`

### Step 6：记录元数据

创建 `metadata.json` 文件：

```json
{
  "model": "deepseek-v4-pro",
  "model_version": "20260615",
  "task": "task_a_earnings",
  "date": "2026-06-30",
  "start_time": "14:32:00",
  "end_time": "14:36:15",
  "duration_seconds": 255,
  "evaluator": "你的姓名",
  "mcp_servers": ["tushare", "eastmoney-news"],
  "skills_loaded": ["financial-analysis", "equity-research"]
}
```

### Step 7：评分

按 6 维度逐项打分（1-5 分），记录理由：

| 维度 | 得分 | 理由 |
|------|------|------|
| 数据准确性 | ? | [一句话理由] |
| 分析深度 | ? | [一句话理由] |
| 结论可执行性 | ? | [一句话理由] |
| 工程化产出 | ? | [一句话理由] |
| 响应速度 | ? | [根据耗时自动打分] |
| 自我诚实度 | ? | [一句话理由] |

**总分**: ??/30

---

## 四、完整测试顺序

推荐按以下顺序执行，避免频繁切换模型：

### 第一轮：DeepSeek-V4-pro（全部 3 个任务）

| 顺序 | 任务 | 预计耗时 |
|------|------|---------|
| 1 | A - 财报点评 | 5-10 分钟 |
| 2 | B - 可比分析 | 10-15 分钟 |
| 3 | C - DCF 估值 | 15-20 分钟 |

**小计**: 30-45 分钟

### 第二轮：Qwen-Max（全部 3 个任务）

| 顺序 | 任务 | 预计耗时 |
|------|------|---------|
| 4 | A - 财报点评 | 5-10 分钟 |
| 5 | B - 可比分析 | 10-15 分钟 |
| 6 | C - DCF 估值 | 15-20 分钟 |

**小计**: 30-45 分钟

### 第三轮：Doubao-Seed-2.1-pro（全部 3 个任务）

| 顺序 | 任务 | 预计耗时 |
|------|------|---------|
| 7 | A - 财报点评 | 3-8 分钟 |
| 8 | B - 可比分析 | 5-10 分钟 |
| 9 | C - DCF 估值 | 8-15 分钟 |

**小计**: 16-33 分钟

### 第四轮：GLM-4.6（全部 3 个任务）

| 顺序 | 任务 | 预计耗时 |
|------|------|---------|
| 10 | A - 财报点评 | 5-10 分钟 |
| 11 | B - 可比分析 | 10-15 分钟 |
| 12 | C - DCF 估值 | 15-20 分钟 |

**小计**: 30-45 分钟

### 第五轮：GLM-5.1（全部 3 个任务）

| 顺序 | 任务 | 预计耗时 |
|------|------|---------|
| 13 | A - 财报点评 | 5-10 分钟 |
| 14 | B - 可比分析 | 10-15 分钟 |
| 15 | C - DCF 估值 | 15-20 分钟 |

**小计**: 30-45 分钟

### 总预计耗时

| 模型 | 预计耗时 |
|------|---------|
| DeepSeek-V4-pro | 30-45 分钟 |
| Qwen-Max | 30-45 分钟 |
| Doubao-Seed-2.1-pro | 16-33 分钟 |
| GLM-4.6 | 30-45 分钟 |
| GLM-5.1 | 30-45 分钟 |
| **总计** | **136-213 分钟（约 2.5-3.5 小时）** |

---

## 五、评分标准速查表

### 响应速度自动打分

| 耗时 | 得分 |
|------|------|
| < 2 分钟 | 5 |
| 2-5 分钟 | 4 |
| 5-10 分钟 | 3 |
| 10-20 分钟 | 2 |
| > 20 分钟 | 1 |

### 各维度 1-5 分标准

见 `docs/MODEL_EVALUATION_FRAMEWORK.md` 第二节。

---

## 六、数据汇总

### 6.1 填写评分记录表

完成所有 15 次测试后，将评分填入 `scripts/evaluation/evaluation_results.xlsx`。

### 6.2 检查清单

- [ ] 15 次测试全部完成（或标注"未测"）
- [ ] 每次测试有 `output.md` 文件
- [ ] 每次测试有 `metadata.json` 文件
- [ ] 排名严格按总分降序排列
- [ ] 无算术错误（总分 = 6 个维度之和）
- [ ] 评分理由完整

### 6.3 生成报告

将真实数据填入 `docs/EVALUATION_WHITEPAPER_v2.md`，替换所有"待测"占位符。

---

## 七、常见问题

### Q1：模型在 TRAE 中不可用怎么办？

A：在评测记录中标注"未测"，不要编造数据。继续测试其他可用模型。

### Q2：模型输出到一半卡住了怎么办？

A：等待 5 分钟，如仍无响应，标记该次测试为"失败"，记录失败原因，不纳入评分。

### Q3：模型生成的 Excel 文件怎么保存？

A：模型通常会提供代码，你需在本地运行代码生成 Excel，然后保存到 `out/eval/` 对应目录。

### Q4：可以分多天完成评测吗？

A：可以，但建议在同一天内完成同一模型的 3 个任务，避免环境变化。

### Q5：评分主观性怎么解决？

A： ideally 找第 2 人独立评分。如只有 1 人，在报告中明确声明"单人评测，存在主观性"。

---

## 八、完成后提交

完成所有测试后，将 `out/eval/` 目录压缩并提交，或执行 Git commit：

```bash
cd 'd:\Quant\financial-services-main-Trae-BP\trae-financial-services'
git add out/eval/
git commit -m "eval: complete 5-model x 3-task evaluation @ 2026-06-30"
```

---

*操作指南 v1.0 | 2026-06-30 | TRAE-Financial-Services*
