from __future__ import annotations

import hashlib
import json
import re
import unittest

from helpers import TempDirTestCase

from sigma.util import (
    FakeClock,
    approx_tokens,
    atomic_write_text,
    new_id,
    read_json,
    read_text,
    sha256_file,
    sha256_text,
    sha256_tree,
    slugify,
    truncate,
    write_json,
)


class IdAndTextTests(unittest.TestCase):
    def test_new_id_shape(self):
        value = new_id("tsk")
        self.assertRegex(value, r"^tsk_[0-9a-f]{12}$")
        self.assertNotEqual(value, new_id("tsk"))

    def test_new_id_rejects_bad_prefix(self):
        with self.assertRaises(ValueError):
            new_id("Bad Prefix")

    def test_slugify(self):
        self.assertEqual(slugify("Hello, World!"), "hello-world")
        self.assertEqual(slugify("  ---  "), "item")

    def test_truncate(self):
        self.assertEqual(truncate("abcdef", 10), "abcdef")
        self.assertEqual(truncate("abcdef", 4), "abc\u2026")
        self.assertEqual(truncate("abcdef", 1), "a")
        with self.assertRaises(ValueError):
            truncate("x", -1)

    def test_approx_tokens(self):
        self.assertEqual(approx_tokens(""), 0)
        self.assertEqual(approx_tokens("abcd"), 1)
        self.assertEqual(approx_tokens("a" * 8), 2)


class FileTests(TempDirTestCase):
    def test_atomic_write_creates_parents(self):
        path = self.tmp / "deep" / "file.txt"
        atomic_write_text(path, "hello\n")
        self.assertEqual(path.read_text(), "hello\n")
        self.assertEqual(read_text(path), "hello\n")
        self.assertIsNone(read_text(self.tmp / "missing.txt"))

    def test_json_roundtrip_and_default(self):
        path = self.tmp / "data.json"
        write_json(path, {"a": 1, "b": [1, 2]})
        self.assertEqual(read_json(path), {"a": 1, "b": [1, 2]})
        self.assertEqual(read_json(self.tmp / "missing.json", default={"x": 1}), {"x": 1})
        path.write_text("{not json")
        self.assertIsNone(read_json(path))

    def test_sha256(self):
        self.assertEqual(sha256_text("abc"), hashlib.sha256(b"abc").hexdigest())
        file = self.tmp / "f.txt"
        file.write_text("abc")
        self.assertEqual(sha256_file(file), sha256_text("abc"))

    def test_sha256_tree_is_order_independent_and_content_sensitive(self):
        root = self.tmp / "tree"
        (root / "b").mkdir(parents=True)
        (root / "a.txt").write_text("one")
        (root / "b" / "two.txt").write_text("two")
        first = sha256_tree(root)
        self.assertEqual(first, sha256_tree(root))
        (root / "a.txt").write_text("changed")
        self.assertNotEqual(first, sha256_tree(root))


class ClockTests(unittest.TestCase):
    def test_fake_clock(self):
        clock = FakeClock()
        start = clock.now()
        clock.sleep(5)
        self.assertEqual(clock.now(), start + 5)
        self.assertEqual(clock.slept, [5])
        clock.advance(2)
        self.assertEqual(clock.now(), start + 7)
        clock.sleep(0)
        self.assertEqual(clock.slept, [5])


if __name__ == "__main__":
    unittest.main()
