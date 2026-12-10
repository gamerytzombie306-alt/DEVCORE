from __future__ import annotations

import json
import os
import unittest
from unittest import mock

from helpers import PROJECT_ROOT, TempDirTestCase, run_cli, write_skill


class CliTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.home = self.tmp / "home"
        self.ws = self.tmp / "ws"
        self.ws.mkdir()
        # Isolate from any SIGMA_* variables of the surrounding session: the
        # environment overrides the config file by design.
        patcher = mock.patch.dict(
            os.environ,
            {"SIGMA_HOME": str(self.home), "SIGMA_WORKSPACE": str(self.ws)},
            clear=False,
        )
        patcher.start()
        self.addCleanup(patcher.stop)
        self.config = self.tmp / "sigma.toml"
        self.config.write_text(
            f"""
[core]
home = "{self.home}"
workspace = "{self.ws}"
max_workers = 2

[routing]
default_model = "qwen2.5:0.5b"

[providers.ollama]
kind = "openai_compatible"
base_url = "http://127.0.0.1:11434/v1"
timeout_s = 5

[providers.mock]
kind = "mock"
""",
            encoding="utf-8",
        )

    def cli(self, *args: str):
        return run_cli(["--config", str(self.config), *args])

    def seed_models(self) -> None:
        code, out, err = self.cli("models", "seed", "--file", str(PROJECT_ROOT / "config" / "models.example.json"))
        self.assertEqual(code, 0, err)

    # -- core ---------------------------------------------------------------
    def test_init_writes_example_config(self):
        target = self.tmp / "generated.toml"
        code, out, err = self.cli("init", "--output", str(target))
        self.assertEqual(code, 0, err)
        self.assertTrue(target.is_file())
        self.assertIn("[providers.ollama]", target.read_text())

    def test_audit_json(self):
        code, out, err = self.cli("audit", "--json")
        self.assertEqual(code, 0, err)
        audit = json.loads(out)
        self.assertEqual(audit["format"], "sigma-environment-audit-v1")
        names = {item["name"] for item in audit["items"]}
        self.assertIn("platform", names)
        self.assertIn("env:credentials", names)
        self.assertIn("summary", audit)

    def test_config_show(self):
        code, out, err = self.cli("config", "show")
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        self.assertEqual(data["providers"]["mock"]["kind"], "mock")

    def test_missing_config_file(self):
        code, out, err = run_cli(["--config", str(self.tmp / "missing.toml"), "config", "show"])
        self.assertEqual(code, 2)
        self.assertIn("configuration error", err)

    # -- models -------------------------------------------------------------
    def test_models_seed_list_show_route(self):
        self.seed_models()
        code, out, err = self.cli("models", "list", "--json")
        self.assertEqual(code, 0, err)
        self.assertEqual(len(json.loads(out)), 2)

        code, out, err = self.cli("models", "show", "qwen2.5:0.5b")
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(out)["provider"], "ollama")

        code, out, err = self.cli("models", "route", "Build a tool that reads files", "--json")
        self.assertEqual(code, 0, err)
        explanation = json.loads(out)
        self.assertEqual(explanation["selected"], "qwen2.5:0.5b")

        code, out, err = self.cli("models", "show", "missing")
        self.assertEqual(code, 1)

    # -- plan / run ---------------------------------------------------------
    def test_plan_and_resume_mock_run(self):
        self.seed_models()
        code, out, err = self.cli("plan", "Build a small parser", "--executor", "mock", "--json")
        self.assertEqual(code, 0, err)
        planned = json.loads(out)
        root_id = planned["root"]["id"]

        code, out, err = self.cli("run", "--resume", root_id, "--executor", "mock", "--json")
        self.assertEqual(code, 0, err + out)
        report = json.loads(out)
        self.assertEqual(report["verdict"], "complete")
        self.assertEqual(report["issues"], [])

    def test_direct_mock_run(self):
        self.seed_models()
        code, out, err = self.cli("run", "Document the memory module", "--executor", "mock", "--json")
        self.assertEqual(code, 0, err)
        report = json.loads(out)
        self.assertEqual(report["verdict"], "complete")
        self.assertTrue((self.home / "reports" / f"{report['root_id']}.json").is_file())

    def test_run_without_objective(self):
        code, out, err = self.cli("run", "--executor", "mock")
        self.assertEqual(code, 2)

    # -- tasks --------------------------------------------------------------
    def test_task_commands(self):
        code, out, err = self.cli("task", "create", "--title", "Inspect logs", "--role", "debugger")
        self.assertEqual(code, 0, err)
        task = json.loads(out)
        code, out, err = self.cli("task", "list", "--json")
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(out)["stats"]["total"], 1)
        code, out, err = self.cli("task", "show", task["id"])
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(out)["id"], task["id"])
        code, out, err = self.cli("task", "stats")
        self.assertEqual(code, 0, err)

    # -- skills -------------------------------------------------------------
    def test_skills_discover_audit_install(self):
        skills_root = self.tmp / "skills"
        write_skill(skills_root, "demo-skill")
        code, out, err = self.cli("skills", "discover", str(skills_root))
        self.assertEqual(code, 0, err)
        self.assertIn("demo-skill", out)

        code, out, err = self.cli("skills", "audit", str(skills_root))
        self.assertEqual(code, 0, err)
        self.assertIn("approved", out)

        managed = self.tmp / "managed"
        code, out, err = self.cli("skills", "install", str(skills_root / "demo-skill"), "--dest", str(managed))
        self.assertEqual(code, 0, err)
        self.assertTrue((managed / "demo-skill" / "SKILL.md").is_file())

        code, out, err = self.cli("skills", "list", "--json")
        self.assertEqual(code, 0, err)
        self.assertEqual(len(json.loads(out)), 1)

        code, out, err = self.cli("skills", "status", "demo-skill", "disabled")
        self.assertEqual(code, 0, err)

    # -- memory -------------------------------------------------------------
    def test_memory_commands(self):
        code, out, err = self.cli(
            "memory", "put", "--layer", "project", "--key", "movement",
            "--content", "Server authoritative movement prevents speed exploits.",
        )
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(out)["layer"], "project")

        code, out, err = self.cli("memory", "get", "--layer", "project", "--key", "movement")
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(out)["version"], 1)

        code, out, err = self.cli("memory", "search", "authoritative")
        self.assertEqual(code, 0, err)
        self.assertIn("movement", out)

        code, out, err = self.cli("memory", "put", "--layer", "project", "--key", "leak", "--content", "sk-" + "a" * 24)
        self.assertEqual(code, 1)
        self.assertIn("refused", err)

    # -- benchmarks ---------------------------------------------------------
    def test_bench_run_and_compare(self):
        suite = self.tmp / "suite.json"
        suite.write_text(json.dumps({
            "name": "cli-smoke",
            "cases": [{"id": "echo", "prompt": "say hi", "expect_contains": ["mock"], "forbid_contains": ["error"]}],
        }))
        first = self.tmp / "run1.json"
        second = self.tmp / "run2.json"
        for target in (first, second):
            code, out, err = self.cli("bench", "run", "--suite", str(suite), "--executor", "mock", "--out", str(target))
            self.assertEqual(code, 0, err)
            self.assertTrue(target.is_file())
        code, out, err = self.cli("bench", "compare", str(first), str(second))
        self.assertEqual(code, 0, err)
        self.assertIn("pass rate", out)

    # -- self-evaluation ----------------------------------------------------
    def test_selfeval_flow(self):
        code, out, err = self.cli(
            "selfeval", "create", "--name", "router", "--hypothesis", "cheaper is enough",
            "--baseline", '{"quality": [0.5, 0.5, 0.5]}',
            "--candidate", '{"quality": [0.7, 0.7, 0.7]}',
        )
        self.assertEqual(code, 0, err)
        experiment = json.loads(out)
        code, out, err = self.cli(
            "selfeval", "decide", experiment["id"], "--metric", "quality",
            "--min-delta", "0.1", "--min-samples", "3",
        )
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(out)["decision"], "keep")
        code, out, err = self.cli("selfeval", "list")
        self.assertEqual(code, 0, err)
        self.assertIn("router", out)

    # -- verification -------------------------------------------------------
    def test_verify_commands(self):
        code, out, err = self.cli("verify", "set", "--capability", "demo", "--name", "Demo", "--status", "designed")
        self.assertEqual(code, 0, err)
        code, out, err = self.cli("verify", "set", "--capability", "demo", "--status", "blocked")
        self.assertEqual(code, 1)
        self.assertIn("refused", err)
        code, out, err = self.cli("verify", "report", "--json")
        self.assertEqual(code, 0, err)
        report = json.loads(out)
        self.assertEqual(report["total"], 1)
        self.assertEqual(report["capabilities"][0]["status"], "designed")


if __name__ == "__main__":
    unittest.main()
