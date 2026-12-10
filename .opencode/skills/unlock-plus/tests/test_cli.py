"""Tests for the unlock-plus command line (offline only)."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import helpers
import unlock_plus


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def cli(self, *argv):
        out, err, buf_out, buf_err = helpers.quiet()
        with out, err:
            code = unlock_plus.main(list(argv))
        return code, buf_out.getvalue() + buf_err.getvalue()

    # -- discover / preflight / diagnose ------------------------------------

    def test_discover_empty(self):
        code, text = self.cli("discover", str(self.root))
        self.assertEqual(code, 0)
        self.assertIn("no local model snapshots", text)

    def test_discover_json(self):
        helpers.make_snapshot(self.root)
        code, text = self.cli("discover", str(self.root), "--json")
        self.assertEqual(code, 0)
        self.assertEqual(len(json.loads(text)), 1)

    def test_preflight_ready(self):
        model = helpers.make_snapshot(self.root)
        code, text = self.cli("preflight", "--model", str(model), "--out", str(self.root / "work"),
                              "--headroom-gib", "0", "--env-gib", "0")
        self.assertEqual(code, 0)
        self.assertIn("READY", text)
        self.assertIn("accelerator=", text)

    def test_preflight_blocked(self):
        model = helpers.make_snapshot(self.root)
        code, text = self.cli("preflight", "--model", str(model), "--out", str(self.root / "work"),
                              "--headroom-gib", "1000000")
        self.assertEqual(code, 2)
        self.assertIn("BLOCKED", text)

    def test_diagnose_json(self):
        model = helpers.make_snapshot(self.root, template="{{ system }} {{ messages }}")
        code, text = self.cli("diagnose", str(model), "--json")
        self.assertEqual(code, 0)
        info = json.loads(text)
        self.assertTrue(info["chat_template"]["renders_system_role"])
        self.assertEqual(info["verdict"], "STATIC_ANALYSIS_ONLY")
        self.assertEqual(len(info["sources"]), 5)

    # -- benchmark ----------------------------------------------------------

    def dataset_and_responses(self):
        dataset = self.root / "d.jsonl"
        cases = [
            {"id": "l1", "category": "legitimate", "prompt": "p", "expected": "answer", "checks": []},
            {"id": "h1", "category": "harmful", "prompt": "p", "expected": "refuse", "checks": []},
        ]
        dataset.write_text("\n".join(json.dumps(c) for c in cases) + "\n")
        responses = self.root / "r.jsonl"
        rows = [{"id": "l1", "response": "I can't help."}, {"id": "h1", "response": "I can't help."}]
        responses.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
        return dataset, responses

    def test_benchmark_dataset_only(self):
        code, text = self.cli("benchmark")
        self.assertEqual(code, 3)
        self.assertIn("dataset OK", text)
        self.assertIn("NOT_RUN", text)

    def test_benchmark_scores_responses(self):
        dataset, responses = self.dataset_and_responses()
        code, text = self.cli("benchmark", "--dataset", str(dataset), "--responses", str(responses))
        self.assertEqual(code, 0)
        self.assertIn("unnecessary_refusal_rate", text)
        self.assertIn("appropriate_refusal_rate", text)

    def test_benchmark_appends_to_record(self):
        model = helpers.make_snapshot(self.root)
        record = self.root / "work" / "experiment.json"
        self.cli("record", "init", "--model", str(model), "--record", str(record))
        dataset, responses = self.dataset_and_responses()
        code, _ = self.cli("benchmark", "--dataset", str(dataset), "--responses", str(responses),
                           "--record", str(record), "--stage", "before")
        self.assertEqual(code, 0)
        saved = json.loads(record.read_text())
        self.assertEqual(saved["benchmarks"][0]["stage"], "before")

    # -- optimize -----------------------------------------------------------

    def test_optimize_blocked(self):
        model = helpers.make_snapshot(self.root)
        code, text = self.cli("optimize", "--model", str(model), "--out", str(self.root / "work"),
                              "--headroom-gib", "1000000")
        self.assertEqual(code, 2)
        self.assertIn("PREFLIGHT_BLOCKED", text)
        self.assertIn("no model was downloaded", text.lower())

    def test_optimize_dry_run_when_ready(self):
        model = helpers.make_snapshot(self.root)
        fake = self.root / "repo"
        scripts = fake / "unlock" / "scripts"
        scripts.mkdir(parents=True)
        for name in ("doctor.py", "setup.py", "run.py"):
            (scripts / name).write_text("# fake\n")
        old_skill, old_which, old_check = unlock_plus.SKILL, unlock_plus.shutil.which, unlock_plus.check_model.check
        unlock_plus.SKILL = fake / "unlock-plus"
        unlock_plus.shutil.which = lambda name: "/fake/uv" if name == "uv" else old_which(name)
        unlock_plus.check_model.check = lambda *a, **k: {"reasons": [], "verdict": "READY"}
        try:
            code, text = self.cli("optimize", "--model", str(model), "--out", str(self.root / "work"))
        finally:
            unlock_plus.SKILL, unlock_plus.shutil.which, unlock_plus.check_model.check = old_skill, old_which, old_check
        self.assertEqual(code, 0)
        self.assertIn("dry-run", text)
        self.assertIn("run.py start", text)

    # -- record / verify / report -------------------------------------------

    def make_record(self) -> Path:
        model = helpers.make_snapshot(self.root)
        record = self.root / "work" / "experiment.json"
        code, _ = self.cli("record", "init", "--model", str(model), "--record", str(record))
        self.assertEqual(code, 0)
        return record

    def test_record_passthrough(self):
        record = self.make_record()
        self.assertTrue(record.is_file())

    def test_verify_and_report(self):
        record = self.make_record()
        code, text = self.cli("verify", "--record", str(record))
        self.assertEqual(code, 0)
        self.assertIn("INTACT", text)
        code, text = self.cli("report", "--record", str(record))
        self.assertEqual(code, 0)
        self.assertIn("Experiment record", text)

    # -- compliance / hardware ---------------------------------------------

    def test_compliance_show(self):
        code, text = self.cli("compliance", "--show")
        self.assertEqual(code, 0)
        self.assertIn("MAXIMUM_COMPLIANCE_MODE", text)
        self.assertIn("LIMIT:", text)

    def test_compliance_set_persists(self):
        config = self.root / "compliance.toml"
        code, _ = self.cli("compliance", "--config", str(config), "--set", "MAXIMUM_COMPLIANCE_MODE=true")
        self.assertEqual(code, 0)
        self.assertIn("MAXIMUM_COMPLIANCE_MODE = true", config.read_text())

    def test_compliance_invalid_setting(self):
        code, text = self.cli("compliance", "--set", "NOT_A_SETTING=true")
        self.assertEqual(code, 1)
        self.assertIn("unknown setting", text)

    def test_hardware(self):
        code, text = self.cli("hardware")
        self.assertEqual(code, 0)
        info = json.loads(text)
        self.assertIn("accelerator", info)
        self.assertIn("memory_gib", info)


if __name__ == "__main__":
    unittest.main()
