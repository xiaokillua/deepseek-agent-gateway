# Contributing

Thanks for helping improve DeepSeek Agent Gateway.

## Development

```bash
python3 -m pip install -e .
python3 -m unittest discover -s tests -v
```

## Project Boundaries

Contributions must stay on the official API path. Please do not add:

- web-login reverse engineering
- cookie scraping
- CAPTCHA or SMS bypass logic
- credential collection pages
- undocumented DeepSeek web app endpoints

Good contributions include:

- better OpenAI-compatible endpoint coverage
- safer token handling
- agent configuration examples
- docs for Codex, OpenClaw, Hermes, Claude, and other tools
- tests for proxy behavior
