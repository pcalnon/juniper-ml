#!/usr/bin/env python3
"""Moving a gone only-behind checkout back fast-forwards it in place.

``repair`` refuses while a listed ``branch refs/heads/main`` directory is gone, ahead or only behind.
Putting that directory back on the registered path (not ``git worktree repair``) makes the next run see
a real checkout again. An only-behind main must then fast-forward with ``merge --ff-only`` in that
checkout. ``reset --keep`` is the ahead path. ``update-ref`` would move the branch under the checkout
and leave its index as a staged revert of upstream.

Same fixture and git isolation as ``tests/test_local_main_sync.py``.
"""

from __future__ import annotations

import unittest
from pathlib import Path

from tests.test_local_main_sync import GitWorld


class BehindMoveBackTests(GitWorld):
    """An only-behind main, checked out in a linked worktree that was moved and moved back."""

    def _behind_on_linked_main(self) -> tuple[str, str, Path]:
        """Primary on ``topic``. ``main`` lacks one upstream commit and is checked out at ``linked``."""
        behind = self.sha(self.work, "main")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.assertEqual(self.counts(), (0, 1))
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        self.assertEqual(self.sha(linked, "HEAD"), behind)
        self.assertFalse((linked / "upstream.txt").exists())
        return behind, upstream, linked

    def test_moving_an_only_behind_checkout_back_fast_forwards_it(self) -> None:
        behind, upstream, linked = self._behind_on_linked_main()
        moved = self.root / "linked-moved"
        linked.rename(moved)
        listed = self.git(self.work, "worktree", "list", "--porcelain").stdout
        self.assertIn(str(linked), listed)
        self.assertNotIn(str(moved), listed)

        refused = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(refused, 1)
        self.assertIn("that directory is gone", refused.stdout)
        self.assertIn("move it back", refused.stdout)
        self.assertNotIn("merge --ff-only", refused.stdout)
        self.assertNotIn("reset --keep", refused.stdout)
        self.assertNotIn("update-ref", refused.stdout)
        self.assertEqual(self.sha(self.work, "main"), behind)
        self.assertEqual(self.backups(), [])
        self.assertEqual(self.git(moved, "status", "--porcelain=v1").stdout, "")
        self.assertFalse((moved / "upstream.txt").exists())

        moved.rename(linked)
        self.assertIn(str(linked), self.git(self.work, "worktree", "list", "--porcelain").stdout)
        plan = f"git -C {linked} merge --ff-only origin/main"
        dry = self.tool("repair", "--no-fetch")
        self.assert_tool(dry, 0)
        self.assertIn(plan, dry.stdout)
        self.assertNotIn("reset --keep", dry.stdout)
        self.assertNotIn("update-ref", dry.stdout)
        self.assertIn("Dry run: nothing was changed", dry.stdout)
        self.assertEqual(self.sha(self.work, "main"), behind)
        self.assertEqual(self.backups(), [])
        self.assertFalse((linked / "upstream.txt").exists())

        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(plan, proc.stdout)
        self.assertNotIn("reset --keep", proc.stdout)
        self.assertNotIn("update-ref", proc.stdout)
        self.assertIn("LEVEL:", proc.stdout)
        self.assertEqual(self.sha(linked, "HEAD"), upstream)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.sha(self.work, "topic"), behind, "the topic checkout must not fast-forward")
        self.assertEqual(self.git(self.work, "symbolic-ref", "--short", "HEAD").stdout.strip(), "topic")
        self.assertEqual((linked / "upstream.txt").read_text(), "upstream\n")
        self.assertFalse((self.work / "upstream.txt").exists())
        self.assertEqual(self.git(linked, "status", "--porcelain=v1").stdout, "")
        self.assertEqual(self.backups(), [])
        reflog = self.git(self.work, "log", "-g", "-1", "--format=%gs", "main").stdout
        self.assertIn("Fast-forward", reflog)
        self.assertNotIn("reset:", reflog)


if __name__ == "__main__":
    unittest.main()
