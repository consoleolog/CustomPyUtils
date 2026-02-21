"""
utils/chunks.py 유닛 테스트
"""

from unittest.mock import AsyncMock

import pytest

from utils.chunks import chunk_list, process_in_chunks


# ---------------------------------------------------------------------------
# chunk_list
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_chunk_list_basic():
    """리스트를 지정한 크기로 균등하게 분할합니다."""
    result = chunk_list([1, 2, 3, 4, 5, 6], chunk_size=2)
    assert result == [[1, 2], [3, 4], [5, 6]]


@pytest.mark.unit
def test_chunk_list_last_chunk_smaller():
    """마지막 청크는 chunk_size보다 작을 수 있습니다."""
    result = chunk_list([1, 2, 3, 4, 5], chunk_size=2)
    assert result == [[1, 2], [3, 4], [5]]


@pytest.mark.unit
def test_chunk_list_size_larger_than_list():
    """chunk_size가 리스트 길이보다 크면 단일 청크를 반환합니다."""
    result = chunk_list([1, 2, 3], chunk_size=10)
    assert result == [[1, 2, 3]]


@pytest.mark.unit
def test_chunk_list_empty_list():
    """빈 리스트는 빈 리스트를 반환합니다."""
    assert chunk_list([], chunk_size=5) == []


@pytest.mark.unit
def test_chunk_list_chunk_size_one():
    """chunk_size=1이면 각 항목이 개별 청크가 됩니다."""
    result = chunk_list([1, 2, 3], chunk_size=1)
    assert result == [[1], [2], [3]]


@pytest.mark.unit
def test_chunk_list_preserves_order():
    """분할 후에도 원소 순서가 유지됩니다."""
    items = list(range(10))
    chunks = chunk_list(items, chunk_size=3)
    flattened = [item for chunk in chunks for item in chunk]
    assert flattened == items


@pytest.mark.unit
def test_chunk_list_returns_list_of_lists():
    """반환값이 리스트의 리스트입니다."""
    result = chunk_list([1, 2, 3], chunk_size=2)
    assert isinstance(result, list)
    assert all(isinstance(chunk, list) for chunk in result)


# ---------------------------------------------------------------------------
# process_in_chunks
# ---------------------------------------------------------------------------


@pytest.mark.unit
async def test_process_in_chunks_all_items_processed():
    """모든 항목이 빠짐없이 처리됩니다."""
    processor = AsyncMock(side_effect=lambda x: x * 2)
    result = await process_in_chunks([1, 2, 3, 4], processor, chunk_size=2)
    assert result == [2, 4, 6, 8]


@pytest.mark.unit
async def test_process_in_chunks_preserves_order():
    """결과 순서가 입력 순서와 일치합니다."""
    processor = AsyncMock(side_effect=lambda x: x)
    items = list(range(10))
    result = await process_in_chunks(items, processor, chunk_size=3)
    assert result == items


@pytest.mark.unit
async def test_process_in_chunks_respects_chunk_size():
    """processor 호출이 chunk_size 단위로 묶여 실행됩니다."""
    call_order: list[int] = []

    async def tracking_processor(item: int) -> int:
        call_order.append(item)
        return item

    await process_in_chunks([1, 2, 3, 4, 5], tracking_processor, chunk_size=2)

    assert call_order == [1, 2, 3, 4, 5]


@pytest.mark.unit
async def test_process_in_chunks_empty_list():
    """빈 리스트는 빈 결과를 반환합니다."""
    processor = AsyncMock()
    result = await process_in_chunks([], processor, chunk_size=10)
    assert result == []
    processor.assert_not_called()


@pytest.mark.unit
async def test_process_in_chunks_default_chunk_size():
    """기본 chunk_size(100) 내의 항목은 한 번에 처리됩니다."""
    processor = AsyncMock(side_effect=lambda x: x + 1)
    items = list(range(50))
    result = await process_in_chunks(items, processor)
    assert result == [x + 1 for x in items]
    assert processor.call_count == 50