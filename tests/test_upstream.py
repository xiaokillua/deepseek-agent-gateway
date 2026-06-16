from __future__ import annotations

import json
import unittest
from unittest.mock import patch
from urllib.error import URLError

from deepseek_agent_gateway.upstream import DeepSeekClient


class DeepSeekClientTests(unittest.TestCase):
    def test_network_errors_return_json_gateway_error(self) -> None:
        client = DeepSeekClient(api_key="secret", base_url="https://api.deepseek.test")
        with patch("deepseek_agent_gateway.upstream.urlopen", side_effect=URLError("offline")):
            response = client.post_json(
                path="/v1/chat/completions",
                payload=b"{}",
                incoming_headers={"content-type": "application/json"},
            )

        payload = json.loads(response.body)
        self.assertEqual(response.status, 502)
        self.assertEqual(response.headers["Content-Type"], "application/json")
        self.assertIn("upstream request failed", payload["error"]["message"])


if __name__ == "__main__":
    unittest.main()
