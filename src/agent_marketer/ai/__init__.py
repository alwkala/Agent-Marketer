"""Core AI Engine: unified providers, routing, tool registry, and bounded agent loop."""

from agent_marketer.ai.agent_loop import AIEngine, AgentLoop, ToolRegistry
from agent_marketer.ai.providers import AIProviderError, GeminiProvider, LlamaCppProvider, OpenAIProvider
from agent_marketer.ai.router import ProviderRouter
from agent_marketer.ai.types import AIRequest, AIResponse, Message, ProviderHealth, TokenUsage, ToolCall, ToolSpec

__all__ = [
    "AIEngine",
    "AIProviderError",
    "AIRequest",
    "AIResponse",
    "AgentLoop",
    "GeminiProvider",
    "LlamaCppProvider",
    "Message",
    "OpenAIProvider",
    "ProviderHealth",
    "ProviderRouter",
    "TokenUsage",
    "ToolCall",
    "ToolRegistry",
    "ToolSpec",
]
