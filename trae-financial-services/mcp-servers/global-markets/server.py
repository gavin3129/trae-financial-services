#!/usr/bin/env python3
"""
Global Markets MCP Server
为 TRAE 提供港股、美股及全球主要股指行情的 MCP 数据连接器

使用方式：
    python server.py

依赖：
    pip install akshare mcp pandas
    # 可选 fallback
    pip install yfinance
"""

import os
import sys
import json
import re
from typing import Any

import pandas as pd

# MCP SDK
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# akshare
import akshare as ak

# 可选 yfinance fallback
try:
    import yfinance as yf
    _HAS_YFINANCE = True
except ImportError:
    _HAS_YFINANCE = False

# 创建 MCP Server
app = Server("global-markets-mcp-server")


# ---------------------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------------------

def _df_to_records(df: pd.DataFrame) -> list[dict]:
    """将 DataFrame 转换为记录列表，处理 NaN 和日期"""
    if df is None or df.empty:
        return []
    df = df.where(pd.notnull(df), None)
    for col in df.columns:
        if df[col].dtype == "datetime64[ns]":
            df[col] = df[col].dt.strftime("%Y-%m-%d %H:%M:%S")
    return df.to_dict(orient="records")


def _normalize_hk_symbol(symbol: str) -> str:
    """
    标准化港股代码格式：
      0700    -> 00700.HK
      00700   -> 00700.HK
      00700.HK -> 00700.HK
      腾讯    -> 腾讯（保留原样，用于名称搜索）
    """
    if not symbol or not isinstance(symbol, str):
        return symbol
    s = symbol.strip().upper()
    # 已经是标准格式
    if re.match(r"^\d{5}\.HK$", s):
        return s
    # 纯数字，补零到5位
    if s.isdigit():
        return f"{int(s):05d}.HK"
    # 带.HK后缀但前面不足5位，如 700.HK -> 00700.HK
    m = re.match(r"^(\d+)\.HK$", s)
    if m:
        return f"{int(m.group(1)):05d}.HK"
    return s


def _filter_df_by_code_or_name(df: pd.DataFrame, keyword: str, code_col: str = "代码", name_col: str = "名称") -> pd.DataFrame:
    """按代码或名称过滤 DataFrame"""
    if df is None or df.empty:
        return df
    keyword = keyword.strip()
    # 先尝试精确匹配代码
    mask_code = df[code_col].astype(str).str.strip().str.upper() == keyword.upper()
    if mask_code.any():
        return df[mask_code]
    # 再尝试包含匹配名称
    mask_name = df[name_col].astype(str).str.contains(keyword, case=False, na=False)
    if mask_name.any():
        return df[mask_name]
    return df.iloc[0:0]  # 空 DataFrame 保持列结构


# ---------------------------------------------------------------------------
# 数据获取函数（带 fallback）
# ---------------------------------------------------------------------------

def _get_hk_quote_from_akshare(symbol: str) -> dict:
    """通过 akshare 获取港股行情（多层 fallback）"""
    normalized = _normalize_hk_symbol(symbol)
    errors = []

    # 尝试 1: stock_hk_spot_em（东方财富）
    try:
        df = ak.stock_hk_spot_em()
        result = _filter_df_by_code_or_name(df, normalized)
        if not result.empty:
            return {"source": "stock_hk_spot_em", "data": _df_to_records(result)}
        errors.append("stock_hk_spot_em: 未找到该股票")
    except Exception as e:
        errors.append(f"stock_hk_spot_em: {e}")

    # 尝试 2: stock_hk_spot（新浪财经）
    try:
        df = ak.stock_hk_spot()
        # stock_hk_spot 的代码列是纯数字5位，不含 .HK
        search_key = normalized.replace(".HK", "")
        result = _filter_df_by_code_or_name(df, search_key, code_col="代码", name_col="中文名称")
        if not result.empty:
            return {"source": "stock_hk_spot", "data": _df_to_records(result)}
        errors.append("stock_hk_spot: 未找到该股票")
    except Exception as e:
        errors.append(f"stock_hk_spot: {e}")

    # 尝试 3: stock_zh_ah_spot（A+H股，部分港股可用）
    try:
        df = ak.stock_zh_ah_spot()
        result = _filter_df_by_code_or_name(df, normalized.replace(".HK", ""))
        if not result.empty:
            return {"source": "stock_zh_ah_spot", "data": _df_to_records(result)}
        errors.append("stock_zh_ah_spot: 未找到该股票")
    except Exception as e:
        errors.append(f"stock_zh_ah_spot: {e}")

    raise RuntimeError("; ".join(errors))


def _get_hk_quote_from_yfinance(symbol: str) -> dict:
    """通过 yfinance 获取港股行情"""
    if not _HAS_YFINANCE:
        raise RuntimeError("yfinance 未安装，无法使用 fallback")
    normalized = _normalize_hk_symbol(symbol)
    ticker = yf.Ticker(normalized)
    info = ticker.info or {}
    hist = ticker.history(period="1d", interval="1d")

    record = {
        "symbol": normalized,
        "name": info.get("shortName") or info.get("longName"),
        "currency": info.get("currency"),
        "market_price": info.get("regularMarketPrice"),
        "previous_close": info.get("regularMarketPreviousClose"),
        "open": info.get("regularMarketOpen"),
        "high": info.get("regularMarketDayHigh"),
        "low": info.get("regularMarketDayLow"),
        "volume": info.get("regularMarketVolume"),
        "market_cap": info.get("marketCap"),
        "fifty_two_week_high": info.get("fiftyTwoWeekHigh"),
        "fifty_two_week_low": info.get("fiftyTwoWeekLow"),
    }

    if not hist.empty:
        record["latest_close"] = float(hist["Close"].iloc[-1]) if pd.notna(hist["Close"].iloc[-1]) else None
        record["latest_volume"] = int(hist["Volume"].iloc[-1]) if pd.notna(hist["Volume"].iloc[-1]) else None

    # 过滤掉 None 值，保持简洁
    record = {k: v for k, v in record.items() if v is not None}
    if not record:
        raise RuntimeError("yfinance 返回数据为空")
    return {"source": "yfinance", "data": [record]}


def _get_us_quote_from_akshare(symbol: str) -> dict:
    """通过 akshare 获取美股行情"""
    symbol = symbol.strip().upper()
    errors = []

    # 尝试 1: stock_us_spot_em（东方财富）
    try:
        df = ak.stock_us_spot_em()
        result = _filter_df_by_code_or_name(df, symbol)
        if not result.empty:
            return {"source": "stock_us_spot_em", "data": _df_to_records(result)}
        errors.append("stock_us_spot_em: 未找到该股票")
    except Exception as e:
        errors.append(f"stock_us_spot_em: {e}")

    # 尝试 2: stock_us_spot（新浪财经，数据量很大，较慢）
    try:
        df = ak.stock_us_spot()
        result = _filter_df_by_code_or_name(df, symbol)
        if not result.empty:
            return {"source": "stock_us_spot", "data": _df_to_records(result)}
        errors.append("stock_us_spot: 未找到该股票")
    except Exception as e:
        errors.append(f"stock_us_spot: {e}")

    raise RuntimeError("; ".join(errors))


def _get_us_quote_from_yfinance(symbol: str) -> dict:
    """通过 yfinance 获取美股行情"""
    if not _HAS_YFINANCE:
        raise RuntimeError("yfinance 未安装，无法使用 fallback")
    symbol = symbol.strip().upper()
    ticker = yf.Ticker(symbol)
    info = ticker.info or {}
    hist = ticker.history(period="1d", interval="1d")

    record = {
        "symbol": symbol,
        "name": info.get("shortName") or info.get("longName"),
        "currency": info.get("currency"),
        "market_price": info.get("regularMarketPrice"),
        "previous_close": info.get("regularMarketPreviousClose"),
        "open": info.get("regularMarketOpen"),
        "high": info.get("regularMarketDayHigh"),
        "low": info.get("regularMarketDayLow"),
        "volume": info.get("regularMarketVolume"),
        "market_cap": info.get("marketCap"),
        "pe_ratio": info.get("trailingPE"),
        "eps": info.get("trailingEps"),
        "fifty_two_week_high": info.get("fiftyTwoWeekHigh"),
        "fifty_two_week_low": info.get("fiftyTwoWeekLow"),
    }

    if not hist.empty:
        record["latest_close"] = float(hist["Close"].iloc[-1]) if pd.notna(hist["Close"].iloc[-1]) else None
        record["latest_volume"] = int(hist["Volume"].iloc[-1]) if pd.notna(hist["Volume"].iloc[-1]) else None

    record = {k: v for k, v in record.items() if v is not None}
    if not record:
        raise RuntimeError("yfinance 返回数据为空")
    return {"source": "yfinance", "data": [record]}


def _get_global_index() -> dict:
    """获取全球主要股指行情"""
    errors = []

    # 尝试 1: index_global_spot_em（东方财富，推荐）
    try:
        df = ak.index_global_spot_em()
        if not df.empty:
            return {"source": "index_global_spot_em", "data": _df_to_records(df)}
        errors.append("index_global_spot_em: 返回数据为空")
    except Exception as e:
        errors.append(f"index_global_spot_em: {e}")

    # 尝试 2: index_global_hist_em（历史数据，取最新一天）
    try:
        # 全球指数代码表
        name_df = ak.index_global_name_table()
        all_records = []
        for _, row in name_df.head(20).iterrows():  # 取前20个指数避免太慢
            try:
                code = row["代码"]
                hist_df = ak.index_global_hist_em(symbol=code, period="每日")
                if not hist_df.empty:
                    latest = hist_df.iloc[[-1]].copy()
                    latest["代码"] = code
                    latest["名称"] = row.get("名称", "")
                    all_records.extend(_df_to_records(latest))
            except Exception:
                continue
        if all_records:
            return {"source": "index_global_hist_em", "data": all_records}
        errors.append("index_global_hist_em: 未获取到有效数据")
    except Exception as e:
        errors.append(f"index_global_hist_em: {e}")

    raise RuntimeError("; ".join(errors))


# ---------------------------------------------------------------------------
# MCP 工具定义
# ---------------------------------------------------------------------------

@app.list_tools()
async def list_tools() -> list[Tool]:
    """列出所有可用工具"""
    return [
        Tool(
            name="get_hk_quote",
            description="获取港股实时行情数据（最新价、涨跌幅、成交量、成交额等）。支持 00700.HK、0700 或中文名称。",
            inputSchema={
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string",
                        "description": "港股代码，如 00700.HK、0700、腾讯。支持5位数字代码或带.HK后缀。"
                    }
                },
                "required": ["symbol"]
            }
        ),
        Tool(
            name="get_us_quote",
            description="获取美股实时行情数据（最新价、涨跌幅、成交量等）。优先使用 akshare，失败时自动 fallback 到 yfinance。",
            inputSchema={
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string",
                        "description": "美股代码，如 AAPL、TSLA、MSFT。"
                    }
                },
                "required": ["symbol"]
            }
        ),
        Tool(
            name="get_global_index",
            description="获取全球主要股指实时行情（标普500、纳斯达克、恒生指数、日经225、上证综指等）。",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """调用工具"""
    try:
        if name == "get_hk_quote":
            symbol = arguments.get("symbol", "").strip()
            if not symbol:
                return [TextContent(type="text", text=json.dumps({
                    "error": "参数缺失",
                    "detail": "symbol 参数不能为空"
                }, ensure_ascii=False))]

            try:
                result = _get_hk_quote_from_akshare(symbol)
            except Exception as ak_err:
                # fallback 到 yfinance
                if _HAS_YFINANCE:
                    try:
                        result = _get_hk_quote_from_yfinance(symbol)
                    except Exception as yf_err:
                        return [TextContent(type="text", text=json.dumps({
                            "error": f"akshare 失败: {ak_err}",
                            "detail": f"yfinance fallback 也失败: {yf_err}"
                        }, ensure_ascii=False))]
                else:
                    return [TextContent(type="text", text=json.dumps({
                        "error": str(ak_err),
                        "detail": "yfinance 未安装，无法进行 fallback"
                    }, ensure_ascii=False))]

            return [TextContent(type="text", text=json.dumps({
                "tool": name,
                "symbol": _normalize_hk_symbol(symbol),
                "count": len(result.get("data", [])),
                "source": result.get("source"),
                "data": result.get("data")
            }, ensure_ascii=False, indent=2))]

        elif name == "get_us_quote":
            symbol = arguments.get("symbol", "").strip()
            if not symbol:
                return [TextContent(type="text", text=json.dumps({
                    "error": "参数缺失",
                    "detail": "symbol 参数不能为空"
                }, ensure_ascii=False))]

            try:
                result = _get_us_quote_from_akshare(symbol)
            except Exception as ak_err:
                if _HAS_YFINANCE:
                    try:
                        result = _get_us_quote_from_yfinance(symbol)
                    except Exception as yf_err:
                        return [TextContent(type="text", text=json.dumps({
                            "error": f"akshare 失败: {ak_err}",
                            "detail": f"yfinance fallback 也失败: {yf_err}"
                        }, ensure_ascii=False))]
                else:
                    return [TextContent(type="text", text=json.dumps({
                        "error": str(ak_err),
                        "detail": "yfinance 未安装，无法进行 fallback"
                    }, ensure_ascii=False))]

            return [TextContent(type="text", text=json.dumps({
                "tool": name,
                "symbol": symbol.upper(),
                "count": len(result.get("data", [])),
                "source": result.get("source"),
                "data": result.get("data")
            }, ensure_ascii=False, indent=2))]

        elif name == "get_global_index":
            result = _get_global_index()
            return [TextContent(type="text", text=json.dumps({
                "tool": name,
                "count": len(result.get("data", [])),
                "source": result.get("source"),
                "data": result.get("data")
            }, ensure_ascii=False, indent=2))]

        else:
            return [TextContent(type="text", text=json.dumps({
                "error": f"未知工具: {name}",
                "detail": "请使用 get_hk_quote / get_us_quote / get_global_index"
            }, ensure_ascii=False))]

    except Exception as e:
        return [TextContent(type="text", text=json.dumps({
            "error": str(e),
            "detail": f"工具 {name} 执行异常"
        }, ensure_ascii=False))]


async def main():
    """主入口"""
    # 简单验证 akshare 可用性
    try:
        df = ak.index_global_spot_em()
        print(f"Global Markets MCP Server 启动成功 (akshare OK, 共 {len(df)} 条全球指数数据)", file=sys.stderr)
    except Exception as e:
        print(f"akshare 连接测试失败: {e}", file=sys.stderr)
        # 不退出，仍然尝试启动，实际调用时再做 fallback

    print(f"yfinance fallback: {'可用' if _HAS_YFINANCE else '未安装'}", file=sys.stderr)

    async with stdio_server() as streams:
        await app.run(streams[0], streams[1], app.create_initialization_options())


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
