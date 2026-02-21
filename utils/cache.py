import time
from typing import Any


class TTLCache:
    """TTL(Time To Live) 기반 인메모리 캐시.

    키-값 쌍을 저장하며, ttl 시간이 경과한 항목은 자동으로 만료 처리된다.
    만료된 항목은 get 호출 시점에 삭제된다.

    Args:
        ttl: 캐시 항목의 유효 시간 (초, 기본값 300)
    """

    def __init__(self, ttl: int = 300):
        self.ttl = ttl
        self.cache = {}
        self.timestamps = {}

    def get(self, key: str) -> Any | None:
        """캐시에서 값을 조회한다.

        키가 존재하고 TTL이 만료되지 않은 경우에만 값을 반환한다.
        만료된 항목은 이 시점에 삭제된다.

        Args:
            key: 조회할 캐시 키

        Returns:
            저장된 값, 키가 없거나 만료된 경우 None
        """
        if key in self.cache:
            if time.time() - self.timestamps[key] < self.ttl:
                return self.cache[key]
            else:
                del self.cache[key]
                del self.timestamps[key]
        return None

    def set(self, key: str, value: Any):
        """캐시에 값을 저장한다.

        이미 존재하는 키에 설정하면 값과 타임스탬프가 갱신된다.

        Args:
            key: 저장할 캐시 키
            value: 저장할 값
        """
        self.cache[key] = value
        self.timestamps[key] = time.time()

    def clear(self):
        """캐시의 모든 항목을 삭제한다."""
        self.cache.clear()
        self.timestamps.clear()