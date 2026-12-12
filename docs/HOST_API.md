# Hosting API

The SDK uses the SICUWAVE Hosting API to query and manage bots, files, and scan results.

## Base URL and authentication

```text
https://api.sicuwave.link/v1
```

Issue your Hosting API key at [https://host.sicuwave.link/host/api/](https://host.sicuwave.link/host/api/). Select only the permissions your application needs when issuing it.

Send a Hosting API key as a Bearer token:

```http
Authorization: Bearer <hosting-api-key>
```

Requests are limited to 30 per 60 seconds per key. A `429` response may include a `Retry-After` header. Use only the permissions your application needs:

| Permission | Operations |
|---|---|
| `read` | List bots, read bot details, statistics, and console output |
| `control` | Start, restart, stop, or kill a bot |
| `files:read` | List/read files, view scan history, and request a scan |
| `files:write` | Create, edit, upload, rename, and delete files |

Operations are limited to bots associated with the authenticated account.

## Endpoints

All paths below are relative to `/v1`.

| Method | Path | SDK method | Permission |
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

File paths are relative to the bot workspace. The service validates paths and may mask sensitive file contents.

## Errors

Error responses use this shape:

```json
{"error":{"code":"forbidden","message":"Required permission is missing"}}
```

The SDK maps `401` to `AuthenticationError`, `403` to `ForbiddenError`, `404` to `NotFoundError`, and `429` to `RateLimitError`. Other unsuccessful responses raise `APIError`.
