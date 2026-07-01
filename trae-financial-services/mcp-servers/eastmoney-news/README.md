# Eastmoney News MCP Server

为 TRAE 提供东方财富网及财新网财经新闻数据的 MCP（Model Context Protocol）连接器。

## 功能

| 工具名 | 说明 |
|--------|------|
| `get_stock_news` | 获取指定个股的最新新闻，支持按最近 N 天过滤 |
| `get_industry_news` | 按关键词搜索行业/主题相关新闻，先从沪深300新闻中检索，无结果时 fallback 到财新新闻 |
| `get_top_news` | 获取最新财经头条，聚合财新网与沪深300相关要闻，按发布时间排序 |

## 环境要求

- Python >= 3.10
- 已安装依赖：`akshare`, `mcp`, `pandas`, `pytest`（仅测试）

```bash
pip install akshare mcp pandas pytest
```

## 启动方式

```bash
python server.py
```

Server 以 `stdio` 模式运行，等待 MCP Client 连接。

## 工具详情

### get_stock_news

- **参数**
  - `symbol` (string, 必需): 股票代码，如 `000001`、`600519`、`000300`
  - `days` (integer, 默认 7): 只返回最近 N 天的新闻

- **返回示例**
  ```json
  {
    "tool": "get_stock_news",
    "count": 3,
    "data": [
      {
        "title": "...",
        "source": "证券时报网",
        "published_at": "2026-06-29 16:36:00",
        "url": "http://finance.eastmoney.com/a/...",
        "summary": "...",
        "keyword": "000001"
      }
    ]
  }
  ```

### get_industry_news

- **参数**
  - `keyword` (string, 必需): 搜索关键词，如 `新能源`、`银行`、`人工智能`
  - `days` (integer, 默认 7): 只返回最近 N 天的新闻（对财新 fallback 不生效，因财新源无精确时间戳）

- **说明**
  - 先从 `000300`（沪深300）相关新闻中按关键词匹配标题与摘要；
  - 若未命中，则自动 fallback 到财新新闻进行关键词匹配。

### get_top_news

- **参数**
  - `count` (integer, 默认 20): 返回条数上限，最大 100

- **说明**
  - 聚合财新网新闻与沪深300市场新闻；
  - 按 URL 去重，按发布时间倒序排列。

## 错误处理

所有工具在失败时均返回统一格式的 JSON：

```json
{
  "error": "[get_stock_news] ...",
  "detail": "详细错误说明",
  "tool": "get_stock_news"
}
```

## 缓存策略

新闻数据通过 TTL 缓存（10 分钟）减少重复请求，提升响应速度。缓存键基于函数名与调用参数生成。

## 测试

```bash
pytest test_server.py -v
```

测试覆盖：
- 各工具正常调用与字段校验
- 参数缺失/空值错误路径
- 未知工具错误
- 缓存命中与过期
- 外部 API 异常 fallback
