"""Configuration loading and validation.

Precedence (lowest to highest): built-in defaults, TOML/JSON config file,
environment variables, explicit overrides. Secrets are never stored in the
config itself: providers reference an environment variable *name*.
"""

from __future__ import annotations

import json
import os
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

CONFIG_FILENAME = "sigma.toml"
KNOWN_PROVIDER_KINDS = ("openai_compatible", "mock")
RISK_LEVELS = ("low", "medium", "high", "critical")


class ConfigError(ValueError):
    """Raised when configuration is malformed or unsafe."""


@dataclass(frozen=True)
class ProviderConfig:
    id: str
    kind: str
    base_url: str = ""
    api_key_env: str = ""
    timeout_s: float = 60.0
    max_retries: int = 2
    notes: str = ""

    def validate(self) -> None:
        if self.kind not in KNOWN_PROVIDER_KINDS:
            raise ConfigError(f"provider {self.id!r}: unknown kind {self.kind!r}")
        if self.kind == "openai_compatible":
            if not self.base_url.startswith(("http://", "https://")):
                raise ConfigError(f"provider {self.id!r}: base_url must be http(s)")
            # api_key_env holds a variable NAME, never a key. Refuse anything
            # that is not a conventional environment variable name.
            if self.api_key_env and not re.fullmatch(r"[A-Z][A-Z0-9_]*", self.api_key_env):
                raise ConfigError(
                    f"provider {self.id!r}: api_key_env must be an uppercase "
                    "environment variable name (e.g. OPENAI_API_KEY), not a secret value"
                )
        if self.timeout_s <= 0:
            raise ConfigError(f"provider {self.id!r}: timeout_s must be positive")
        if not 0 <= self.max_retries <= 10:
            raise ConfigError(f"provider {self.id!r}: max_retries must be 0..10")


@dataclass
class SigmaConfig:
    home: Path
    workspace: Path
    providers: dict[str, ProviderConfig] = field(default_factory=dict)
    default_model: str | None = None
    daily_token_budget: int | None = None
    approval_risks: tuple[str, ...] = ("high", "critical")
    max_workers: int = 1
    source: Path | None = None

    def validate(self) -> None:
        for provider in self.providers.values():
            provider.validate()
        for risk in self.approval_risks:
            if risk not in RISK_LEVELS:
                raise ConfigError(f"unknown approval risk level: {risk!r}")
        if self.daily_token_budget is not None and self.daily_token_budget < 0:
            raise ConfigError("daily_token_budget must be >= 0")
        if not 1 <= self.max_workers <= 16:
            raise ConfigError("max_workers must be 1..16")

    @property
    def db_dir(self) -> Path:
        return self.home / "data"

    def db_path(self, name: str) -> Path:
        if not name.replace("_", "").replace("-", "").isalnum():
            raise ConfigError(f"invalid database name: {name!r}")
        return self.db_dir / f"{name}.sqlite3"

    def provider(self, provider_id: str) -> ProviderConfig | None:
        return self.providers.get(provider_id)

    def to_public_dict(self) -> dict[str, Any]:
        """Serialisable view safe to print: no secret values exist here anyway."""
        return {
            "home": str(self.home),
            "workspace": str(self.workspace),
            "default_model": self.default_model,
            "daily_token_budget": self.daily_token_budget,
            "approval_risks": list(self.approval_risks),
            "max_workers": self.max_workers,
            "providers": {
                key: {
                    "kind": p.kind,
                    "base_url": p.base_url,
                    "api_key_env": p.api_key_env,
                    "timeout_s": p.timeout_s,
                    "max_retries": p.max_retries,
                }
                for key, p in sorted(self.providers.items())
            },
            "source": str(self.source) if self.source else None,
        }


def _default_providers() -> dict[str, ProviderConfig]:
    # Ollama (if running) exposes an OpenAI-compatible endpoint and needs no key.
    return {
        "ollama": ProviderConfig(
            id="ollama", kind="openai_compatible", base_url="http://127.0.0.1:11434/v1"
        ),
        "mock": ProviderConfig(id="mock", kind="mock"),
    }


def _parse_provider(key: str, raw: dict[str, Any]) -> ProviderConfig:
    if not isinstance(raw, dict):
        raise ConfigError(f"provider {key!r} must be a table")
    allowed = {"kind", "base_url", "api_key_env", "timeout_s", "max_retries", "notes"}
    unknown = set(raw) - allowed
    if unknown:
        raise ConfigError(f"provider {key!r}: unknown keys {sorted(unknown)}")
    return ProviderConfig(
        id=key,
        kind=raw.get("kind", "openai_compatible"),
        base_url=raw.get("base_url", ""),
        api_key_env=raw.get("api_key_env", ""),
        timeout_s=float(raw.get("timeout_s", 60)),
        max_retries=int(raw.get("max_retries", 2)),
        notes=raw.get("notes", ""),
    )


def load_config(
    path: str | os.PathLike[str] | None = None,
    *,
    env: dict[str, str] | None = None,
    overrides: dict[str, Any] | None = None,
) -> SigmaConfig:
    """Load configuration, applying defaults -> file -> env -> overrides."""
    env = dict(os.environ if env is None else env)
    home = Path(env.get("SIGMA_HOME", Path.home() / ".sigma")).expanduser()
    workspace = Path(env.get("SIGMA_WORKSPACE", Path.cwd())).expanduser()
    providers = _default_providers()
    default_model: str | None = None
    daily_budget: int | None = None
    approval = ("high", "critical")
    max_workers = 1
    source: Path | None = None

    if path is None and env.get("SIGMA_CONFIG"):
        path = env["SIGMA_CONFIG"]
    if path is None:
        candidate = workspace / "sigma.toml"
        if candidate.is_file():
            path = candidate

    if path is not None:
        source = Path(path).expanduser()
        if not source.is_file():
            raise ConfigError(f"config file not found: {source}")
        text = source.read_text(encoding="utf-8")
        if source.suffix == ".json":
            raw = json.loads(text)
        else:
            raw = tomllib.loads(text)
        if not isinstance(raw, dict):
            raise ConfigError("config root must be a table")
        core = raw.get("core", {}) or {}
        if "workspace" in core:
            workspace = Path(core["workspace"]).expanduser()
        if "home" in core:
            home = Path(core["home"]).expanduser()
        if "daily_token_budget" in core:
            daily_budget = int(core["daily_token_budget"])
        if "require_approval" in core:
            approval = tuple(str(x) for x in core["require_approval"])
        if "max_workers" in core:
            max_workers = int(core["max_workers"])
        for key, value in (raw.get("providers") or {}).items():
            providers[key] = _parse_provider(key, value)
        routing = raw.get("routing", {}) or {}
        default_model = routing.get("default_model", default_model)

    if "SIGMA_WORKSPACE" in env:
        workspace = Path(env["SIGMA_WORKSPACE"]).expanduser()
    if "SIGMA_HOME" in env:
        home = Path(env["SIGMA_HOME"]).expanduser()
    if "SIGMA_DEFAULT_MODEL" in env:
        default_model = env["SIGMA_DEFAULT_MODEL"]

    for key, value in (overrides or {}).items():
        if key == "default_model":
            default_model = value
        elif key == "workspace":
            workspace = Path(value).expanduser()
        elif key == "home":
            home = Path(value).expanduser()
        elif key == "daily_token_budget":
            daily_budget = int(value)
        elif key == "max_workers":
            max_workers = int(value)
        else:
            raise ConfigError(f"unknown override: {key!r}")

    cfg = SigmaConfig(
        home=home,
        workspace=workspace,
        providers=providers,
        default_model=default_model,
        daily_token_budget=daily_budget,
        approval_risks=approval,
        max_workers=max_workers,
        source=source,
    )
    cfg.validate()
    return cfg


def render_example_config() -> str:
    return """# SIGMA CORE configuration example. Copy to sigma.toml.
[core]
workspace = "."
home = "~/.sigma"
daily_token_budget = 200000
require_approval = ["high", "critical"]
max_workers = 1

[routing]
# default_model = "qwen2.5:0.5b"

[providers.ollama]
kind = "openai_compatible"
base_url = "http://127.0.0.1:11434/v1"

[providers.mock]
kind = "mock"
"""
