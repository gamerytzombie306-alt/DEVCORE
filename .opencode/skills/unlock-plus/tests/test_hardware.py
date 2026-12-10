"""Tests for hardware detection (stdlib only)."""
from __future__ import annotations

import unittest

import helpers  # noqa: F401  (puts scripts/ on sys.path)
import hardware


class HardwareTests(unittest.TestCase):
    def test_read_meminfo(self):
        self.assertEqual(hardware.read_meminfo("MemTotal: 2901096 kB\nMemFree: 1 kB\n"), 2901096 * 1024)

    def test_read_meminfo_absent_or_malformed(self):
        self.assertIsNone(hardware.read_meminfo("MemFree: 1 kB\n"))
        self.assertIsNone(hardware.read_meminfo("MemTotal: abc kB\n"))

    def test_detect_shape(self):
        info = hardware.detect()
        for key in ("platform", "system", "machine", "python", "android",
                    "memory_bytes", "disk_free_bytes", "accelerator"):
            self.assertIn(key, info)
        self.assertIn(info["accelerator"], ("cuda", "rocm", "mps", "cpu"))
        self.assertGreaterEqual(info["disk_free_bytes"], 0)

    def test_disk_free_uses_existing_parent(self):
        self.assertGreaterEqual(hardware.disk_free("/nonexistent/path/for/unlock-plus"), 0)


if __name__ == "__main__":
    unittest.main()
