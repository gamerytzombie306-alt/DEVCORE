from __future__ import annotations

import unittest

from helpers import TempDirTestCase

from sigma.verification import (
    BenchmarkCase,
    BenchmarkRun,
    BenchmarkSuite,
    CapabilityStatus,
    CaseResult,
    Evidence,
    QualityGate,
    StatusRegistry,
    compare_runs,
    environment_fingerprint,
)

FAKE_KEY = "sk-" + "a" * 24


class StatusRegistryTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.registry = StatusRegistry(self.tmp / "verification.sqlite3")
        self.addCleanup(self.registry.close)

    def evidence(self, kind="code", exit_code=None, summary="evidence"):
        records = {
            "code": dict(kind="code", summary=summary, artifact="sigma/x.py"),
            "test": dict(kind="test", summary=summary, command="python3 -m unittest", exit_code=exit_code),
            "environment": dict(kind="environment", summary=summary, command="sigma audit", exit_code=exit_code),
            "benchmark": dict(kind="benchmark", summary=summary, command="sigma bench run", exit_code=exit_code),
        }
        return self.registry.add_evidence(Evidence(**records[kind]))

    def test_evidence_validation(self):
        with self.assertRaises(ValueError):
            self.registry.add_evidence(Evidence(kind="magic", summary="x"))
        with self.assertRaises(ValueError):
            self.registry.add_evidence(Evidence(kind="test", summary="x"))  # exit_code required
        with self.assertRaises(ValueError):
            self.registry.add_evidence(Evidence(kind="code", summary=""))

    def test_evidence_roundtrip(self):
        record = self.evidence("test", exit_code=0)
        self.assertTrue(record.id.startswith("evd_"))
        loaded = self.registry.get_evidence(record.id)
        self.assertEqual(loaded.summary, "evidence")
        self.assertEqual(len(self.registry.list_evidence(kind="test")), 1)
        self.assertEqual(self.registry.list_evidence(kind="code"), [])

    def test_status_gating(self):
        code = self.evidence("code")
        passing = self.evidence("test", exit_code=0)
        failing = self.evidence("test", exit_code=1)
        environment = self.evidence("environment", exit_code=0)
        benchmark = self.evidence("benchmark", exit_code=0)

        self.registry.register("routing", "Model routing")
        self.assertEqual(self.registry.set_status("routing", CapabilityStatus.DESIGNED).status, CapabilityStatus.DESIGNED)

        with self.assertRaises(ValueError):
            self.registry.set_status("routing", CapabilityStatus.IMPLEMENTED)
        self.registry.set_status("routing", CapabilityStatus.IMPLEMENTED, evidence_ids=[code.id])

        with self.assertRaises(ValueError):
            self.registry.set_status("routing", CapabilityStatus.AUTOMATED_TESTED, evidence_ids=[code.id])
        with self.assertRaises(ValueError):
            self.registry.set_status("routing", CapabilityStatus.AUTOMATED_TESTED, evidence_ids=[failing.id])
        self.registry.set_status("routing", CapabilityStatus.AUTOMATED_TESTED, evidence_ids=[passing.id])

        with self.assertRaises(ValueError):
            self.registry.set_status("routing", CapabilityStatus.ENVIRONMENT_VERIFIED, evidence_ids=[passing.id])
        self.registry.set_status("routing", CapabilityStatus.ENVIRONMENT_VERIFIED, evidence_ids=[environment.id])

        with self.assertRaises(ValueError):
            self.registry.set_status("routing", CapabilityStatus.BENCHMARK_VERIFIED, evidence_ids=[environment.id])
        self.registry.set_status("routing", CapabilityStatus.BENCHMARK_VERIFIED, evidence_ids=[benchmark.id])

        with self.assertRaises(ValueError):
            self.registry.set_status("routing", CapabilityStatus.BLOCKED)
        self.registry.set_status("routing", CapabilityStatus.BLOCKED, blocked_reason="needs a paid provider")

    def test_unknown_evidence_and_capability(self):
        self.registry.register("x", "X")
        with self.assertRaises(ValueError):
            self.registry.set_status("x", CapabilityStatus.IMPLEMENTED, evidence_ids=["evd_missing"])
        with self.assertRaises(KeyError):
            self.registry.set_status("missing", CapabilityStatus.DESIGNED)

    def test_report(self):
        self.registry.register("a", "A")
        self.registry.register("b", "B")
        self.registry.set_status("b", CapabilityStatus.BLOCKED, blocked_reason="reason")
        report = self.registry.report()
        self.assertEqual(report["total"], 2)
        self.assertEqual(report["by_status"]["blocked"], 1)
        markdown = self.registry.render_markdown()
        self.assertIn("| A |", markdown)
        self.assertIn("reason", markdown)


class GateTests(TempDirTestCase):
    def test_checks_and_required_semantics(self):
        gate = QualityGate("demo")
        gate.add("true check", check=lambda: True)
        gate.add("optional false", check=lambda: False, required=False)
        report = gate.evaluate()
        self.assertTrue(report.passed)
        self.assertEqual(len(report.results), 2)

        gate = QualityGate("failing")
        gate.add("false check", check=lambda: False)
        self.assertFalse(gate.evaluate().passed)

    def test_exception_is_a_failure(self):
        def boom():
            raise RuntimeError("kaboom")

        gate = QualityGate("boom")
        gate.add("raises", check=boom)
        report = gate.evaluate()
        self.assertFalse(report.passed)
        self.assertIn("kaboom", report.results[0].reason)

    def test_empty_gate_fails_closed(self):
        self.assertFalse(QualityGate("empty").evaluate().passed)

    def test_criterion_needs_check_or_evidence(self):
        with self.assertRaises(ValueError):
            QualityGate("x").add("nothing")

    def test_evidence_criteria(self):
        registry = StatusRegistry(self.tmp / "v.sqlite3")
        self.addCleanup(registry.close)
        good = registry.add_evidence(Evidence(kind="test", summary="ok", exit_code=0))
        bad = registry.add_evidence(Evidence(kind="test", summary="bad", exit_code=1))

        gate = QualityGate("evidence")
        gate.add("good evidence", evidence_id=good.id)
        self.assertTrue(gate.evaluate(registry).passed)

        gate = QualityGate("bad evidence")
        gate.add("bad evidence", evidence_id=bad.id)
        self.assertFalse(gate.evaluate(registry).passed)

        gate = QualityGate("missing store")
        gate.add("needs store", evidence_id=good.id)
        report = gate.evaluate()
        self.assertFalse(report.passed)
        self.assertIn("evidence store", report.results[0].reason)

    def test_render(self):
        gate = QualityGate("render")
        gate.add("ok", check=lambda: True)
        text = gate.evaluate().render()
        self.assertIn("PASS", text)
        self.assertIn("Quality gate: render", text)


class BenchmarkTests(TempDirTestCase):
    def suite(self) -> BenchmarkSuite:
        return BenchmarkSuite(
            "demo",
            [
                BenchmarkCase("pass", "say pong", expect_contains=("pong",)),
                BenchmarkCase("forbid", "say error", forbid_contains=("error",)),
                BenchmarkCase("long", "x", max_output_chars=3),
            ],
        )

    def test_suite_validation(self):
        with self.assertRaises(ValueError):
            BenchmarkSuite("dup", [BenchmarkCase("a", "p"), BenchmarkCase("a", "q")])
        with self.assertRaises(ValueError):
            BenchmarkCase("bad id!", "p")
        with self.assertRaises(ValueError):
            BenchmarkCase("ok", "  ")

    def test_run_metrics(self):
        outputs = {"pass": "PONG", "forbid": "an error happened", "long": "abcdef"}
        run = self.suite().run(lambda case: outputs[case.id], model="m", provider="p")
        self.assertEqual(run.metrics["total"], 3)
        self.assertEqual(run.metrics["passed"], 1)
        self.assertEqual(run.metrics["failed"], 2)
        self.assertEqual(run.metrics["pass_rate"], 0.3333)
        self.assertEqual(run.metrics["forbidden_hits"], 1)
        self.assertEqual(run.metrics["missing_hits"], 0)

    def test_case_insensitive_matching(self):
        suite = BenchmarkSuite("ci", [BenchmarkCase("a", "p", expect_contains=("PONG",))])
        run = suite.run(lambda case: "pong", model="m", provider="p")
        self.assertTrue(run.results[0].passed)

    def test_executor_error_fails_case(self):
        suite = BenchmarkSuite("err", [BenchmarkCase("a", "p")])
        run = suite.run(lambda case: 1 / 0, model="m", provider="p")
        self.assertFalse(run.results[0].passed)
        self.assertIn("executor error", run.results[0].failures)

    def test_save_load_and_redaction(self):
        suite = BenchmarkSuite("save", [BenchmarkCase("a", "p")])
        run = suite.run(lambda case: f"here is a key {FAKE_KEY}", model="m", provider="p")
        target = run.save(self.tmp / "run.json")
        text = target.read_text()
        self.assertNotIn(FAKE_KEY, text)
        self.assertIn("[REDACTED:api_key]", text)
        loaded = BenchmarkRun.load(target)
        self.assertEqual(loaded.suite, "save")
        self.assertEqual(loaded.model, "m")
        self.assertEqual(loaded.metrics, run.metrics)

    def test_compare(self):
        def make(suite_name, statuses, model="m"):
            results = [
                CaseResult(case_id=case_id, output="", passed=passed, failures=[], latency_ms=1)
                for case_id, passed in statuses.items()
            ]
            return BenchmarkRun(
                suite=suite_name,
                model=model,
                provider="p",
                environment={"platform": "x"},
                results=results,
                metrics={"pass_rate": sum(statuses.values()) / len(statuses)},
            )

        baseline = make("s", {"a": False, "b": True, "c": True})
        candidate = make("s", {"a": True, "b": False, "c": True}, model="other")
        comparison = compare_runs(baseline, candidate)
        self.assertEqual(comparison["fixed"], ["a"])
        self.assertEqual(comparison["regressed"], ["b"])
        self.assertEqual(comparison["unchanged"], ["c"])
        self.assertTrue(any("models differ" in warning for warning in comparison["warnings"]))

        with self.assertRaises(ValueError):
            compare_runs(baseline, make("other", {"a": True, "b": True, "c": True}))
        with self.assertRaises(ValueError):
            compare_runs(baseline, make("s", {"a": True}))

    def test_environment_fingerprint(self):
        data = environment_fingerprint({"workspace": "/x"})
        self.assertIn("platform", data)
        self.assertIn("python", data)
        self.assertEqual(data["workspace"], "/x")


if __name__ == "__main__":
    unittest.main()
