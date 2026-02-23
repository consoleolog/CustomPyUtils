import re
import time
from datetime import datetime, timedelta, timezone


def get_timestamp() -> int:
    """현재 Unix timestamp 반환"""
    return int(time.time())


def get_timestamp_ms() -> int:
    """현재 시간을 밀리초(ms) 단위의 정수로 반환"""
    return int(time.time() * 1000)


def format_timestamp(timestamp: int | float, fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
    """Unix timestamp 를 읽을 수 있게 formatting"""
    return datetime.fromtimestamp(timestamp, tz=timezone.utc).strftime(fmt)


def parse_timeframe(timeframe: str) -> timedelta:
    """정수를 timedelta 로 변환 (e.g., '1h', '5m', '1d')"""
    patterns = {
        r"(\d+)s": lambda x: timedelta(seconds=int(x)),
        r"(\d+)m": lambda x: timedelta(minutes=int(x)),
        r"(\d+)h": lambda x: timedelta(hours=int(x)),
        r"(\d+)d": lambda x: timedelta(days=int(x)),
        r"(\d+)w": lambda x: timedelta(weeks=int(x)),
    }

    for pattern, func in patterns.items():
        match = re.search(pattern, timeframe.lower())
        if match:
            return func(match.group(1))

    raise ValueError(f"{timeframe} 에 대한 formatting 함수를 찾을 수 없습니다.")

