# Tushare MCP Server

为 TRAE 提供 A 股金融数据的 MCP（Model Context Protocol）数据连接器。

## 功能

| 工具 | 说明 |
|---|---|
| `get_stock_basic` | 获取 A 股上市公司基本信息 |
| `get_daily_price` | 获取日线行情数据 |
| `get_income_statement` | 获取利润表 |
| `get_balance_sheet` | 获取资产负债表 |
| `get_cash_flow` | 获取现金流量表 |
| `get_financial_indicator` | 获取财务指标（ROE、毛利率等） |
| `get_daily_basic` | 获取每日基本面指标（PE、PB、市值等） |
| `search_stock` | 根据名称/代码搜索股票 |

## 前置条件

1. **Tushare Pro 账号**
   - 前往 https://tushare.pro/register 注册
   - 在个人中心获取 API Token

2. **Python 依赖**
   ```bash
   pip install tushare pandas mcp
   ```

## 配置方法

### 步骤 1：设置环境变量

复制 `.env.example` 为 `.env`，填入你的 Token：

```bash
TUSHARE_TOKEN=your_actual_token_here
```

或在启动前设置环境变量：

```powershell
# Windows PowerShell
$env:TUSHARE_TOKEN="your_actual_token_here"
```

### 步骤 2：在 TRAE 中添加 MCP Server

**TRAE IDE：**
1. 打开 **设置 → MCP Server → 添加 MCP Server**
2. 名称：`tushare`
3. 类型：`stdio`
4. 命令：
   ```
   python "d:\Quant\financial-services-main-Trae-BP\trae-financial-services\mcp-servers\tushare\server.py"
   ```
5. 点击保存

**TRAE Work：**
1. 打开 **设置 → MCP → 添加 MCP Server**
2. 按同样方式配置

### 步骤 3：验证连接

在 TRAE 中发送消息：
> 请使用 Tushare 搜索一下平安银行的基本信息

如果 MCP Server 正常工作，智能体会调用 `search_stock` 或 `get_stock_basic` 工具返回数据。

## 股票代码格式

Tushare 使用带后缀的代码格式：
- 深圳证券交易所：`000001.SZ`（主板）、`300001.SZ`（创业板）
- 上海证券交易所：`600000.SH`（主板）、`688001.SH`（科创板）
- 北京证券交易所：`430001.BJ`

## 示例调用

### 获取日线数据
```json
{
  "ts_code": "000001.SZ",
  "start_date": "20240601",
  "end_date": "20240628",
  "limit": 20
}
```

### 获取财务报表
```json
{
  "ts_code": "000001.SZ",
  "start_period": "20211231",
  "end_period": "20241231",
  "limit": 10
}
```

### 搜索股票
```json
{
  "keyword": "贵州茅台",
  "limit": 5
}
```

## 故障排查

| 问题 | 解决方案 |
|---|---|
| "TUSHARE_TOKEN 未设置" | 确认环境变量已设置，或 .env 文件存在 |
| "连接超时" | 检查网络，Tushare 服务器在国内 |
| "无数据返回" | 检查股票代码格式是否正确（需带 .SZ/.SH 后缀） |
| "权限不足" | Tushare 部分接口需要积分，免费用户可能受限 |

## 数据说明

- 数据来源：Tushare Pro 金融数据平台
- 更新频率：日线数据 T+1，财报数据按披露周期
- 覆盖范围：A 股全部上市公司
- 免费额度：Tushare 免费用户有每日调用限制，大量数据需求建议购买积分
