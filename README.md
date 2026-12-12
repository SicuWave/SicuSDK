# SICUWAVE Python SDK

[한국어](README.ko.md)

`sicuwave` is an asynchronous Python client for the SICUWAVE Hosting API and AI analysis API.
It supports Python 3.10+ and uses `httpx`.

## Install

From the SDK directory, install the package in your active virtual environment:

```powershell
python -m pip install -e .
```

Editable mode makes the local SDK source importable without copying it. Run the command while the current directory is `sdk`; the package can also be installed normally by omitting `-e`.

## Get an API key

### Hosting API key

1. Sign in to the Hosting dashboard with your Discord account.
2. Open **API 키 관리** at `/host/api/`.
3. Create a key and select only the scopes your application needs:
   - `read`: bot list, details, statistics, and console
   - `control`: start, restart, stop, and kill
   - `files:read`: workspace files and scan history
   - `files:write`: create, edit, upload, rename, and delete files
4. Copy the key immediately. It is shown only once.

Each user can have one active Hosting API key. Revoke the current key before issuing its replacement. Hosting API keys are limited to 30 requests per 60 seconds across reads and writes.

### AI API key

AI analysis uses a separate key. Issue a standard key from **Hosting dashboard → API 키 관리** at `/host/api/`; it is limited to 30 requests per 60 seconds. Administrators can also issue keys from **Admin panel → AI/모델 설정** and can grant or remove unlimited access for existing AI keys.

Never commit either key to source control or include it in logs. Store keys in environment variables or a secret manager.

## Quick start

Set the Hosting key in PowerShell:

```powershell
$env:SICUWAVE_API_KEY = "<your hosting API key>"
```

Then use the async client:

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

The client closes its HTTP connection when the `async with` block exits.

## API methods

- Bots: `get_bots`, `get_bot`, `get_stats`, `get_console`, `control`
- Files: `list_files`, `read_file`, `write_file`, `create_file`, `delete_file`, `rename_file`, `upload_file`
- Scans: `get_scans`, `scan_now`
- AI: `analyze_text`, `analyze_image`

The server checks key scopes and bot ownership for every request. Insufficient scopes raise `ForbiddenError`.

### AI analysis

Pass the separate AI key when creating the client. The Hosting key remains the default credential for Hosting endpoints:

```powershell
$env:SICUWAVE_AI_API_KEY = "<your AI API key>"
```

```python
import asyncio
import os

from sicuwave import SicuWave


async def main():
    async with SicuWave.from_env(
        ai_api_key=os.environ["SICUWAVE_AI_API_KEY"]
    ) as api:
        result = await api.analyze_text("Text to analyze")
        print(result)


asyncio.run(main())
```

## Errors and rate limits

`APIError` includes `status_code`, `code`, and `message`. Common subclasses are:

- `AuthenticationError` for an invalid or revoked key
- `ForbiddenError` when the key lacks a required scope
- `NotFoundError` when a resource is unavailable
- `RateLimitError` for HTTP 429; its `retry_after` attribute contains the server's `Retry-After` value when provided

Catch `RateLimitError` to pause before retrying. Do not retry other errors blindly; inspect their status and message.

## More information

See [the API reference](../docs/HOST_API.md) for Hosting endpoints and [the AI API guide](../docs/AI_API.md) for AI request formats.
