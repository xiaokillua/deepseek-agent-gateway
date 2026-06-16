from __future__ import annotations

import argparse
import os
import secrets
import sys

from . import __version__
from .config import DEFAULT_BASE_URL, DEFAULT_HOST, DEFAULT_PORT, GatewayConfig
from .server import make_server


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "serve":
        return serve(args)
    if args.command == "doctor":
        return doctor(args)
    if args.command == "config":
        return show_config(args)
    if args.command == "version":
        print(__version__)
        return 0
    parser.print_help()
    return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="deepseek-agent-gateway",
        description="Local DeepSeek API gateway for agent tools.",
    )
    subparsers = parser.add_subparsers(dest="command")

    serve_parser = subparsers.add_parser("serve", help="Run the local agent gateway.")
    add_common_options(serve_parser)
    serve_parser.add_argument("--timeout", type=float, default=float(os.getenv("DEEPSEEK_TIMEOUT", "120")))

    doctor_parser = subparsers.add_parser("doctor", help="Check local gateway configuration.")
    add_common_options(doctor_parser)

    config_parser = subparsers.add_parser("config", help="Print agent client configuration.")
    add_common_options(config_parser)

    subparsers.add_parser("version", help="Print version.")
    return parser


def add_common_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--host", default=os.getenv("DEEPSEEK_GATEWAY_HOST", DEFAULT_HOST))
    parser.add_argument("--port", type=int, default=int(os.getenv("DEEPSEEK_GATEWAY_PORT", str(DEFAULT_PORT))))
    parser.add_argument("--base-url", default=os.getenv("DEEPSEEK_BASE_URL", DEFAULT_BASE_URL))
    parser.add_argument("--api-key", default=os.getenv("DEEPSEEK_API_KEY"))
    parser.add_argument("--gateway-token", default=os.getenv("DEEPSEEK_GATEWAY_TOKEN"))


def config_from_args(args: argparse.Namespace, require_key: bool = True) -> GatewayConfig:
    api_key = args.api_key
    if require_key and not api_key:
        raise ValueError("DEEPSEEK_API_KEY is required. Pass --api-key or set the environment variable.")
    gateway_token = args.gateway_token or secrets.token_urlsafe(24)
    return GatewayConfig(
        deepseek_api_key=api_key or "",
        gateway_token=gateway_token,
        base_url=args.base_url,
        host=args.host,
        port=args.port,
        timeout=getattr(args, "timeout", 120.0),
    )


def serve(args: argparse.Namespace) -> int:
    try:
        config = config_from_args(args)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    server = make_server(config)
    print("DeepSeek Agent Gateway")
    print(f"Version: {__version__}")
    print(f"Listening: {config.public_base_url}")
    print(f"OpenAI-compatible base URL: {config.openai_base_url}")
    print(f"Gateway bearer token: {config.gateway_token}")
    print("Use Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping gateway.")
    finally:
        server.server_close()
    return 0


def doctor(args: argparse.Namespace) -> int:
    config = config_from_args(args, require_key=False)
    print("DeepSeek Agent Gateway Doctor")
    print(f"Version: {__version__}")
    print(f"DeepSeek API key: {'present' if bool(args.api_key) else 'missing'}")
    print(f"Gateway token: {'present' if bool(args.gateway_token) else 'will be generated at serve time'}")
    print(f"DeepSeek base URL: {config.base_url}")
    print(f"Local URL: {config.public_base_url}")
    print(f"OpenAI-compatible base URL: {config.openai_base_url}")
    return 0


def show_config(args: argparse.Namespace) -> int:
    config = config_from_args(args, require_key=False)
    print("# Agent client configuration")
    print(f"OPENAI_BASE_URL={config.openai_base_url}")
    print(f"OPENAI_API_KEY={config.gateway_token}")
    print("")
    print("# Start the gateway")
    print("export DEEPSEEK_API_KEY=your_deepseek_api_key")
    print(f"export DEEPSEEK_GATEWAY_TOKEN={config.gateway_token}")
    print("deepseek-agent-gateway serve")
    return 0
