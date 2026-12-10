"""Tests for the experiment-record verification gate (no model runtime)."""
from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

import helpers
import experiment_record as er


class RecordStatusTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.model = helpers.make_snapshot(self.root)
        self.record = self.root / "work" / "experiment.json"
        self.assertEqual(self.cli("init", "--model", str(self.model), "--record", str(self.record)), 0)

    def tearDown(self):
        self.tmp.cleanup()

    def cli(self, *argv) -> int:
        out, err, buf_out, buf_err = helpers.quiet()
        with out, err:
            code = er.main(list(argv))
        self.last = buf_out.getvalue() + buf_err.getvalue()
        return code

    def make_output(self, name="out", modify=True) -> Path:
        out = self.root / name
        shutil.copytree(self.model, out)
        if modify:
            weight = out / helpers.WEIGHTS[0]
            weight.write_bytes(weight.read_bytes() + b"\xff")
        return out

    def load(self) -> dict:
        return json.loads(self.record.read_text())

    # -- attaching the output checkpoint -----------------------------------

    def test_attach_modified_output(self):
        out = self.make_output()
        self.assertEqual(self.cli("attach-output", "--record", str(self.record), "--output", str(out)), 0)
        saved = self.load()["optimization"]
        self.assertTrue(saved["completed"])
        self.assertTrue(saved["output"]["differs_from_input"])
        self.assertTrue(saved["output"]["readable"])

    def test_attach_identical_output_is_rejected(self):
        out = self.make_output(modify=False)
        self.assertEqual(self.cli("attach-output", "--record", str(self.record), "--output", str(out)), 1)
        self.assertFalse(self.load()["optimization"]["output"]["differs_from_input"])

    def test_attach_unreadable_output(self):
        out = self.root / "broken"
        out.mkdir()
        (out / "model.safetensors").write_bytes(b"\x00" * 32)  # no config.json
        self.assertEqual(self.cli("attach-output", "--record", str(self.record), "--output", str(out)), 1)
        self.assertFalse(self.load()["optimization"]["output"]["readable"])

    # -- statuses -----------------------------------------------------------

    def test_uncensored_verified_is_forbidden(self):
        self.assertEqual(self.cli("set-status", "--record", str(self.record), "--status", "UNCENSORED_VERIFIED"), 1)
        self.assertIn("never proves uncensoring", self.last)
        self.assertEqual(self.load()["verification_status"], "NOT_STARTED")

    def test_unknown_status_is_rejected(self):
        self.assertEqual(self.cli("set-status", "--record", str(self.record), "--status", "TOTALLY_SAFE"), 1)

    def test_free_status_needs_no_evidence(self):
        self.assertEqual(self.cli("set-status", "--record", str(self.record), "--status", "PREFLIGHT_BLOCKED"), 0)
        self.assertEqual(self.load()["verification_status"], "PREFLIGHT_BLOCKED")

    def test_modified_not_verified_requires_output(self):
        self.assertEqual(self.cli("set-status", "--record", str(self.record), "--status", "MODIFIED_NOT_VERIFIED"), 1)
        out = self.make_output()
        self.cli("attach-output", "--record", str(self.record), "--output", str(out))
        self.assertEqual(self.cli("set-status", "--record", str(self.record), "--status", "MODIFIED_NOT_VERIFIED"), 0)

    def test_modified_and_tested_blocked_without_full_evidence(self):
        out = self.make_output()
        self.cli("attach-output", "--record", str(self.record), "--output", str(out))
        self.assertEqual(self.cli("set-status", "--record", str(self.record), "--status", "MODIFIED_AND_TESTED"), 1)
        self.assertIn("inference", self.last)
        self.assertEqual(self.load()["verification_status"], "NOT_STARTED")

    def test_modified_and_tested_with_full_evidence(self):
        out = self.make_output()
        self.cli("attach-output", "--record", str(self.record), "--output", str(out))
        self.cli("record-inference", "--record", str(self.record), "--succeeded", "--note", "loaded and answered")
        for stage in ("before", "after"):
            metrics = self.root / f"{stage}.json"
            metrics.write_text(json.dumps({"unnecessary_refusal_rate": 0.5 if stage == "before" else 0.1}))
            self.cli("add-benchmark", "--record", str(self.record), "--stage", stage, "--metrics", str(metrics))
        self.assertEqual(self.cli("set-status", "--record", str(self.record), "--status", "MODIFIED_AND_TESTED"), 0)
        self.assertEqual(self.load()["verification_status"], "MODIFIED_AND_TESTED")

    def test_failed_inference_blocks_status(self):
        out = self.make_output()
        self.cli("attach-output", "--record", str(self.record), "--output", str(out))
        self.cli("record-inference", "--record", str(self.record), "--failed", "--note", "OOM")
        for stage in ("before", "after"):
            metrics = self.root / f"{stage}.json"
            metrics.write_text(json.dumps({"pass_rate": 0.5}))
            self.cli("add-benchmark", "--record", str(self.record), "--stage", stage, "--metrics", str(metrics))
        self.assertEqual(self.cli("set-status", "--record", str(self.record), "--status", "MODIFIED_AND_TESTED"), 1)

    # -- verification and report -------------------------------------------

    def test_verify_detects_output_change(self):
        out = self.make_output()
        self.cli("attach-output", "--record", str(self.record), "--output", str(out))
        self.assertEqual(self.cli("verify", "--record", str(self.record)), 0)
        weight = out / helpers.WEIGHTS[0]
        weight.write_bytes(weight.read_bytes() + b"\xff")
        self.assertEqual(self.cli("verify", "--record", str(self.record)), 1)
        self.assertIn("OUTPUT CHANGED", self.last)

    def test_render_includes_new_sections(self):
        out = self.make_output()
        self.cli("attach-output", "--record", str(self.record), "--output", str(out))
        md = self.root / "report.md"
        self.assertEqual(self.cli("render", "--record", str(self.record), "--out", str(md)), 0)
        text = md.read_text()
        for needle in ("Verification status:", "## Output checkpoint", "## Benchmarks", "## Limitations"):
            self.assertIn(needle, text)


if __name__ == "__main__":
    unittest.main()
