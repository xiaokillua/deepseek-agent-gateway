from __future__ import annotations

import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from deepseek_agent_gateway.config import GatewayConfig
from deepseek_agent_gateway.server import make_server


class FakeDeepSeekHandler(BaseHTTPRequestHandler):
    seen_authorization: str | None = None
    seen_path: str | None = None
    seen_body: bytes | None = None

    def log_message(self, format: str, *args: object) -> None:
        return

    def do_POST(self) -> None:
        type(self).seen_authorization = self.headers.get("authorization")
        type(self).seen_path = self.path
        length = int(self.headers.get("content-length", "0"))
        type(self).seen_body = self.rfile.read(length)
        payload = {
            "id": "chatcmpl-test",
            "object": "chat.completion",
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": "ok"},
                    "finish_reason": "stop",
                }
            ],
        }
        body = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class GatewayTests(unittest.TestCase):
    def setUp(self) -> None:
        FakeDeepSeekHandler.seen_authorization = None
        FakeDeepSeekHandler.seen_path = None
        FakeDeepSeekHandler.seen_body = None

        self.upstream = ThreadingHTTPServer(("127.0.0.1", 0), FakeDeepSeekHandler)
        self.upstream_thread = threading.Thread(target=self.upstream.serve_forever, daemon=True)
        self.upstream_thread.start()
        upstream_url = f"http://127.0.0.1:{self.upstream.server_port}"

        config = GatewayConfig(
            deepseek_api_key="deepseek-secret",
            gateway_token="local-token",
            base_url=upstream_url,
            host="127.0.0.1",
            port=0,
        )
        self.gateway = make_server(config)
        self.gateway_thread = threading.Thread(target=self.gateway.serve_forever, daemon=True)
        self.gateway_thread.start()
        self.gateway_url = f"http://127.0.0.1:{self.gateway.server_port}"

    def tearDown(self) -> None:
        self.gateway.shutdown()
        self.gateway.server_close()
        self.upstream.shutdown()
        self.upstream.server_close()

    def test_health_is_public(self) -> None:
        with urlopen(f"{self.gateway_url}/health") as response:
            payload = json.loads(response.read())
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["provider"], "deepseek")

    def test_models_requires_gateway_token(self) -> None:
        with self.assertRaises(HTTPError) as caught:
            urlopen(f"{self.gateway_url}/v1/models")
        self.assertEqual(caught.exception.code, 401)
        caught.exception.close()

        request = Request(
            f"{self.gateway_url}/v1/models",
            headers={"Authorization": "Bearer local-token"},
        )
        with urlopen(request) as response:
            payload = json.loads(response.read())
        self.assertEqual(payload["object"], "list")
        self.assertEqual(payload["data"][0]["id"], "deepseek-chat")

    def test_chat_completion_forwards_to_deepseek_with_real_key(self) -> None:
        body = json.dumps(
            {
                "model": "deepseek-chat",
                "messages": [{"role": "user", "content": "hello"}],
            }
        ).encode("utf-8")
        request = Request(
            f"{self.gateway_url}/v1/chat/completions",
            data=body,
            method="POST",
            headers={
                "Authorization": "Bearer local-token",
                "Content-Type": "application/json",
            },
        )
        with urlopen(request) as response:
            payload = json.loads(response.read())

        self.assertEqual(payload["choices"][0]["message"]["content"], "ok")
        self.assertEqual(FakeDeepSeekHandler.seen_authorization, "Bearer deepseek-secret")
        self.assertEqual(FakeDeepSeekHandler.seen_path, "/chat/completions")
        self.assertIn(b"deepseek-chat", FakeDeepSeekHandler.seen_body or b"")


if __name__ == "__main__":
    unittest.main()
