# SICUWAVE Python SDK

[한국어](README.ko.md)

`sicuwave` is an asynchronous Python client for the SICUWAVE Hosting and AI APIs. It supports Python 3.10+ and uses `httpx`.

## Install

From the SDK directory, install into the active virtual environment:

```powershell
python -m pip install -e .
```

Editable mode uses the source in this directory. Omit `-e` for a regular install.

## Credentials

The client uses a Hosting API key for Hosting methods and a separate AI API key for analysis methods. Both keys must be issued at [https://host.sicuwave.link/host/api/](https://host.sicuwave.link/host/api/). The SDK consumes credentials; it does not create or manage them.

Set the Hosting API key in PowerShell:

```powershell
$env:SICUWAVE_API_KEY = "<hosting API key>"
```

Create a client and make an asynchronous request:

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

The `async with` block closes the HTTP connection when it exits.

## AI analysis

Issue the AI API key at [https://host.sicuwave.link/host/api/](https://host.sicuwave.link/host/api/), then set it separately and pass it to the client:

```powershell
$env:SICUWAVE_AI_API_KEY = "<AI API key>"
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

## Client configuration

`SicuWave` accepts `api_key`, optional `ai_api_key`, `base_url`, `timeout`, and an optional `httpx` transport. The default base URL is `https://api.sicuwave.link`; `from_env()` reads `SICUWAVE_API_KEY` unless another variable name is provided.

```python
import os

api = SicuWave(
    api_key=os.environ["SICUWAVE_API_KEY"],
    ai_api_key=os.getenv("SICUWAVE_AI_API_KEY"),
    timeout=15,
)
```

Use the async context manager or call `await api.close()` when finished.

## Available methods

- Bots: `get_bots`, `get_bot`, `get_stats`, `get_console`, `control`
- Files: `list_files`, `read_file`, `write_file`, `create_file`, `delete_file`, `rename_file`, `upload_file`
- Scans: `get_scans`, `scan_now`
- AI: `analyze_text`, `analyze_image`

## Errors and request limits

`APIError` exposes `status_code`, `code`, and `message`. Specific subclasses are:

- `AuthenticationError`: the credential is invalid or revoked
- `ForbiddenError`: the credential does not permit the requested operation
- `NotFoundError`: the requested resource does not exist or is unavailable
- `RateLimitError`: HTTP 429; `retry_after` contains the server's `Retry-After` value when provided

Hosting API keys are limited to 30 requests per 60 seconds. If a request is rate-limited, wait for the provided retry interval before trying again. Check other errors instead of retrying them blindly.
The default limit is one active AI API key per account. All non-unlimited AI keys on the same account share a quota of 30 requests per 60 seconds.

## API references

- [Hosting API](docs/HOST_API.md)
- [AI API](docs/AI_API.md)
