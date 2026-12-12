# 호스팅 API

`sicuwave` SDK는 호스팅 API로 봇, 파일, 검사 결과를 조회하고 관리합니다.

## 기본 주소와 인증

```text
https://api.sicuwave.link/v1
```

호스팅 API 키는 [https://host.sicuwave.link/host/api/](https://host.sicuwave.link/host/api/)에서 발급받아야 합니다. 발급 시 애플리케이션에 필요한 권한만 선택하세요.

호스팅 API 키를 Bearer 토큰으로 전달합니다.

```http
Authorization: Bearer <호스팅-API-키>
```

키별 요청 제한은 60초당 30회입니다. `429` 응답에는 `Retry-After` 헤더가 포함될 수 있습니다. 애플리케이션에 필요한 최소 권한만 사용하세요.

| 권한 | 작업 |
|---|---|
| `read` | 봇 목록·정보·통계·콘솔 조회 |
| `control` | 봇 시작·재시작·정지·강제 종료 |
| `files:read` | 파일 조회, 검사 기록 조회 및 검사 요청 |
| `files:write` | 파일 생성·수정·업로드·이름 변경·삭제 |

요청은 인증된 계정에 연결된 봇에만 적용됩니다.

## 엔드포인트

아래 경로는 모두 `/v1` 기준입니다.

| 메서드 | 경로 | SDK 메서드 | 권한 |
|---|---|---|---|
| `GET` | `/bots` | `get_bots()` | `read` |
| `GET` | `/bots/{bot_id}` | `get_bot(bot_id)` | `read` |
| `GET` | `/bots/{bot_id}/stats` | `get_stats(bot_id)` | `read` |
| `GET` | `/bots/{bot_id}/console?cursor=0&limit=100` | `get_console(bot_id, cursor=0, limit=100)` | `read` |
| `POST` | `/bots/{bot_id}/control/{action}` | `control(bot_id, action)` | `control` |
| `GET` | `/bots/{bot_id}/files` | `list_files(bot_id)` | `files:read` |
| `GET` | `/bots/{bot_id}/files/content?path=...` | `read_file(bot_id, path)` | `files:read` |
| `GET` | `/bots/{bot_id}/scans?limit=100` | `get_scans(bot_id, limit=100)` | `files:read` |
| `POST` | `/bots/{bot_id}/scans` | `scan_now(bot_id)` | `files:read` |
| `PUT` | `/bots/{bot_id}/files/content` | `write_file(bot_id, path, content)` | `files:write` |
| `POST` | `/bots/{bot_id}/files/create` | `create_file(bot_id, path, type="file")` | `files:write` |
| `POST` | `/bots/{bot_id}/files/delete` | `delete_file(bot_id, path)` | `files:write` |
| `POST` | `/bots/{bot_id}/files/rename` | `rename_file(bot_id, path, new_path)` | `files:write` |
| `POST` | `/bots/{bot_id}/files/upload?path=...` | `upload_file(bot_id, path, content)` | `files:write` |

파일 경로는 봇 워크스페이스 기준 상대 경로입니다. 서버에서 경로를 검증하며 민감한 파일 내용은 가려질 수 있습니다.

## 오류

오류 응답 형식:

```json
{"error":{"code":"forbidden","message":"Required permission is missing"}}
```

SDK는 `401`을 `AuthenticationError`, `403`을 `ForbiddenError`, `404`를 `NotFoundError`, `429`를 `RateLimitError`로 변환합니다. 그 외 실패 응답은 `APIError`를 발생시킵니다.
