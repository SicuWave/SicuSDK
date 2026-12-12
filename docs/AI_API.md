# AI API

The AI API provides text and image analysis. It uses a credential separate from the Hosting API key.

The default issuance limit is one active AI API key per account. All non-unlimited AI keys on the same account share a quota of 30 requests per 60 seconds. Unlimited keys bypass this quota. Exceeding the quota returns `429` and may include `Retry-After`.

## Base URL and authentication

```text
https://api.sicuwave.link/v1
```

Issue your AI API key at [https://host.sicuwave.link/host/api/](https://host.sicuwave.link/host/api/). It is a separate credential from the Hosting API key.

Send the AI API key as a Bearer token. The SDK sets this credential for `analyze_text()` and `analyze_image()` calls when `ai_api_key` is provided.

```http
Authorization: Bearer <ai-api-key>
```

When the quota is exceeded, the API returns `429` and may include `Retry-After`.

## Text analysis

`POST /ai/text/analyze`

```json
{
  "text": "Text to analyze",
  "tier": "tsunami",
  "guild_id": 123456789,
  "allow_downgrade": true
}
```

`text` is required and may contain 1–1000 characters. `tier` is optional and accepts `wave`, `tsunami`, or `tornado`. `guild_id` is optional. `allow_downgrade` defaults to `true`.

SDK example:

```python
result = await api.analyze_text(
    "Text to analyze",
    tier="tsunami",
    allow_downgrade=True,
)
```

The response contains the analysis result, labels or scores, selected model tier, and processing latency.

## Image analysis

`POST /ai/image/analyze`

The request body is the raw image bytes. Set `Content-Type` to the image format, for example `image/png` or `image/jpeg`. The default maximum image size is 10 MiB.

```python
from pathlib import Path

result = await api.analyze_image(
    Path("image.png"),
    content_type="image/png",
)
```

The response contains image classifications, scores, tags, and processing latency.

## Errors

Errors use the standard API response:

```json
{"error":{"code":"unauthorized","message":"A Bearer credential is required"}}
```

`401` indicates invalid or missing credentials, `413` indicates an oversized image, `422` indicates invalid input, and `429` indicates the current request quota has been reached. The SDK raises `AuthenticationError`, `APIError`, or `RateLimitError` as appropriate.
