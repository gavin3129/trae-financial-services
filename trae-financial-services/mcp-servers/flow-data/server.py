#!/usr/bin/env python3
"""
Flow Data MCP Server
为 TRAE 提供 A 股市场资金流向数据连接器：
- 龙虎榜（每日异动个股及席位明细）
- 北向资金（沪深港通资金流向与持仓）
- 大宗交易（block trade 每日明细）

使用方式：
    python server.py

依赖：
    pip install akshare pandas mcp
"""

import os
import sys
import json
import traceback
from datetime import datetime, timedelta
from typing import Any

# MCP SDK
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

import akshare as ak
import pandas as pd

# 创建 MCP Server
app = Server("flow-data-mcp-server")


def _df_to_records(df: pd.DataFrame) -> list[dict]:
    """将 DataFrame 转换为记录列表，处理 NaN 和日期"""
    if df is None or df.empty:
        return []
    # 转换日期列
    for col in df.columns:
        if df[col].dtype == "datetime64[ns]":
            df[col] = df[col].dt.strftime("%Y-%m-%d")
    # 处理 NaN -> None：先转 object 再替换，避免 float 列把 None 转回 NaN
    df = df.astype(object).where(pd.notnull(df), None)
    return df.to_dict(orient="records")


def _make_success(tool: str, records: list[dict]) -> list[TextContent]:
    return [
        TextContent(
            type="text",
            text=json.dumps(
                {"tool": tool, "count": len(records), "data": records},
                ensure_ascii=False,
                indent=2,
            ),
        )
    ]


def _make_error(tool: str, message: str, detail: str = "") -> list[TextContent]:
    payload: dict[str, Any] = {"error": message, "tool": tool}
    if detail:
        payload["detail"] = detail
    return [
        TextContent(
            type="text",
            text=json.dumps(payload, ensure_ascii=False, indent=2),
        )
    ]


@app.list_tools()
async def list_tools() -> list[Tool]:
    """列出所有可用工具"""
    return [
        Tool(
            name="get_longhubang",
            description="获取 A 股龙虎榜数据（每日异动个股、营业部买卖明细）",
            inputSchema={
                "type": "object",
                "properties": {
                    "date": {
                        "type": "string",
                        "description": "交易日期（YYYYMMDD 格式，如 20240628）。不填则默认最近一个交易日。",
                    },
                    "market": {
                        "type": "string",
                        "description": "市场筛选：all（全部）、sh（沪市）、sz（深市）",
                        "default": "all",
                    },
                },
            },
        ),
        Tool(
            name="get_north_money",
            description="获取北向资金（沪深港通）流向或个股持仓数据",
            inputSchema={
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string",
                        "description": "股票代码（如 000001、600000）。不填则返回整体北向资金历史流向。",
                    },
                    "days": {
                        "type": "integer",
                        "description": "返回最近多少天的数据（默认 30，最大 365）",
                        "default": 30,
                    },
                },
            },
        ),
        Tool(
            name="get_big_deals",
            description="获取 A 股大宗交易（block trade）每日明细",
            inputSchema={
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string",
                        "description": "股票代码或名称（如 000001、平安银行）。不填则返回全部大宗交易。",
                    },
                    "days": {
                        "type": "integer",
                        "description": "查询最近多少天的数据（默认 30，最大 90）",
                        "default": 30,
                    },
                },
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """调用工具"""
    try:
        if name == "get_longhubang":
            return await _handle_get_longhubang(arguments)
        elif name == "get_north_money":
            return await _handle_get_north_money(arguments)
        elif name == "get_big_deals":
            return await _handle_get_big_deals(arguments)
        else:
            return _make_error(name, f"未知工具: {name}")
    except Exception as e:
        return _make_error(name, str(e), detail=traceback.format_exc())


async def _handle_get_longhubang(arguments: dict) -> list[TextContent]:
    """处理 get_longhubang 工具调用"""
    date_str = arguments.get("date", "")
    market = arguments.get("market", "all")

    # 默认取最近交易日
    if not date_str:
        trade_date = datetime.now()
        # 若当前为周末，回退到周五
        while trade_date.weekday() >= 5:
            trade_date -= timedelta(days=1)
        date_str = trade_date.strftime("%Y%m%d")
    else:
        # 简单校验格式
        try:
            datetime.strptime(date_str, "%Y%m%d")
        except ValueError:
            return _make_error(
                "get_longhubang",
                f"日期格式错误: {date_str}，请使用 YYYYMMDD 格式",
            )

    # 调用 akshare：龙虎榜详情
    try:
        df = ak.stock_lhb_detail_em(start_date=date_str, end_date=date_str)
    except Exception as e:
        # 降级尝试新浪源
        try:
            df = ak.stock_lhb_detail_daily_sina()
            # 新浪源无日期参数，需外部过滤
            if df is not None and not df.empty and "交易日" in df.columns:
                df = df[df["交易日"] == date_str]
        except Exception:
            raise e  # 抛出原始异常

    if df is None or df.empty:
        return _make_success("get_longhubang", [])

    # 市场过滤（基于代码前缀）
    if market.lower() == "sh":
        # 沪市主板 60/68/69 开头，或包含 "沪"
        if "代码" in df.columns:
            df = df[df["代码"].astype(str).str.startswith(("60", "68", "69"))]
        elif "股票代码" in df.columns:
            df = df[df["股票代码"].astype(str).str.startswith(("60", "68", "69"))]
    elif market.lower() == "sz":
        if "代码" in df.columns:
            df = df[df["代码"].astype(str).str.startswith(("00", "30", "20"))]
        elif "股票代码" in df.columns:
            df = df[df["股票代码"].astype(str).str.startswith(("00", "30", "20"))]

    records = _df_to_records(df)
    return _make_success("get_longhubang", records)


async def _handle_get_north_money(arguments: dict) -> list[TextContent]:
    """处理 get_north_money 工具调用"""
    symbol = arguments.get("symbol", "")
    days = arguments.get("days", 30)

    # 限制天数范围
    days = max(1, min(int(days), 365))

    if symbol:
        # 个股北向持仓明细
        try:
            df = ak.stock_hsgt_individual_em(symbol=symbol)
        except Exception as e:
            return _make_error(
                "get_north_money",
                f"获取个股 {symbol} 北向资金数据失败: {e}",
            )
    else:
        # 整体北向资金流向
        try:
            df = ak.stock_hsgt_hist_em(symbol="北向资金")
        except Exception as e:
            # 降级尝试其他 symbol
            for fallback in ["沪股通", "深股通"]:
                try:
                    df = ak.stock_hsgt_hist_em(symbol=fallback)
                    break
                except Exception:
                    continue
            else:
                return _make_error(
                    "get_north_money",
                    f"获取北向资金整体流向失败: {e}",
                )

    if df is None or df.empty:
        return _make_success("get_north_money", [])

    # 取最近 N 条
    df = df.tail(days).reset_index(drop=True)
    records = _df_to_records(df)
    return _make_success("get_north_money", records)


async def _handle_get_big_deals(arguments: dict) -> list[TextContent]:
    """处理 get_big_deals 工具调用"""
    symbol = arguments.get("symbol", "")
    days = arguments.get("days", 30)

    days = max(1, min(int(days), 90))

    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)

    # 去除周末简化处理
    start_date_str = start_date.strftime("%Y%m%d")
    end_date_str = end_date.strftime("%Y%m%d")

    try:
        df = ak.stock_dzjy_mrmx(
            symbol="A股", start_date=start_date_str, end_date=end_date_str
        )
    except Exception as e:
        return _make_error(
            "get_big_deals",
            f"获取大宗交易数据失败: {e}",
        )

    if df is None or df.empty:
        return _make_success("get_big_deals", [])

    # 按 symbol 过滤
    if symbol:
        symbol_str = str(symbol).strip()
        mask = pd.Series(False, index=df.index)
        for col in ["代码", "股票代码", "证券代码", "名称", "股票名称", "证券名称"]:
            if col in df.columns:
                mask = mask | df[col].astype(str).str.contains(symbol_str, na=False)
        df = df[mask]

    records = _df_to_records(df)
    return _make_success("get_big_deals", records)


async def main():
    """主入口"""
    # 验证 akshare 可用性
    try:
        ak.__version__
        print("Flow Data MCP Server 启动成功", file=sys.stderr)
    except Exception as e:
        print(f"akshare 加载失败: {e}", file=sys.stderr)
        sys.exit(1)

    async with stdio_server() as streams:
        await app.run(streams[0], streams[1], app.create_initialization_options())


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
