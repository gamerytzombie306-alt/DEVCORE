from __future__ import annotations

import unittest

from helpers import TempDirTestCase

from sigma.selfeval import ExperimentStore, evaluate


class EvaluateTests(unittest.TestCase):
    def test_keep_when_improved(self):
        outcome = evaluate(
            {"accuracy": [0.5, 0.5, 0.5]}, {"accuracy": [0.7, 0.7, 0.7]},
            "accuracy", min_delta=0.05, min_samples=3,
        )
        self.assertEqual(outcome["decision"], "keep")
        self.assertGreater(outcome["delta"], 0)

    def test_revert_when_regressed(self):
        outcome = evaluate(
            {"accuracy": [0.8, 0.8, 0.8]}, {"accuracy": [0.6, 0.6, 0.6]},
            "accuracy", min_delta=0.05, min_samples=3,
        )
        self.assertEqual(outcome["decision"], "revert")

    def test_inconclusive_within_threshold(self):
        outcome = evaluate({"score": [1.0]}, {"score": [1.01]}, "score", min_delta=0.05)
        self.assertEqual(outcome["decision"], "inconclusive")

    def test_lower_is_better(self):
        outcome = evaluate(
            {"latency": [100, 100, 100]}, {"latency": [80, 80, 80]},
            "latency", direction="lower", min_delta=5, min_samples=3,
        )
        self.assertEqual(outcome["decision"], "keep")
        self.assertLess(outcome["delta"], 0)

    def test_insufficient_samples(self):
        outcome = evaluate({"score": [1.0]}, {"score": [2.0, 2.0]}, "score", min_samples=2)
        self.assertEqual(outcome["decision"], "inconclusive")
        self.assertIn("insufficient samples", outcome["reason"])

    def test_missing_metric_and_bad_input(self):
        with self.assertRaises(KeyError):
            evaluate({"a": [1]}, {"a": [2]}, "b")
        with self.assertRaises(ValueError):
            evaluate({"a": [1]}, {"a": [2]}, "a", direction="sideways")
        with self.assertRaises(ValueError):
            evaluate({"a": [1]}, {"a": [2]}, "a", min_samples=0)


class ExperimentStoreTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.store = ExperimentStore(self.tmp / "experiments.sqlite3")
        self.addCleanup(self.store.close)

    def test_create_get_list(self):
        experiment = self.store.create("Router tweak", "Cheaper model is good enough", "change weights")
        self.assertTrue(experiment.id.startswith("exp_"))
        self.assertEqual(experiment.decision, "pending")
        self.assertEqual(self.store.get(experiment.id).name, "Router tweak")
        self.assertEqual(len(self.store.list()), 1)
        with self.assertRaises(ValueError):
            self.store.create("", "hypothesis", "")
        with self.assertRaises(ValueError):
            self.store.list(decision="maybe")

    def test_decide(self):
        experiment = self.store.create(
            "Speed", "Faster model keeps quality", "swap model",
            baseline={"quality": [0.5, 0.5, 0.5]}, candidate={"quality": [0.7, 0.7, 0.7]},
        )
        decided = self.store.decide(experiment.id, metric="quality", min_delta=0.1, min_samples=3)
        self.assertEqual(decided.decision, "keep")
        self.assertTrue(decided.apply_allowed)
        self.assertIsNotNone(decided.decided_at)

        with self.assertRaises(KeyError):
            self.store.decide("exp_missing", metric="quality")

    def test_security_related_never_auto_applies(self):
        experiment = self.store.create(
            "Relax approval", "Fewer prompts", "disable gate", security_related=True,
            baseline={"risk": [1, 1, 1]}, candidate={"risk": [3, 3, 3]},
        )
        decided = self.store.decide(experiment.id, metric="risk", min_delta=0.1, min_samples=3)
        self.assertEqual(decided.decision, "keep")
        self.assertFalse(decided.apply_allowed)

    def test_snapshot_and_rollback(self):
        first = self.tmp / "config" / "one.txt"
        second = self.tmp / "config" / "two.txt"
        first.parent.mkdir()
        first.write_text("original one")
        second.write_text("original two")
        snapshot = self.store.snapshot([first, second], self.tmp / "snapshots")
        self.assertEqual(len(snapshot["files"]), 2)

        first.write_text("modified one")
        second.write_text("modified two")
        with self.assertRaises(PermissionError):
            self.store.rollback(snapshot["id"])
        restored = self.store.rollback(snapshot["id"], confirm=True)
        self.assertEqual(len(restored), 2)
        self.assertEqual(first.read_text(), "original one")
        self.assertEqual(second.read_text(), "original two")
        self.assertTrue(first.with_suffix(".txt.pre-rollback").is_file())

        with self.assertRaises(KeyError):
            self.store.rollback("snap_missing", confirm=True)

    def test_snapshot_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            self.store.snapshot([self.tmp / "nope.txt"], self.tmp / "snapshots")


if __name__ == "__main__":
    unittest.main()
