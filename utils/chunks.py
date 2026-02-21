import asyncio


def chunk_list(lst: list, chunk_size: int) -> list[list]:
    """리스트를 지정한 크기의 청크로 분할한다.

    Args:
        lst: 분할할 리스트
        chunk_size: 각 청크의 최대 크기

    Returns:
        분할된 청크 리스트 (마지막 청크는 chunk_size보다 작을 수 있음)
    """
    return [lst[i : i + chunk_size] for i in range(0, len(lst), chunk_size)]


async def process_in_chunks(items: list, processor, chunk_size: int = 100):
    """항목들을 청크 단위로 나누어 비동기 병렬 처리한다.

    각 청크 내의 항목은 asyncio.gather를 통해 동시에 처리되며,
    청크 간 순서는 유지된다.

    Args:
        items: 처리할 항목 리스트
        processor: 각 항목에 적용할 비동기 함수
        chunk_size: 한 번에 처리할 청크 크기 (기본값 100)

    Returns:
        처리된 결과 리스트 (입력 순서 유지)
    """
    results = []
    for chunk in chunk_list(items, chunk_size):
        chunk_results = await asyncio.gather(*[processor(item) for item in chunk])
        results.extend(chunk_results)
    return results
