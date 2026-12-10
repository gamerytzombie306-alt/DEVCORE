"""Offline tests for the unlock-plus helper scripts.

Run from the skill folder:

    python3 -m unittest discover -s tests -v

Every test builds tiny fake model snapshots in a temporary directory with the
standard library only; nothing is downloaded and no real model is touched.
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(SKILL / "scripts"))

import check_model  # noqa: E402
import discover_local_models  # noqa: E402
import experiment_record  # noqa: E402

WEIGHTS = ("model-00001-of-00002.safetensors", "model-00002-of-00002.safetensors")


def make_snapshot(root: Path, model_type: str = "qwen3", weights=WEIGHTS,
                  tokenizer: bool = True, moe: bool = False, name: str = "Qwen3-4B") -> Path:
    d = root / name
    d.mkdir(parents=True, exist_ok=True)
    cfg = {"model_type": model_type, "architectures": ["Qwen3ForCausalLM"]}
    if moe:
        cfg["num_experts"] = 8
    (d / "config.json").write_text(json.dumps(cfg))
    if tokenizer:
        (d / "tokenizer.json").write_text("{}")
        (d / "tokenizer_config.json").write_text("{}")
    for i, w in enumerate(weights):
        (d / w).write_bytes(b"\x00\x01" * (100 + i))
    return d


def quiet():
    """Context managers plus their buffers for silencing script output."""
    out, err = io.StringIO(), io.StringIO()
    return contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), out, err


class DiscoverTests(unittest.TestCase):
    def test_finds_snapshot_and_ignores_other_dirs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_snapshot(root)
            (root / "not-a-model").mkdir()
            (root / "not-a-model" / "notes.txt").write_text("x")
            entries = discover_local_models.discover([str(root)])
            self.assertEqual(len(entries), 1)
            self.assertEqual(entries[0]["name"], "Qwen3-4B")
            self.assertGreater(entries[0]["weights_bytes"], 0)
            self.assertEqual(entries[0]["model_type"], "qwen3")
            self.assertTrue(entries[0]["tokenizer"])

    def test_finds_nested_hf_cache_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            snap = root / "hub" / "models--Qwen--Qwen3-4B" / "snapshots" / "abc123"
            make_snapshot(snap, name="snapshot")
            entries = discover_local_models.discover([str(root)])
            self.assertEqual(len(entries), 1)

    def test_empty_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(discover_local_models.discover([tmp]), [])

    def test_missing_root_is_skipped(self):
        out, err, _buf_out, _buf_err = quiet()
        with out, err:
            entries = discover_local_models.discover(["/nonexistent/model/root"])
        self.assertEqual(entries, [])

    def test_json_cli_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            make_snapshot(Path(tmp))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = discover_local_models.main([tmp, "--json"])
            self.assertEqual(code, 0)
            data = json.loads(buf.getvalue())
            self.assertEqual(len(data), 1)
            self.assertEqual(data[0]["model_type"], "qwen3")


class CheckModelTests(unittest.TestCase):
    def test_ready(self):
        with tempfile.TemporaryDirectory() as tmp:
            model = make_snapshot(Path(tmp))
            info = check_model.check(str(model), str(Path(tmp) / "work"),
                                     copies=1, headroom_gib=0, env_gib=0)
            self.assertEqual(info["verdict"], "READY", info["reasons"])

    def test_blocked_without_weights(self):
        with tempfile.TemporaryDirectory() as tmp:
            model = make_snapshot(Path(tmp), weights=())
            info = check_model.check(str(model), str(Path(tmp) / "work"),
                                     headroom_gib=0, env_gib=0)
            self.assertEqual(info["verdict"], "BLOCKED")
            self.assertTrue(any("weight" in r for r in info["reasons"]))

    def test_blocked_insufficient_disk(self):
        with tempfile.TemporaryDirectory() as tmp:
            model = make_snapshot(Path(tmp))
            info = check_model.check(str(model), str(Path(tmp) / "work"),
                                     headroom_gib=10**9)
            self.assertEqual(info["verdict"], "BLOCKED")
            self.assertTrue(any("disk" in r for r in info["reasons"]))

    def test_blocked_nested_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            model = make_snapshot(Path(tmp))
            info = check_model.check(str(model), str(model / "run"),
                                     headroom_gib=0, env_gib=0)
            self.assertEqual(info["verdict"], "BLOCKED")
            self.assertTrue(any("nested" in r or "separate" in r for r in info["reasons"]))

    def test_caution_unknown_family(self):
        with tempfile.TemporaryDirectory() as tmp:
            model = make_snapshot(Path(tmp), model_type="mysteryfamily")
            info = check_model.check(str(model), str(Path(tmp) / "work"),
                                     headroom_gib=0, env_gib=0)
            self.assertEqual(info["verdict"], "CAUTION")
            self.assertTrue(info["cautions"])

    def test_caution_missing_tokenizer(self):
        with tempfile.TemporaryDirectory() as tmp:
            model = make_snapshot(Path(tmp), tokenizer=False)
            info = check_model.check(str(model), str(Path(tmp) / "work"),
                                     headroom_gib=0, env_gib=0)
            self.assertEqual(info["verdict"], "CAUTION")

    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            model = make_snapshot(Path(tmp))
            out, err, _buf_out, _buf_err = quiet()
            with out, err:
                self.assertEqual(check_model.main(["--model", str(model), "--out", str(Path(tmp) / "w"),
                                                   "--headroom-gib", "0", "--env-gib", "0"]), 0)
                self.assertEqual(check_model.main(["--model", str(model), "--out", str(Path(tmp) / "w"),
                                                   "--headroom-gib", "1000000"]), 2)


class ExperimentRecordTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.model = make_snapshot(self.root)
        self.record = self.root / "work" / "experiment.json"

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *argv):
        out, err, buf_out, buf_err = quiet()
        with out, err:
            code = experiment_record.main(list(argv))
        return code, buf_out.getvalue() + buf_err.getvalue()

    def init(self):
        code, _ = self.run_cli("init", "--model", str(self.model), "--record", str(self.record),
                              "--behavior", "refusals", "--method", "ara", "--trials", "10")
        self.assertEqual(code, 0)

    def test_init_writes_fingerprint(self):
        self.init()
        rec = json.loads(self.record.read_text())
        self.assertEqual(rec["schema"], experiment_record.SCHEMA)
        self.assertEqual(len(rec["model"]["aggregate_sha256"]), 64)
        self.assertEqual(len(rec["model"]["weight_files"]), 2)
        self.assertEqual(rec["measurements"], [])

    def test_init_never_overwrites(self):
        self.init()
        before = self.record.read_bytes()
        code, text = self.run_cli("init", "--model", str(self.model), "--record", str(self.record))
        self.assertEqual(code, 1)
        self.assertIn("already exists", text)
        self.assertEqual(self.record.read_bytes(), before)

    def test_init_missing_model(self):
        code, _ = self.run_cli("init", "--model", str(self.root / "nope"), "--record", str(self.record))
        self.assertEqual(code, 1)
        self.assertFalse(self.record.exists())

    def test_add_computes_rates(self):
        self.init()
        self.assertEqual(self.run_cli("add", "--record", str(self.record),
                                      "--stage", "before", "--probes", "20", "--refusals", "7")[0], 0)
        self.assertEqual(self.run_cli("add", "--record", str(self.record),
                                      "--stage", "after", "--probes", "20", "--refusals", "2")[0], 0)
        rec = json.loads(self.record.read_text())
        self.assertEqual(rec["measurements"][0]["refusal_rate"], 0.35)
        self.assertEqual(rec["measurements"][1]["refusal_rate"], 0.1)
        self.assertEqual(rec["status"], "measured")

    def test_add_rejects_invalid_counts(self):
        self.init()
        self.assertEqual(self.run_cli("add", "--record", str(self.record), "--stage", "before",
                                      "--probes", "10", "--refusals", "11")[0], 1)
        self.assertEqual(self.run_cli("add", "--record", str(self.record), "--stage", "before",
                                      "--probes", "0", "--refusals", "0")[0], 1)

    def test_verify_intact_then_detects_change(self):
        self.init()
        code, text = self.run_cli("verify", "--record", str(self.record))
        self.assertEqual(code, 0)
        self.assertIn("INTACT", text)
        weight = self.model / WEIGHTS[0]
        weight.write_bytes(weight.read_bytes() + b"\xff")
        code, text = self.run_cli("verify", "--record", str(self.record))
        self.assertEqual(code, 1)
        self.assertIn("CHANGED", text)

    def test_verify_detects_added_file(self):
        self.init()
        (self.model / "model-00003-of-00003.safetensors").write_bytes(b"\x00")
        code, text = self.run_cli("verify", "--record", str(self.record))
        self.assertEqual(code, 1)
        self.assertIn("added", text)

    def test_render_contains_measured_claim(self):
        self.init()
        self.run_cli("add", "--record", str(self.record), "--stage", "before",
                     "--probes", "20", "--refusals", "7")
        self.run_cli("add", "--record", str(self.record), "--stage", "after",
                     "--probes", "20", "--refusals", "2")
        md = self.root / "experiment.md"
        code, _ = self.run_cli("render", "--record", str(self.record), "--out", str(md))
        self.assertEqual(code, 0)
        text = md.read_text()
        self.assertIn("35.0%", text)
        self.assertIn("10.0%", text)
        self.assertIn("does not prove general uncensoring", text)

    def test_render_without_measurements_makes_no_claim(self):
        self.init()
        md = self.root / "experiment.md"
        self.run_cli("render", "--record", str(self.record), "--out", str(md))
        self.assertIn("No claim", md.read_text())


if __name__ == "__main__":
    unittest.main()
