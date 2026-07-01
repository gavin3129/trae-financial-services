# Flow Data MCP Server

A 股市场资金流向数据 MCP 服务器，基于 [akshare](https://www.akshare.xyz/) 提供：

- **龙虎榜** — 每日异动个股及营业部买卖明细
- **北向资金** — 沪深港通资金流向与个股持仓
- **大宗交易** — Block Trade 每日明细

## 目录结构

```
flow-data/
├── server.py      # MCP Server 主程序
├── test_server.py # pytest 测试套件
└── README.md      # 本文件
```

## 环境准备

```bash
# 1. 确保已安装依赖
pip install akshare pandas mcp

# 2. 验证 akshare 可用
python -c "import akshare; print(akshare.__version__)"
```

## 启动方式

```bash
# 直接运行（stdio 模式，供 MCP Client 连接）
python server.py
```

## 可用工具

### 1. `get_longhubang`

获取 A 股龙虎榜数据（每日异动个股、营业部买卖明细）。

**参数：**

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `date` | string | 否 | 交易日期（YYYYMMDD，如 `20240628`）。不填则默认最近交易日。 |
| `market` | string | 否 | 市场筛选：`all`（全部，默认）、`sh`（沪市）、`sz`（深市）。 |

**示例输出：**

```json
{
  "tool": "get_longhubang",
  "count": 3,
  "data": [
    {
      "代码": "000001",
      "名称": "平安银行",
      "上榜原因": "日涨幅偏离值达到7%的前5只证券",
      ...
    }
  ]
}
```

### 2. `get_north_money`

获取北向资金（沪深港通）流向或个股持仓数据。

**参数：**

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `symbol` | string | 否 | 股票代码（如 `000001`、`600000`）。不填则返回整体北向资金历史流向。 |
| `days` | integer | 否 | 返回最近多少天的数据（默认 `30`，最大 `365`）。 |

**示例调用（整体流向）：**

```json
{
  "symbol": null,
  "days": 10
}
```

**示例调用（个股持仓）：**

```json
{
  "symbol": "000001",
  "days": 30
}
```

### 3. `get_big_deals`

获取 A 股大宗交易（block trade）每日明细。

**参数：**

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `symbol` | string | 否 | 股票代码或名称（如 `000001`、`平安银行`）。不填则返回全部大宗交易。 |
| `days` | integer | 否 | 查询最近多少天的数据（默认 `30`，最大 `90`）。 |

**示例调用：**

```json
{
  "symbol": "000001",
  "days": 7
}
```

## 错误处理

所有工具在异常时均返回 JSON 格式错误信息：

```json
{
  "error": "错误描述",
  "tool": "工具名",
  "detail": "详细堆栈（如有）"
}
```

常见错误场景：

- **日期格式错误**：`get_longhubang` 的 `date` 不是 `YYYYMMDD` 格式
- **数据源临时不可用**：akshare 依赖东方财富等网站，偶有网络波动，server 已内置降级逻辑
- **参数越界**：`days` 超出范围会被自动裁剪到合法区间

## 测试

```bash
# 运行全部测试（至少 6 个用例）
pytest test_server.py -v
```

测试覆盖：

- 每个工具的正常调用路径
- 参数边界值处理
- 空结果返回
- 异常输入的错误格式
- 未知工具的兜底处理
- akshare 数据获取失败的降级/错误包装

## 与 Tushare MCP Server 的关系

本项目代码风格与接口规范参考了同目录下的 `tushare/server.py`，保持一致的 MCP SDK 使用方式（`Server`、`stdio_server`、`Tool`、`TextContent`），方便统一接入 TRAE 的 MCP Client。
