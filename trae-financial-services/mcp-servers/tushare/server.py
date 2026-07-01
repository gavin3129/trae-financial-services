#!/usr/bin/env python3
"""
Tushare MCP Server
为 TRAE 提供 A股行情、财务数据、宏观数据的 MCP 数据连接器

使用方式：
    python server.py
    
环境变量：
    TUSHARE_TOKEN — Tushare Pro API Token（必需）
"""

import os
import sys
import json
from datetime import datetime, timedelta
from typing import Any

# MCP SDK
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

import tushare as ts
import pandas as pd

# 全局 Tushare Pro 实例
_ts_pro = None


def get_ts_pro():
    """获取或初始化 Tushare Pro 实例"""
    global _ts_pro
    if _ts_pro is None:
        token = os.environ.get("TUSHARE_TOKEN", "")
        if not token:
            raise RuntimeError(
                "TUSHARE_TOKEN 环境变量未设置。请在 .env 文件中设置或在启动前 export。"
            )
        _ts_pro = ts.pro_api(token)
    return _ts_pro


# 创建 MCP Server
app = Server("tushare-mcp-server")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """列出所有可用工具"""
    return [
        Tool(
            name="get_stock_basic",
            description="获取 A 股上市公司基本信息（名称、行业、上市日期等）",
            inputSchema={
                "type": "object",
                "properties": {
                    "ts_code": {
                        "type": "string",
                        "description": "股票代码（如 000001.SZ, 600000.SH）。支持逗号分隔多个代码。"
                    },
                    "name": {
                        "type": "string",
                        "description": "股票名称模糊查询"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "返回记录数上限（默认 100，最大 5000）",
                        "default": 100
                    }
                }
            }
        ),
        Tool(
            name="get_daily_price",
            description="获取 A 股日线行情数据（开盘价、收盘价、最高价、最低价、成交量、成交额等）",
            inputSchema={
                "type": "object",
                "properties": {
                    "ts_code": {
                        "type": "string",
                        "description": "股票代码（如 000001.SZ, 600000.SH）。支持逗号分隔多个代码。"
                    },
                    "trade_date": {
                        "type": "string",
                        "description": "交易日期（YYYYMMDD 格式，如 20240628）。不填则返回最近数据。"
                    },
                    "start_date": {
                        "type": "string",
                        "description": "开始日期（YYYYMMDD）"
                    },
                    "end_date": {
                        "type": "string",
                        "description": "结束日期（YYYYMMDD，默认今天）"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "返回记录数上限（默认 100）",
                        "default": 100
                    }
                },
                "required": ["ts_code"]
            }
        ),
        Tool(
            name="get_income_statement",
            description="获取上市公司利润表数据（营业收入、营业成本、净利润等）",
            inputSchema={
                "type": "object",
                "properties": {
                    "ts_code": {
                        "type": "string",
                        "description": "股票代码（如 000001.SZ）"
                    },
                    "period": {
                        "type": "string",
                        "description": "报告期（如 20241231 表示 2024 年报，20240630 表示 2024 中报）"
                    },
                    "start_period": {
                        "type": "string",
                        "description": "开始报告期"
                    },
                    "end_period": {
                        "type": "string",
                        "description": "结束报告期"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "返回记录数上限（默认 20）",
                        "default": 20
                    }
                },
                "required": ["ts_code"]
            }
        ),
        Tool(
            name="get_balance_sheet",
            description="获取上市公司资产负债表数据（总资产、总负债、股东权益等）",
            inputSchema={
                "type": "object",
                "properties": {
                    "ts_code": {
                        "type": "string",
                        "description": "股票代码（如 000001.SZ）"
                    },
                    "period": {
                        "type": "string",
                        "description": "报告期（YYYYMMDD）"
                    },
                    "start_period": {
                        "type": "string",
                        "description": "开始报告期"
                    },
                    "end_period": {
                        "type": "string",
                        "description": "结束报告期"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "返回记录数上限（默认 20）",
                        "default": 20
                    }
                },
                "required": ["ts_code"]
            }
        ),
        Tool(
            name="get_cash_flow",
            description="获取上市公司现金流量表数据（经营/投资/筹资活动现金流）",
            inputSchema={
                "type": "object",
                "properties": {
                    "ts_code": {
                        "type": "string",
                        "description": "股票代码（如 000001.SZ）"
                    },
                    "period": {
                        "type": "string",
                        "description": "报告期（YYYYMMDD）"
                    },
                    "start_period": {
                        "type": "string",
                        "description": "开始报告期"
                    },
                    "end_period": {
                        "type": "string",
                        "description": "结束报告期"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "返回记录数上限（默认 20）",
                        "default": 20
                    }
                },
                "required": ["ts_code"]
            }
        ),
        Tool(
            name="get_financial_indicator",
            description="获取上市公司财务指标数据（ROE、毛利率、净利率、资产负债率等）",
            inputSchema={
                "type": "object",
                "properties": {
                    "ts_code": {
                        "type": "string",
                        "description": "股票代码（如 000001.SZ）"
                    },
                    "period": {
                        "type": "string",
                        "description": "报告期（YYYYMMDD）"
                    },
                    "start_period": {
                        "type": "string",
                        "description": "开始报告期"
                    },
                    "end_period": {
                        "type": "string",
                        "description": "结束报告期"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "返回记录数上限（默认 20）",
                        "default": 20
                    }
                },
                "required": ["ts_code"]
            }
        ),
        Tool(
            name="get_daily_basic",
            description="获取 A 股每日基本面指标（换手率、市盈率、市净率、总市值等）",
            inputSchema={
                "type": "object",
                "properties": {
                    "ts_code": {
                        "type": "string",
                        "description": "股票代码（如 000001.SZ）"
                    },
                    "trade_date": {
                        "type": "string",
                        "description": "交易日期（YYYYMMDD，默认最近交易日）"
                    },
                    "start_date": {
                        "type": "string",
                        "description": "开始日期"
                    },
                    "end_date": {
                        "type": "string",
                        "description": "结束日期"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "返回记录数上限（默认 100）",
                        "default": 100
                    }
                },
                "required": ["ts_code"]
            }
        ),
        Tool(
            name="search_stock",
            description="根据名称或代码搜索 A 股股票",
            inputSchema={
                "type": "object",
                "properties": {
                    "keyword": {
                        "type": "string",
                        "description": "搜索关键词（股票名称或代码）"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "返回记录数上限（默认 10）",
                        "default": 10
                    }
                },
                "required": ["keyword"]
            }
        )
    ]


def _df_to_records(df: pd.DataFrame) -> list[dict]:
    """将 DataFrame 转换为记录列表，处理 NaN 和日期"""
    if df is None or df.empty:
        return []
    # 处理 NaN
    df = df.where(pd.notnull(df), None)
    # 转换日期列
    for col in df.columns:
        if df[col].dtype == 'datetime64[ns]':
            df[col] = df[col].dt.strftime('%Y-%m-%d')
    return df.to_dict(orient='records')


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """调用工具"""
    pro = get_ts_pro()
    
    try:
        if name == "get_stock_basic":
            ts_code = arguments.get("ts_code", "")
            name_kw = arguments.get("name", "")
            limit = arguments.get("limit", 100)
            
            kwargs = {"limit": limit}
            if ts_code:
                kwargs["ts_code"] = ts_code
            if name_kw:
                kwargs["name"] = name_kw
                
            df = pro.stock_basic(**kwargs)
            records = _df_to_records(df)
            return [TextContent(type="text", text=json.dumps({
                "tool": name,
                "count": len(records),
                "data": records
            }, ensure_ascii=False, indent=2))]
        
        elif name == "get_daily_price":
            ts_code = arguments["ts_code"]
            trade_date = arguments.get("trade_date", "")
            start_date = arguments.get("start_date", "")
            end_date = arguments.get("end_date", "")
            limit = arguments.get("limit", 100)
            
            kwargs = {"ts_code": ts_code, "limit": limit}
            if trade_date:
                kwargs["trade_date"] = trade_date
            if start_date:
                kwargs["start_date"] = start_date
            if end_date:
                kwargs["end_date"] = end_date
            
            df = pro.daily(**kwargs)
            records = _df_to_records(df)
            return [TextContent(type="text", text=json.dumps({
                "tool": name,
                "count": len(records),
                "data": records
            }, ensure_ascii=False, indent=2))]
        
        elif name == "get_income_statement":
            ts_code = arguments["ts_code"]
            period = arguments.get("period", "")
            start_period = arguments.get("start_period", "")
            end_period = arguments.get("end_period", "")
            limit = arguments.get("limit", 20)
            
            kwargs = {"ts_code": ts_code, "limit": limit}
            if period:
                kwargs["end_date"] = period
            if start_period:
                kwargs["start_date"] = start_period
            if end_period:
                kwargs["end_date"] = end_period
            
            df = pro.income(**kwargs)
            records = _df_to_records(df)
            return [TextContent(type="text", text=json.dumps({
                "tool": name,
                "count": len(records),
                "data": records
            }, ensure_ascii=False, indent=2))]
        
        elif name == "get_balance_sheet":
            ts_code = arguments["ts_code"]
            period = arguments.get("period", "")
            start_period = arguments.get("start_period", "")
            end_period = arguments.get("end_period", "")
            limit = arguments.get("limit", 20)
            
            kwargs = {"ts_code": ts_code, "limit": limit}
            if period:
                kwargs["end_date"] = period
            if start_period:
                kwargs["start_date"] = start_period
            if end_period:
                kwargs["end_date"] = end_period
            
            df = pro.balancesheet(**kwargs)
            records = _df_to_records(df)
            return [TextContent(type="text", text=json.dumps({
                "tool": name,
                "count": len(records),
                "data": records
            }, ensure_ascii=False, indent=2))]
        
        elif name == "get_cash_flow":
            ts_code = arguments["ts_code"]
            period = arguments.get("period", "")
            start_period = arguments.get("start_period", "")
            end_period = arguments.get("end_period", "")
            limit = arguments.get("limit", 20)
            
            kwargs = {"ts_code": ts_code, "limit": limit}
            if period:
                kwargs["end_date"] = period
            if start_period:
                kwargs["start_date"] = start_period
            if end_period:
                kwargs["end_date"] = end_period
            
            df = pro.cashflow(**kwargs)
            records = _df_to_records(df)
            return [TextContent(type="text", text=json.dumps({
                "tool": name,
                "count": len(records),
                "data": records
            }, ensure_ascii=False, indent=2))]
        
        elif name == "get_financial_indicator":
            ts_code = arguments["ts_code"]
            period = arguments.get("period", "")
            start_period = arguments.get("start_period", "")
            end_period = arguments.get("end_period", "")
            limit = arguments.get("limit", 20)
            
            kwargs = {"ts_code": ts_code, "limit": limit}
            if period:
                kwargs["end_date"] = period
            if start_period:
                kwargs["start_date"] = start_period
            if end_period:
                kwargs["end_date"] = end_period
            
            df = pro.fina_indicator(**kwargs)
            records = _df_to_records(df)
            return [TextContent(type="text", text=json.dumps({
                "tool": name,
                "count": len(records),
                "data": records
            }, ensure_ascii=False, indent=2))]
        
        elif name == "get_daily_basic":
            ts_code = arguments["ts_code"]
            trade_date = arguments.get("trade_date", "")
            start_date = arguments.get("start_date", "")
            end_date = arguments.get("end_date", "")
            limit = arguments.get("limit", 100)
            
            kwargs = {"ts_code": ts_code, "limit": limit}
            if trade_date:
                kwargs["trade_date"] = trade_date
            if start_date:
                kwargs["start_date"] = start_date
            if end_date:
                kwargs["end_date"] = end_date
            
            df = pro.daily_basic(**kwargs)
            records = _df_to_records(df)
            return [TextContent(type="text", text=json.dumps({
                "tool": name,
                "count": len(records),
                "data": records
            }, ensure_ascii=False, indent=2))]
        
        elif name == "search_stock":
            keyword = arguments["keyword"]
            limit = arguments.get("limit", 10)
            
            # 先用名称搜索
            df = pro.stock_basic(name=keyword, limit=limit)
            if df is None or df.empty:
                # 再用代码搜索
                df = pro.stock_basic(ts_code=keyword, limit=limit)
            
            records = _df_to_records(df)
            return [TextContent(type="text", text=json.dumps({
                "tool": name,
                "count": len(records),
                "data": records
            }, ensure_ascii=False, indent=2))]
        
        else:
            return [TextContent(type="text", text=json.dumps({
                "error": f"未知工具: {name}"
            }, ensure_ascii=False))]
    
    except Exception as e:
        return [TextContent(type="text", text=json.dumps({
            "error": str(e),
            "tool": name
        }, ensure_ascii=False))]


async def main():
    """主入口"""
    # 验证 token
    try:
        pro = get_ts_pro()
        # 简单测试调用
        pro.trade_cal(exchange="", limit=1)
        print("Tushare MCP Server 启动成功", file=sys.stderr)
    except Exception as e:
        print(f"Tushare 连接失败: {e}", file=sys.stderr)
        sys.exit(1)
    
    async with stdio_server() as streams:
        await app.run(streams[0], streams[1], app.create_initialization_options())


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
