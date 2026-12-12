from __future__ import annotations

import os
from pathlib import Path
from types import TracebackType
from typing import Any, Literal, TypeVar

import httpx

from .errors import (
    APIError,
    AuthenticationError,
    ForbiddenError,
    NotFoundError,
    RateLimitError,
)

ControlAction = Literal["start", "restart", "stop", "kill"]
_Client = TypeVar("_Client", bound="SicuWave")


class SicuWave:
    """Asynchronous client for the SICUWAVE Hosting API."""

    def __init__(
        self,
        api_key: str,
        *,
        ai_api_key: str | None = None,
        base_url: str = "https://api.sicuwave.link",
        timeout: float = 30.0,
        transport: httpx.AsyncBaseTransport | None = None,
    ):
        if not api_key or not api_key.strip():
            raise ValueError("api_key must not be empty")
        self._http = httpx.AsyncClient(
            base_url=base_url.rstrip("/"),
            headers={"Authorization": f"Bearer {api_key.strip()}"},
            timeout=timeout,
            transport=transport,
        )
        self._ai_api_key = ai_api_key.strip() if ai_api_key else None

    @classmethod
    def from_env(cls, variable: str = "SICUWAVE_API_KEY", **kwargs: Any) -> SicuWave:
        """Create a client from an environment variable."""
        api_key = os.getenv(variable)
        if not api_key:
            raise ValueError(f"Environment variable {variable} is not set")
        return cls(api_key, **kwargs)

    async def __aenter__(self: _Client) -> _Client:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        await self.close()

    async def close(self) -> None:
        await self._http.aclose()

    async def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        api_key = kwargs.pop("api_key", None)
        if api_key:
            request_headers = dict(kwargs.pop("headers", {}))
            request_headers["Authorization"] = f"Bearer {api_key}"
            kwargs["headers"] = request_headers
        try:
            response = await self._http.request(method, f"/v1{path}", **kwargs)
        except httpx.HTTPError as exc:
            raise APIError(0, "transport_error", str(exc)) from exc

        if response.is_success:
            if response.status_code == 204 or not response.content:
                return None
            return response.json()

        try:
            payload = response.json()
        except ValueError:
            payload = {}
        detail = payload.get("error", {}) if isinstance(payload, dict) else {}
        code = str(detail.get("code", "api_error"))
        message = str(detail.get("message", response.text or response.reason_phrase))
        arguments = (response.status_code, code, message)
        if response.status_code == 401:
            raise AuthenticationError(*arguments)
        if response.status_code == 403:
            raise ForbiddenError(*arguments)
        if response.status_code == 404:
            raise NotFoundError(*arguments)
        if response.status_code == 429:
            try:
                retry_after = float(response.headers["Retry-After"])
            except (KeyError, ValueError):
                retry_after = None
            raise RateLimitError(*arguments, retry_after=retry_after)
        raise APIError(*arguments)

    async def get_bots(self) -> dict[str, Any]:
        return await self._request("GET", "/bots")

    async def get_bot(self, bot_id: int) -> dict[str, Any]:
        return await self._request("GET", f"/bots/{bot_id}")

    async def get_stats(self, bot_id: int) -> dict[str, Any]:
        return await self._request("GET", f"/bots/{bot_id}/stats")

    async def get_console(
        self, bot_id: int, *, cursor: int = 0, limit: int = 100
    ) -> dict[str, Any]:
        return await self._request(
            "GET",
            f"/bots/{bot_id}/console",
            params={"cursor": cursor, "limit": limit},
        )

    async def control(self, bot_id: int, action: ControlAction) -> dict[str, Any]:
        if action not in {"start", "restart", "stop", "kill"}:
            raise ValueError(f"Unsupported control action: {action}")
        return await self._request("POST", f"/bots/{bot_id}/control/{action}")

    async def list_files(self, bot_id: int) -> dict[str, Any]:
        return await self._request("GET", f"/bots/{bot_id}/files")

    async def read_file(self, bot_id: int, path: str) -> dict[str, Any]:
        return await self._request(
            "GET", f"/bots/{bot_id}/files/content", params={"path": path}
        )

    async def write_file(
        self, bot_id: int, path: str, content: str, *, allow_secret: bool = False
    ) -> dict[str, Any]:
        return await self._request(
            "PUT",
            f"/bots/{bot_id}/files/content",
            json={"path": path, "content": content, "allow_secret": allow_secret},
        )

    async def create_file(
        self, bot_id: int, path: str, *, type: Literal["file", "dir"] = "file"
    ) -> dict[str, Any]:
        return await self._request(
            "POST",
            f"/bots/{bot_id}/files/create",
            json={"path": path, "type": type},
        )

    async def delete_file(self, bot_id: int, path: str) -> dict[str, Any]:
        return await self._request(
            "POST", f"/bots/{bot_id}/files/delete", json={"path": path}
        )

    async def rename_file(
        self, bot_id: int, path: str, new_path: str
    ) -> dict[str, Any]:
        return await self._request(
            "POST",
            f"/bots/{bot_id}/files/rename",
            json={"path": path, "new_path": new_path},
        )

    async def upload_file(
        self, bot_id: int, path: str, content: bytes | bytearray | Path
    ) -> dict[str, Any]:
        data = content.read_bytes() if isinstance(content, Path) else bytes(content)
        return await self._request(
            "POST",
            f"/bots/{bot_id}/files/upload",
            params={"path": path},
            content=data,
        )

    async def get_scans(self, bot_id: int, *, limit: int = 100) -> dict[str, Any]:
        return await self._request(
            "GET", f"/bots/{bot_id}/scans", params={"limit": limit}
        )

    async def scan_now(self, bot_id: int) -> dict[str, Any]:
        return await self._request("POST", f"/bots/{bot_id}/scans")

    async def analyze_text(
        self,
        text: str,
        *,
        tier: Literal["wave", "tsunami", "tornado"] | None = None,
        guild_id: int | None = None,
        allow_downgrade: bool = True,
    ) -> dict[str, Any]:
        if not self._ai_api_key:
            raise ValueError("Set ai_api_key to use AI analysis endpoints")
        payload: dict[str, Any] = {"text": text, "allow_downgrade": allow_downgrade}
        if tier is not None:
            payload["tier"] = tier
        if guild_id is not None:
            payload["guild_id"] = guild_id
        return await self._request(
            "POST", "/ai/text/analyze", json=payload, api_key=self._ai_api_key
        )

    async def analyze_image(
        self,
        image: bytes | bytearray | Path,
        *,
        content_type: str = "image/png",
    ) -> dict[str, Any]:
        if not self._ai_api_key:
            raise ValueError("Set ai_api_key to use AI analysis endpoints")
        data = image.read_bytes() if isinstance(image, Path) else bytes(image)
        response = await self._request(
            "POST",
            "/ai/image/analyze",
            content=data,
            headers={"Content-Type": content_type},
            api_key=self._ai_api_key,
        )
        return response
