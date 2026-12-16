"""Provider-agnostic domain types for the Agent-Marketer Core AI Engine."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Literal

Role = Literal["system", "user", "assistant", "tool"]


@dataclass
class ToolCall:
    """Normalized tool invocation requested by an AI provider."""

    id: str
    name: str
    arguments: dict[str, Any] = field(default_factory=dict)


@dataclass
class Message:
    """Normalized conversation turn across all AI providers."""

    role: Role
    content: str = ""
    name: str | None = None
    tool_call_id: str | None = None
    tool_calls: list[ToolCall] = field(default_factory=list)


@dataclass(frozen=True)
class ToolSpec:
    """Pluggable domain tool registered in ToolRegistry for AgentLoop execution."""

    name: str
    description: str
    parameters_schema: dict[str, Any]
    handler: Callable[[dict[str, Any]], Any]


@dataclass(frozen=True)
class TokenUsage:
    """Token accounting metadata."""

    prompt_tokens: int = 0
    completion_tokens: int = 0


@dataclass
class AIRequest:
    """Normalized inference request routed by ProviderRouter."""

    messages: list[Message]
    tools: list[ToolSpec] = field(default_factory=list)
    json_mode: bool = False
    response_schema: dict[str, Any] | None = None
    provider: str = "auto"
    model: str | None = None
    temperature: float = 0.2
    max_tokens: int = 4096
    task: str = "general"


@dataclass
class ProviderTurnResult:
    """Single raw provider response turn before loop aggregation."""

    content: str
    provider: str
    model: str
    tool_calls: list[ToolCall] = field(default_factory=list)
    usage: TokenUsage = field(default_factory=TokenUsage)
    latency_ms: int = 0


@dataclass
class AIResponse:
    """Final aggregated response from AIEngine / AgentLoop."""

    content: str
    parsed_json: Any = None
    provider: str = ""
    model: str = ""
    usage: TokenUsage = field(default_factory=TokenUsage)
    tool_trace: list[dict[str, Any]] = field(default_factory=list)
    latency_ms: int = 0


@dataclass(frozen=True)
class ProviderHealth:
    """Live availability & circuit-breaker state for an AI provider."""

    name: str
    configured: bool
    model: str
    circuit_open: bool
    failures: int
    last_error: str = ""
