# deal-sourcing

## 描述
项目搜寻与初步评级工具，基于赛道关键词、地域及阶段偏好，从公开市场数据中发现潜在投资标的并给出A/B/C初步评级与理由。

## 适用场景
- 早期项目池构建与线索发现
- 行业赛道mapping与潜在标的扫描
- 投资主题驱动的主动项目搜寻
- 地域性产业投资机会挖掘

## 输入
| 字段 | 类型 | 说明 |
|------|------|------|
| keywords | array[string] | 赛道关键词列表（如：["人形机器人", "减速器", "力矩传感器"]） |
| region | string | 地域偏好（如：长三角、大湾区、北京、全部），默认全部 |
| stage_preference | string | 阶段偏好（天使/A/B/C/Pre-IPO/全部），默认全部 |
| market_cap_range | object | 市值区间（亿元），含min、max，可选 |
| list_only | boolean | 是否仅筛选已上市标的，默认false |
| exclude_tickers | array[string] | 排除的股票代码列表（可选） |
| min_turnover | number | 最低日均成交额（万元，可选，用于流动性筛选） |

## 输出
| 字段 | 类型 | 说明 |
|------|------|------|
| sourcing_excel | string | 潜在项目清单Excel文件路径 |
| project_list | array[object] | 潜在项目清单，含：ticker/name/region/industry/stage/grade/grade_reason |
| grade_distribution | object | 评级分布统计（A/B/C各等级数量） |
| region_distribution | object | 地域分布统计 |
| theme_coverage | object | 关键词覆盖度分析 |

## 工作流
1. 接收赛道关键词、地域及阶段偏好。
2. 调用Tushare `concept`接口获取概念股列表，匹配关键词关联的概念板块。
3. 调用Tushare `industry`接口获取行业分类数据，交叉验证标的所属赛道。
4. 调用Tushare `daily_basic`接口获取最新交易数据（市值、成交额、PE、PB等）。
5. 综合匹配：标的需同时满足概念匹配、地域偏好（注册地/办公地）、阶段/市值偏好、流动性要求。
6. 初步评级：
   - A级：赛道核心龙头，财务指标优异，流动性好，与关键词高度匹配；
   - B级：赛道重要参与者，财务指标良好，有一定匹配度；
   - C级：边缘关联标的，或财务指标一般，需进一步验证。
7. 生成评级理由：基于市值排名、营收增速、盈利能力、概念纯度等维度自动撰写。
8. 使用openpyxl生成Excel：含项目清单页、评级汇总页、地域分布页、概念覆盖页。
9. 输出Excel路径及分析结果。

## 数据源
- Tushare concept（概念板块数据）
- Tushare industry（行业分类数据）
- Tushare daily_basic（每日基础指标）
- 本地模板/计算

## 示例
### 示例1
输入:
```json
{
  "keywords": ["人形机器人", "减速器", "力矩传感器"],
  "region": "长三角",
  "stage_preference": "Pre-IPO",
  "market_cap_range": {"min": 30, "max": 300},
  "list_only": true,
  "min_turnover": 5000
}
```
输出:
```json
{
  "sourcing_excel": "人形机器人_项目搜寻清单.xlsx",
  "project_list": [
    {
      "ticker": "603XXX.SH",
      "name": "某减速器龙头",
      "region": "江苏",
      "industry": "机械设备",
      "stage": "上市公司",
      "grade": "A",
      "grade_reason": "国内谐波减速器市占率第一，2024年营收增速45%，PE 35倍，与'减速器'关键词高度匹配。"
    },
    {
      "ticker": "688YYY.SH",
      "name": "某传感器公司",
      "region": "浙江",
      "industry": "电子",
      "stage": "上市公司",
      "grade": "B",
      "grade_reason": "力矩传感器业务占比30%，处于拓展期，营收增速25%，但市值偏小，流动性一般。"
    }
  ],
  "grade_distribution": {"A": 1, "B": 1, "C": 0},
  "region_distribution": {"江苏": 1, "浙江": 1},
  "theme_coverage": {"人形机器人": 2, "减速器": 1, "力矩传感器": 1}
}
```
