# SICUWAVE Python SDK

`sicuwave`는 SICUWAVE 호스팅 API와 AI 분석 API를 비동기로 호출하는 Python 라이브러리입니다.
Python 3.10 이상을 지원하며 HTTP 통신에 `httpx`를 사용합니다.

[English](README.md)

## 설치

`sdk` 폴더에서 가상환경을 활성화한 다음 설치합니다. SDK 폴더만 별도로 받은 경우에도 해당 폴더로 이동해 실행하면 됩니다.

```powershell
python -m pip install -e .
```

`-e` 옵션을 사용하면 소스 파일을 복사하지 않고 현재 폴더의 SDK 코드를 사용합니다. 이 옵션을 빼면 일반 설치로 사용할 수 있습니다.

## API 키 발급

### 호스팅 API 키

1. Discord 계정으로 호스팅 대시보드에 로그인합니다.
2. `/host/api/`의 **API 키 관리** 페이지를 엽니다.
3. API 키를 만들고 필요한 최소 권한만 선택합니다.
   - `read`: 봇 목록·정보·통계·콘솔 조회
   - `control`: 봇 시작·재시작·정지·강제 종료
   - `files:read`: 워크스페이스 파일 및 검사 기록 조회
   - `files:write`: 파일 생성·수정·업로드·이름 변경·삭제
4. 키 원문은 발급 직후 한 번만 표시되므로 즉시 복사해 안전하게 보관합니다.

사용자당 활성 호스팅 API 키는 하나만 발급할 수 있습니다. 새 키가 필요하면 기존 키를 먼저 폐기하세요. 읽기와 쓰기를 합쳐 60초당 30회 요청할 수 있습니다.

### AI API 키

AI 분석에는 호스팅 API 키와 별도의 AI API 키가 필요합니다. 기본 AI 키는 **호스팅 대시보드 → API 키 관리**(`/host/api/`)에서 직접 발급할 수 있으며, 60초당 30회 요청으로 제한됩니다. 관리자도 **관리자 패널 → AI/모델 설정** 또는 관리자 대시보드에서 키를 발급할 수 있고, 기존 AI 키에 무제한 권한을 부여하거나 해제할 수 있습니다.

키를 소스 저장소에 커밋하거나 로그에 기록하지 마세요. 환경 변수나 비밀 정보 관리 도구에 저장하세요.

## 빠른 시작

PowerShell에서 호스팅 API 키를 환경 변수로 설정합니다.

```powershell
$env:SICUWAVE_API_KEY = "<발급받은 호스팅 API 키>"
```

이후 비동기 클라이언트를 사용할 수 있습니다.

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

`async with` 블록을 벗어나면 클라이언트가 HTTP 연결을 닫습니다.

## API 메서드

- 봇: `get_bots`, `get_bot`, `get_stats`, `get_console`, `control`
- 파일: `list_files`, `read_file`, `write_file`, `create_file`, `delete_file`, `rename_file`, `upload_file`
- 검사: `get_scans`, `scan_now`
- AI: `analyze_text`, `analyze_image`

서버는 매 요청마다 키의 권한 범위와 봇 소유권을 확인합니다. 필요한 권한이 없으면 `ForbiddenError`가 발생합니다.

### AI 분석

클라이언트를 만들 때 별도 AI 키를 전달합니다. 호스팅 API 요청에는 호스팅 키가 계속 사용됩니다.

```powershell
$env:SICUWAVE_AI_API_KEY = "<발급받은 AI API 키>"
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

## 오류와 요청 제한

`APIError`에는 `status_code`, `code`, `message`가 포함됩니다. 주요 하위 예외는 다음과 같습니다.

- `AuthenticationError`: 키가 유효하지 않거나 폐기된 경우
- `ForbiddenError`: 키에 필요한 권한 범위가 없는 경우
- `NotFoundError`: 리소스를 찾을 수 없는 경우
- `RateLimitError`: HTTP 429 응답. 서버가 `Retry-After`를 제공하면 `retry_after` 속성에서 확인할 수 있습니다.

`RateLimitError`가 발생하면 안내된 시간만큼 기다렸다가 재시도하세요. 다른 오류는 무조건 재시도하지 말고 상태 코드와 메시지를 확인하세요.

## 더 알아보기

호스팅 API 경로는 [API 문서](../docs/HOST_API.md)를, AI 요청 형식은 [AI API 안내](../docs/AI_API.md)를 참고하세요.
