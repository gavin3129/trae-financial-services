"""
Eastmoney News MCP Server 测试
运行：pytest test_server.py -v
"""

import json
import time
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock

import pytest
import pandas as pd

# 被测模块需要先导入，以便 patch 其内部引用
import server as srv
from server import (
    app,
    call_tool,
    list_tools,
    _cache_store,
    clear_cache,
    _parse_datetime,
    _df_to_news_records,
)


# ---------- Fixtures ----------

@pytest.fixture(autouse=True)
def reset_cache():
    """每个测试前清空缓存"""
    clear_cache()
    yield
    clear_cache()


@pytest.fixture
def mock_stock_news_em_df() -> pd.DataFrame:
    """构造模拟的东方财富个股新闻 DataFrame"""
    now = datetime.now()
    data = [
        {
            "关键词": "000001",
            "新闻标题": "7.31亿元资金今日流入银行股",
            "新闻内容": "银行股今日获主力资金青睐...",
            "发布时间": (now - timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S"),
            "文章来源": "证券时报网",
            "新闻链接": "http://finance.eastmoney.com/a/202606293786684627.html",
        },
        {
            "关键词": "000001",
            "新闻标题": "平安银行发布最新财报",
            "新闻内容": "平安银行2026年中报数据...",
            "发布时间": (now - timedelta(days=10)).strftime("%Y-%m-%d %H:%M:%S"),
            "文章来源": "财中社",
            "新闻链接": "http://finance.eastmoney.com/a/202606243781535171.html",
        },
    ]
    return pd.DataFrame(data)


@pytest.fixture
def mock_stock_news_main_cx_df() -> pd.DataFrame:
    """构造模拟的财新新闻 DataFrame"""
    data = [
        {
            "tag": "市场动态",
            "summary": "新能源板块今日大幅反弹，锂电池产业链领涨",
            "url": "https://database.caixin.com/2026-06-30/102459035.html",
        },
        {
            "tag": "数据图解",
            "summary": "国际经验显示标准化是服务业规模化关键",
            "url": "https://database.caixin.com/2026-06-30/102459046.html",
        },
    ]
    return pd.DataFrame(data)


# ---------- Helper ----------

async def _invoke_tool(name: str, arguments: dict) -> dict:
    """调用工具并解析返回的 JSON"""
    results = await call_tool(name, arguments)
    assert len(results) == 1
    assert results[0].type == "text"
    return json.loads(results[0].text)


# ---------- Test Cases ----------

@pytest.mark.asyncio
async def test_get_stock_news_success(mock_stock_news_em_df):
    """TC1: get_stock_news 正常返回，字段完整"""
    with patch("server.ak.stock_news_em", return_value=mock_stock_news_em_df):
        resp = await _invoke_tool("get_stock_news", {"symbol": "000001", "days": 7})

    assert "error" not in resp
    assert resp["tool"] == "get_stock_news"
    assert resp["count"] == 1  # 10 天前的新闻被过滤掉
    record = resp["data"][0]
    assert record["title"] == "7.31亿元资金今日流入银行股"
    assert record["source"] == "证券时报网"
    assert "published_at" in record
    assert record["url"].startswith("http")
    assert record["keyword"] == "000001"


@pytest.mark.asyncio
async def test_get_stock_news_empty_symbol():
    """TC2: get_stock_news 空 symbol 应返回错误"""
    resp = await _invoke_tool("get_stock_news", {"symbol": "", "days": 7})
    assert "error" in resp
    assert "symbol" in resp["error"].lower() or "不能为空" in resp["detail"]
    assert resp["tool"] == "get_stock_news"


@pytest.mark.asyncio
async def test_get_industry_news_success(mock_stock_news_em_df):
    """TC3: get_industry_news 通过 keyword 命中沪深300新闻"""
    # 把 keyword 放到 summary 中以便匹配
    mock_stock_news_em_df.loc[0, "新闻内容"] = "新能源板块今日获主力资金青睐..."
    with patch("server.ak.stock_news_em", return_value=mock_stock_news_em_df):
        resp = await _invoke_tool("get_industry_news", {"keyword": "新能源", "days": 7})

    assert "error" not in resp
    assert resp["tool"] == "get_industry_news"
    assert resp["count"] >= 1
    titles = [r["title"] for r in resp["data"]]
    assert "7.31亿元资金今日流入银行股" in titles


@pytest.mark.asyncio
async def test_get_industry_news_empty_keyword():
    """TC4: get_industry_news 空 keyword 应返回错误"""
    resp = await _invoke_tool("get_industry_news", {"keyword": "  ", "days": 7})
    assert "error" in resp
    assert "keyword" in resp["error"].lower() or "不能为空" in resp["detail"]
    assert resp["tool"] == "get_industry_news"


@pytest.mark.asyncio
async def test_get_industry_news_fallback_to_caixin(mock_stock_news_em_df, mock_stock_news_main_cx_df):
    """TC5: get_industry_news 在沪深300无命中时 fallback 到财新新闻"""
    with patch("server.ak.stock_news_em", return_value=mock_stock_news_em_df):
        with patch("server.ak.stock_news_main_cx", return_value=mock_stock_news_main_cx_df):
            resp = await _invoke_tool("get_industry_news", {"keyword": "锂电池", "days": 7})

    assert "error" not in resp
    assert resp["tool"] == "get_industry_news"
    assert resp["count"] == 1
    assert "锂电池" in resp["data"][0]["summary"]


@pytest.mark.asyncio
async def test_get_top_news_success(mock_stock_news_em_df, mock_stock_news_main_cx_df):
    """TC6: get_top_news 聚合去重并排序"""
    with patch("server.ak.stock_news_em", return_value=mock_stock_news_em_df):
        with patch("server.ak.stock_news_main_cx", return_value=mock_stock_news_main_cx_df):
            resp = await _invoke_tool("get_top_news", {"count": 10})

    assert "error" not in resp
    assert resp["tool"] == "get_top_news"
    assert resp["count"] <= 10
    # 验证去重：所有 URL 唯一
    urls = [r["url"] for r in resp["data"] if r["url"]]
    assert len(urls) == len(set(urls))


@pytest.mark.asyncio
async def test_get_top_news_count_boundary(mock_stock_news_em_df, mock_stock_news_main_cx_df):
    """TC7: get_top_news count 边界值处理（<=1 或 >100 均被 clamp）"""
    with patch("server.ak.stock_news_em", return_value=mock_stock_news_em_df):
        with patch("server.ak.stock_news_main_cx", return_value=mock_stock_news_main_cx_df):
            resp_zero = await _invoke_tool("get_top_news", {"count": 0})
            resp_large = await _invoke_tool("get_top_news", {"count": 999})

    assert resp_zero["count"] >= 1
    assert resp_large["count"] <= 100


@pytest.mark.asyncio
async def test_unknown_tool():
    """TC8: 调用不存在的工具应返回错误"""
    resp = await _invoke_tool("nonexistent_tool", {})
    assert "error" in resp
    assert "未知工具" in resp["error"] or "nonexistent_tool" in resp["error"]


@pytest.mark.asyncio
async def test_cache_hit(mock_stock_news_em_df):
    """TC9: TTL 缓存命中，akshare 应只被调用一次"""
    mock_fn = MagicMock(return_value=mock_stock_news_em_df)
    with patch("server.ak.stock_news_em", mock_fn):
        # 第一次调用
        resp1 = await _invoke_tool("get_stock_news", {"symbol": "000001", "days": 7})
        # 第二次调用（相同参数）应命中缓存
        resp2 = await _invoke_tool("get_stock_news", {"symbol": "000001", "days": 7})

    assert resp1 == resp2
    assert mock_fn.call_count == 1


def test_parse_datetime_various_formats():
    """TC10: 日期解析覆盖多种格式"""
    assert _parse_datetime("2026-06-30 14:30:00") == datetime(2026, 6, 30, 14, 30, 0)
    assert _parse_datetime("2026-06-30") == datetime(2026, 6, 30)
    assert _parse_datetime("2026/06/30 14:30") == datetime(2026, 6, 30, 14, 30)
    assert _parse_datetime("http://example.com/20260630/abc") == datetime(2026, 6, 30)
    assert _parse_datetime("") is None
    assert _parse_datetime(None) is None


@pytest.mark.asyncio
async def test_df_to_news_records_empty():
    """TC11: 空 DataFrame 应返回空列表"""
    empty_df = pd.DataFrame()
    records = _df_to_news_records(empty_df, days=7)
    assert records == []


@pytest.mark.asyncio
async def test_api_exception_returns_error_json(mock_stock_news_em_df):
    """TC12: akshare 异常时应返回 {error, detail} JSON"""
    with patch("server.ak.stock_news_em", side_effect=RuntimeError("网络超时")):
        resp = await _invoke_tool("get_stock_news", {"symbol": "000001", "days": 7})

    assert "error" in resp
    assert "detail" in resp
    assert "网络超时" in resp["error"]
    assert resp["tool"] == "get_stock_news"
