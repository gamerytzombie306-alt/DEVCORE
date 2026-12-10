from __future__ import annotations

import unittest

from sigma.security.secrets import (
    assert_clean,
    contains_secret,
    is_sensitive_name,
    redact,
    redact_mapping,
    scan,
)

FAKE_OPENAI = "sk-" + "a1B2c3D4" * 4  # 32 chars after the prefix, not a real key
FAKE_AWS = "AKIA" + "ABCDEFGHIJKLMNOP"
FAKE_GITHUB = "ghp_" + ("a1B2c3D4e5F6" * 3)
FAKE_PRIVATE_KEY = "-----BEGIN " + "RSA PRIVATE KEY" + "-----"


class ScanTests(unittest.TestCase):
    def test_detects_common_credential_shapes(self):
        text = f"key={FAKE_OPENAI}\naws {FAKE_AWS}\ngithub {FAKE_GITHUB}\n{FAKE_PRIVATE_KEY}\n"
        kinds = {finding.kind for finding in scan(text)}
        self.assertIn("api_key", kinds)
        self.assertIn("aws_access_key", kinds)
        self.assertIn("github_token", kinds)
        self.assertIn("private_key", kinds)

    def test_placeholder_values_are_ignored(self):
        for text in (
            "api_key = ${OPENAI_API_KEY}",
            "token: your_token_here",
            "password = changeme",
            "secret: <redacted>",
        ):
            with self.subTest(text=text):
                self.assertFalse(contains_secret(text), scan(text))

    def test_assigned_secret(self):
        findings = scan('password = "hunter2hunter2"')
        self.assertTrue(findings)
        self.assertEqual(findings[0].kind, "assigned_secret")

    def test_bearer_token(self):
        findings = scan("Authorization: Bearer abcdefghijklmnopqrstuvwxyz123456")
        self.assertEqual(findings[0].kind, "bearer_token")

    def test_findings_do_not_overlap(self):
        findings = scan(f"api_key = {FAKE_OPENAI}")
        spans = [(f.start, f.end) for f in findings]
        for (_, end_a), (start_b, _) in zip(spans, spans[1:]):
            self.assertLessEqual(end_a, start_b)

    def test_preview_is_masked(self):
        findings = scan(f"x {FAKE_OPENAI}")
        self.assertNotIn(FAKE_OPENAI, findings[0].preview)


class RedactTests(unittest.TestCase):
    def test_redact_removes_secret(self):
        text = f"before {FAKE_OPENAI} after"
        cleaned = redact(text)
        self.assertNotIn(FAKE_OPENAI, cleaned)
        self.assertIn("[REDACTED:api_key]", cleaned)
        self.assertTrue(cleaned.startswith("before "))

    def test_redact_noop_without_secret(self):
        self.assertEqual(redact("nothing here"), "nothing here")

    def test_redact_mapping(self):
        result = redact_mapping({"SAFE": "hello", "ANY_NAME": FAKE_AWS})
        self.assertEqual(result["SAFE"], "hello")
        self.assertNotIn(FAKE_AWS, result["ANY_NAME"])

    def test_assert_clean(self):
        with self.assertRaises(ValueError):
            assert_clean(f"token {FAKE_OPENAI}", "memory")
        assert_clean("ordinary text", "memory")

    def test_sensitive_name(self):
        self.assertTrue(is_sensitive_name("OPENAI_API_KEY"))
        self.assertTrue(is_sensitive_name("db_password"))
        self.assertFalse(is_sensitive_name("PATH"))


if __name__ == "__main__":
    unittest.main()
