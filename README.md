# custom-py-utils

Python 프로젝트에서 공통으로 사용하는 유틸리티 모음입니다.

---

## 설치

### 요구 사항

- Python 3.10+
- [uv](https://docs.astral.sh/uv/getting-started/installation/)

### uv로 설치

```bash
# 저장소 클론
git clone <repo-url>
cd CustomPyUtils

# 의존성 설치 (dev 포함)
uv sync --dev

# 편집 가능 모드로 패키지 설치
uv pip install -e .

# pre-commit 훅 등록
uv run pre-commit install
```

### import

```python
# 개별 import
from utils.cache import TTLCache
from utils.chunks import chunk_list, process_in_chunks
from utils.decorators import retry_async, measure_time, rate_limit
from utils.formattings import format_number, truncate_string, safe_json_loads, deep_merge_dicts
from utils.times import get_timestamp, get_timestamp_ms, format_timestamp, parse_timeframe

# 패키지에서 한 번에 import
from utils import TTLCache, chunk_list, retry_async, format_number, get_timestamp
```

---

## 유틸리티 레퍼런스

### cache — TTL 기반 인메모리 캐시

#### `TTLCache(ttl: int = 300)`

키-값 쌍을 저장하며, TTL이 경과한 항목은 `get` 호출 시점에 자동 삭제됩니다.

| 메서드 | 설명 |
|--------|------|
| `set(key, value)` | 값 저장 (기존 키는 값·타임스탬프 갱신) |
| `get(key)` → `Any \| None` | TTL 내 값 반환, 만료 또는 없으면 `None` |
| `clear()` | 전체 항목 삭제 |

```python
from utils.cache import TTLCache

cache = TTLCache(ttl=60)  # 60초 유효

cache.set("user:1", {"name": "Alice"})
cache.get("user:1")   # {"name": "Alice"}
cache.get("missing")  # None

cache.clear()
```

---

### chunks — 리스트 청크 처리

#### `chunk_list(lst, chunk_size) → list[list]`

리스트를 지정한 크기의 청크로 분할합니다.

```python
from utils.chunks import chunk_list

chunk_list([1, 2, 3, 4, 5], chunk_size=2)
# [[1, 2], [3, 4], [5]]
```

#### `process_in_chunks(items, processor, chunk_size=100)` *(async)*

항목들을 청크 단위로 나누어 비동기 병렬 처리합니다. 청크 내 항목은 `asyncio.gather`로 동시 실행되며, 결과 순서는 입력 순서를 유지합니다.

```python
import asyncio
from utils.chunks import process_in_chunks

async def fetch(item):
    await asyncio.sleep(0.1)
    return item * 2

results = asyncio.run(process_in_chunks([1, 2, 3, 4, 5], fetch, chunk_size=2))
# [2, 4, 6, 8, 10]
```

---

### decorators — 함수 데코레이터

#### `@retry_async(max_retries=3, delay=1.0, exponential_backoff=True)`

비동기 함수 실패 시 자동 재시도합니다. 모든 재시도 실패 시 마지막 예외를 발생시킵니다.

| 파라미터 | 설명 |
|----------|------|
| `max_retries` | 최대 재시도 횟수 (기본값 3) |
| `delay` | 재시도 간 대기 시간 초 (기본값 1.0) |
| `exponential_backoff` | `True`이면 `delay * 2^attempt`로 대기 시간 증가 |

```python
from utils.decorators import retry_async

@retry_async(max_retries=3, delay=0.5, exponential_backoff=True)
async def call_api():
    ...
```

#### `@measure_time`

함수 실행 시간을 측정하여 DEBUG 레벨로 로깅합니다. `async`/`sync` 함수 모두 지원합니다.

```python
from utils.decorators import measure_time

@measure_time
async def heavy_task():
    ...

@measure_time
def sync_task():
    ...
```

#### `@rate_limit(calls=10, period=1.0)`

비동기 함수의 호출 빈도를 제한합니다. `period`초 내에 `calls` 횟수를 초과하면 다음 호출까지 자동 대기합니다.

```python
from utils.decorators import rate_limit

@rate_limit(calls=5, period=1.0)
async def limited_api_call():
    ...
```

---

### formattings — 데이터 포맷팅

#### `format_number(value, decimals=2) → str`

숫자를 천 단위 구분자와 지정 소수점 자리수로 포맷팅합니다.

```python
from utils.formattings import format_number

format_number(1234567.89)        # "1,234,567.89"
format_number(1000, decimals=0)  # "1,000"
```

#### `truncate_string(text, max_length=50, suffix="...") → str`

문자열이 최대 길이를 초과하면 잘라내고 suffix를 붙입니다.

```python
from utils.formattings import truncate_string

truncate_string("Hello, World!", max_length=8)  # "Hello..."
truncate_string("Hi", max_length=10)            # "Hi"
```

#### `safe_json_loads(json_str, default=None) → Any`

JSON 파싱 실패 시 예외 없이 `default` 값을 반환합니다.

```python
from utils.formattings import safe_json_loads

safe_json_loads('{"key": 1}')          # {"key": 1}
safe_json_loads("invalid", default={}) # {}
```

#### `deep_merge_dicts(dict1, dict2) → dict`

두 딕셔너리를 재귀적으로 병합합니다. 충돌 시 `dict2` 값이 우선하며, 원본은 변경되지 않습니다.

```python
from utils.formattings import deep_merge_dicts

d1 = {"a": {"x": 1, "y": 2}}
d2 = {"a": {"y": 99, "z": 3}, "b": 4}

deep_merge_dicts(d1, d2)
# {"a": {"x": 1, "y": 99, "z": 3}, "b": 4}
```

---

### times — 시간 유틸리티

#### `get_timestamp() → int`

현재 Unix timestamp를 정수로 반환합니다.

```python
from utils.times import get_timestamp

get_timestamp()  # 1700000000
```

#### `get_timestamp_ms() → int`

현재 시간을 밀리초 단위 정수로 반환합니다.

```python
from utils.times import get_timestamp_ms

get_timestamp_ms()  # 1700000000123
```

#### `format_timestamp(timestamp, fmt="%Y-%m-%d %H:%M:%S") → str`

Unix timestamp를 읽기 쉬운 문자열로 변환합니다 (UTC 기준).

```python
from utils.times import format_timestamp

format_timestamp(0)                        # "1970-01-01 00:00:00"
format_timestamp(1700000000, "%Y/%m/%d")   # "2023/11/14"
```

#### `parse_timeframe(timeframe) → timedelta`

`"1h"`, `"30m"` 등의 문자열을 `timedelta`로 변환합니다.

| 단위 | 의미 | 예시 |
|------|------|------|
| `s` | 초 | `"30s"` → `timedelta(seconds=30)` |
| `m` | 분 | `"5m"` → `timedelta(minutes=5)` |
| `h` | 시 | `"1h"` → `timedelta(hours=1)` |
| `d` | 일 | `"7d"` → `timedelta(days=7)` |
| `w` | 주 | `"2w"` → `timedelta(weeks=2)` |

```python
from utils.times import parse_timeframe

parse_timeframe("1h")   # timedelta(hours=1)
parse_timeframe("30m")  # timedelta(minutes=30)
```

---

## 개발

### 테스트

```bash
uv run pytest            # 전체 테스트 (커버리지 포함)
uv run pytest --no-cov   # 커버리지 없이 빠르게
uv run pytest -m unit    # unit 마커만
```

### Lint / Format

```bash
uv run ruff check --fix . && uv run ruff format .
```

### 보안 분석

```bash
uv run bandit -c bandit.yaml -r utils/
```