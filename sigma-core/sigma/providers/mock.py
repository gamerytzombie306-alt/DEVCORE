"""Deterministic in-process provider for tests and dry runs.

It is never presented as a real model: CLI output that uses it is labelled
``mock`` and cannot produce benchmark-verified status.
"""

from __future__ import annotations

from typing import Callable, Iterable

from .base import CompletionRequest, CompletionResponse, Provider


class MockProvider(Provider):
    def __init__(
        self,
        provider_id: str = "mock",
        responses: Iterable[str] | Callable[[CompletionRequest], str] | None = None,
    ) -> None:
        self.id = provider_id
        self._responses = list(responses) if responses is not None and not callable(responses) else responses
        self._cursor = 0
        self.calls: list[CompletionRequest] = []

    def complete(self, request: CompletionRequest) -> CompletionResponse:
        self.calls.append(request)
        if callable(self._responses):
            text = self._responses(request)
        elif isinstance(self._responses, list) and self._responses:
            text = self._responses[min(self._cursor, len(self._responses) - 1)]
            self._cursor += 1
        else:
            last = request.messages[-1].content
            text = f"mock response to: {last[:120]}"
        return CompletionResponse(
            text=text,
            model=request.model,
            provider=self.id,
            latency_ms=0,
            usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
        )
