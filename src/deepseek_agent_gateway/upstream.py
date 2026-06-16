from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
from urllib.request import Request, urlopen


HOP_BY_HOP_HEADERS = {
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailer",
    "transfer-encoding",
    "upgrade",
}


@dataclass(slots=True)
class UpstreamResponse:
    status: int
    headers: dict[str, str]
    body: bytes


class DeepSeekClient:
    def __init__(self, api_key: str, base_url: str, timeout: float = 120.0) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/") + "/"
        self.timeout = timeout

    def post_json(self, path: str, payload: bytes, incoming_headers: Mapping[str, str]) -> UpstreamResponse:
        upstream_path = self._map_path(path)
        url = urljoin(self.base_url, upstream_path.lstrip("/"))
        headers = self._upstream_headers(incoming_headers)
        request = Request(url, data=payload, headers=headers, method="POST")
        try:
            with urlopen(request, timeout=self.timeout) as response:
                return UpstreamResponse(
                    status=response.status,
                    headers=response_headers(response.headers),
                    body=response.read(),
                )
        except HTTPError as exc:
            return UpstreamResponse(
                status=exc.code,
                headers=response_headers(exc.headers),
                body=exc.read(),
            )
        except (TimeoutError, URLError, OSError) as exc:
            return UpstreamResponse(
                status=502,
                headers={"Content-Type": "application/json"},
                body=json_bytes({"error": {"message": f"DeepSeek upstream request failed: {exc}"}}),
            )

    def _upstream_headers(self, incoming_headers: Mapping[str, str]) -> dict[str, str]:
        headers: dict[str, str] = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": incoming_headers.get("content-type", "application/json"),
            "Accept": incoming_headers.get("accept", "application/json"),
        }
        if "user-agent" in incoming_headers:
            headers["User-Agent"] = incoming_headers["user-agent"]
        return headers

    def _map_path(self, path: str) -> str:
        if path == "/v1/chat/completions":
            return "/chat/completions"
        if path == "/chat/completions":
            return "/chat/completions"
        return path


def response_headers(headers: Mapping[str, str]) -> dict[str, str]:
    output: dict[str, str] = {}
    for key, value in headers.items():
        if key.lower() in HOP_BY_HOP_HEADERS:
            continue
        output[key] = value
    return output


def json_bytes(payload: object) -> bytes:
    return json.dumps(payload, ensure_ascii=False).encode("utf-8")
