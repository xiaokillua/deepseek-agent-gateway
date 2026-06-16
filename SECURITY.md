# Security Policy

DeepSeek Agent Gateway is designed to avoid risky web-login automation.

## Explicit Non-Goals

This project will not include:

- DeepSeek web login reverse engineering
- browser cookie extraction
- account password collection
- captcha, SMS, or risk-control bypass
- scraping private DeepSeek web sessions
- pretending to be DeepSeek OAuth

## Supported Authentication Path

Use the official DeepSeek API key flow:

```bash
export DEEPSEEK_API_KEY=your_deepseek_api_key
```

The gateway then exposes a local agent token:

```bash
export DEEPSEEK_GATEWAY_TOKEN=local_agent_token
```

Agent tools should use the local token, not the real DeepSeek API key.

## Local Exposure

The gateway binds to `127.0.0.1` by default. Do not expose it publicly unless you understand the network and authentication risks.

## Reporting Issues

Please open a GitHub issue for normal bugs.

For sensitive security issues, avoid posting secrets, API keys, logs with tokens, or exploit details publicly. Open a minimal issue asking for a private contact path if GitHub private vulnerability reporting is not available.
