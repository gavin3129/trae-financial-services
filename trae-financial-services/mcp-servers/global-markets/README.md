# Global Markets MCP Server

为 TRAE 提供港股、美股及全球主要股指实时行情的 MCP 数据连接器。

## 功能特性

- **港股行情** (`get_hk_quote`): 支持 00700.HK、0700 或中文名称查询，自动标准化代码格式。
- **美股行情** (`get_us_quote`): 支持 AAPL、TSLA 等美股代码，akshare 失败时自动 fallback 到 yfinance。
- **全球股指** (`get_global_index`): 获取标普500、纳斯达克、恒生指数、日经225、上证综指等主要指数。

## 环境要求

- Python >= 3.10
- 已安装依赖：`akshare`, `mcp`, `pandas`
- 可选依赖：`yfinance`（作为美股/港股 fallback 数据源）

## 安装

```bash
# 进入项目目录
cd trae-financial-services/mcp-servers/global-markets

# 安装核心依赖
pip install akshare mcp pandas

# 可选：安装 yfinance 以启用 fallback
pip install yfinance
```

## 运行

```bash
python server.py
```

服务器以 `stdio` 模式运行，专为 MCP 客户端设计。

## MCP 工具列表

### 1. `get_hk_quote`

获取港股实时行情。

**参数：**

| 字段   | 类型   | 必填 | 说明                                   |
|--------|--------|------|----------------------------------------|
| symbol | string | 是   | 港股代码，如 `00700.HK`、`0700`、腾讯 |

**示例调用：**

```json
{
  "symbol": "0700"
}
```

**返回示例：**

```json
{
  "tool": "get_hk_quote",
  "symbol": "00700.HK",
  "count": 1,
  "source": "stock_hk_spot_em",
  "data": [
    {
      "代码": "00700",
      "名称": "腾讯控股",
      "最新价": 385.2,
      "涨跌幅": 1.23,
      ...
    }
  ]
}
```

### 2. `get_us_quote`

获取美股实时行情。

**参数：**

| 字段   | 类型   | 必填 | 说明                          |
|--------|--------|------|-------------------------------|
| symbol | string | 是   | 美股代码，如 `AAPL`、`TSLA` |

**示例调用：**

```json
{
  "symbol": "AAPL"
}
```

**返回示例：**

```json
{
  "tool": "get_us_quote",
  "symbol": "AAPL",
  "count": 1,
  "source": "stock_us_spot_em",
  "data": [
    {
      "代码": "AAPL",
      "名称": "苹果",
      "最新价": 189.52,
      ...
    }
  ]
}
```

### 3. `get_global_index`

获取全球主要股指实时行情。

**参数：** 无

**示例调用：**

```json
{}
```

**返回示例：**

```json
{
  "tool": "get_global_index",
  "count": 30,
  "source": "index_global_spot_em",
  "data": [
    {"代码": "SPX", "名称": "标普500", "最新价": 5200.0, "涨跌幅": 0.45},
    {"代码": "NDX", "名称": "纳斯达克", "最新价": 18000.0, "涨跌幅": 0.62},
    {"代码": "HSI", "名称": "恒生指数", "最新价": 17500.0, "涨跌幅": -0.12}
    ...
  ]
}
```

## 错误处理

所有工具在失败时返回标准错误 JSON：

```json
{
  "error": "错误简述",
  "detail": "详细错误信息"
}
```

常见错误场景：
- 网络连接失败（会自动尝试 fallback 数据源）
- 股票代码不存在
- 参数缺失（如 symbol 为空）

## 测试

```bash
pip install pytest pytest-asyncio
pytest test_server.py -v
```

## 架构说明

- **数据源优先级（港股）**: `stock_hk_spot_em` -> `stock_hk_spot` -> `stock_zh_ah_spot` -> `yfinance`
- **数据源优先级（美股）**: `stock_us_spot_em` -> `stock_us_spot` -> `yfinance`
- **数据源优先级（全球指数）**: `index_global_spot_em` -> `index_global_hist_em`

## 许可证

MIT
