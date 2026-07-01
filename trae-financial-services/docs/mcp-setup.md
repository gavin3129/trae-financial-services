# TRAE MCP 配置指南

## 什么是 MCP？

MCP（Model Context Protocol）是一种协议，允许 AI 模型访问外部工具和服务。通过 MCP Server，TRAE 的智能体可以调用外部数据源（如 Tushare 金融数据）。

## 已实现的 MCP Server

### 1. Tushare MCP Server

**路径**：`mcp-servers/tushare/server.py`

**提供工具**：
- 股票基本信息查询
- 日线行情数据
- 财务报表（利润表、资产负债表、现金流量表）
- 财务指标（ROE、毛利率、PE、PB 等）
- 股票搜索

### 2. 东方财富新闻 MCP Server

**路径**：`mcp-servers/eastmoney-news/server.py`

**提供工具**：
- `get_stock_news(symbol, days=7)` — 个股新闻
- `get_industry_news(keyword, days=7)` — 行业新闻
- `get_top_news(count=20)` — 财经头条

**依赖**：`pip install akshare pandas mcp`

### 3. 龙虎榜与北向资金 MCP Server

**路径**：`mcp-servers/flow-data/server.py`

**提供工具**：
- `get_longhubang(date, market='all')` — 龙虎榜
- `get_north_money(symbol=None, days=30)` — 北向资金
- `get_big_deals(symbol, days=30)` — 大宗交易

**依赖**：`pip install akshare pandas mcp`

### 4. 港股/美股 MCP Server

**路径**：`mcp-servers/global-markets/server.py`

**提供工具**：
- `get_hk_quote(symbol)` — 港股行情（支持 0700 → 00700.HK 自动转换）
- `get_us_quote(symbol)` — 美股行情
- `get_global_index()` — 全球主要股指

**依赖**：`pip install akshare pandas mcp yfinance`

## 在 TRAE 中添加 MCP Server

### TRAE IDE

1. 打开 **设置**（Ctrl+, 或 Cmd+,）
2. 找到 **MCP Server** 选项
3. 点击 **添加 MCP Server**
4. 填写配置：

| 名称 | 类型 | 命令 |
|---|---|---|
| `tushare` | `stdio` | `python "完整路径\trae-financial-services\mcp-servers\tushare\server.py"` |
| `eastmoney-news` | `stdio` | `python "完整路径\trae-financial-services\mcp-servers\eastmoney-news\server.py"` |
| `flow-data` | `stdio` | `python "完整路径\trae-financial-services\mcp-servers\flow-data\server.py"` |
| `global-markets` | `stdio` | `python "完整路径\trae-financial-services\mcp-servers\global-markets\server.py"` |

5. 点击 **保存**

### TRAE Work

1. 打开 **设置**
2. 找到 **MCP** 选项
3. 点击 **添加 MCP Server**
4. 同样配置为 stdio 类型，参照上表填写对应路径

## 环境变量配置

MCP Server 需要 `TUSHARE_TOKEN` 环境变量。推荐方式：

### 方式 1：.env 文件（推荐）

在项目根目录创建 `.env` 文件：
```
TUSHARE_TOKEN=your_actual_token
```

### 方式 2：系统环境变量

**Windows PowerShell：**
```powershell
[Environment]::SetEnvironmentVariable("TUSHARE_TOKEN", "your_token", "User")
```

**macOS/Linux：**
```bash
export TUSHARE_TOKEN=your_token
```

## 验证 MCP 是否正常工作

添加 MCP Server 后，在 TRAE 中创建一个新对话，发送：

> 请搜索一下贵州茅台的股票代码

如果 MCP 工作正常，智能体会返回搜索结果。

## 故障排查

### 问题 1：MCP Server 显示"未连接"

**原因**：
- Python 环境未配置
- server.py 路径错误
- 依赖未安装

**解决**：
```bash
pip install tushare pandas mcp
python mcp-servers/tushare/server.py
```

### 问题 2：调用工具时返回错误

**原因**：
- TUSHARE_TOKEN 未设置
- 股票代码格式错误

**解决**：
- 确认 .env 文件存在且 Token 正确
- 股票代码格式：`000001.SZ` 或 `600000.SH`

### 问题 3：无数据返回

**原因**：
- Tushare 免费用户接口受限
- 查询日期范围错误
- akshare 数据源维护中（东方财富/新浪接口偶尔调整）

**解决**：
- 检查 Tushare 积分余额
- 确认日期格式为 YYYYMMDD
- 对于 akshare 类 MCP，等待几分钟后重试，或检查 akshare 版本：`pip install -U akshare`

### 问题 4：akshare MCP Server 启动失败

**原因**：
- `akshare` 未安装或版本过旧
- 网络环境问题导致 akshare 初始化失败

**解决**：
```bash
pip install -U akshare pandas mcp
# 对于 global-markets 还需
pip install yfinance
```

## 扩展：添加更多 MCP Server

### Wind MCP Server（预留）

如需接入 Wind 金融终端数据：
1. 安装 Wind API：`pip install WindPy`
2. 配置 Wind 账号密码
3. 参考 `mcp-servers/wind/` 目录（待实现）

### 自定义 MCP Server

参考 Tushare MCP Server 的结构，使用 `mcp` Python SDK 创建自己的数据连接器：

```python
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

app = Server("my-mcp-server")

@app.list_tools()
async def list_tools() -> list[Tool]:
    return [Tool(name="my_tool", description="...", inputSchema={...})]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    # 实现工具逻辑
    return [TextContent(type="text", text="result")]
```
