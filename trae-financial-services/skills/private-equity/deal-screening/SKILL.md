# deal-screening

## 描述
基于用户设定的行业、阶段、金额区间等条件，从A股/港股中筛选符合PE/VC投资标准的标的清单，并输出核心财务指标分析表。

## 适用场景
- 二级市场跟投/配售标的初筛
- Pre-IPO项目池构建
- 行业赛道扫描与对标分析
- 并购重组标的筛选

## 输入
| 字段 | 类型 | 说明 |
|------|------|------|
| industry | string | 目标行业/赛道（如：半导体、创新药、新能源） |
| stage | string | 投资阶段偏好（天使/A/B/C/Pre-IPO），Pre-IPO映射至已上市标的 |
| amount_min | number | 投资金额区间下限（万元） |
| amount_max | number | 投资金额区间上限（万元） |
| market | string | 市场范围（A股/港股/全部），默认全部 |
| market_cap_min | number | 市值下限（亿元，可选） |
| market_cap_max | number | 市值上限（亿元，可选） |
| pe_ratio_max | number | 市盈率上限（可选） |
| roe_min | number | ROE下限（%，可选） |
| revenue_growth_min | number | 营收增速下限（%，可选） |
| list_date_after | string | 上市日期晚于（YYYY-MM-DD，可选） |

## 输出
| 字段 | 类型 | 说明 |
|------|------|------|
| screening_excel | string | 筛选结果Excel文件路径 |
| shortlisted_tickers | array[string] | 入围标的股票代码列表 |
| shortlisted_count | number | 入围标的数量 |
| financial_summary | array[object] | 核心财务指标汇总，含：ticker、name、market_cap、pe、pb、roe、revenue_growth、net_profit_margin |
| industry_match_reason | string | 行业匹配逻辑说明 |

## 工作流
1. 接收筛选条件，解析行业关键词与投资阶段映射关系。
2. 调用Tushare `stock_basic`接口获取A股/港股基础信息（股票代码、名称、行业分类、上市日期、市值）。
3. 调用Tushare `fina_indicator`接口获取最新财务指标（PE、PB、ROE、营收增速、净利率等）。
4. 按条件过滤：行业分类匹配、市值区间、上市日期、财务指标阈值。
5. 对Pre-IPO阶段，重点筛选上市未满3年、市值适中、成长性好的标的；对早期阶段，提示转向一级市场项目库。
6. 汇总核心财务指标，生成结构化筛选清单。
7. 使用openpyxl生成Excel：含筛选条件页、标的清单页、财务指标对比页。
8. 输出Excel路径及入围结果。

## 数据源
- Tushare stock_basic（股票基础信息）
- Tushare fina_indicator（财务指标）
- 本地模板/计算

## 示例
### 示例1
输入:
```json
{
  "industry": "半导体",
  "stage": "Pre-IPO",
  "amount_min": 5000,
  "amount_max": 20000,
  "market": "A股",
  "market_cap_min": 50,
  "market_cap_max": 500,
  "pe_ratio_max": 60,
  "roe_min": 10,
  "revenue_growth_min": 20,
  "list_date_after": "2021-01-01"
}
```
输出:
```json
{
  "screening_excel": "半导体_PreIPO_筛选结果.xlsx",
  "shortlisted_tickers": ["688XXX.SH", "688YYY.SH"],
  "shortlisted_count": 2,
  "financial_summary": [
    {"ticker": "688XXX.SH", "name": "某半导体公司A", "market_cap": 180, "pe": 45, "pb": 5.2, "roe": 15, "revenue_growth": 35, "net_profit_margin": 22}
  ],
  "industry_match_reason": "基于Tushare行业分类'半导体'一级行业及'集成电路设计/制造'二级行业匹配"
}
```
