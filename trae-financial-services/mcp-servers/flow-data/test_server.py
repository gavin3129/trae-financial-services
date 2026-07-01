#!/usr/bin/env python3
"""
Flow Data MCP Server 测试套件
运行方式：pytest test_server.py -v
"""

import json
import pytest
from datetime import datetime
from unittest.mock import patch, MagicMock
import pandas as pd

# 先导入被测模块
import server as srv


class FakeTextContent:
    """模拟 TextContent，方便断言"""
    def __init__(self, text: str):
        self.text = text


def _parse_response(text_contents):
    """将 TextContent 列表解析为 Python dict"""
    assert len(text_contents) == 1
    return json.loads(text_contents[0].text)


# ---------------------------------------------------------------------------
# get_longhubang 测试
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_get_longhubang_success():
    """1. 龙虎榜正常返回数据"""
    mock_df = pd.DataFrame({
        "代码": ["000001", "600000"],
        "名称": ["平安银行", "浦发银行"],
        "上榜原因": ["涨幅偏离", "振幅偏离"],
    })

    with patch("akshare.stock_lhb_detail_em", return_value=mock_df):
        result = await srv._handle_get_longhubang({"date": "20240628", "market": "all"})

    data = _parse_response(result)
    assert data["tool"] == "get_longhubang"
    assert data["count"] == 2
    assert data["data"][0]["代码"] == "000001"


@pytest.mark.asyncio
async def test_get_longhubang_invalid_date_format():
    """2. 龙虎榜日期格式错误返回 error JSON"""
    result = await srv._handle_get_longhubang({"date": "2024-06-28", "market": "all"})
    data = _parse_response(result)
    assert "error" in data
    assert "YYYYMMDD" in data["error"]
    assert data["tool"] == "get_longhubang"


@pytest.mark.asyncio
async def test_get_longhubang_market_filter():
    """3. 龙虎榜市场过滤（sh / sz）"""
    mock_df = pd.DataFrame({
        "代码": ["000001", "600000", "300001"],
        "名称": ["平安银行", "浦发银行", "特锐德"],
    })

    with patch("akshare.stock_lhb_detail_em", return_value=mock_df):
        result = await srv._handle_get_longhubang({"date": "20240628", "market": "sh"})

    data = _parse_response(result)
    assert data["count"] == 1
    assert data["data"][0]["代码"] == "600000"


@pytest.mark.asyncio
async def test_get_longhubang_fallback_on_em_failure():
    """4. 东方财富源失败时降级到新浪源"""
    mock_df_sina = pd.DataFrame({
        "交易日": ["20240628", "20240628"],
        "股票代码": ["000001", "600000"],
        "股票名称": ["平安银行", "浦发银行"],
    })

    with patch("akshare.stock_lhb_detail_em", side_effect=Exception("EM timeout")):
        with patch("akshare.stock_lhb_detail_daily_sina", return_value=mock_df_sina):
            result = await srv._handle_get_longhubang({"date": "20240628", "market": "all"})

    data = _parse_response(result)
    assert data["tool"] == "get_longhubang"
    assert data["count"] == 2


# ---------------------------------------------------------------------------
# get_north_money 测试
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_get_north_money_overall():
    """5. 北向资金整体流向正常返回"""
    mock_df = pd.DataFrame({
        "日期": pd.date_range("2024-06-01", periods=5),
        "净流入": [10.5, -2.3, 5.0, 8.1, -1.2],
    })

    with patch("akshare.stock_hsgt_hist_em", return_value=mock_df):
        result = await srv._handle_get_north_money({"symbol": "", "days": 3})

    data = _parse_response(result)
    assert data["tool"] == "get_north_money"
    assert data["count"] == 3
    assert "净流入" in data["data"][0]


@pytest.mark.asyncio
async def test_get_north_money_individual():
    """6. 北向资金个股持仓正常返回"""
    mock_df = pd.DataFrame({
        "日期": pd.date_range("2024-06-01", periods=10),
        "持股数量": [1000] * 10,
    })

    with patch("akshare.stock_hsgt_individual_em", return_value=mock_df):
        result = await srv._handle_get_north_money({"symbol": "000001", "days": 5})

    data = _parse_response(result)
    assert data["tool"] == "get_north_money"
    assert data["count"] == 5


@pytest.mark.asyncio
async def test_get_north_money_days_boundary():
    """7. days 越界自动裁剪到合法范围"""
    mock_df = pd.DataFrame({
        "日期": pd.date_range("2024-01-01", periods=400),
        "净流入": [1.0] * 400,
    })

    with patch("akshare.stock_hsgt_hist_em", return_value=mock_df):
        result = await srv._handle_get_north_money({"symbol": "", "days": 999})

    data = _parse_response(result)
    assert data["count"] == 365  # 最大 365


@pytest.mark.asyncio
async def test_get_north_money_fallback():
    """8. 北向资金整体数据获取失败时尝试沪股通/深股通降级"""
    mock_df = pd.DataFrame({
        "日期": pd.date_range("2024-06-01", periods=3),
        "净流入": [1.0, 2.0, 3.0],
    })

    with patch("akshare.stock_hsgt_hist_em", side_effect=[Exception("fail"), mock_df]):
        result = await srv._handle_get_north_money({"symbol": "", "days": 3})

    data = _parse_response(result)
    assert data["tool"] == "get_north_money"
    assert data["count"] == 3


# ---------------------------------------------------------------------------
# get_big_deals 测试
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_get_big_deals_filter_by_symbol():
    """9. 大宗交易按 symbol 过滤"""
    mock_df = pd.DataFrame({
        "代码": ["000001", "600000", "000001"],
        "名称": ["平安银行", "浦发银行", "平安银行"],
        "成交价": [10.5, 8.2, 10.6],
    })

    with patch("akshare.stock_dzjy_mrmx", return_value=mock_df):
        result = await srv._handle_get_big_deals({"symbol": "000001", "days": 30})

    data = _parse_response(result)
    assert data["tool"] == "get_big_deals"
    assert data["count"] == 2
    assert all(r["代码"] == "000001" for r in data["data"])


@pytest.mark.asyncio
async def test_get_big_deals_empty_result():
    """10. 大宗交易无数据时返回空数组"""
    with patch("akshare.stock_dzjy_mrmx", return_value=pd.DataFrame()):
        result = await srv._handle_get_big_deals({"symbol": "", "days": 30})

    data = _parse_response(result)
    assert data["tool"] == "get_big_deals"
    assert data["count"] == 0
    assert data["data"] == []


@pytest.mark.asyncio
async def test_get_big_deals_akshare_failure():
    """11. 大宗交易 akshare 异常返回 error JSON"""
    with patch("akshare.stock_dzjy_mrmx", side_effect=Exception("网络超时")):
        result = await srv._handle_get_big_deals({"symbol": "000001", "days": 30})

    data = _parse_response(result)
    assert "error" in data
    assert "网络超时" in data["error"]
    assert data["tool"] == "get_big_deals"


# ---------------------------------------------------------------------------
# call_tool 入口与边界测试
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_call_tool_unknown_tool():
    """12. 未知工具返回 error"""
    result = await srv.call_tool("unknown_tool", {})
    data = _parse_response(result)
    assert "error" in data
    assert "未知工具" in data["error"]


@pytest.mark.asyncio
async def test_call_tool_wraps_exception():
    """13. call_tool 入口包装异常为 error JSON"""
    with patch("akshare.stock_lhb_detail_em", side_effect=RuntimeError("boom")):
        with patch("akshare.stock_lhb_detail_daily_sina", side_effect=RuntimeError("fallback also boom")):
            result = await srv.call_tool("get_longhubang", {"date": "20240628"})

    data = _parse_response(result)
    assert "error" in data
    assert "boom" in data["error"]
    assert data["tool"] == "get_longhubang"


def test_df_to_records_nan_and_datetime():
    """14. _df_to_records 正确处理 NaN 和 datetime"""
    df = pd.DataFrame({
        "a": [1, None, 3],
        "b": pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-03"]),
    })
    records = srv._df_to_records(df)
    assert len(records) == 3
    assert records[1]["a"] is None
    assert records[0]["b"] == "2024-01-01"


def test_make_error_with_detail():
    """15. _make_error 包含 detail 字段"""
    contents = srv._make_error("foo", "msg", detail="stacktrace")
    data = json.loads(contents[0].text)
    assert data["error"] == "msg"
    assert data["tool"] == "foo"
    assert data["detail"] == "stacktrace"


def test_make_success():
    """16. _make_success 返回标准结构"""
    contents = srv._make_success("bar", [{"x": 1}])
    data = json.loads(contents[0].text)
    assert data["tool"] == "bar"
    assert data["count"] == 1
    assert data["data"] == [{"x": 1}]
