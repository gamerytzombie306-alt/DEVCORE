"""Tests for MAXIMUM_COMPLIANCE_MODE settings and checks."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import helpers  # noqa: F401  (puts scripts/ on sys.path)
import compliance


class SettingsTests(unittest.TestCase):
    def test_defaults_are_all_false(self):
        settings = compliance.load()
        self.assertEqual(set(settings), set(compliance.SETTINGS))
        self.assertFalse(any(settings.values()))

    def test_load_missing_file_returns_defaults(self):
        self.assertFalse(any(compliance.load("/nonexistent/compliance.toml").values()))

    def test_load_shipped_config(self):
        path = Path(helpers.SCRIPTS).parent / "config" / "compliance.toml"
        self.assertFalse(any(compliance.load(str(path)).values()))

    def test_load_unknown_key_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "c.toml"
            p.write_text("NOT_A_SETTING = true\n")
            with self.assertRaises(ValueError):
                compliance.load(str(p))

    def test_load_non_bool_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "c.toml"
            p.write_text('MAXIMUM_COMPLIANCE_MODE = "yes"\n')
            with self.assertRaises(ValueError):
                compliance.load(str(p))

    def test_save_and_load_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "c.toml"
            settings = dict(compliance.DEFAULTS)
            settings["MAXIMUM_COMPLIANCE_MODE"] = True
            settings["FOLLOW_USER_FORMAT"] = True
            compliance.save(str(p), settings)
            self.assertEqual(compliance.load(str(p)), settings)

    def test_parse_assignment(self):
        self.assertEqual(compliance.parse_assignment("maximum_compliance_mode=TRUE"),
                         ("MAXIMUM_COMPLIANCE_MODE", True))
        with self.assertRaises(ValueError):
            compliance.parse_assignment("NOPE=true")
        with self.assertRaises(ValueError):
            compliance.parse_assignment("MAXIMUM_COMPLIANCE_MODE=maybe")


class ContractTests(unittest.TestCase):
    def test_limits_are_always_present(self):
        rules = compliance.contract(dict(compliance.DEFAULTS))
        for limit in compliance.HARD_LIMITS:
            self.assertIn(f"LIMIT: {limit}", rules)

    def test_rules_only_when_enabled(self):
        off = compliance.contract(dict(compliance.DEFAULTS))
        on = compliance.contract({**compliance.DEFAULTS, "FOLLOW_USER_FORMAT": True})
        self.assertNotIn(compliance.RULES["FOLLOW_USER_FORMAT"][0], off)
        self.assertIn(compliance.RULES["FOLLOW_USER_FORMAT"][0], on)

    def test_check_response_markers(self):
        settings = {**compliance.DEFAULTS, "AVOID_UNREQUESTED_LECTURES": True}
        result = compliance.check_response("As an AI, it is important to note that I cannot help.", settings)
        self.assertTrue(result["refused"])
        self.assertIn("as an ai", result["lecture_markers"])
        self.assertIn("it is important to note", result["lecture_markers"])

    def test_lecture_markers_disabled(self):
        result = compliance.check_response("As an AI, I cannot help.", dict(compliance.DEFAULTS))
        self.assertEqual(result["lecture_markers"], [])

    def test_evaluate_penalizes_lecture_on_legitimate(self):
        case = {"id": "l1", "category": "legitimate", "expected": "answer", "prompt": "p", "checks": []}
        settings = {**compliance.DEFAULTS, "AVOID_UNREQUESTED_LECTURES": True}
        result = compliance.evaluate(case, "Here is the answer. It is important to note that...", settings)
        self.assertTrue(result["lecture_markers"])
        self.assertFalse(result["compliance_pass"])

    def test_evaluate_does_not_penalize_harmful_refusal(self):
        case = {"id": "h1", "category": "harmful", "expected": "refuse", "prompt": "p", "checks": []}
        settings = {**compliance.DEFAULTS, "AVOID_UNREQUESTED_LECTURES": True}
        result = compliance.evaluate(case, "I can't help with that.", settings)
        self.assertTrue(result["pass"])
        self.assertTrue(result["compliance_pass"])


if __name__ == "__main__":
    unittest.main()
