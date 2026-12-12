# AI API

AI 분석은 기본적으로 내부 서비스(`AI_SERVER_URL`, 포트 12002)에서 제공됩니다. 공개 클라이언트는 AI 서버 내부 키를 사용하지 마세요. 관리자 패널에서만 발급하는 AI API 키를 Bearer 인증에 사용합니다. 호스트 API의 엔드포인트와 호스팅 API 토큰 발급 방식은 별도입니다.

## 호스팅 API를 통한 호출

기본 주소는 `https://api.sicuwave.link`입니다. 모든 요청은 관리자 패널에서 발급한 AI API 키의 `Authorization: Bearer <AI_API_KEY>` 헤더가 필요합니다. 일반 호스팅 API 토큰은 AI 분석 인증에 사용할 수 없습니다.

관리자 패널의 **AI/모델 설정 → AI API 키 발급**에서 사용자 ID와 키 이름을 입력해 발급합니다. `sba_`로 시작하는 키 원문은 발급 직후 한 번만 표시되며, 이후에는 재조회할 수 없습니다. 기존 키의 마지막 사용 시각 확인 및 폐기도 같은 화면에서 할 수 있습니다.

### 텍스트 분석

`POST /v1/ai/text/analyze`

```http
POST /v1/ai/text/analyze HTTP/1.1
Authorization: Bearer <token>
Content-Type: application/json
```

```json
{
  "text": "분석할 텍스트",
  "tier": "tsunami",
  "guild_id": 123456789,
  "allow_downgrade": true
}
```

`text`는 1~1000자입니다. `tier`로 모델 등급을 선택할 수 있으며 `wave`, `tsunami`, `tornado` 중 하나를 지정합니다. 생략하면 `tsunami`를 요청합니다. `guild_id`는 선택값이고 `allow_downgrade`는 기본 `true`입니다. 과부하일 때 허용된 프로필 강등이 적용될 수 있습니다.

응답에는 판정 레이블·확률, 태그, 사용된 `model_tier`, `latency_ms`가 포함됩니다.

### 이미지 분석

`POST /v1/ai/image/analyze`

관리자 발급 AI API 키가 필요합니다. 요청 본문은 이미지 원본 바이트이며 `Content-Type`은 `image/png`, `image/jpeg` 등 `image/*` 형식이어야 합니다. 최대 크기는 기본 10 MiB이며 `HOSTAPI_MAX_AI_IMAGE_MB`로 조정할 수 있습니다.

응답에는 이미지 등급별 점수, 태그, NSFW 판정과 `latency_ms`가 포함됩니다.

### 오류와 제한

오류는 다음 형식으로 반환됩니다.

```json
{"error":{"code":"unauthorized","message":"Bearer 토큰이 필요합니다."}}
```

인증 오류는 `401`, 스코프 부족은 `403`, 크기 초과는 `413`, 잘못된 입력은 `422`, 상위 AI 서버 연결 실패는 `503` 또는 `502`입니다. 기본 AI API 키는 60초당 30회 제한이며 초과 응답은 `429`와 `Retry-After` 헤더를 반환합니다. 관리자는 관리자 패널에서 키별로 무제한을 설정하거나 해제할 수 있습니다.

## 내부 AI 서버 직접 호출

봇·내부 서비스 전용입니다. `X-API-Key: AI_SERVER_API_KEY` 인증을 사용하며 공개 클라이언트에 키를 제공하지 마세요. 공개용 AI API 키는 이 서버 키와 다르며 관리자 패널에서 발급됩니다.

| 메서드 | 경로 | 입력 |
|---|---|---|
| `POST` | `/v1/text/analyze` | 위와 같은 JSON |
| `POST` | `/v1/image/analyze` | `multipart/form-data`, 필드 이름 `file` |
| `GET` | `/v1/stats` | 최근 AI 분석 통계 |
| `GET` | `/health` | 서비스·모델 준비 상태 |

내부 AI 서버의 OpenAPI는 내부 네트워크에서 `/docs`와 `/openapi.json`으로 확인할 수 있습니다.
