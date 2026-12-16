"""AI Provider Ports & Adapters (Gemini, OpenAI, and local llama.cpp) using stdlib urllib."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from typing import Any, Protocol

from agent_marketer.ai.types import AIRequest, ProviderTurnResult, TokenUsage, ToolCall


class AIProviderError(RuntimeError):
    """Structured provider transport/API failure."""

    def __init__(self, provider: str, message: str, status_code: int | None = None) -> None:
        self.provider = provider
        self.status_code = status_code
        super().__init__(f"[{provider}] {message}")


class AIProvider(Protocol):
    """Port interface implemented by every AI provider adapter."""

    name: str
    default_model: str

    def is_configured(self) -> bool: ...

    def complete(self, request: AIRequest) -> ProviderTurnResult: ...


def _post_json(url: str, payload: dict[str, Any], headers: dict[str, str], *, provider: str, timeout: int = 45) -> dict[str, Any]:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        raise AIProviderError(provider, body or f"HTTP {exc.code}", status_code=exc.code) from exc
    except Exception as exc:
        raise AIProviderError(provider, str(exc)) from exc


def _openai_compat_complete(
    *,
    provider: str,
    endpoint_url: str,
    api_key: str,
    model: str,
    request: AIRequest,
) -> ProviderTurnResult:
    t0 = time.monotonic()
    msgs: list[dict[str, Any]] = []
    for m in request.messages:
        item: dict[str, Any] = {"role": m.role, "content": m.content}
        if m.role == "tool" and m.tool_call_id:
            item["tool_call_id"] = m.tool_call_id
        if m.tool_calls:
            item["tool_calls"] = [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {"name": tc.name, "arguments": json.dumps(tc.arguments, ensure_ascii=False)},
                }
                for tc in m.tool_calls
            ]
        msgs.append(item)

    payload: dict[str, Any] = {
        "model": model,
        "messages": msgs,
        "temperature": request.temperature,
        "max_tokens": request.max_tokens,
    }
    if request.tools:
        payload["tools"] = [
            {
                "type": "function",
                "function": {"name": t.name, "description": t.description, "parameters": t.parameters_schema},
            }
            for t in request.tools
        ]
    elif request.json_mode or request.response_schema:
        payload["response_format"] = {"type": "json_object"}

    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    data = _post_json(endpoint_url, payload, headers, provider=provider)
    choice = (data.get("choices") or [{}])[0]
    msg = choice.get("message") or {}
    raw_calls = msg.get("tool_calls") or []
    tool_calls: list[ToolCall] = []
    for rc in raw_calls:
        fn = rc.get("function") or {}
        args_raw = fn.get("arguments") or "{}"
        try:
            args = json.loads(args_raw) if isinstance(args_raw, str) else dict(args_raw)
        except json.JSONDecodeError:
            args = {}
        tool_calls.append(ToolCall(id=str(rc.get("id") or uuid.uuid4().hex[:8]), name=str(fn.get("name") or ""), arguments=args))

    u = data.get("usage") or {}
    return ProviderTurnResult(
        content=str(msg.get("content") or ""),
        provider=provider,
        model=model,
        tool_calls=tool_calls,
        usage=TokenUsage(prompt_tokens=int(u.get("prompt_tokens") or 0), completion_tokens=int(u.get("completion_tokens") or 0)),
        latency_ms=int((time.monotonic() - t0) * 1000),
    )


class GeminiProvider:
    """Google Gemini REST API adapter supporting JSON output and function calling."""

    name = "gemini"
    default_model = "gemini-2.5-flash"

    def __init__(self, api_key: str, model: str | None = None) -> None:
        self.api_key = api_key.strip()
        self.default_model = (model or self.default_model).strip()

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def complete(self, request: AIRequest) -> ProviderTurnResult:
        if not self.api_key:
            raise AIProviderError(self.name, "GEMINI_API_KEY is not configured")
        t0 = time.monotonic()
        model = request.model or self.default_model
        sys_parts = [m.content for m in request.messages if m.role == "system" and m.content]
        contents: list[dict[str, Any]] = []
        for m in request.messages:
            if m.role == "system":
                continue
            if m.role == "tool":
                contents.append(
                    {
                        "role": "user",
                        "parts": [
                            {
                                "functionResponse": {
                                    "name": m.name or "tool",
                                    "response": {"result": m.content},
                                }
                            }
                        ],
                    }
                )
                continue
            parts: list[dict[str, Any]] = []
            if m.content:
                parts.append({"text": m.content})
            for tc in m.tool_calls:
                parts.append({"functionCall": {"name": tc.name, "args": tc.arguments}})
            contents.append({"role": "model" if m.role == "assistant" else "user", "parts": parts or [{"text": ""}]})

        gen_cfg: dict[str, Any] = {"temperature": request.temperature, "maxOutputTokens": request.max_tokens}
        if (request.json_mode or request.response_schema) and not request.tools:
            gen_cfg["responseMimeType"] = "application/json"

        payload: dict[str, Any] = {"contents": contents, "generationConfig": gen_cfg}
        if sys_parts:
            payload["systemInstruction"] = {"parts": [{"text": "\n\n".join(sys_parts)}]}
        if request.tools:
            payload["tools"] = [
                {
                    "functionDeclarations": [
                        {"name": t.name, "description": t.description, "parameters": t.parameters_schema}
                        for t in request.tools
                    ]
                }
            ]

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{urllib.parse.quote(model)}:generateContent?key={urllib.parse.quote(self.api_key)}"
        data = _post_json(url, payload, {}, provider=self.name)
        cand = (data.get("candidates") or [{}])[0]
        parts = (cand.get("content") or {}).get("parts") or []
        texts: list[str] = []
        tool_calls: list[ToolCall] = []
        for p in parts:
            if "text" in p:
                texts.append(str(p["text"]))
            elif "functionCall" in p:
                fc = p["functionCall"]
                tool_calls.append(
                    ToolCall(
                        id=uuid.uuid4().hex[:8],
                        name=str(fc.get("name") or ""),
                        arguments=dict(fc.get("args") or {}),
                    )
                )
        um = data.get("usageMetadata") or {}
        return ProviderTurnResult(
            content="\n".join(texts).strip(),
            provider=self.name,
            model=model,
            tool_calls=tool_calls,
            usage=TokenUsage(
                prompt_tokens=int(um.get("promptTokenCount") or 0),
                completion_tokens=int(um.get("candidatesTokenCount") or 0),
            ),
            latency_ms=int((time.monotonic() - t0) * 1000),
        )


class OpenAIProvider:
    """OpenAI Chat Completions adapter."""

    name = "openai"
    default_model = "gpt-4o-mini"

    def __init__(self, api_key: str, model: str | None = None) -> None:
        self.api_key = api_key.strip()
        self.default_model = (model or self.default_model).strip()

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def complete(self, request: AIRequest) -> ProviderTurnResult:
        if not self.api_key:
            raise AIProviderError(self.name, "OPENAI_API_KEY is not configured")
        return _openai_compat_complete(
            provider=self.name,
            endpoint_url="https://api.openai.com/v1/chat/completions",
            api_key=self.api_key,
            model=request.model or self.default_model,
            request=request,
        )


class LlamaCppProvider:
    """Local llama.cpp OpenAI-compatible server adapter."""

    name = "llama_cpp"
    default_model = "local-model"

    def __init__(self, base_url: str, api_key: str = "", model: str | None = None) -> None:
        self.base_url = base_url.strip().rstrip("/")
        self.api_key = api_key.strip()
        self.default_model = (model or self.default_model).strip()

    def is_configured(self) -> bool:
        return bool(self.base_url)

    def complete(self, request: AIRequest) -> ProviderTurnResult:
        if not self.base_url:
            raise AIProviderError(self.name, "LLAMA_CPP_BASE_URL is not configured")
        return _openai_compat_complete(
            provider=self.name,
            endpoint_url=f"{self.base_url}/v1/chat/completions",
            api_key=self.api_key,
            model=request.model or self.default_model,
            request=request,
        )
