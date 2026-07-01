---
name: pptx-author
description: |
  生成 .pptx PowerPoint 文件。当需要以文件形式交付演示文稿时使用。支持 pitch deck、行业报告、业绩展示等场景。
  触发条件："生成PPT"、"做演示文稿"、"pptx"、"幻灯片"。
---

# PPTX 文件生成

## 使用场景

当用户需要生成 PowerPoint 文件作为交付物时使用。适用于：
- Pitch Deck（推介材料）
- 行业报告演示
- 业绩展示
- 投委会汇报
- 任何需要幻灯片输出的场景

## 输出约定

- 写入 `./out/<name>.pptx`。如 `./out/` 不存在则创建。
- 在最终消息中返回相对路径。

## 构建演示文稿

编写 Python 脚本并使用 Bash 运行。使用 `python-pptx`：

```python
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# 标题页
slide_layout = prs.slide_layouts[6]  # 空白布局
slide = prs.slides.add_slide(slide_layout)

title_box = slide.shapes.add_textbox(Inches(1), Inches(2), Inches(11), Inches(2))
tf = title_box.text_frame
tf.text = "演示文稿标题"
p = tf.paragraphs[0]
p.font.size = Pt(36)
p.font.bold = True
p.font.color.rgb = RGBColor(31, 78, 121)  # 深蓝

prs.save("./out/presentation.pptx")
```

## 格式规范

### 页面尺寸
- 宽屏：13.333" × 7.5"（16:9）
- 标准：10" × 7.5"（4:3）— 默认使用宽屏

### 配色方案
- **主色**：深蓝 `RGB(31, 78, 121)` — 标题、强调
- **次色**：中蓝 `RGB(68, 114, 196)` — 副标题、图表
- **强调色**：浅蓝 `RGB(189, 215, 238)` — 背景、高亮
- **文字**：黑色 `RGB(0, 0, 0)` 或深灰 `RGB(64, 64, 64)`

### 字体规范
- **标题**：28-36pt，粗体
- **副标题**：20-24pt
- **正文**：14-18pt
- **注释**：10-12pt，灰色

### 布局原则
- 每页不超过 6 个 bullet points
- 多用图表，少用文字
- 保持一致的页眉/页脚
- 每页有清晰的标题

## 标准幻灯片结构

1. **封面** — 标题、副标题、日期、公司名
2. **目录** — 报告结构概览
3. **执行摘要** — 核心观点（1页）
4. **正文内容** — 分章节展开
5. **结论/建议** — 行动项
6. **附录** — 详细数据

## 核心原则

- **简洁优先**：每页一个核心信息
- **视觉导向**：数据用图表，不要用大段文字
- **一致性**：统一字体、颜色、布局
- **专业感**：避免过多动画和装饰

## 质量检查清单

交付前确认：
- [ ] 所有页面有标题
- [ ] 字体大小一致
- [ ] 颜色方案统一
- [ ] 图表清晰可读
- [ ] 页码正确
- [ ] 无拼写错误

## 工作流

1. **接收输入**：获取用户提供的参数/数据
2. **数据获取**：通过 MCP 或本地模板获取所需数据
3. **分析处理**：按照本 Skill 定义的逻辑执行分析
4. **生成输出**：按照输出格式要求生成结构化结果
5. **质量检查**：检查数据完整性和计算正确性
6. **交付确认**：确认输出符合预期，标注"草稿-待审核"

## 示例

### 示例1
输入:
```json
{
  "示例": "请根据实际业务场景提供具体输入"
}
```
输出:
```
[根据实际业务逻辑生成的输出]
```

### 示例2
输入:
```json
{
  "示例": "请根据实际业务场景提供具体输入"
}
```
输出:
```
[根据实际业务逻辑生成的输出]
```
