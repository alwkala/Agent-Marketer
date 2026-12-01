# Local LLM (`llama-cpp`) & Cloud Fallback

<span class="status-badge status-external">EXTERNAL INTEGRATION</span>

`Agent-Marketer` reserves port `8080` (`LLAMA_CPP_BASE_URL="http://localhost:8080"`) for local LLM inference used by `scrapegraphai` and content extraction, keeping sensitive client briefs private before falling back to `GEMINI_API_KEY` or `OPENAI_API_KEY`.
