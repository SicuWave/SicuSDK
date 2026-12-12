# SICUWAVE Python SDK

[`English`](README.md)

`sicuwave`는 SICUWAVE 호스팅 API와 AI API를 비동기로 호출하는 Python 클라이언트입니다. Python 3.10 이상을 지원하며 `httpx`를 사용합니다.

## 설치

SDK 폴더에서 활성화된 가상환경에 설치합니다.

```powershell
python -m pip install -e .
```

`-e` 옵션을 사용하면 현재 폴더의 소스 코드를 그대로 사용합니다. 일반 설치를 원하면 `-e`를 생략하세요.

## 인증 정보

호스팅 기능에는 호스팅 API 키를, AI 분석 기능에는 별도의 AI API 키를 사용합니다. 두 키 모두 [https://host.sicuwave.link/host/api/](https://host.sicuwave.link/host/api/)에서 발급받아야 합니다. 이 SDK는 인증 정보를 사용해 요청을 보내며 키를 생성하거나 관리하지 않습니다.

PowerShell에서 호스팅 API 키를 설정합니다.

```powershell
$env:SICUWAVE_API_KEY = "<호스팅 API 키>"
```

비동기 클라이언트를 사용합니다.

```python
import asyncio

from sicuwave import SicuWave


async def main():
    async with SicuWave.from_env() as api:
        result = await api.get_bots()
        for bot in result["bots"]:
            print(bot["id"], bot["bot_name"])


asyncio.run(main())
```

`async with` 블록을 벗어나면 HTTP 연결이 닫힙니다.

## AI 분석

AI API 키는 [https://host.sicuwave.link/host/api/](https://host.sicuwave.link/host/api/)에서 발급받은 뒤, 호스팅 API 키와 별도로 전달합니다.

```powershell
$env:SICUWAVE_AI_API_KEY = "<AI API 키>"
```

```python
import asyncio
import os

from sicuwave import SicuWave


async def main():
    async with SicuWave.from_env(
        ai_api_key=os.environ["SICUWAVE_AI_API_KEY"]
    ) as api:
        result = await api.analyze_text("분석할 텍스트")
        print(result)


asyncio.run(main())
```

## 클라이언트 설정

`SicuWave`는 `api_key`, 선택 인수 `ai_api_key`, `base_url`, `timeout`, 선택적인 `httpx` transport를 받습니다. 기본 API 주소는 `https://api.sicuwave.link`입니다. `from_env()`는 별도 지정이 없으면 `SICUWAVE_API_KEY` 환경 변수를 읽습니다.

```python
api = SicuWave(
    api_key=os.environ["SICUWAVE_API_KEY"],
    ai_api_key=os.getenv("SICUWAVE_AI_API_KEY"),
    timeout=15,
)
```

사용이 끝나면 비동기 컨텍스트 매니저를 사용하거나 `await api.close()`를 호출하세요.

## 주요 메서드

- 봇: `get_bots`, `get_bot`, `get_stats`, `get_console`, `control`
- 파일: `list_files`, `read_file`, `write_file`, `create_file`, `delete_file`, `rename_file`, `upload_file`
- 검사: `get_scans`, `scan_now`
- AI: `analyze_text`, `analyze_image`

## 오류와 요청 제한

`APIError`에는 `status_code`, `code`, `message`가 포함됩니다.

- `AuthenticationError`: 인증 정보가 유효하지 않거나 폐기된 경우
- `ForbiddenError`: 요청한 작업에 필요한 권한이 없는 경우
- `NotFoundError`: 요청한 리소스를 찾을 수 없거나 사용할 수 없는 경우
- `RateLimitError`: HTTP 429 응답. 서버가 `Retry-After`를 제공하면 `retry_after`에서 확인할 수 있습니다.

호스팅 API 키는 60초당 30회 요청으로 제한됩니다. 요청이 제한되면 안내된 시간만큼 기다린 뒤 재시도하세요. 다른 오류는 무조건 재시도하지 말고 상태 코드와 메시지를 확인하세요.
일반 AI API 키는 계정당 활성 키 1개가 기본이며, 같은 계정의 키들은 60초당 30회 요청 한도를 공유합니다. 무제한 키에는 이 제한이 적용되지 않습니다.

## API 참고 문서

- [호스팅 API](docs/HOST_API.ko.md)
- [AI API](docs/AI_API.ko.md)
