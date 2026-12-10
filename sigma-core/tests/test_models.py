from __future__ import annotations

import unittest

from helpers import TempDirTestCase

from sigma.models.health import HealthMonitor, QuotaTracker
from sigma.models.registry import ModelRecord, ModelRegistry
from sigma.models.router import (
    ModelRouter,
    TaskProfile,
    estimate_complexity,
    profile_for_objective,
)
from sigma.util import FakeClock


def record(model_id: str, **overrides) -> ModelRecord:
    data = dict(
        id=model_id,
        name=model_id.upper(),
        provider="mock",
        context_window=8192,
        max_output=2048,
        supports_tools=True,
        status="available",
    )
    data.update(overrides)
    return ModelRecord(**data)


class RegistryTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.registry = ModelRegistry(self.tmp / "models.sqlite3")
        self.addCleanup(self.registry.close)

    def test_upsert_and_get_roundtrip(self):
        saved = self.registry.upsert(record("m1", supports_vision=True, local=True, reasoning=0.5))
        self.assertTrue(saved.updated_at)
        loaded = self.registry.get("m1")
        self.assertIsNotNone(loaded)
        self.assertTrue(loaded.supports_vision)
        self.assertTrue(loaded.local)
        self.assertEqual(loaded.reasoning, 0.5)
        self.assertEqual(self.registry.count(), 1)

    def test_upsert_updates_existing(self):
        self.registry.upsert(record("m1"))
        self.registry.upsert(record("m1", context_window=16384))
        self.assertEqual(self.registry.get("m1").context_window, 16384)
        self.assertEqual(self.registry.count(), 1)

    def test_validation(self):
        with self.assertRaises(ValueError):
            self.registry.upsert(record("bad id!"))
        with self.assertRaises(ValueError):
            self.registry.upsert(record("m2", max_output=99999))
        with self.assertRaises(ValueError):
            self.registry.upsert(record("m2", reasoning=1.5))
        with self.assertRaises(ValueError):
            self.registry.upsert(record("m2", status="maybe"))
        with self.assertRaises(ValueError):
            self.registry.upsert(record("m2", cost_input=1.0))  # priced but no source_url
        with self.assertRaises(ValueError):
            ModelRecord.from_dict({"id": "m", "name": "M", "provider": "p", "surprise": 1})

    def test_filters(self):
        self.registry.seed(
            [
                record("a", provider="p1", supports_tools=True, local=False),
                record("b", provider="p2", supports_tools=False, local=True),
                record("c", status="unverified", supports_tools=False),
            ]
        )
        self.assertEqual([m.id for m in self.registry.list(provider="p1")], ["a"])
        self.assertEqual([m.id for m in self.registry.list(local=True)], ["b"])
        self.assertEqual([m.id for m in self.registry.list(supports_tools=True)], ["a"])
        self.assertEqual([m.id for m in self.registry.list(status="unverified")], ["c"])

    def test_seed_export_roundtrip(self):
        count = self.registry.seed({"models": [record("x").to_dict(), record("y").to_dict()]})
        self.assertEqual(count, 2)
        target = self.tmp / "export.json"
        self.registry.export_file(target)
        self.assertEqual(len(self.registry.export()), 2)
        text = target.read_text()
        self.assertIn('"x"', text)

    def test_remove_and_checks(self):
        self.registry.upsert(record("m1"))
        self.registry.record_check("m1", ok=True, latency_ms=12)
        self.registry.record_check("m1", ok=False, error="down")
        checks = self.registry.checks("m1")
        self.assertEqual(len(checks), 2)
        self.assertEqual(checks[0]["error"], "down")
        with self.assertRaises(KeyError):
            self.registry.record_check("missing", ok=True)
        self.assertTrue(self.registry.remove("m1"))
        self.assertFalse(self.registry.remove("m1"))


class RouterTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.registry = ModelRegistry(self.tmp / "models.sqlite3")
        self.addCleanup(self.registry.close)
        self.registry.seed(
            [
                record("small:fast", context_window=4096, reasoning=0.3, coding=0.3, latency_class="fast", local=True).to_dict(),
                record(
                    "big:reason", context_window=128000, max_output=8192, reasoning=0.9, coding=0.85,
                    latency_class="slow", cost_input=0.01, cost_output=0.03,
                    source_url="https://example.invalid/pricing",
                ).to_dict(),
                record("vision:model", context_window=32000, supports_vision=True).to_dict(),
                record("unverified:model", status="unverified", context_window=8000).to_dict(),
                record("down:model", status="unavailable").to_dict(),
                record("noctx:model", context_window=0).to_dict(),
            ]
        )
        self.router = ModelRouter(self.registry)

    def test_never_selects_unavailable(self):
        selected = self.router.select(TaskProfile())
        self.assertIsNotNone(selected)
        self.assertNotEqual(selected.id, "down:model")

    def test_unverified_excluded_by_default(self):
        ids = [candidate.model.id for candidate in self.router.route(TaskProfile(), limit=20)]
        self.assertNotIn("unverified:model", ids)
        allowed = ModelRouter(self.registry, allow_unverified=True)
        ids = [candidate.model.id for candidate in allowed.route(TaskProfile(), limit=20)]
        self.assertIn("unverified:model", ids)

    def test_unknown_context_excluded(self):
        ids = [candidate.model.id for candidate in self.router.route(TaskProfile(), limit=20)]
        self.assertNotIn("noctx:model", ids)

    def test_tools_requirement(self):
        for candidate in self.router.route(TaskProfile(needs_tools=True), limit=20):
            self.assertTrue(candidate.model.supports_tools)

    def test_vision_requirement(self):
        selected = self.router.select(TaskProfile(needs_vision=True))
        self.assertEqual(selected.id, "vision:model")

    def test_context_requirement_excludes_small(self):
        profile = TaskProfile(estimated_input_tokens=8000, expected_output_tokens=2000)
        ids = [candidate.model.id for candidate in self.router.route(profile, limit=20)]
        self.assertNotIn("small:fast", ids)
        self.assertIn("big:reason", ids)

    def test_required_model_overrides(self):
        selected = self.router.select(TaskProfile(required_model="small:fast"))
        self.assertEqual(selected.id, "small:fast")

    def test_denied_and_allowed(self):
        self.assertNotIn("big:reason", [c.model.id for c in self.router.route(TaskProfile(denied=("big:reason",)), limit=20)])
        allowed = self.router.route(TaskProfile(allowed=("vision:model",)), limit=20)
        self.assertEqual([c.model.id for c in allowed], ["vision:model"])

    def test_health_cooldown_excludes_model(self):
        clock = FakeClock()
        health = HealthMonitor(self.tmp / "health.sqlite3", clock=clock.now, failure_threshold=2)
        self.addCleanup(health.close)
        router = ModelRouter(self.registry, health=health)
        self.assertEqual(router.select(TaskProfile()).id, "big:reason")
        health.record_failure("big:reason", "boom")
        health.record_failure("big:reason", "boom")
        self.assertTrue(health.in_cooldown("big:reason"))
        self.assertNotEqual(router.select(TaskProfile()).id, "big:reason")
        clock.advance(1000)
        self.assertFalse(health.in_cooldown("big:reason"))

    def test_quota_excludes_provider(self):
        quota = QuotaTracker(self.tmp / "quota.sqlite3")
        self.addCleanup(quota.close)
        router = ModelRouter(self.registry, quota=quota, daily_token_budget=10_000)
        self.assertIsNotNone(router.select(TaskProfile()))
        quota.record("mock", 10_000)
        self.assertIsNone(router.select(TaskProfile()))

    def test_explain_reports_rejections(self):
        explanation = self.router.explain(TaskProfile(needs_vision=True))
        self.assertEqual(explanation["selected"], "vision:model")
        rejected_ids = {item["model"] for item in explanation["rejected"]}
        self.assertIn("small:fast", rejected_ids)
        reasons = {item["model"]: " ".join(item["reasons"]) for item in explanation["rejected"]}
        self.assertIn("vision", reasons["small:fast"])

    def test_candidates_sorted_by_score(self):
        candidates = self.router.route(TaskProfile(), limit=10)
        scores = [c.score for c in candidates]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_invalid_profile(self):
        with self.assertRaises(ValueError):
            TaskProfile(complexity=9)
        with self.assertRaises(ValueError):
            TaskProfile(latency_priority=2)


class ObjectiveTests(unittest.TestCase):
    def test_complexity_estimation(self):
        self.assertEqual(estimate_complexity("what is 2+2"), 1)
        simple = estimate_complexity("rename this variable")
        self.assertLessEqual(simple, 2)
        complex_task = estimate_complexity(
            "Architect and implement an end-to-end migration: first audit the security model, "
            "then refactor the data layer, debug replication issues, benchmark the result and design "
            "a rollback plan. " + "detail " * 200
        )
        self.assertEqual(complex_task, 5)

    def test_profile_for_objective(self):
        profile = profile_for_objective("Build a tool that takes a screenshot and tests the web app quickly for free")
        self.assertTrue(profile.needs_tools)
        self.assertTrue(profile.needs_vision)
        self.assertGreaterEqual(profile.complexity, 1)
        self.assertEqual(profile.latency_priority, 0.7)
        self.assertEqual(profile.cost_priority, 0.8)


class HealthAndQuotaTests(TempDirTestCase):
    def test_health_lifecycle(self):
        clock = FakeClock()
        health = HealthMonitor(self.tmp / "h.sqlite3", clock=clock.now, failure_threshold=3, cooldown_s=60)
        self.addCleanup(health.close)
        self.assertEqual(health.score("m"), 0.5)
        health.record_success("m", 100)
        self.assertAlmostEqual(health.score("m"), 0.6)
        health.record_success("m", 300)
        snapshot = health.snapshot("m")
        self.assertAlmostEqual(snapshot["ewma_latency_ms"], 160.0)
        health.record_failure("m", "e1")
        health.record_failure("m", "e2")
        self.assertFalse(health.in_cooldown("m"))
        health.record_failure("m", "e3")
        self.assertTrue(health.in_cooldown("m"))
        self.assertEqual(health.score("m"), 0.0)
        clock.advance(61)
        self.assertFalse(health.in_cooldown("m"))
        health.record_success("m", 50)
        self.assertEqual(health.snapshot("m")["consecutive_failures"], 0)
        health.reset("m")
        self.assertEqual(health.score("m"), 0.5)

    def test_quota(self):
        quota = QuotaTracker(self.tmp / "q.sqlite3")
        self.addCleanup(quota.close)
        self.assertTrue(quota.can_spend("p", 10_000, None))
        self.assertTrue(quota.can_spend("p", 50, 100))
        quota.record("p", 60, 0.25)
        self.assertEqual(quota.usage("p")["tokens_used"], 60)
        self.assertAlmostEqual(quota.usage("p")["cost_used"], 0.25)
        self.assertTrue(quota.can_spend("p", 40, 100))
        self.assertFalse(quota.can_spend("p", 41, 100))
        quota.reset("p")
        self.assertEqual(quota.usage("p")["tokens_used"], 0)


if __name__ == "__main__":
    unittest.main()
