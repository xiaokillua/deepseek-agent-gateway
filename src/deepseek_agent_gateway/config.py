from __future__ import annotations

from dataclasses import dataclass


DEFAULT_BASE_URL = "https://api.deepseek.com"
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8787


@dataclass(slots=True)
class GatewayConfig:
    deepseek_api_key: str
    gateway_token: str
    base_url: str = DEFAULT_BASE_URL
    host: str = DEFAULT_HOST
    port: int = DEFAULT_PORT
    timeout: float = 120.0

    @property
    def public_base_url(self) -> str:
        return f"http://{self.host}:{self.port}"

    @property
    def openai_base_url(self) -> str:
        return f"{self.public_base_url}/v1"
