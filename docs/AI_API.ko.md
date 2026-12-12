# AI API

계정당 활성 AI API 키는 기본 1개까지 발급할 수 있습니다. 같은 계정의 일반 AI API 키는 키 개수와 관계없이 60초당 30회 요청 한도를 공유합니다. 무제한 키는 이 한도에서 제외됩니다. 한도를 넘으면 `429` 응답이 반환되며 `Retry-After`가 포함될 수 있습니다.

AI API는 텍스트와 이미지 분석을 제공합니다. 호스팅 API 키와 별도의 인증 정보를 사용합니다.

## 기본 주소와 인증

```text
https://api.sicuwave.link/v1
```

AI API 키는 [https://host.sicuwave.link/host/api/](https://host.sicuwave.link/host/api/)에서 발급받아야 합니다. 호스팅 API 키와는 별도로 발급되는 인증 정보입니다.

AI API 키를 Bearer 토큰으로 전달합니다. `ai_api_key`를 지정하면 SDK의 `analyze_text()`와 `analyze_image()` 요청에 이 키가 사용됩니다.

```http
Authorization: Bearer <AI-API-키>
```

요청 한도를 넘으면 `429` 응답이 반환되며 `Retry-After` 헤더가 포함될 수 있습니다.

## 텍스트 분석

`POST /ai/text/analyze`

```json
{
  "text": "분석할 텍스트",
  "tier": "tsunami",
  "guild_id": 123456789,
  "allow_downgrade": true
}
```

`text`는 필수이며 1~1000자입니다. 선택 항목인 `tier`는 `wave`, `tsunami`, `tornado` 중 하나를 사용합니다. `guild_id`는 선택값이며 `allow_downgrade`의 기본값은 `true`입니다.

SDK 예시:

```python
result = await api.analyze_text(
    "분석할 텍스트",
    tier="tsunami",
    allow_downgrade=True,
)
```

응답에는 분석 결과, 레이블 또는 점수, 사용된 모델 등급과 처리 시간이 포함됩니다.

## 이미지 분석

`POST /ai/image/analyze`

요청 본문은 이미지 원본 바이트입니다. `Content-Type`에 `image/png`, `image/jpeg` 등 이미지 형식을 지정합니다. 기본 최대 크기는 10MiB입니다.

```python
from pathlib import Path

result = await api.analyze_image(
    Path("image.png"),
    content_type="image/png",
)
```

응답에는 이미지 분류 결과, 점수, 태그와 처리 시간이 포함됩니다.

## 오류

오류는 공통 API 응답 형식을 사용합니다.

```json
{"error":{"code":"unauthorized","message":"A Bearer credential is required"}}
```

`401`은 인증 정보 누락 또는 오류, `413`은 이미지 크기 초과, `422`는 입력 오류, `429`는 요청 한도 초과를 뜻합니다. SDK는 상황에 따라 `AuthenticationError`, `APIError`, `RateLimitError`를 발생시킵니다.
