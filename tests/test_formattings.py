"""
utils/formattings.py 유닛 테스트
"""

from decimal import Decimal

import pytest

from utils.formattings import deep_merge_dicts, format_number, safe_json_loads, truncate_string


# ---------------------------------------------------------------------------
# format_number
# ---------------------------------------------------------------------------


@pytest.mark.unit
@pytest.mark.parametrize(
    "value, decimals, expected",
    [
        (1234567.89, 2, "1,234,567.89"),
        (1000, 0, "1,000"),
        (0.5, 2, "0.50"),
        (Decimal("9999.999"), 3, "9,999.999"),
        (-1234.5, 2, "-1,234.50"),
    ],
)
def test_format_number_various_inputs(value, decimals, expected):
    """다양한 숫자 타입과 소수점 자리수를 올바르게 포맷팅합니다."""
    assert format_number(value, decimals) == expected


@pytest.mark.unit
def test_format_number_default_decimals():
    """기본 소수점 자리수는 2입니다."""
    assert format_number(1000) == "1,000.00"


@pytest.mark.unit
def test_format_number_returns_string():
    """반환값이 문자열입니다."""
    assert isinstance(format_number(42), str)


# ---------------------------------------------------------------------------
# truncate_string
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_truncate_string_short_text_unchanged():
    """최대 길이 이하의 문자열은 그대로 반환합니다."""
    assert truncate_string("hello", max_length=10) == "hello"


@pytest.mark.unit
def test_truncate_string_exact_length_unchanged():
    """최대 길이와 정확히 같은 문자열은 그대로 반환합니다."""
    text = "a" * 50
    assert truncate_string(text, max_length=50) == text


@pytest.mark.unit
def test_truncate_string_long_text_truncated():
    """최대 길이를 초과하면 잘라내고 suffix를 붙입니다."""
    result = truncate_string("abcdefghij", max_length=7, suffix="...")
    assert result == "abcd..."
    assert len(result) == 7


@pytest.mark.unit
def test_truncate_string_custom_suffix():
    """커스텀 suffix가 올바르게 적용됩니다."""
    result = truncate_string("abcdefghij", max_length=6, suffix="--")
    assert result.endswith("--")
    assert len(result) == 6


@pytest.mark.unit
def test_truncate_string_returns_string():
    """반환값이 문자열입니다."""
    assert isinstance(truncate_string("hello"), str)


# ---------------------------------------------------------------------------
# safe_json_loads
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_safe_json_loads_valid_object():
    """유효한 JSON 객체를 파싱합니다."""
    assert safe_json_loads('{"key": "value"}') == {"key": "value"}


@pytest.mark.unit
def test_safe_json_loads_valid_array():
    """유효한 JSON 배열을 파싱합니다."""
    assert safe_json_loads("[1, 2, 3]") == [1, 2, 3]


@pytest.mark.unit
def test_safe_json_loads_invalid_returns_none():
    """잘못된 JSON은 None을 반환합니다."""
    assert safe_json_loads("not json") is None


@pytest.mark.unit
def test_safe_json_loads_invalid_returns_custom_default():
    """잘못된 JSON은 지정한 default 값을 반환합니다."""
    assert safe_json_loads("not json", default=[]) == []


@pytest.mark.unit
def test_safe_json_loads_none_input_returns_default():
    """None 입력 시 default 값을 반환합니다."""
    assert safe_json_loads(None, default="fallback") == "fallback"  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# deep_merge_dicts
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_deep_merge_dicts_basic():
    """두 딕셔너리를 병합합니다."""
    result = deep_merge_dicts({"a": 1}, {"b": 2})
    assert result == {"a": 1, "b": 2}


@pytest.mark.unit
def test_deep_merge_dicts_dict2_overrides_dict1():
    """충돌하는 키는 dict2 값이 우선합니다."""
    result = deep_merge_dicts({"a": 1}, {"a": 99})
    assert result["a"] == 99


@pytest.mark.unit
def test_deep_merge_dicts_nested():
    """중첩된 딕셔너리를 재귀적으로 병합합니다."""
    dict1 = {"a": {"x": 1, "y": 2}}
    dict2 = {"a": {"y": 99, "z": 3}}
    result = deep_merge_dicts(dict1, dict2)
    assert result == {"a": {"x": 1, "y": 99, "z": 3}}


@pytest.mark.unit
def test_deep_merge_dicts_does_not_mutate_originals():
    """원본 딕셔너리를 변경하지 않습니다."""
    dict1 = {"a": 1}
    dict2 = {"b": 2}
    deep_merge_dicts(dict1, dict2)
    assert dict1 == {"a": 1}
    assert dict2 == {"b": 2}


@pytest.mark.unit
def test_deep_merge_dicts_empty_inputs():
    """빈 딕셔너리도 올바르게 처리합니다."""
    assert deep_merge_dicts({}, {"a": 1}) == {"a": 1}
    assert deep_merge_dicts({"a": 1}, {}) == {"a": 1}
    assert deep_merge_dicts({}, {}) == {}