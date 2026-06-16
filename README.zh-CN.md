# DeepSeek Agent Gateway

[![CI](https://github.com/xiaokillua/deepseek-agent-gateway/actions/workflows/ci.yml/badge.svg)](https://github.com/xiaokillua/deepseek-agent-gateway/actions/workflows/ci.yml)
[![License](https://img.shields.io/github/license/xiaokillua/deepseek-agent-gateway)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue)](pyproject.toml)

[English README](README.md) | [安全说明](SECURITY.md) | [DeepSeek API 文档](https://api-docs.deepseek.com/)

DeepSeek Agent Gateway 是一个本地 OpenAI-compatible 网关，方便 agent 工具通过 DeepSeek 官方 API 使用 DeepSeek。

它**不会**逆向 DeepSeek 网页登录，**不会**自动操作 DeepSeek 网页，也**不会**读取浏览器 cookie。它的设计是：真实 `DEEPSEEK_API_KEY` 只留在你本机的 gateway 进程里，agent 只拿一个本地 token。

## 为什么做这个

很多 agent 工具都支持 OpenAI-compatible endpoint，但你不一定想把真实 DeepSeek API key 填到每一个工具里。

这个 gateway 提供：

- 默认只监听 `127.0.0.1`
- OpenAI-compatible `/v1/chat/completions`
- 给 agent 使用的本地 bearer token
- DeepSeek API key 只在 gateway 进程里使用
- 运行时零依赖

## 安装

```bash
git clone https://github.com/xiaokillua/deepseek-agent-gateway.git
cd deepseek-agent-gateway
python3 -m pip install -e .
```

## 快速开始

先在 DeepSeek 官方平台创建 API key，然后运行：

```bash
export DEEPSEEK_API_KEY=your_deepseek_api_key
export DEEPSEEK_GATEWAY_TOKEN=local_agent_token
deepseek-agent-gateway serve
```

在支持 OpenAI-compatible provider 的 agent 工具里填：

```bash
OPENAI_BASE_URL=http://127.0.0.1:8787/v1
OPENAI_API_KEY=local_agent_token
```

测试：

```bash
curl http://127.0.0.1:8787/v1/chat/completions \
  -H "Authorization: Bearer local_agent_token" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "deepseek-chat",
    "messages": [{"role": "user", "content": "Say hello"}]
  }'
```

## 命令

```bash
deepseek-agent-gateway doctor
deepseek-agent-gateway config --gateway-token local_agent_token
deepseek-agent-gateway serve
deepseek-agent-gateway version
```

## 接口

| Endpoint | 作用 |
| --- | --- |
| `GET /health` | 本地健康检查 |
| `GET /v1/models` | OpenAI 风格模型列表，需要本地 token |
| `POST /v1/chat/completions` | 转发到 DeepSeek 官方 API，需要本地 token |

## Agent Skill

项目同时提供一个可选的 skill 文件夹：

```text
agent-skill/deepseek-agent-gateway
```

支持 `SKILL.md` 的 agent 可以使用它来快速理解如何连接本地 gateway。这个 skill 也会明确避开网页登录自动化、cookie、验证码绕过等高风险方向。

## 安全边界

这个项目故意不碰这些东西：

- 不逆向网页登录
- 不抓浏览器 session
- 不读取 cookie
- 不绕验证码或风控
- 不做账号密码收集页面
- 默认只监听 `127.0.0.1`

DeepSeek 官方 API 当前使用 API key Bearer Auth。这个项目走官方 API 路径，不冒充 DeepSeek 网页端。

## 开发

```bash
python3 -m pip install -e .
python3 -m unittest discover -s tests -v
```

## License

MIT
