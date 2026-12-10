"""A pool that resolves a model record to its configured provider."""

from __future__ import annotations

from ..models.registry import ModelRecord
from .base import CompletionRequest, CompletionResponse, Provider, ProviderError


class ProviderPool:
    def __init__(self, providers: dict[str, Provider] | None = None) -> None:
        self._providers: dict[str, Provider] = dict(providers or {})

    def add(self, provider: Provider) -> None:
        self._providers[provider.id] = provider

    def get(self, provider_id: str) -> Provider:
        try:
            return self._providers[provider_id]
        except KeyError:
            raise ProviderError(f"no provider configured with id {provider_id!r}", provider=provider_id) from None

    def ids(self) -> list[str]:
        return sorted(self._providers)

    def complete(self, provider_id: str, request: CompletionRequest) -> CompletionResponse:
        return self.get(provider_id).complete(request)

    def complete_for_model(self, model: ModelRecord, request: CompletionRequest) -> CompletionResponse:
        return self.complete(model.provider, request)

    def close(self) -> None:
        for provider in self._providers.values():
            provider.close()
        self._providers.clear()
