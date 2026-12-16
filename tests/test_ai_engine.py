"""Unit tests for the system-wide Core AI Engine: ProviderRouter, Circuit Breaker, ToolRegistry, and AgentLoop."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

from cryptography.fernet import Fernet
from pydantic import BaseModel

from agent_marketer.ai import AIEngine, AIProviderError, AIRequest, Message, ProviderRouter, ToolCall, ToolSpec
from agent_marketer.ai.types import ProviderTurnResult, TokenUsage
from agent_marketer.integrations.meta_token_vault import TokenVault


class _SampleOutput(BaseModel):
    headline: str
    score: int


def test_provider_router_priority_failover_and_telemetry(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", Fernet.generate_key().decode("ascii"))
    vault = TokenVault(db_path=tmp_path / "meta_tokens.db")
    vault.set_setting("GEMINI_API_KEY", "gem-test", category="runtime", is_secret=True)
    vault.set_setting("OPENAI_API_KEY", "oai-test", category="runtime", is_secret=True)
    vault.set_setting("AI_PROVIDER_ORDER", "gemini,openai", category="runtime", is_secret=False)

    router = ProviderRouter(vault=vault, failure_threshold=1, cooldown_seconds=60)
    assert router.provider_order()[:2] == ["gemini", "openai"]

    req = AIRequest(messages=[Message(role="user", content="hello")], task="unit_test")
    with (
        patch("agent_marketer.ai.providers.GeminiProvider.complete", side_effect=AIProviderError("gemini", "429 rate limit", 429)),
        patch(
            "agent_marketer.ai.providers.OpenAIProvider.complete",
            return_value=ProviderTurnResult(content="ok", provider="openai", model="gpt-4o-mini", usage=TokenUsage(10, 5), latency_ms=12),
        ),
    ):
        res = router.complete(req)

    assert res.provider == "openai"
    assert res.content == "ok"

    # Circuit for gemini is now open
    health = {h.name: h for h in router.health()}
    assert health["gemini"].circuit_open is True
    assert health["openai"].circuit_open is False

    logs = vault.recent_ai_requests(limit=5)
    assert len(logs) == 2
    assert {l["status"] for l in logs} == {"ok", "error"}


def test_agent_loop_tool_use_and_pydantic_self_repair(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", Fernet.generate_key().decode("ascii"))
    vault = TokenVault(db_path=tmp_path / "meta_tokens.db")
    vault.set_setting("GEMINI_API_KEY", "gem-test", category="runtime", is_secret=True)

    ai = AIEngine(vault=vault)
    ai.tools.register(
        ToolSpec(
            name="double_num",
            description="Double an integer",
            parameters_schema={"type": "object", "properties": {"n": {"type": "integer"}}},
            handler=lambda args: {"result": int(args["n"]) * 2},
        )
    )

    # Turn 1: tool call; Turn 2: invalid JSON/schema (score="bad"); Turn 3: repaired valid JSON
    turns = iter(
        [
            ProviderTurnResult(content="", provider="gemini", model="gemini-2.5-flash", tool_calls=[ToolCall(id="1", name="double_num", arguments={"n": 5})]),
            ProviderTurnResult(content='{"headline": "hi", "score": "not-an-int"}', provider="gemini", model="gemini-2.5-flash"),
            ProviderTurnResult(content='```json\n{"headline": "hi", "score": 10}\n```', provider="gemini", model="gemini-2.5-flash"),
        ]
    )

    with patch.object(ai.router, "complete", side_effect=lambda _req: next(turns)):
        resp, model_obj = ai.generate_structured(
            system_prompt="sys",
            user_prompt="usr",
            response_model=_SampleOutput,
            tool_names=["double_num"],
        )

    assert model_obj.headline == "hi"
    assert model_obj.score == 10
    assert len(resp.tool_trace) == 1
    assert json.loads(resp.tool_trace[0]["result"])["result"] == 10


def test_model_overrides_and_cli_ai_health(tmp_path: Path, monkeypatch, capsys) -> None:
    monkeypatch.setenv("TOKEN_ENCRYPTION_KEY", Fernet.generate_key().decode("ascii"))
    vault = TokenVault(db_path=tmp_path / "meta_tokens.db")
    vault.set_setting("AI_GEMINI_MODEL", "gemini-2.5-pro", category="runtime", is_secret=False)
    router = ProviderRouter(vault=vault)
    health = {h.name: h for h in router.health()}
    assert health["gemini"].model == "gemini-2.5-pro"

    from agent_marketer.cli import main

    rc = main(["--workspace", str(tmp_path), "ai", "health"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "gemini-2.5-pro" in out

