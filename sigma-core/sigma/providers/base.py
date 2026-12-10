"""Provider protocol and request/response types."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ChatMessage:
    role: str
    content: str

    def __post_init__(self) -> None:
        if self.role not in {"system", "user", "assistant", "tool"}:
            raise ValueError(f"invalid chat role: {self.role!r}")

    def to_dict(self) -> dict[str, str]:
        return {"role": self.role, "content": self.content}


@dataclass
class CompletionRequest:
    model: str
    messages: list[ChatMessage]
    temperature: float = 0.2
    max_tokens: int | None = None
    tools: list[dict[str, Any]] | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.model:
            raise ValueError("model is required")
        if not self.messages:
            raise ValueError("at least one message is required")
        if not 0.0 <= self.temperature <= 2.0:
            raise ValueError("temperature must be within 0..2")


@dataclass
class CompletionResponse:
    text: str
    model: str
    provider: str
    latency_ms: int = 0
    usage: dict[str, int] = field(default_factory=dict)
    raw: dict[str, Any] | None = None
    tool_calls: list[dict[str, Any]] = field(default_factory=list)

    @property
    def total_tokens(self) -> int:
        return int(self.usage.get("total_tokens", 0)) if self.usage else 0


class ProviderError(RuntimeError):
    def __init__(self, message: str, *, provider: str = "", retryable: bool = False, status: int | None = None) -> None:
        super().__init__(message)
        self.provider = provider
        self.retryable = retryable
        self.status = status


class Provider(ABC):
    id: str = "provider"

    @abstractmethod
    def complete(self, request: CompletionRequest) -> CompletionResponse:
        """Return a completion or raise :class:`ProviderError`."""

    def close(self) -> None:  # pragma: no cover - optional hook
        return None
