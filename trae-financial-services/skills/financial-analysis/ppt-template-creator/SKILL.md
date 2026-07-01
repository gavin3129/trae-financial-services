# ppt-template-creator

## 描述
根据模板用途、配色与页数要求，自动生成基于python-pptx的标准化PPT代码模板，包含完整页面结构与样式定义。

## 适用场景
- 快速生成可复用的PPT代码框架
- 统一团队PPT输出风格与版式
- 自动化报告生成的底层模板搭建

## 输入
| 字段 | 类型 | 说明 |
|------|------|------|
| template_name | string | 模板名称（如"pitch-deck"/"earnings-review"） |
| color_scheme | dict | 配色方案，含primary、secondary、accent、background、text |
| page_requirements | dict | 页数要求，如{"min":10,"max":20,"must_have":["title","toc","content","chart","closing"]} |
| font_config | dict | 可选，字体配置，如{"title":"微软雅黑","body":"Calibri"} |
| slide_size | string | 可选，幻灯片尺寸，如"16:9"/"4:3"，默认16:9 |

## 输出
| 字段 | 类型 | 说明 |
|------|------|------|
| py_file | string | 生成的python-pptx代码文件路径 |
| template_preview | list[dict] | 各幻灯片页面类型与说明列表 |

## 工作流
1. 接收模板配置参数，校验配色与页数要求的合法性。
2. 根据page_requirements生成标准页面结构：
   - 标题页（Title Slide）：主标题、副标题、日期、演讲人
   - 目录页（Table of Contents）：章节导航，自动编号
   - 内容页（Content Slide）：标题+正文 bullet 列表，支持两级缩进
   - 图表页（Chart Slide）：标题+图表占位区（柱图/饼图/折线图可选）
   - 结尾页（Closing Slide）：致谢、联系方式、免责声明
3. 生成python-pptx代码，包含：
   - 幻灯片尺寸与母版设置
   - 配色常量定义（RGB元组）
   - 各页面类型的独立函数（如`add_title_slide(prs, ...)`）
   - 通用样式辅助函数（文本框、形状、图表封装）
   - 主程序入口，演示如何组装完整PPT
4. 将代码写入文件并返回路径与页面结构预览。

## 数据源
- 本地模板/计算（python-pptx代码模板与样式定义）

## 示例
### 示例1
输入:
```json
{
  "template_name": "earnings-review",
  "color_scheme": {
    "primary": "#1F4E78",
    "secondary": "#4472C4",
    "accent": "#ED7D31",
    "background": "#FFFFFF",
    "text": "#333333"
  },
  "page_requirements": {
    "min": 8,
    "max": 15,
    "must_have": ["title","toc","content","chart","closing"]
  },
  "font_config": {"title": "微软雅黑", "body": "Calibri"},
  "slide_size": "16:9"
}
```
输出:
```json
{
  "py_file": "/templates/earnings_review_template.py",
  "template_preview": [
    {"page": 1, "type": "title", "desc": "标题页：主标题+副标题+日期"},
    {"page": 2, "type": "toc", "desc": "目录页：4大章节导航"},
    {"page": 3, "type": "content", "desc": "内容页：要点 bullet 列表"},
    {"page": 4, "type": "chart", "desc": "图表页：收入趋势折线图占位"},
    {"page": 5, "type": "closing", "desc": "结尾页：致谢与免责声明"}
  ]
}
```
