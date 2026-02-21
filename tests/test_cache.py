"""
utils/cache.py 유닛 테스트
"""

from unittest.mock import patch

import pytest

from utils.cache import TTLCache


# ---------------------------------------------------------------------------
# TTLCache.set / get
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_set_and_get_value():
    """저장한 값을 올바르게 조회합니다."""
    cache = TTLCache(ttl=60)
    cache.set("key", "value")
    assert cache.get("key") == "value"


@pytest.mark.unit
def test_get_missing_key_returns_none():
    """존재하지 않는 키는 None을 반환합니다."""
    cache = TTLCache(ttl=60)
    assert cache.get("missing") is None


@pytest.mark.unit
def test_set_overwrites_existing_key():
    """같은 키에 set하면 값이 갱신됩니다."""
    cache = TTLCache(ttl=60)
    cache.set("key", "first")
    cache.set("key", "second")
    assert cache.get("key") == "second"


@pytest.mark.unit
def test_get_returns_none_after_ttl_expired():
    """TTL이 만료된 항목은 None을 반환합니다."""
    cache = TTLCache(ttl=10)
    cache.set("key", "value")

    with patch("utils.cache.time.time", return_value=cache.timestamps["key"] + 11):
        assert cache.get("key") is None


@pytest.mark.unit
def test_get_returns_value_before_ttl_expired():
    """TTL 이내의 항목은 값을 반환합니다."""
    cache = TTLCache(ttl=10)
    cache.set("key", "value")

    with patch("utils.cache.time.time", return_value=cache.timestamps["key"] + 9):
        assert cache.get("key") == "value"


@pytest.mark.unit
def test_expired_key_deleted_on_get():
    """만료된 항목은 get 호출 시점에 캐시에서 삭제됩니다."""
    cache = TTLCache(ttl=10)
    cache.set("key", "value")

    with patch("utils.cache.time.time", return_value=cache.timestamps["key"] + 11):
        cache.get("key")

    assert "key" not in cache.cache
    assert "key" not in cache.timestamps


@pytest.mark.unit
def test_set_refreshes_timestamp():
    """같은 키에 재설정하면 타임스탬프가 갱신되어 TTL이 연장됩니다."""
    cache = TTLCache(ttl=10)
    cache.set("key", "old")
    old_ts = cache.timestamps["key"]

    with patch("utils.cache.time.time", return_value=old_ts + 5):
        cache.set("key", "new")
        new_ts = cache.timestamps["key"]

    assert new_ts == old_ts + 5
    assert cache.cache["key"] == "new"


@pytest.mark.unit
def test_get_supports_various_value_types():
    """다양한 타입의 값을 저장하고 조회합니다."""
    cache = TTLCache(ttl=60)

    cache.set("int", 42)
    cache.set("list", [1, 2, 3])
    cache.set("dict", {"a": 1})
    cache.set("none", None)

    assert cache.get("int") == 42
    assert cache.get("list") == [1, 2, 3]
    assert cache.get("dict") == {"a": 1}
    assert cache.get("none") is None


# ---------------------------------------------------------------------------
# TTLCache.clear
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_clear_removes_all_entries():
    """clear 후 모든 항목이 삭제됩니다."""
    cache = TTLCache(ttl=60)
    cache.set("a", 1)
    cache.set("b", 2)
    cache.clear()

    assert cache.get("a") is None
    assert cache.get("b") is None


@pytest.mark.unit
def test_clear_empties_internal_storage():
    """clear 후 내부 저장소가 비어 있습니다."""
    cache = TTLCache(ttl=60)
    cache.set("key", "value")
    cache.clear()

    assert len(cache.cache) == 0
    assert len(cache.timestamps) == 0


@pytest.mark.unit
def test_clear_on_empty_cache_is_safe():
    """빈 캐시에 clear를 호출해도 오류가 발생하지 않습니다."""
    cache = TTLCache(ttl=60)
    cache.clear()

    assert len(cache.cache) == 0


# ---------------------------------------------------------------------------
# TTLCache 초기화
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_default_ttl_is_300():
    """기본 TTL은 300초입니다."""
    cache = TTLCache()
    assert cache.ttl == 300


@pytest.mark.unit
def test_custom_ttl_is_set():
    """지정한 TTL이 올바르게 설정됩니다."""
    cache = TTLCache(ttl=3600)
    assert cache.ttl == 3600


@pytest.mark.unit
def test_initial_cache_is_empty():
    """초기 캐시는 비어 있습니다."""
    cache = TTLCache()
    assert len(cache.cache) == 0
    assert len(cache.timestamps) == 0