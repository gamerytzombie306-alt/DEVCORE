"""OpenAI-compatible chat completions over the standard library.

Works with hosted OpenAI-style APIs and local servers (Ollama, llama.cpp,
vLLM, LM Studio) that expose ``/v1/chat/completions``. No SDK dependency, so it
runs on a phone. The API key is read from the environment by the caller and is
never logged, stored or included in error messages.
"""

from __future__ import annotations

import json
import socket
import time
import urllib.error
import urllib.request
from typing import Callable

from ..security.secrets import redact
from ..util import truncate
from .base import CompletionRequest, CompletionResponse, Provider, ProviderError


class OpenAICompatibleProvider(Provider):
    def __init__(
        self,
        provider_id: str,
        base_url: str,
        *,
        api_key: str | None = None,
        timeout_s: float = 60.0,
        max_retries: int = 2,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if not base_url.startswith(("http://", "https://")):
            raise ValueError("base_url must start with http:// or https://")
        self.id = provider_id
        self.base_url = base_url.rstrip("/")
        self._api_key = api_key or None
        self.timeout_s = timeout_s
        self.max_retries = max_retries
        self._sleep = sleep
        self._clock = clock

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"
        return headers

    def _scrub(self, text: str) -> str:
        """Redact secret-shaped strings and this provider's own key, if any."""
        cleaned = redact(text)
        if self._api_key:
            cleaned = cleaned.replace(self._api_key, "[REDACTED:api_key]")
        return cleaned

    def _post(self, url: str, payload: dict) -> dict:
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(url, data=data, headers=self._headers(), method="POST")
        with urllib.request.urlopen(request, timeout=self.timeout_s) as response:
            body = response.read().decode("utf-8", errors="replace")
        try:
            return json.loads(body)
        except json.JSONDecodeError as exc:
            raise ProviderError(
                f"{self.id}: invalid JSON response ({truncate(self._scrub(body), 300)})",
                provider=self.id,
                retryable=False,
            ) from exc

    def complete(self, request: CompletionRequest) -> CompletionResponse:
        url = f"{self.base_url}/chat/completions"
        payload: dict = {
            "model": request.model,
            "messages": [message.to_dict() for message in request.messages],
            "temperature": request.temperature,
            "stream": False,
        }
        if request.max_tokens is not None:
            payload["max_tokens"] = request.max_tokens
        if request.tools:
            payload["tools"] = request.tools

        started = self._clock()
        last_error: ProviderError | None = None
        for attempt in range(self.max_retries + 1):
            try:
                data = self._post(url, payload)
                return self._parse(data, request.model, started)
            except urllib.error.HTTPError as exc:
                status = exc.code
                try:
                    body = exc.read().decode("utf-8", errors="replace")
                except Exception:  # pragma: no cover - defensive
                    body = ""
                finally:
                    exc.close()
                retryable = status in (408, 429) or 500 <= status < 600
                last_error = ProviderError(
                    f"{self.id}: HTTP {status}: {truncate(self._scrub(body), 500)}",
                    provider=self.id,
                    retryable=retryable,
                    status=status,
                )
                if not retryable or attempt >= self.max_retries:
                    raise last_error from exc
            except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError) as exc:
                reason = getattr(exc, "reason", exc)
                last_error = ProviderError(
                    f"{self.id}: connection error: {truncate(self._scrub(str(reason)), 300)}",
                    provider=self.id,
                    retryable=True,
                )
                if attempt >= self.max_retries:
                    raise last_error from exc
            # exponential backoff with a small cap
            self._sleep(min(8.0, 0.5 * (2**attempt)))
        raise last_error or ProviderError(f"{self.id}: request failed", provider=self.id)

    def _parse(self, data: dict, model: str, started: float) -> CompletionResponse:
        choices = data.get("choices")
        if not isinstance(choices, list) or not choices:
            raise ProviderError(f"{self.id}: response has no choices", provider=self.id, retryable=False)
        message = choices[0].get("message") or {}
        content = message.get("content")
        text = content if isinstance(content, str) else ""
        tool_calls = message.get("tool_calls") or []
        usage_raw = data.get("usage") or {}
        usage = {
            key: int(value)
            for key, value in usage_raw.items()
            if key in {"prompt_tokens", "completion_tokens", "total_tokens"} and isinstance(value, (int, float))
        }
        return CompletionResponse(
            text=text,
            model=data.get("model") or model,
            provider=self.id,
            latency_ms=int((self._clock() - started) * 1000),
            usage=usage,
            raw=data,
            tool_calls=tool_calls,
        )

    def list_models(self) -> list[str]:
        """Query ``/models`` (used for environment verification, not routing)."""
        request = urllib.request.Request(f"{self.base_url}/models", headers=self._headers(), method="GET")
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_s) as response:
                data = json.loads(response.read().decode("utf-8", errors="replace"))
        except urllib.error.HTTPError as exc:
            exc.close()
            raise ProviderError(
                f"{self.id}: could not list models: {truncate(self._scrub(str(exc)), 300)}",
                provider=self.id,
                retryable=True,
            ) from exc
        except (urllib.error.URLError, socket.timeout, json.JSONDecodeError) as exc:
            raise ProviderError(
                f"{self.id}: could not list models: {truncate(self._scrub(str(exc)), 300)}",
                provider=self.id,
                retryable=True,
            ) from exc
        items = data.get("data", data.get("models", [])) if isinstance(data, dict) else []
        names: list[str] = []
        for item in items:
            if isinstance(item, dict):
                name = item.get("id") or item.get("name") or item.get("model")
                if name:
                    names.append(str(name))
            elif isinstance(item, str):
                names.append(item)
        return names
