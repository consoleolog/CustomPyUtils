import json
from decimal import Decimal
from typing import Any


def format_number(value: int | float | Decimal, decimals: int = 2) -> str:
    """숫자를 천 단위 구분자와 지정 소수점 자리수로 포맷팅한다.

    Args:
        value: 포맷팅할 숫자 (int, float, Decimal)
        decimals: 소수점 자리수 (기본값 2)

    Returns:
        포맷팅된 문자열 (예: 1,234,567.89)
    """
    if isinstance(value, (int, float)):
        value = Decimal(str(value))

    formatted = f"{value:,.{decimals}f}"
    return formatted


def truncate_string(text: str, max_length: int = 50, suffix: str = "...") -> str:
    """문자열이 최대 길이를 초과하면 잘라내고 suffix를 붙인다.

    Args:
        text: 대상 문자열
        max_length: 허용 최대 길이 (기본값 50)
        suffix: 잘린 경우 끝에 붙일 문자열 (기본값 "...")

    Returns:
        원본 또는 잘린 문자열
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def safe_json_loads(json_str: str, default: Any = None) -> Any:
    """JSON 문자열을 파싱하되, 실패 시 default 값을 반환한다.

    Args:
        json_str: 파싱할 JSON 문자열
        default: 파싱 실패 시 반환할 기본값 (기본값 None)

    Returns:
        파싱된 Python 객체 또는 default 값
    """
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError):
        return default


def deep_merge_dicts(dict1: dict, dict2: dict) -> dict:
    """두 딕셔너리를 재귀적으로 병합한다.

    중첩된 딕셔너리는 재귀적으로 병합하며, 같은 키에서 충돌 시 dict2의 값이 우선한다.

    Args:
        dict1: 기준 딕셔너리
        dict2: 병합할 딕셔너리 (충돌 시 우선 적용)

    Returns:
        병합된 새 딕셔너리 (원본 변경 없음)
    """
    result = dict1.copy()

    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge_dicts(result[key], value)
        else:
            result[key] = value

    return result

