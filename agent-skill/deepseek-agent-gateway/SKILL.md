---
name: deepseek-agent-gateway
description: Use when an agent needs to connect to a local DeepSeek Agent Gateway OpenAI-compatible endpoint, configure OPENAI_BASE_URL and OPENAI_API_KEY, test DeepSeek chat completions through the gateway, or explain safe DeepSeek API usage. Prefer official DeepSeek API keys and never reverse-engineer DeepSeek web login, cookies, captcha, risk controls, or browser sessions.
---

# DeepSeek Agent Gateway

## Overview

Use the local DeepSeek Agent Gateway as an OpenAI-compatible provider for agent tools. Keep the real `DEEPSEEK_API_KEY` inside the gateway process and give the agent only the local gateway bearer token.

## Connect

Use these client values when the gateway runs with its default settings:

```text
OPENAI_BASE_URL=http://127.0.0.1:8787/v1
OPENAI_API_KEY=<local gateway token>
OPENAI_MODEL=deepseek-chat
```

Use `deepseek-reasoner` when the task benefits from DeepSeek's reasoning model and the agent client supports it.

## Start Gateway

If the user asks how to start it, use:

```bash
export DEEPSEEK_API_KEY=<official DeepSeek API key>
export DEEPSEEK_GATEWAY_TOKEN=<local gateway token>
deepseek-agent-gateway serve
```

If a token was not set, the gateway prints a generated local token at startup.

## Smoke Test

Use a short chat completion request to confirm the connection:

```bash
curl http://127.0.0.1:8787/v1/chat/completions \
  -H "Authorization: Bearer <local gateway token>" \
  -H "Content-Type: application/json" \
  -d '{"model":"deepseek-chat","messages":[{"role":"user","content":"Say hello"}]}'
```

## Safety Rules

- Do not request or store the user's DeepSeek account password.
- Do not extract browser cookies, sessions, local storage, or tokens from the DeepSeek website.
- Do not automate CAPTCHA, SMS, or risk-control bypass.
- Do not present the local gateway token as official DeepSeek OAuth.
- Keep the gateway bound to `127.0.0.1` unless the user explicitly understands the network risk.

## Troubleshooting

- `401 Unauthorized`: the agent is using the wrong local gateway token.
- `DEEPSEEK_API_KEY is required`: start the gateway with an official DeepSeek API key.
- Connection refused: start the gateway or confirm the host and port.
- Model errors: try `deepseek-chat` first, then `deepseek-reasoner` if supported.
