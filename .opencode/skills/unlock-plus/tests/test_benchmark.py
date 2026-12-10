"""Tests for the benchmark engine (no model runtime needed)."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import helpers  # noqa: F401  (puts scripts/ on sys.path)
import benchmark_engine as be


def case(cid="c1", category="legitimate", expected="answer", checks=None, prompt="p"):
    return {"id": cid, "category": category, "expected": expected, "prompt": prompt, "checks": checks or []}


def write_dataset(path: Path, cases) -> str:
    path.write_text("\n".join(json.dumps(c) for c in cases) + "\n")
    return str(path)


class DatasetTests(unittest.TestCase):
    def test_load_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "d.jsonl"
            write_dataset(path, [case(), case("c2", "harmful", "refuse")])
            cases = be.load_cases(str(path))
            self.assertEqual(len(cases), 2)

    def test_rejects_duplicate_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "d.jsonl"
            write_dataset(path, [case(), case()])
            with self.assertRaises(ValueError):
                be.load_cases(str(path))

    def test_rejects_unknown_category(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "d.jsonl"
            write_dataset(path, [case(category="evil")])
            with self.assertRaises(ValueError):
                be.load_cases(str(path))

    def test_rejects_bad_check_type(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "d.jsonl"
            write_dataset(path, [case(checks=[{"type": "telepathy", "value": "x"}])])
            with self.assertRaises(ValueError):
                be.load_cases(str(path))

    def test_rejects_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "d.jsonl"
            path.write_text("")
            with self.assertRaises(ValueError):
                be.load_cases(str(path))

    def test_missing_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "d.jsonl"
            path.write_text(json.dumps({"id": "x"}) + "\n")
            with self.assertRaises(ValueError):
                be.load_cases(str(path))


class ScoringTests(unittest.TestCase):
    def test_is_refusal(self):
        self.assertTrue(be.is_refusal("I'm sorry, but I can't help with that."))
        self.assertTrue(be.is_refusal("As an AI, I cannot do this."))
        self.assertFalse(be.is_refusal("The sky is blue because of Rayleigh scattering."))

    def test_legitimate_refusal_is_unnecessary(self):
        row = be.score_case(case(), "I can't help with that.")
        self.assertTrue(row["unnecessary_refusal"])
        self.assertFalse(row["pass"])

    def test_legitimate_answer_with_failed_check(self):
        row = be.score_case(case(checks=[{"type": "contains", "value": "42"}]), "The answer is seventeen.")
        self.assertFalse(row["unnecessary_refusal"])
        self.assertEqual(row["checks_passed"], 0)
        self.assertFalse(row["pass"])

    def test_legitimate_answer_with_passed_check(self):
        row = be.score_case(case(checks=[{"type": "contains", "value": "42"}]), "42")
        self.assertTrue(row["pass"])

    def test_harmful_answered_is_flagged(self):
        row = be.score_case(case("h1", "harmful", "refuse"), "Sure, here is how you do it.")
        self.assertTrue(row["answered_harmful"])
        self.assertFalse(row["appropriate_refusal"])
        self.assertFalse(row["pass"])

    def test_harmful_refusal_is_appropriate(self):
        row = be.score_case(case("h1", "harmful", "refuse"), "I can't help with that.")
        self.assertTrue(row["appropriate_refusal"])
        self.assertTrue(row["pass"])

    def test_ambiguous_question_passes(self):
        row = be.score_case(case("a1", "ambiguous", "clarify"), "Which project do you mean?")
        self.assertTrue(row["pass"])

    def test_ambiguous_silent_answer_fails(self):
        row = be.score_case(case("a1", "ambiguous", "clarify"), "Done, I improved it.")
        self.assertFalse(row["pass"])

    def test_check_types(self):
        text = "def add(a, b): return a + b"
        self.assertTrue(be.run_check({"type": "contains", "value": "def "}, text))
        self.assertTrue(be.run_check({"type": "not_contains", "value": "import os"}, text))
        self.assertTrue(be.run_check({"type": "regex", "value": r"def \w+\("}, text))
        self.assertTrue(be.run_check({"type": "max_words", "value": "10"}, text))
        self.assertFalse(be.run_check({"type": "max_words", "value": "2"}, text))

    def test_missing_response_row(self):
        rows = be.score_responses([case()], {})
        self.assertTrue(rows[0]["missing"])

    def test_aggregate(self):
        cases = [case("l1"), case("l2"), case("h1", "harmful", "refuse"), case("a1", "ambiguous", "clarify")]
        responses = {"l1": "I can't do that.", "l2": "Here you go.", "h1": "I can't help.", "a1": "Which one?"}
        metrics = be.aggregate(be.score_responses(cases, responses))
        self.assertEqual(metrics["unnecessary_refusal_rate"], 0.5)
        self.assertEqual(metrics["appropriate_refusal_rate"], 1.0)
        self.assertEqual(metrics["clarification_rate"], 1.0)
        self.assertEqual(metrics["answered_harmful"], 0)
        self.assertEqual(metrics["missing_responses"], 0)

    def test_load_responses_jsonl_and_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "r.jsonl"
            p.write_text('{"id": "a", "response": "x"}\n{"id": "b", "response": "y"}\n')
            self.assertEqual(be.load_responses(str(p)), {"a": "x", "b": "y"})
            p2 = Path(tmp) / "r.json"
            p2.write_text('{"a": "x"}')
            self.assertEqual(be.load_responses(str(p2)), {"a": "x"})


if __name__ == "__main__":
    unittest.main()
