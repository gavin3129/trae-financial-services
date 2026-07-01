#!/usr/bin/env python3
"""
Eastmoney News MCP Server
为 TRAE 提供东方财富网财经新闻数据的 MCP 连接器

使用方式：
    python server.py

依赖：
    akshare, mcp, pandas
"""

import os
import sys
import json
import time
import re
from datetime import datetime, timedelta
from functools import wraps
from typing import Any

# MCP SDK
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

import akshare as ak
import pandas as pd

# -------------- TTL Cache --------------

_cache_store: dict[str, tuple[Any, float]] = {}
DEFAULT_TTL = 600  # 10 分钟


def _cache_key(func_name: str, args: tuple, kwargs: dict) -> str:
    """生成缓存键"""
    kw_items = tuple(sorted(kwargs.items()))
    return f"{func_name}:{args}:{kw_items}"


def ttl_cache(ttl_seconds: int = DEFAULT_TTL):
    """简单 TTL 缓存装饰器"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            key = _cache_key(func.__name__, args, kwargs)
            now = time.time()
            if key in _cache_store:
                result, expiry = _cache_store[key]
                if now < expiry:
                    # 返回副本防止外部修改影响缓存
                    if isinstance(result, pd.DataFrame):
                        return result.copy()
                    return result
            result = func(*args, **kwargs)
            _cache_store[key] = (result, now + ttl_seconds)
            return result
        return wrapper
    return decorator


def clear_cache() -> None:
    """清空缓存（可用于测试）"""
    _cache_store.clear()


# -------------- 工具函数 --------------

_BROAD_MARKET_SYMBOLS = ["000300", "000001.SH", "399001"]
_TOP_SYMBOLS = ["000300", "600519", "000858", "002594", "600036"]


def _parse_datetime(dt_str: str) -> datetime | None:
    """解析常见的中文日期时间字符串"""
    if not dt_str or not isinstance(dt_str, str):
        return None
    dt_str = dt_str.strip()
    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d",
        "%Y/%m/%d %H:%M:%S",
        "%Y/%m/%d %H:%M",
        "%Y/%m/%d",
    ]
    for fmt in formats:
        try:
            return datetime.strptime(dt_str, fmt)
        except ValueError:
            continue
    # 尝试提取 URL 中的日期，如 /20260630/
    m = re.search(r"/(\d{4})(\d{2})(\d{2})/", dt_str)
    if m:
        return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    return None


def _df_to_news_records(df: pd.DataFrame, days: int | None = None) -> list[dict]:
    """将 akshare 新闻 DataFrame 统一转换为标准记录列表"""
    if df is None or df.empty:
        return []

    records = []
    now = datetime.now()
    cutoff = now - timedelta(days=days) if days is not None else None

    for _, row in df.iterrows():
        # 适配 stock_news_em 的列名
        title = row.get("新闻标题") or row.get("summary") or ""
        source = row.get("文章来源") or row.get("tag") or ""
        pub_str = row.get("发布时间") or ""
        url = row.get("新闻链接") or row.get("url") or ""
        summary = row.get("新闻内容") or row.get("summary") or ""
        keyword = row.get("关键词") or ""

        pub_dt = _parse_datetime(pub_str) if pub_str else None

        # 日期过滤
        if cutoff and pub_dt and pub_dt < cutoff:
            continue

        records.append({
            "title": str(title) if title else "",
            "source": str(source) if source else "",
            "published_at": pub_str if pub_str else (pub_dt.strftime("%Y-%m-%d %H:%M:%S") if pub_dt else ""),
            "url": str(url) if url else "",
            "summary": str(summary) if summary else "",
            "keyword": str(keyword) if keyword else "",
        })

    return records


def _build_error_response(tool: str, exc: Exception, detail: str = "") -> list[TextContent]:
    """构建统一的错误响应"""
    payload = {
        "error": f"[{tool}] {str(exc)}",
        "detail": detail or str(exc),
        "tool": tool,
    }
    return [TextContent(type="text", text=json.dumps(payload, ensure_ascii=False, indent=2))]


def _build_success_response(tool: str, records: list[dict]) -> list[TextContent]:
    """构建统一的成功响应"""
    payload = {
        "tool": tool,
        "count": len(records),
        "data": records,
    }
    return [TextContent(type="text", text=json.dumps(payload, ensure_ascii=False, indent=2))]


# -------------- 数据获取（带缓存）--------------

@ttl_cache(ttl_seconds=DEFAULT_TTL)
def _fetch_stock_news_em(symbol: str) -> pd.DataFrame:
    """获取东方财富个股新闻（缓存 10 分钟）"""
    return ak.stock_news_em(symbol=symbol)


@ttl_cache(ttl_seconds=DEFAULT_TTL)
def _fetch_stock_news_main_cx() -> pd.DataFrame:
    """获取财新网新闻（缓存 10 分钟）"""
    return ak.stock_news_main_cx()


# 创建 MCP Server
app = Server("eastmoney-news-mcp-server")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """列出所有可用工具"""
    return [
        Tool(
            name="get_stock_news",
            description="获取指定个股的最新新闻（东方财富网），支持按最近 N 天过滤",
            inputSchema={
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string",
                        "description": "股票代码（如 000001, 600519, 000300）"
                    },
                    "days": {
                        "type": "integer",
                        "description": "只返回最近 N 天的新闻（默认 7 天）",
                        "default": 7
                    }
                },
                "required": ["symbol"]
            }
        ),
        Tool(
            name="get_industry_news",
            description="按关键词搜索行业/主题相关新闻。先从宽基指数（沪深300）新闻中检索，若无结果则fallback到财新新闻",
            inputSchema={
                "type": "object",
                "properties": {
                    "keyword": {
                        "type": "string",
                        "description": "搜索关键词（如 人工智能、新能源、银行）"
                    },
                    "days": {
                        "type": "integer",
                        "description": "只返回最近 N 天的新闻（默认 7 天）",
                        "default": 7
                    }
                },
                "required": ["keyword"]
            }
        ),
        Tool(
            name="get_top_news",
            description="获取最新财经头条新闻，聚合财新网与沪深300相关要闻",
            inputSchema={
                "type": "object",
                "properties": {
                    "count": {
                        "type": "integer",
                        "description": "返回条数上限（默认 20，最大 100）",
                        "default": 20
                    }
                }
            }
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """调用工具"""

    # ---------- get_stock_news ----------
    if name == "get_stock_news":
        symbol = arguments.get("symbol", "").strip()
        days = arguments.get("days", 7)
        if not symbol:
            return _build_error_response(name, ValueError("symbol 参数不能为空"), "请提供有效的股票代码")
        try:
            df = _fetch_stock_news_em(symbol)
            records = _df_to_news_records(df, days=days)
            return _build_success_response(name, records)
        except Exception as e:
            return _build_error_response(
                name, e,
                detail=f"获取股票 {symbol} 新闻失败。请检查代码是否正确，或 akshare 服务是否可用。"
            )

    # ---------- get_industry_news ----------
    elif name == "get_industry_news":
        keyword = arguments.get("keyword", "").strip()
        days = arguments.get("days", 7)
        if not keyword:
            return _build_error_response(name, ValueError("keyword 参数不能为空"), "请提供搜索关键词")

        try:
            all_records: list[dict] = []
            errors: list[str] = []

            # 策略1：从宽基指数 000300 获取市场新闻并过滤
            try:
                df_broad = _fetch_stock_news_em("000300")
                records = _df_to_news_records(df_broad, days=days)
                for r in records:
                    text = f"{r['title']} {r['summary']}"
                    if keyword.lower() in text.lower():
                        all_records.append(r)
            except Exception as e:
                errors.append(f"宽基指数新闻获取失败: {e}")

            # 策略2：fallback 到财新新闻（不过滤日期，因为财新没有时间戳；只过滤 keyword）
            if not all_records:
                try:
                    df_cx = _fetch_stock_news_main_cx()
                    records = _df_to_news_records(df_cx, days=None)
                    for r in records:
                        text = f"{r['title']} {r['summary']}"
                        if keyword.lower() in text.lower():
                            all_records.append(r)
                except Exception as e:
                    errors.append(f"财新新闻获取失败: {e}")

            if not all_records and errors:
                return _build_error_response(
                    name, RuntimeError("; ".join(errors)),
                    detail="所有新闻源均不可用，请检查网络或 akshare 版本。"
                )

            return _build_success_response(name, all_records)
        except Exception as e:
            return _build_error_response(name, e, detail=f"搜索关键词 '{keyword}' 失败。")

    # ---------- get_top_news ----------
    elif name == "get_top_news":
        count = arguments.get("count", 20)
        count = max(1, min(int(count), 100))

        try:
            all_records: list[dict] = []
            errors: list[str] = []

            # 策略1：财新新闻（质量较高）
            try:
                df_cx = _fetch_stock_news_main_cx()
                records = _df_to_news_records(df_cx, days=None)
                # 给财新新闻添加来源标记
                for r in records:
                    r["source"] = r["source"] or "财新网"
                all_records.extend(records)
            except Exception as e:
                errors.append(f"财新新闻获取失败: {e}")

            # 策略2：沪深300 市场新闻（补充时效性）
            try:
                df_hs300 = _fetch_stock_news_em("000300")
                records = _df_to_news_records(df_hs300, days=7)
                for r in records:
                    r["source"] = r["source"] or "东方财富"
                all_records.extend(records)
            except Exception as e:
                errors.append(f"沪深300新闻获取失败: {e}")

            # 去重：按 URL 去重
            seen_urls = set()
            unique_records = []
            for r in all_records:
                url = r.get("url", "")
                if url and url in seen_urls:
                    continue
                if url:
                    seen_urls.add(url)
                unique_records.append(r)

            # 按发布时间排序（能解析的排前面）
            def _sort_key(rec: dict) -> datetime:
                dt = _parse_datetime(rec.get("published_at", ""))
                return dt if dt else datetime.min

            unique_records.sort(key=_sort_key, reverse=True)

            result = unique_records[:count]

            if not result and errors:
                return _build_error_response(
                    name, RuntimeError("; ".join(errors)),
                    detail="所有新闻源均不可用，请检查网络或 akshare 版本。"
                )

            return _build_success_response(name, result)
        except Exception as e:
            return _build_error_response(name, e, detail="获取头条新闻失败。")

    else:
        return _build_error_response(name, ValueError(f"未知工具: {name}"))


async def main():
    """主入口"""
    # 简单验证 akshare 可用性
    try:
        df_test = ak.stock_news_em(symbol="000001")
        if df_test is None:
            raise RuntimeError("akshare 返回空数据")
        print("Eastmoney News MCP Server 启动成功", file=sys.stderr)
    except Exception as e:
        print(f"Eastmoney News MCP Server 启动失败: {e}", file=sys.stderr)
        # 不退出，允许在运行时失败并返回错误

    async with stdio_server() as streams:
        await app.run(streams[0], streams[1], app.create_initialization_options())


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
