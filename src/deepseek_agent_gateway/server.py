from __future__ import annotations

import json
import secrets
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from .config import GatewayConfig
from .upstream import DeepSeekClient, json_bytes


MODELS = [
    {"id": "deepseek-chat", "object": "model", "owned_by": "deepseek"},
    {"id": "deepseek-reasoner", "object": "model", "owned_by": "deepseek"},
]


class GatewayServer(ThreadingHTTPServer):
    config: GatewayConfig
    client: DeepSeekClient


def make_server(config: GatewayConfig) -> GatewayServer:
    server = GatewayServer((config.host, config.port), GatewayHandler)
    server.config = config
    server.client = DeepSeekClient(
        api_key=config.deepseek_api_key,
        base_url=config.base_url,
        timeout=config.timeout,
    )
    return server


class GatewayHandler(BaseHTTPRequestHandler):
    server: GatewayServer
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: Any) -> None:
        message = format % args
        api_key = self.server.config.deepseek_api_key
        redacted = message.replace(api_key, "[redacted]") if api_key else message
        sys.stderr.write(f"{self.address_string()} - - [{self.log_date_time_string()}] {redacted}\n")

    def do_OPTIONS(self) -> None:
        self._send_empty(HTTPStatus.NO_CONTENT, extra_headers=cors_headers())

    def do_GET(self) -> None:
        if self.path == "/health":
            self._send_json(
                HTTPStatus.OK,
                {
                    "status": "ok",
                    "provider": "deepseek",
                    "base_url": self.server.config.base_url,
                    "openai_base_url": self.server.config.openai_base_url,
                },
            )
            return

        if self.path in {"/v1/models", "/models"}:
            if not self._authorized():
                self._send_unauthorized()
                return
            self._send_json(HTTPStatus.OK, {"object": "list", "data": MODELS})
            return

        self._send_json(HTTPStatus.NOT_FOUND, {"error": {"message": "Not found"}})

    def do_POST(self) -> None:
        if self.path not in {"/v1/chat/completions", "/chat/completions"}:
            self._send_json(HTTPStatus.NOT_FOUND, {"error": {"message": "Not found"}})
            return

        if not self._authorized():
            self._send_unauthorized()
            return

        content_length = int(self.headers.get("content-length", "0"))
        body = self.rfile.read(content_length)
        if not body:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": {"message": "Request body is required"}})
            return

        upstream = self.server.client.post_json(
            path=self.path,
            payload=body,
            incoming_headers={key.lower(): value for key, value in self.headers.items()},
        )
        headers = {
            "Content-Type": upstream.headers.get("Content-Type", "application/json"),
            **cors_headers(),
        }
        self._send_bytes(upstream.status, upstream.body, headers)

    def _authorized(self) -> bool:
        auth = self.headers.get("authorization", "")
        return secrets.compare_digest(auth, f"Bearer {self.server.config.gateway_token}")

    def _send_unauthorized(self) -> None:
        self._send_json(
            HTTPStatus.UNAUTHORIZED,
            {"error": {"message": "Missing or invalid gateway bearer token"}},
            extra_headers={"WWW-Authenticate": 'Bearer realm="deepseek-agent-gateway"'},
        )

    def _send_json(
        self,
        status: int | HTTPStatus,
        payload: object,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        self._send_bytes(
            status=status,
            body=json_bytes(payload),
            headers={"Content-Type": "application/json", **cors_headers(), **(extra_headers or {})},
        )

    def _send_empty(
        self,
        status: int | HTTPStatus,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        self.send_response(int(status))
        for key, value in {**cors_headers(), **(extra_headers or {})}.items():
            self.send_header(key, value)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _send_bytes(
        self,
        status: int | HTTPStatus,
        body: bytes,
        headers: dict[str, str],
    ) -> None:
        self.send_response(int(status))
        for key, value in headers.items():
            if key.lower() == "content-length":
                continue
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def cors_headers() -> dict[str, str]:
    return {
        "Access-Control-Allow-Origin": "http://localhost",
        "Access-Control-Allow-Headers": "authorization, content-type",
        "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    }
