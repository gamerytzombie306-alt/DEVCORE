from __future__ import annotations

import unittest

from helpers import TempDirTestCase

from sigma.memory import MemoryLayer, MemoryStore

FAKE_KEY = "sk-" + "a" * 24


class MemoryTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.store = MemoryStore(self.tmp / "memory.sqlite3")
        self.addCleanup(self.store.close)

    def test_put_get_roundtrip(self):
        memory = self.store.put(
            MemoryLayer.PROJECT, "routing-decision", "Use SQLite for durable task state.",
            tags=["decision", "storage"], scope="project", confidence=0.9, source="test",
        )
        self.assertTrue(memory.id.startswith("mem_"))
        self.assertEqual(memory.version, 1)
        self.assertEqual(memory.tags, "decision,storage")
        loaded = self.store.get("project", "routing-decision")
        self.assertEqual(loaded.content, "Use SQLite for durable task state.")
        self.assertEqual(loaded.confidence, 0.9)
        self.assertEqual(loaded.source, "test")

    def test_update_versions_and_history(self):
        first = self.store.put("project", "k", "version one")
        second = self.store.put("project", "k", "version two", reason="changed")
        self.assertEqual(second.version, 2)
        self.assertEqual(second.id, first.id)
        history = self.store.history(first.id)
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["content"], "version one")
        self.assertEqual(history[0]["reason"], "changed")
        self.assertEqual(self.store.get("project", "k").content, "version two")

    def test_validation(self):
        with self.assertRaises(ValueError):
            self.store.put("nonsense", "k", "content")
        with self.assertRaises(ValueError):
            self.store.put("project", "bad key with spaces", "content")
        with self.assertRaises(ValueError):
            self.store.put("project", "k", "content", scope="galaxy")
        with self.assertRaises(ValueError):
            self.store.put("project", "k", "content", confidence=2)
        with self.assertRaises(ValueError):
            self.store.put("project", "k", "   ")

    def test_secrets_are_rejected(self):
        with self.assertRaises(ValueError):
            self.store.put("project", "leak", f"api_key = {FAKE_KEY}")
        self.assertIsNone(self.store.get("project", "leak"))
        with self.assertRaises(ValueError):
            self.store.put("project", "leak2", "clean content", source=f"token {FAKE_KEY}")

    def test_search_and_layer_filter(self):
        self.store.put("knowledge", "net", "Server authoritative movement prevents speed exploits.")
        self.store.put("failure", "net-bug", "Client trusted its own position and desynced.")
        found = self.store.search("authoritative")
        self.assertEqual([memory.key for memory in found], ["net"])
        self.assertEqual(self.store.search("client", layer="failure")[0].key, "net-bug")
        self.assertEqual(self.store.search("client", layer="knowledge"), [])
        self.assertEqual(self.store.search("***"), [])
        self.assertEqual(self.store.search(""), [])

    def test_forget_and_purge(self):
        memory = self.store.put("decision", "keep", "Keep this until the project ends.")
        self.assertTrue(self.store.forget("decision", "keep"))
        self.assertFalse(self.store.forget("decision", "keep"))
        self.assertIsNone(self.store.get("decision", "keep"))
        self.assertIsNotNone(self.store.get("decision", "keep", include_deleted=True))
        self.assertEqual(self.store.search("project"), [])
        self.assertTrue(self.store.purge("decision", "keep"))
        self.assertIsNone(self.store.get_by_id(memory.id))
        self.assertEqual(self.store.history(memory.id), [])

    def test_export_import(self):
        self.store.put("knowledge", "one", "first fact", tags=["a"])
        self.store.put("project", "two", "second fact")
        target = self.store.export_json(self.tmp / "export.json")
        self.assertTrue(target.is_file())

        other = MemoryStore(self.tmp / "other.sqlite3")
        self.addCleanup(other.close)
        result = other.import_json(target)
        self.assertEqual(result, {"imported": 2, "skipped": 0})
        self.assertEqual(other.get("knowledge", "one").tags, "a")
        self.assertEqual(other.import_json(target), {"imported": 0, "skipped": 2})
        overwritten = other.import_json(target, overwrite=True)
        self.assertEqual(overwritten["imported"], 2)
        self.assertEqual(other.get("knowledge", "one").version, 2)

    def test_stats(self):
        self.store.put("project", "a", "one")
        self.store.put("project", "b", "two")
        self.store.put("failure", "c", "three")
        stats = self.store.stats()
        self.assertEqual(stats["project"], 2)
        self.assertEqual(stats["failure"], 1)
        self.assertEqual(stats["total"], 3)
        self.assertEqual(stats["knowledge"], 0)


if __name__ == "__main__":
    unittest.main()
