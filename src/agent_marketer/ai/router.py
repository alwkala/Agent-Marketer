"""ProviderRouter: dynamic credential lookup, priority routing, circuit-breaker failover, and telemetry."""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Any

from agent_marketer.ai.providers import AIProvider, AIProviderError, GeminiProvider, LlamaCppProvider, OpenAIProvider
from agent_marketer.ai.types import AIRequest, ProviderHealth, ProviderTurnResult
from agent_marketer.integrations.env_loader import load_repo_env
from agent_marketer.integrations.meta_token_vault import TokenVault

DEFAULT_PROVIDER_ORDER = ("gemini", "openai", "llama_cpp")


@dataclass
class _CircuitState:
    failures: int = 0
    open_until: float = 0.0
    last_error: str = ""


class ProviderRouter:
    """Routes AIRequest across configured providers with circuit-breaker failover."""

    def __init__(
        self,
        vault: TokenVault | None = None,
        *,
        failure_threshold: int = 3,
        cooldown_seconds: int = 60,
    ) -> None:
        self.vault = vault
        self.failure_threshold = failure_threshold
        self.cooldown_seconds = cooldown_seconds
        self._circuits: dict[str, _CircuitState] = {}

    def _get_setting(self, key: str, default: str = "") -> str:
        if self.vault is not None:
            try:
                return self.vault.get_setting(key, default)
            except Exception:
                pass
        load_repo_env()
        return os.getenv(key, default).strip()

    def _build_providers(self) -> dict[str, AIProvider]:
        return {
            "gemini": GeminiProvider(self._get_setting("GEMINI_API_KEY"), model=self._get_setting("AI_GEMINI_MODEL") or None),
            "openai": OpenAIProvider(self._get_setting("OPENAI_API_KEY"), model=self._get_setting("AI_OPENAI_MODEL") or None),
            "llama_cpp": LlamaCppProvider(
                self._get_setting("LLAMA_CPP_BASE_URL"),
                self._get_setting("LLAMA_CPP_API_KEY"),
                model=self._get_setting("LLAMA_CPP_MODEL") or None,
            ),
        }

    def provider_order(self) -> list[str]:
        raw = self._get_setting("AI_PROVIDER_ORDER", ",".join(DEFAULT_PROVIDER_ORDER))
        items = [p.strip().lower() for p in raw.split(",") if p.strip() in DEFAULT_PROVIDER_ORDER]
        for p in DEFAULT_PROVIDER_ORDER:
            if p not in items:
                items.append(p)
        return items

    def health(self) -> list[ProviderHealth]:
        now = time.monotonic()
        providers = self._build_providers()
        out: list[ProviderHealth] = []
        for name in self.provider_order():
            prov = providers[name]
            st = self._circuits.get(name, _CircuitState())
            out.append(
                ProviderHealth(
                    name=name,
                    configured=prov.is_configured(),
                    model=prov.default_model,
                    circuit_open=now < st.open_until,
                    failures=st.failures,
                    last_error=st.last_error,
                )
            )
        return out

    def _record_success(self, name: str, result: ProviderTurnResult, task: str) -> None:
        self._circuits[name] = _CircuitState()
        if self.vault is not None:
            try:
                self.vault.log_ai_request(
                    provider=name,
                    model=result.model,
                    task=task,
                    status="ok",
                    prompt_tokens=result.usage.prompt_tokens,
                    completion_tokens=result.usage.completion_tokens,
                    latency_ms=result.latency_ms,
                )
            except Exception:
                pass

    def _record_failure(self, name: str, err: str, task: str) -> None:
        st = self._circuits.setdefault(name, _CircuitState())
        st.failures += 1
        st.last_error = err[:240]
        if st.failures >= self.failure_threshold:
            st.open_until = time.monotonic() + self.cooldown_seconds
        if self.vault is not None:
            try:
                self.vault.log_ai_request(
                    provider=name,
                    model="-",
                    task=task,
                    status="error",
                    detail=err[:240],
                )
            except Exception:
                pass

    def complete(self, request: AIRequest) -> ProviderTurnResult:
        providers = self._build_providers()
        now = time.monotonic()

        if request.provider and request.provider != "auto":
            candidates = [request.provider] if request.provider in providers else []
        else:
            candidates = self.provider_order()

        configured_candidates = [name for name in candidates if providers[name].is_configured()]
        if not configured_candidates:
            raise AIProviderError("router", "لا يوجد مزود ذكاء اصطناعي مضبوط؛ أضف Gemini أو OpenAI أو llama.cpp في شاشة النظام.")

        errors: list[str] = []
        for name in configured_candidates:
            st = self._circuits.get(name)
            if st and now < st.open_until and len(configured_candidates) > 1:
                errors.append(f"{name}: circuit_open")
                continue
            try:
                result = providers[name].complete(request)
                self._record_success(name, result, request.task)
                return result
            except Exception as exc:
                self._record_failure(name, str(exc), request.task)
                errors.append(f"{name}: {exc}")

        raise AIProviderError("router", "تعذر إتمام الطلب عبر جميع المزودات: " + " | ".join(errors))
