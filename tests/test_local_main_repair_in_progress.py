#!/usr/bin/env python3
"""``repair --apply`` refuses while main is checked out and another git operation is unfinished.

The suite in ``tests/test_local_main_sync.py`` stops a conflicted merge (``MERGE_HEAD``) and
then changes nothing. ``IN_PROGRESS`` also names a cherry-pick, a revert, and a bisect.
Those three keep ``main`` checked out, which is the only time ``repair`` looks. Dropping
any one of those names leaves the merge test green and lets ``repair --apply`` move
``main`` and keep a backup branch while that operation is still open.

A rebase detaches ``HEAD``, so this file does not claim to cover ``rebase-merge`` or
``rebase-apply``.
"""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


def _suite():
    path = Path(__file__).resolve().parent / "test_local_main_sync.py"
    spec = importlib.util.spec_from_file_location("local_main_sync_suite", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_SUITE = _suite()


class RepairInProgressTests(_SUITE.GitWorld):
    def _refuse(self, local: str, marker: str) -> None:
        self.assertEqual(self.git(self.work, "branch", "--show-current").stdout.strip(), "main", marker)
        self.assertTrue((self.work / ".git" / marker).exists(), marker)
        proc = self.tool("repair", "--apply")
        self.assert_tool(proc, 1)
        self.assertIn(f"an operation in progress ({marker})", proc.stdout)
        self.assertIn("Nothing was changed", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.backups(), [])
        self.assertTrue((self.work / ".git" / marker).exists(), "repair must leave the operation in place")

    def test_a_cherry_pick_in_progress_refuses_and_changes_nothing(self) -> None:
        local = self.local_commit("README.md", "local line\n", "local only")
        self.land("README.md", "upstream line\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "cherry-pick", "origin/main", check=False)
        self._refuse(local, "CHERRY_PICK_HEAD")

    def test_a_revert_in_progress_refuses_and_changes_nothing(self) -> None:
        self.local_commit("README.md", "first\n", "first")
        local = self.local_commit("README.md", "second\n", "second")
        self.git(self.work, "revert", "--no-edit", "HEAD~1", check=False)
        self._refuse(local, "REVERT_HEAD")

    def test_a_bisect_in_progress_refuses_and_changes_nothing(self) -> None:
        local = self.local_commit("README.md", "local line\n", "local only")
        self.git(self.work, "bisect", "start")
        self._refuse(local, "BISECT_LOG")


if __name__ == "__main__":
    unittest.main()
