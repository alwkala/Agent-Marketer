"""Agent-Marketer embeddable marketing intelligence and growth operations runtime."""
from agent_marketer.core.context import ApprovalHook, EventHook, RuntimeMode, WorkspaceContext
from agent_marketer.core.safety import SafetyViolationError
from agent_marketer.runtime import MarketingRuntime

__version__ = "0.16.1"

__all__ = [
    "ApprovalHook",
    "EventHook",
    "MarketingRuntime",
    "RuntimeMode",
    "SafetyViolationError",
    "WorkspaceContext",
    "__version__",
]
