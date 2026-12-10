from __future__ import annotations

import unittest
from pathlib import Path

from helpers import TempDirTestCase

from sigma.config import ConfigError, load_config, render_example_config


class DefaultConfigTests(TempDirTestCase):
    def test_defaults(self):
        config = load_config(env={})
        self.assertIn("ollama", config.providers)
        self.assertIn("mock", config.providers)
        self.assertEqual(config.providers["ollama"].base_url, "http://127.0.0.1:11434/v1")
        self.assertEqual(config.approval_risks, ("high", "critical"))
        self.assertIsNone(config.default_model)

    def test_db_path(self):
        config = load_config(env={"SIGMA_HOME": str(self.tmp / "home")})
        self.assertEqual(config.db_path("tasks"), self.tmp / "home" / "data" / "tasks.sqlite3")
        with self.assertRaises(ConfigError):
            config.db_path("../evil")


class FileConfigTests(TempDirTestCase):
    def _write(self, text: str) -> Path:
        path = self.tmp / "sigma.toml"
        path.write_text(text)
        return path

    def test_toml_loading(self):
        path = self._write(
            f"""
[core]
workspace = "{self.tmp / 'ws'}"
home = "{self.tmp / 'home'}"
daily_token_budget = 1234
max_workers = 3
require_approval = ["critical"]

[routing]
default_model = "qwen2.5:0.5b"

[providers.custom]
kind = "openai_compatible"
base_url = "http://127.0.0.1:1234/v1"
api_key_env = "CUSTOM_API_KEY"
"""
        )
        config = load_config(path, env={})
        self.assertEqual(config.workspace, self.tmp / "ws")
        self.assertEqual(config.home, self.tmp / "home")
        self.assertEqual(config.daily_token_budget, 1234)
        self.assertEqual(config.max_workers, 3)
        self.assertEqual(config.approval_risks, ("critical",))
        self.assertEqual(config.default_model, "qwen2.5:0.5b")
        self.assertEqual(config.providers["custom"].api_key_env, "CUSTOM_API_KEY")

    def test_json_config(self):
        path = self.tmp / "sigma.json"
        path.write_text('{"core": {"workspace": "%s"}, "providers": {"m": {"kind": "mock"}}}' % self.tmp)
        config = load_config(path, env={})
        self.assertEqual(config.workspace, self.tmp)
        self.assertEqual(config.providers["m"].kind, "mock")

    def test_env_overrides_file(self):
        path = self._write(f'[core]\nhome = "{self.tmp / "file-home"}"\n')
        config = load_config(
            path,
            env={
                "SIGMA_HOME": str(self.tmp / "env-home"),
                "SIGMA_WORKSPACE": str(self.tmp / "env-ws"),
                "SIGMA_DEFAULT_MODEL": "env-model",
            },
        )
        self.assertEqual(config.home, self.tmp / "env-home")
        self.assertEqual(config.workspace, self.tmp / "env-ws")
        self.assertEqual(config.default_model, "env-model")

    def test_explicit_overrides_win(self):
        config = load_config(env={}, overrides={"workspace": self.tmp, "default_model": "m"})
        self.assertEqual(config.workspace, self.tmp)
        self.assertEqual(config.default_model, "m")
        with self.assertRaises(ConfigError):
            load_config(env={}, overrides={"nonsense": 1})

    def test_missing_file(self):
        with self.assertRaises(ConfigError):
            load_config(self.tmp / "missing.toml", env={})


class ValidationTests(TempDirTestCase):
    def _load(self, text: str):
        path = self.tmp / "sigma.toml"
        path.write_text(text)
        return load_config(path, env={})

    def test_unknown_provider_kind(self):
        with self.assertRaises(ConfigError):
            self._load('[providers.x]\nkind = "magic"\n')

    def test_secret_in_api_key_env_is_rejected(self):
        with self.assertRaises(ConfigError):
            self._load('[providers.x]\nkind = "openai_compatible"\nbase_url = "http://localhost:1/v1"\napi_key_env = "sk-abc123"\n')

    def test_unknown_provider_key(self):
        with self.assertRaises(ConfigError):
            self._load('[providers.x]\nkind = "mock"\nfoo = "bar"\n')

    def test_invalid_budget_and_workers(self):
        with self.assertRaises(ConfigError):
            self._load("[core]\ndaily_token_budget = -1\n")
        with self.assertRaises(ConfigError):
            self._load("[core]\nmax_workers = 99\n")

    def test_public_dict_contains_no_secret_values(self):
        config = load_config(env={})
        text = str(config.to_public_dict())
        self.assertIn("api_key_env", text)
        self.assertNotIn("sk-", text)

    def test_example_config_parses(self):
        rendered = render_example_config()
        path = self.tmp / "sigma.toml"
        path.write_text(rendered)
        config = load_config(path, env={})
        self.assertIn("ollama", config.providers)


if __name__ == "__main__":
    unittest.main()
