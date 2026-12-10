"""Capability-aware model routing.

The router never invents capabilities: a model is only eligible when its
registered profile satisfies the task's hard requirements (tools, vision,
context). Soft preferences (quality, latency, cost, reliability) are combined
into a transparent, documented score so a routing decision can be explained.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Iterable

from ..util import approx_tokens
from .health import HealthMonitor, QuotaTracker
from .registry import ModelRecord, ModelRegistry


@dataclass(frozen=True)
class TaskProfile:
    complexity: int = 3
    needs_tools: bool = False
    needs_vision: bool = False
    estimated_input_tokens: int = 2000
    expected_output_tokens: int = 800
    latency_priority: float = 0.5
    cost_priority: float = 0.5
    min_context: int = 0
    required_model: str | None = None
    allowed: tuple[str, ...] = ()
    denied: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not 1 <= self.complexity <= 5:
            raise ValueError("complexity must be 1..5")
        if self.estimated_input_tokens < 0 or self.expected_output_tokens < 0:
            raise ValueError("token estimates must be >= 0")
        for name, value in (("latency_priority", self.latency_priority), ("cost_priority", self.cost_priority)):
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be within 0..1")

    @property
    def context_needed(self) -> int:
        return max(self.min_context, self.estimated_input_tokens + self.expected_output_tokens)


@dataclass
class RouteCandidate:
    model: ModelRecord
    score: float
    reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "model": self.model.id,
            "provider": self.model.provider,
            "score": round(self.score, 4),
            "reasons": self.reasons,
        }


_COMPLEX_MARKERS = (
    "architect", "design", "migrate", "refactor", "debug", "investigate",
    "benchmark", "security", "audit", "multi-step", "end-to-end", "build",
    "implement", "research", "optimi", "orchestrat", "analy",
)
_TOOL_MARKERS = re.compile(
    r"\b(run|execute|test|build|install|compile|search|browse|fetch|download|open|edit|write|create|deploy|check)\b",
    re.IGNORECASE,
)
_VISION_MARKERS = re.compile(r"\b(image|images|vision|screenshot|photo|ocr|diagram|figure|video frame)\b", re.IGNORECASE)
_TRIVIAL = ("what is", "who is", "list ", "show ", "print ", "rename ", "hello", "quick question")


def estimate_complexity(objective: str) -> int:
    """Heuristic task complexity (1..5) used to weight reasoning vs. speed.

    Deliberately simple and explainable; a model-driven planner can replace it
    through the same interface.
    """
    text = (objective or "").lower()
    score = 2
    if len(text) > 240:
        score += 1
    if len(text) > 900:
        score += 1
    if sum(1 for marker in _COMPLEX_MARKERS if marker in text) >= 2:
        score += 1
    if re.search(r"(\b1\.|\bfirst,|\bthen,|\bstep \d|\band then\b)", text):
        score += 1
    if len(text) < 120 and any(text.strip().startswith(prefix) or prefix in text for prefix in _TRIVIAL):
        score -= 1
    return max(1, min(5, score))


def profile_for_objective(objective: str) -> TaskProfile:
    text = objective or ""
    complexity = estimate_complexity(text)
    latency = 0.7 if re.search(r"\b(quick|quickly|fast|asap|now|urgent)\b", text, re.IGNORECASE) else 0.5
    cost = 0.8 if re.search(r"\b(free|cheap|budget|no cost)\b", text, re.IGNORECASE) else 0.5
    return TaskProfile(
        complexity=complexity,
        needs_tools=bool(_TOOL_MARKERS.search(text)),
        needs_vision=bool(_VISION_MARKERS.search(text)),
        estimated_input_tokens=approx_tokens(text) + 800,
        expected_output_tokens=400 + complexity * 300,
        latency_priority=latency,
        cost_priority=cost,
    )


def _num(value: float | None, neutral: float = 0.5) -> float:
    return neutral if value is None else float(value)


class ModelRouter:
    """Ranks registered models for a task profile with hard filters + soft score."""

    def __init__(
        self,
        registry: ModelRegistry,
        *,
        health: HealthMonitor | None = None,
        quota: QuotaTracker | None = None,
        daily_token_budget: int | None = None,
        allow_unverified: bool = False,
    ) -> None:
        self.registry = registry
        self.health = health
        self.quota = quota
        self.daily_token_budget = daily_token_budget
        self.allow_unverified = allow_unverified

    # -- filtering ----------------------------------------------------------
    def _eligible(self, model: ModelRecord, profile: TaskProfile) -> tuple[bool, list[str]]:
        reasons: list[str] = []
        if model.status == "unavailable":
            return False, ["model marked unavailable"]
        if model.status == "unverified" and not self.allow_unverified:
            return False, ["model unverified (use --allow-unverified to consider it)"]
        if profile.denied and model.id in profile.denied:
            return False, ["denied by user"]
        if profile.allowed and model.id not in profile.allowed:
            return False, ["not in user allow-list"]
        if profile.required_model and model.id != profile.required_model:
            return False, ["user forced another model"]
        if profile.needs_tools and not model.supports_tools:
            return False, ["task needs tool calling"]
        if profile.needs_vision and not model.supports_vision:
            return False, ["task needs vision"]
        if model.context_window and model.context_window < profile.context_needed:
            return False, [f"context {model.context_window} < needed {profile.context_needed}"]
        if model.context_window == 0 and profile.context_needed > 0:
            return False, ["context window unknown"]
        if self.health is not None and self.health.in_cooldown(model.id):
            return False, ["health cooldown"]
        if self.quota is not None and not self.quota.can_spend(
            model.provider, profile.estimated_input_tokens + profile.expected_output_tokens, self.daily_token_budget
        ):
            return False, ["daily token budget exhausted for provider"]
        return True, reasons

    # -- scoring ------------------------------------------------------------
    def _score(self, model: ModelRecord, profile: TaskProfile) -> tuple[float, list[str]]:
        reasons: list[str] = []
        reasoning = _num(model.reasoning)
        coding = _num(model.coding)
        if profile.complexity >= 4:
            capability = 0.65 * reasoning + 0.35 * coding
            reasons.append(f"complexity {profile.complexity}: reasoning-weighted")
        else:
            capability = 0.45 * reasoning + 0.55 * coding
        if model.reasoning is None and model.coding is None:
            reasons.append("no quality scores registered (neutral 0.5)")

        needed = max(profile.context_needed, 1)
        if model.context_window:
            fit = min(1.0, model.context_window / (needed * 2))
            reasons.append(f"context {model.context_window} vs needed {needed}")
        else:
            fit = 0.0

        latency = {"fast": 1.0, "standard": 0.6, "slow": 0.25}.get(model.latency_class, 0.6)
        in_tokens = profile.estimated_input_tokens / 1000
        out_tokens = profile.expected_output_tokens / 1000
        est_cost = in_tokens * model.cost_input + out_tokens * model.cost_output
        cost = 1.0 if est_cost <= 0 else 1.0 / (1.0 + 20.0 * est_cost)
        if est_cost <= 0:
            reasons.append("free (no registered cost)")
        else:
            reasons.append(f"estimated cost ${est_cost:.5f}")
        if model.local:
            reasons.append("local model (no network)")

        reliability = self.health.score(model.id) if self.health is not None else 0.7
        if self.health is not None:
            reasons.append(f"health {reliability:.2f}")

        priority_sum = profile.latency_priority + profile.cost_priority
        if priority_sum <= 0:
            latency_w = cost_w = 0.15
        else:
            latency_w = 0.30 * profile.latency_priority / priority_sum
            cost_w = 0.30 * profile.cost_priority / priority_sum
        score = 0.45 * capability + 0.15 * fit + 0.10 * reliability + latency_w * latency + cost_w * cost
        if model.supports_tools and profile.needs_tools:
            reasons.append("tool calling supported")
        if model.supports_vision and profile.needs_vision:
            reasons.append("vision supported")
        return score, reasons

    # -- public -------------------------------------------------------------
    def route(self, profile: TaskProfile, limit: int = 3) -> list[RouteCandidate]:
        candidates: list[RouteCandidate] = []
        for model in self.registry.list():
            eligible, reasons = self._eligible(model, profile)
            if not eligible:
                continue
            score, score_reasons = self._score(model, profile)
            candidates.append(RouteCandidate(model=model, score=score, reasons=reasons + score_reasons))
        candidates.sort(key=lambda c: (-c.score, -c.model.context_window, c.model.id))
        return candidates[: max(0, limit)]

    def select(self, profile: TaskProfile) -> ModelRecord | None:
        candidates = self.route(profile, limit=1)
        return candidates[0].model if candidates else None

    def explain(self, profile: TaskProfile) -> dict:
        all_models = self.registry.list()
        eligible: list[dict] = []
        rejected: list[dict] = []
        for model in all_models:
            ok, reasons = self._eligible(model, profile)
            if not ok:
                rejected.append({"model": model.id, "reasons": reasons})
                continue
            score, score_reasons = self._score(model, profile)
            eligible.append({"model": model.id, "provider": model.provider, "score": round(score, 4), "reasons": reasons + score_reasons})
        eligible.sort(key=lambda item: (-item["score"], item["model"]))
        return {
            "profile": {
                "complexity": profile.complexity,
                "needs_tools": profile.needs_tools,
                "needs_vision": profile.needs_vision,
                "context_needed": profile.context_needed,
                "required_model": profile.required_model,
            },
            "selected": eligible[0]["model"] if eligible else None,
            "fallbacks": [item["model"] for item in eligible[1:4]],
            "eligible": eligible,
            "rejected": rejected,
        }
