# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (C) 2026 Ray Mikael Puolakanaho (own contributions; AI-assisted development)
"""Minimal offline public-release contract tests; no external provider."""
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from epistemic import Memory

class GatewayTests(unittest.TestCase):
    def setUp(self):
        self.old = Path.cwd()
        self.tmp = tempfile.TemporaryDirectory()
        os.chdir(self.tmp.name)
        self.m = Memory("fixture.sqlite3")

    def tearDown(self):
        self.m.close()
        os.chdir(self.old)
        self.tmp.cleanup()

    def test_external_import_blocked(self):
        with self.assertRaises(ValueError):
            self.m.agent("AgentA", "FamilyA", "recorded_external")
        self.m.agent("AgentA", "FamilyA")
        with self.assertRaises(ValueError):
            self.m.source("fixture-A", "AgentA", "fixture://A", "synthetic",
                          b"synthetic response", "external_peer_review")

    def test_stop_locked(self):
        self.m.pending("fixture-send", "AgentA", "AgentB", "fixture://A", b"fixture")
        with self.assertRaises(PermissionError):
            self.m.send("fixture-send")
        with self.assertRaises(sqlite3.IntegrityError):
            self.m.c.execute("UPDATE meta SET value='0' WHERE key='global_stop'")
        self.assertEqual(self.m.summary()["STOP"], 1)
        self.assertFalse(self.m.summary()["external_enabled"])

if __name__ == "__main__":
    unittest.main()
