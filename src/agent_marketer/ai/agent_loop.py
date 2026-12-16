"""Bounded tool-calling AgentLoop, ToolRegistry, and AIEngine facade."""

from __future__ import annotations

import json
import re
import time
from typing import Any, TypeVar

from pydantic import BaseModel, ValidationError

from agent_marketer.ai.router import ProviderRouter
from agent_marketer.ai.types import AIRequest, AIResponse, Message, TokenUsage, ToolSpec

T = TypeVar("T", bound=BaseModel)


def _extract_json_payload(raw_text: str) -> Any:
    """Parse JSON from raw text, stripping optional Markdown code fences."""
    cleaned = raw_text.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned, re.IGNORECASE)
    if fence:
        cleaned = fence.group(1).strip()
    return json.loads(cleaned)


class ToolRegistry:
    """Central registry of pluggable domain tools exposed to AgentLoop."""

    def __init__(self) -> None:
        self._tools: dict[str, ToolSpec] = {}

    def register(self, spec: ToolSpec) -> None:
        self._tools[spec.name] = spec

    def get(self, name: str) -> ToolSpec | None:
        return self._tools.get(name)

    def list_specs(self, names: list[str] | None = None) -> list[ToolSpec]:
        if names is None:
            return list(self._tools.values())
        return [self._tools[n] for n in names if n in self._tools]

    def execute(self, name: str, arguments: dict[str, Any]) -> str:
        spec = self._tools.get(name)
        if not spec:
            return json.dumps({"error": f"Unknown tool: {name}"}, ensure_ascii=False)
        try:
            out = spec.handler(arguments)
            return out if isinstance(out, str) else json.dumps(out, ensure_ascii=False)
        except Exception as exc:
            return json.dumps({"error": str(exc)}, ensure_ascii=False)


class AgentLoop:
    """Executes bounded multi-step tool-use reasoning and Pydantic schema self-repair."""

    def __init__(self, router: ProviderRouter, registry: ToolRegistry, *, max_steps: int = 6) -> None:
        self.router = router
        self.registry = registry
        self.max_steps = max_steps

    def run(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        tool_names: list[str] | None = None,
        provider: str = "auto",
        model: str | None = None,
        json_mode: bool = False,
        response_model: type[T] | None = None,
        task: str = "agent_loop",
    ) -> tuple[AIResponse, T | None]:
        t0 = time.monotonic()
        tools = self.registry.list_specs(tool_names) if tool_names is not None else []
        messages = [
            Message(role="system", content=system_prompt),
            Message(role="user", content=user_prompt),
        ]
        total_prompt = 0
        total_comp = 0
        tool_trace: list[dict[str, Any]] = []
        last_provider = ""
        last_model = ""
        repairs_left = 1

        for _step in range(self.max_steps):
            req = AIRequest(
                messages=messages,
                tools=tools,
                json_mode=json_mode or (response_model is not None),
                provider=provider,
                model=model,
                task=task,
            )
            turn = self.router.complete(req)
            last_provider = turn.provider
            last_model = turn.model
            total_prompt += turn.usage.prompt_tokens
            total_comp += turn.usage.completion_tokens

            if turn.tool_calls:
                messages.append(Message(role="assistant", content=turn.content, tool_calls=turn.tool_calls))
                for tc in turn.tool_calls:
                    res_str = self.registry.execute(tc.name, tc.arguments)
                    tool_trace.append({"tool": tc.name, "args": tc.arguments, "result": res_str[:500]})
                    messages.append(Message(role="tool", name=tc.name, tool_call_id=tc.id, content=res_str))
                continue

            parsed_json: Any = None
            validated: T | None = None
            if response_model is not None:
                try:
                    parsed_json = _extract_json_payload(turn.content)
                    validated = response_model.model_validate(parsed_json)
                except (json.JSONDecodeError, ValidationError) as exc:
                    if repairs_left > 0:
                        repairs_left -= 1
                        messages.append(Message(role="assistant", content=turn.content))
                        messages.append(
                            Message(
                                role="user",
                                content=f"JSON/Schema validation failed: {exc}. Fix the JSON strictly to match the schema and return ONLY valid JSON.",
                            )
                        )
                        continue
                    raise ValueError(f"تعذر التحقق من مخرجات النموذج: {exc}") from exc
            elif json_mode and turn.content:
                try:
                    parsed_json = _extract_json_payload(turn.content)
                except json.JSONDecodeError:
                    parsed_json = None

            return (
                AIResponse(
                    content=turn.content,
                    parsed_json=parsed_json,
                    provider=last_provider,
                    model=last_model,
                    usage=TokenUsage(prompt_tokens=total_prompt, completion_tokens=total_comp),
                    tool_trace=tool_trace,
                    latency_ms=int((time.monotonic() - t0) * 1000),
                ),
                validated,
            )

        raise RuntimeError("AgentLoop exceeded max_steps without producing a final response.")


class AIEngine:
    """System-wide AI Engine facade wired into MarketingRuntime."""

    def __init__(self, vault: Any | None = None) -> None:
        self.router = ProviderRouter(vault=vault)
        self.tools = ToolRegistry()
        self.loop = AgentLoop(self.router, self.tools)

    def generate_structured(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        response_model: type[T],
        tool_names: list[str] | None = None,
        provider: str = "auto",
        model: str | None = None,
        task: str = "structured_generation",
    ) -> tuple[AIResponse, T]:
        resp, model_obj = self.loop.run(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            tool_names=tool_names,
            provider=provider,
            model=model,
            json_mode=True,
            response_model=response_model,
            task=task,
        )
        assert model_obj is not None
        return resp, model_obj
