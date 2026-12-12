# 호스팅 API

기본 공개 주소는 `https://api.sicuwave.link`이며 로컬 기본 포트는 `12017`입니다. OpenAPI UI는 `/v1/docs`, 스키마는 `/v1/openapi.json`에서 확인할 수 있습니다. 공개 API는 사용자별 Bearer 토큰으로 인증하며 DB에는 토큰의 SHA-256 해시만 저장됩니다.

## 인증과 스코프

```http
Authorization: Bearer <호스팅 API 토큰>
```

호스팅 API 토큰은 호스팅 페이지에서 계정당 활성 1개를 발급할 수 있습니다. 기존 키를 폐기하면 새 키를 발급할 수 있습니다. 필요한 최소 스코프만 부여하세요. AI API 키는 별도 자격 증명으로 관리자 패널에서만 발급하며, 호스팅 토큰으로는 AI 분석 API를 호출할 수 없습니다.

| 스코프 | 기능 |
|---|---|
| `read` | 봇 목록·정보·통계·콘솔 조회 |
| `control` | 시작·재시작·정지·강제 종료 |
| `files:read` | 워크스페이스 파일·검사 내역 조회 및 검사 실행 |
| `files:write` | 파일·디렉터리 생성, 편집, 업로드, 이름 변경, 삭제 |

사용자는 자신이 소유한 봇만 조회·제어할 수 있습니다. API 키별 요청 제한은 읽기와 변경 요청을 합쳐 60초당 30회입니다. 초과 응답은 HTTP `429`이며 `Retry-After` 헤더를 포함합니다.

## 엔드포인트

| 메서드 | 경로 | 권한 |
|---|---|---|
| `GET` | `/v1/bots` | `read` |
| `GET` | `/v1/bots/{bot_id}` | `read` |
| `GET` | `/v1/bots/{bot_id}/stats` | `read` |
| `GET` | `/v1/bots/{bot_id}/console?cursor=0&limit=100` | `read` |
| `POST` | `/v1/bots/{bot_id}/control/{start\|restart\|stop\|kill}` | `control` |
| `GET` | `/v1/bots/{bot_id}/files` | `files:read` |
| `GET` | `/v1/bots/{bot_id}/files/content?path=...` | `files:read` |
| `GET` | `/v1/bots/{bot_id}/scans?limit=100` | `files:read` |
| `POST` | `/v1/bots/{bot_id}/scans` | `files:read` |
| `PUT` | `/v1/bots/{bot_id}/files/content` | `files:write` |
| `POST` | `/v1/bots/{bot_id}/files/create` | `files:write` |
| `POST` | `/v1/bots/{bot_id}/files/delete` | `files:write` |
| `POST` | `/v1/bots/{bot_id}/files/rename` | `files:write` |
| `POST` | `/v1/bots/{bot_id}/files/upload?path=...` | `files:write` |

쓰기 API의 JSON 필드는 OpenAPI 스키마에 정의되어 있습니다. 파일 경로는 워크스페이스 안으로 제한되며 민감 파일은 기본 마스킹됩니다.

응답 오류는 `{"error":{"code":"...","message":"..."}}` 형식입니다. 주요 상태는 인증 `401`, 권한 부족 `403`, 미발견 `404`, 요청 제한 `429`, 입력 검증 `422`, 상위 서비스 이용 불가 `503`입니다.

## 운영 메트릭과 로그

요청별 메트릭과 최근 최대 1000건의 로그는 기본 `logs/hostapi_metrics.json`에 요청마다 갱신·저장됩니다. `HOSTAPI_METRICS_PATH`로 파일 위치를 바꿀 수 있습니다. Docker Compose에서는 `/app/logs` 볼륨에 보존됩니다.

관리자 로그인 후 **호스트 API 운영** 화면에서 총 요청·성공·실패 수, 평균 시간 및 최근 200건 로그를 볼 수 있습니다. 내부 지표 API `GET /v1/admin/metrics`는 `X-API-Key: DB_API_KEY` 인증이 필요하며 일반 API 토큰에는 공개되지 않습니다.

- **평균 API 처리 시간 (`average_end_to_end_ms`)**: 호스트 API 서버가 요청을 받은 시점부터 응답을 생성한 시점까지의 평균입니다. AI 호출은 키 검증과 AI 서버 왕복 시간을 포함합니다. 클라이언트 네트워크 전송 시간은 측정할 수 없어 포함하지 않습니다.
- **AI 평균 순수 계산 시간 (`average_net_computation_ms`)**: AI 서버 응답의 `latency_ms` 평균입니다. AI 모델 추론과 AI 서버 내부 동시성 대기를 포함하며 네트워크 왕복 시간은 제외합니다. AI 요청만 집계합니다.

각 로그에는 UTC 시각, HTTP 메서드, 경로 템플릿, 상태 코드, 성공 여부, 처리 시간만 저장합니다. 요청 본문, 프롬프트, 이미지, 인증 헤더·토큰, IP 주소는 저장하지 않습니다. `/health`와 운영 메트릭 조회 요청은 통계에 포함하지 않습니다.
