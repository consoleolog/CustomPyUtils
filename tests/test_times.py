"""
utils/times.py 유닛 테스트
"""

from datetime import timedelta
from unittest.mock import patch

import pytest

from utils.times import format_timestamp, get_timestamp, get_timestamp_ms, parse_timeframe


# ---------------------------------------------------------------------------
# get_timestamp
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_get_timestamp_returns_int():
    """Unix timestamp를 정수로 반환합니다."""
    result = get_timestamp()
    assert isinstance(result, int)


@pytest.mark.unit
def test_get_timestamp_uses_current_time():
    """time.time()을 기반으로 timestamp를 반환합니다."""
    with patch("utils.times.time.time", return_value=1_700_000_000.9):
        result = get_timestamp()

    assert result == 1_700_000_000


# ---------------------------------------------------------------------------
# get_timestamp_ms
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_get_timestamp_ms_returns_int():
    """밀리초 단위 timestamp를 정수로 반환합니다."""
    result = get_timestamp_ms()
    assert isinstance(result, int)


@pytest.mark.unit
def test_get_timestamp_ms_is_milliseconds():
    """get_timestamp보다 약 1000배 큰 값을 반환합니다."""
    with patch("utils.times.time.time", return_value=1_700_000_000.123):
        result = get_timestamp_ms()

    assert result == 1_700_000_000_123


# ---------------------------------------------------------------------------
# format_timestamp
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_format_timestamp_default_format():
    """기본 포맷(%Y-%m-%d %H:%M:%S)으로 변환합니다."""
    result = format_timestamp(0)
    assert result == "1970-01-01 00:00:00"


@pytest.mark.unit
def test_format_timestamp_custom_format():
    """커스텀 포맷으로 변환합니다."""
    result = format_timestamp(0, fmt="%Y/%m/%d")
    assert result == "1970/01/01"


@pytest.mark.unit
def test_format_timestamp_accepts_float():
    """float 타입 timestamp도 처리합니다."""
    result = format_timestamp(0.0)
    assert result == "1970-01-01 00:00:00"


@pytest.mark.unit
def test_format_timestamp_returns_string():
    """반환값이 문자열입니다."""
    assert isinstance(format_timestamp(0), str)


# ---------------------------------------------------------------------------
# parse_timeframe
# ---------------------------------------------------------------------------


@pytest.mark.unit
@pytest.mark.parametrize(
    "timeframe, expected",
    [
        ("30s", timedelta(seconds=30)),
        ("5m", timedelta(minutes=5)),
        ("1h", timedelta(hours=1)),
        ("2d", timedelta(days=2)),
        ("1w", timedelta(weeks=1)),
    ],
)
def test_parse_timeframe_all_units(timeframe, expected):
    """초/분/시/일/주 단위를 올바르게 변환합니다."""
    assert parse_timeframe(timeframe) == expected


@pytest.mark.unit
def test_parse_timeframe_case_insensitive():
    """대문자 단위도 처리합니다."""
    assert parse_timeframe("1H") == timedelta(hours=1)
    assert parse_timeframe("30S") == timedelta(seconds=30)


@pytest.mark.unit
def test_parse_timeframe_returns_timedelta():
    """반환값이 timedelta 타입입니다."""
    assert isinstance(parse_timeframe("1d"), timedelta)


@pytest.mark.unit
def test_parse_timeframe_invalid_raises_value_error():
    """지원하지 않는 형식은 ValueError를 발생시킵니다."""
    with pytest.raises(ValueError, match="formatting 함수를 찾을 수 없습니다"):
        parse_timeframe("invalid")


@pytest.mark.unit
def test_parse_timeframe_unknown_unit_raises_value_error():
    """알 수 없는 단위는 ValueError를 발생시킵니다."""
    with pytest.raises(ValueError):
        parse_timeframe("10x")