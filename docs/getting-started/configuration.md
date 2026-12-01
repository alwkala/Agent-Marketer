# Configuration

<span class="status-badge status-implemented">IMPLEMENTED</span>

## Environment Variables (`.env`)

Copy `.env.example` to `.env` (never commit `.env`).

| Variable | Purpose | Default / Example |
| :--- | :--- | :--- |
| `LLAMA_CPP_BASE_URL` | Local LLM inference endpoint | `http://localhost:8080` |
| `GEMINI_API_KEY` | Optional cloud fallback | `""` |
| `OPENAI_API_KEY` | Optional cloud fallback | `""` |
| `SERPER_API_KEY` / `TAVILY_API_KEY` | Optional search APIs | `""` |
| `GOOGLE_CLOUD_PROJECT` | GCP project ID for `google-ads-mcp` | `""` |
| `GOOGLE_ADS_LOGIN_CUSTOMER_ID` | Optional 10-digit MCC ID | `""` |
| `GOOGLE_ADS_MCP_TOOLS_CONFIG` | Namespace enable/disable YAML | `./tools/google_ads/tools_config.yaml` |
| `PIPEBOARD_API_TOKEN` | Optional CLI fallback for Pipeboard | Commented out by default |

## Vertical Preset (`config/vertical_preset.yaml`)

Customize target markets (`SA`, `AE`, `KW`, `OM`, `LY`, `QA`, `EG`, or your own regions) and industry categories in `config/vertical_preset.yaml`. `web/app.py` reads this file at startup.

## Security Rules

- Keep `?token=` MCP URLs exclusively inside local `~/.gemini/config/mcp_config.json` or untracked `.env`.
- Run `git check-ignore <path>` before saving client files anywhere in the workspace.
