"""
utils/decorators.py 유닛 테스트
"""

import asyncio
import logging
from unittest.mock import AsyncMock, call, patch

import pytest

from utils.decorators import measure_time, rate_limit, retry_async


# ---------------------------------------------------------------------------
# retry_async
# ---------------------------------------------------------------------------


@pytest.mark.unit
async def test_retry_async_returns_on_first_success():
    """첫 번째 호출이 성공하면 즉시 결과를 반환합니다."""
    mock_func = AsyncMock(return_value="result")

    @retry_async(max_retries=3, delay=0.0, exponential_backoff=False)
    async def decorated():
        return await mock_func()

    result = await decorated()

    assert result == "result"
    assert mock_func.call_count == 1


@pytest.mark.unit
async def test_retry_async_retries_on_failure_then_succeeds():
    """실패 후 재시도하여 성공하면 결과를 반환합니다."""
    mock_func = AsyncMock(side_effect=[ValueError("fail"), ValueError("fail"), "ok"])

    @retry_async(max_retries=3, delay=0.0, exponential_backoff=False)
    async def decorated():
        return await mock_func()

    with patch("asyncio.sleep", new_callable=AsyncMock):
        result = await decorated()

    assert result == "ok"
    assert mock_func.call_count == 3


@pytest.mark.unit
async def test_retry_async_raises_last_exception_when_all_retries_fail():
    """모든 재시도가 실패하면 마지막 예외를 발생시킵니다."""
    mock_func = AsyncMock(side_effect=RuntimeError("persistent error"))

    @retry_async(max_retries=3, delay=0.0, exponential_backoff=False)
    async def decorated():
        return await mock_func()

    with patch("asyncio.sleep", new_callable=AsyncMock):
        with pytest.raises(RuntimeError, match="persistent error"):
            await decorated()

    assert mock_func.call_count == 3


@pytest.mark.unit
async def test_retry_async_respects_max_retries():
    """max_retries 횟수만큼만 시도합니다."""
    mock_func = AsyncMock(side_effect=ValueError("fail"))

    @retry_async(max_retries=5, delay=0.0, exponential_backoff=False)
    async def decorated():
        return await mock_func()

    with patch("asyncio.sleep", new_callable=AsyncMock):
        with pytest.raises(ValueError):
            await decorated()

    assert mock_func.call_count == 5


@pytest.mark.unit
async def test_retry_async_exponential_backoff_sleep_times():
    """지수 백오프 시 대기 시간이 올바르게 증가합니다."""
    mock_func = AsyncMock(side_effect=ValueError("fail"))

    @retry_async(max_retries=3, delay=1.0, exponential_backoff=True)
    async def decorated():
        return await mock_func()

    with patch("asyncio.sleep", new_callable=AsyncMock) as mock_sleep:
        with pytest.raises(ValueError):
            await decorated()

    mock_sleep.assert_has_calls([call(1.0), call(2.0), call(4.0)])


@pytest.mark.unit
async def test_retry_async_fixed_delay_sleep_times():
    """exponential_backoff=False 시 모든 재시도에서 동일한 대기 시간을 사용합니다."""
    mock_func = AsyncMock(side_effect=ValueError("fail"))

    @retry_async(max_retries=3, delay=0.5, exponential_backoff=False)
    async def decorated():
        return await mock_func()

    with patch("asyncio.sleep", new_callable=AsyncMock) as mock_sleep:
        with pytest.raises(ValueError):
            await decorated()

    mock_sleep.assert_has_calls([call(0.5), call(0.5), call(0.5)])


@pytest.mark.unit
async def test_retry_async_logs_warning_on_failure(capture_logs):
    """재시도 시 WARNING 로그를 출력합니다."""
    mock_func = AsyncMock(side_effect=[ValueError("fail"), "ok"])

    @retry_async(max_retries=3, delay=0.0, exponential_backoff=False)
    async def decorated():
        return await mock_func()

    with patch("asyncio.sleep", new_callable=AsyncMock):
        with capture_logs(logging.WARNING) as logs:
            await decorated()

    assert any("Attempt 1 failed" in r.message for r in logs.records)


@pytest.mark.unit
async def test_retry_async_preserves_function_metadata():
    """@wraps로 원본 함수의 이름과 docstring이 유지됩니다."""

    @retry_async()
    async def my_async_func():
        """원본 docstring."""

    assert my_async_func.__name__ == "my_async_func"
    assert my_async_func.__doc__ == "원본 docstring."


# ---------------------------------------------------------------------------
# measure_time
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_measure_time_sync_returns_correct_value():
    """sync 함수의 반환값이 유지됩니다."""

    @measure_time
    def add(a, b):
        return a + b

    assert add(2, 3) == 5


@pytest.mark.unit
async def test_measure_time_async_returns_correct_value():
    """async 함수의 반환값이 유지됩니다."""

    @measure_time
    async def async_add(a, b):
        return a + b

    assert await async_add(4, 5) == 9


@pytest.mark.unit
def test_measure_time_sync_logs_debug(capture_logs):
    """sync 함수 실행 시간이 DEBUG 레벨로 로깅됩니다."""

    @measure_time
    def noop():
        return None

    with capture_logs(logging.DEBUG) as logs:
        noop()

    assert any("noop" in r.message for r in logs.records)


@pytest.mark.unit
async def test_measure_time_async_logs_debug(capture_logs):
    """async 함수 실행 시간이 DEBUG 레벨로 로깅됩니다."""

    @measure_time
    async def async_noop():
        return None

    with capture_logs(logging.DEBUG) as logs:
        await async_noop()

    assert any("async_noop" in r.message for r in logs.records)


@pytest.mark.unit
def test_measure_time_wraps_sync_to_sync_function():
    """sync 함수에는 sync wrapper가 적용됩니다."""

    @measure_time
    def sync_func():
        pass

    assert not asyncio.iscoroutinefunction(sync_func)


@pytest.mark.unit
def test_measure_time_wraps_async_to_async_function():
    """async 함수에는 async wrapper가 적용됩니다."""

    @measure_time
    async def async_func():
        pass

    assert asyncio.iscoroutinefunction(async_func)


@pytest.mark.unit
def test_measure_time_sync_propagates_exception():
    """sync 함수 내부 예외가 그대로 전파됩니다."""

    @measure_time
    def failing():
        raise ValueError("sync error")

    with pytest.raises(ValueError, match="sync error"):
        failing()


@pytest.mark.unit
async def test_measure_time_async_propagates_exception():
    """async 함수 내부 예외가 그대로 전파됩니다."""

    @measure_time
    async def async_failing():
        raise RuntimeError("async error")

    with pytest.raises(RuntimeError, match="async error"):
        await async_failing()


@pytest.mark.unit
def test_measure_time_preserves_function_metadata():
    """@wraps로 원본 함수의 이름과 docstring이 유지됩니다."""

    @measure_time
    def documented():
        """원본 docstring."""

    assert documented.__name__ == "documented"
    assert documented.__doc__ == "원본 docstring."


# ---------------------------------------------------------------------------
# rate_limit
# ---------------------------------------------------------------------------


@pytest.mark.unit
async def test_rate_limit_calls_within_limit_do_not_sleep():
    """제한 내 호출은 sleep 없이 즉시 실행됩니다."""
    mock_func = AsyncMock(return_value="ok")

    @rate_limit(calls=3, period=60.0)
    async def decorated():
        return await mock_func()

    with patch("asyncio.sleep", new_callable=AsyncMock) as mock_sleep:
        for _ in range(3):
            result = await decorated()
            assert result == "ok"

    mock_sleep.assert_not_called()


@pytest.mark.unit
async def test_rate_limit_excess_calls_trigger_sleep():
    """제한을 초과하는 호출 시 asyncio.sleep이 호출됩니다."""
    mock_func = AsyncMock(return_value="ok")

    @rate_limit(calls=2, period=60.0)
    async def decorated():
        return await mock_func()

    with patch("asyncio.sleep", new_callable=AsyncMock) as mock_sleep:
        await decorated()  # 1번째
        await decorated()  # 2번째: calls_made 가득 참
        await decorated()  # 3번째: 제한 초과 → sleep 호출

    mock_sleep.assert_called_once()


@pytest.mark.unit
async def test_rate_limit_passes_args_and_kwargs():
    """인자가 원본 함수에 올바르게 전달됩니다."""
    mock_func = AsyncMock(return_value=42)

    @rate_limit(calls=10, period=1.0)
    async def decorated(x, *, y=0):
        return await mock_func(x, y=y)

    result = await decorated(1, y=2)

    assert result == 42
    mock_func.assert_called_once_with(1, y=2)


@pytest.mark.unit
async def test_rate_limit_preserves_function_metadata():
    """@wraps로 원본 함수의 이름과 docstring이 유지됩니다."""

    @rate_limit()
    async def my_rate_limited():
        """원본 docstring."""

    assert my_rate_limited.__name__ == "my_rate_limited"
    assert my_rate_limited.__doc__ == "원본 docstring."