#!/usr/bin/env python3
"""Repair must not move main when its listed checkout path is not a directory.

``repair`` refuses when ``git worktree list`` still says ``branch refs/heads/main`` and that
path fails ``Path.is_dir``. The diverged (ahead) cases, a deleted directory and an ``mv``,
are pinned in ``tests/test_local_main_rebase_repair.py``. Three bounds of the same check
are not.

A main that is only behind never takes the ``reset --keep`` arm. Narrowing the refusal to
``snap.ahead``, then treating the missing path as "checked out nowhere", fast-forwards with
``update-ref``. The moved checkout's index is then a staged reverse of that fast-forward.
Refusing only when the path does not ``exists`` misses a regular file sitting on the
registered path: the list still says ``branch refs/heads/main``, and ``update-ref`` does
the same thing to the checkout that ``mv`` left behind. A symlink at the registered path
is a directory (it follows), so repair must level that checkout with ``reset --keep``
rather than refuse it or move the ref out from under it.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from tests.test_local_main_sync import GitWorld

NOT_THERE = "is registered with main checked out, but that directory is not there."


class MissingCheckoutTests(GitWorld):
    """The listed main checkout is not a directory the tool can ``reset`` in."""

    def _move_main_checkout(self) -> tuple[Path, Path]:
        """Check main out in a linked worktree, then ``mv`` it. The list still names the old path."""
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        moved = self.root / "linked-moved"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        shutil.move(linked, moved)
        return linked, moved

    def _assert_refused(self, linked: Path, local: str) -> None:
        dry = self.tool("repair", "--no-fetch")
        self.assert_tool(dry, 1)
        self.assertIn(str(linked), dry.stdout)
        self.assertIn(NOT_THERE, dry.stdout)
        self.assertIn("Nothing was changed", dry.stdout)
        self.assertNotIn("update-ref", dry.stdout)
        self.assertNotIn("merge --ff-only", dry.stdout)
        self.assertNotIn("reset --keep", dry.stdout)
        self.assertNotIn("REFUSED by git", dry.stdout)
        self.assertNotIn("Dry run:", dry.stdout)
        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 1)
        self.assertIn(NOT_THERE, applied.stdout)
        self.assertNotIn("update-ref", applied.stdout)
        self.assertNotIn("REFUSED by git", applied.stdout)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.backups(), [])

    def test_a_moved_checkout_that_is_only_behind_is_not_fast_forwarded(self) -> None:
        """Only-behind used to take ``update-ref`` once the path was missing. The live checkout then staged the reverse."""
        local = self.sha(self.work, "main")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        linked, moved = self._move_main_checkout()
        self.assertEqual(self.counts(), (0, 1))
        self.assertFalse((moved / "upstream.txt").exists())
        self._assert_refused(linked, local)
        self.assertEqual(self.git(moved, "status", "--short").stdout.strip(), "")
        self.assertEqual(self.sha(self.work, "HEAD"), local, "the topic checkout stays where it was")

        self.git(self.work, "worktree", "repair", str(moved))
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn("merge --ff-only", proc.stdout)
        self.assertNotIn("update-ref", proc.stdout)
        self.assertNotIn("reset --keep", proc.stdout)
        self.assertEqual(self.backups(), [])
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.sha(self.work, "HEAD"), local, "the topic checkout stays where it was")
        self.assertEqual((moved / "upstream.txt").read_text(), "upstream\n")
        self.assertEqual(self.git(moved, "status", "--short").stdout.strip(), "")

    def test_a_file_at_the_registered_path_is_not_treated_as_the_checkout(self) -> None:
        """``exists`` is true for a file. ``is_dir`` is not, and the list still says ``branch refs/heads/main``."""
        local = self.local_commit("upstream.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        linked, moved = self._move_main_checkout()
        linked.write_text("occupying the registered path\n")
        self.assertTrue(linked.is_file())
        listing = self.git(self.work, "worktree", "list", "--porcelain").stdout
        self.assertIn(str(linked), listing)
        self.assertIn("branch refs/heads/main", listing)
        self._assert_refused(linked, local)
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(linked.read_text(), "occupying the registered path\n")
        self.assertEqual((moved / "upstream.txt").read_text(), "local\n")
        self.assertEqual(self.git(moved, "status", "--short").stdout.strip(), "")
        self.assertEqual(self.sha(self.work, "HEAD"), local, "the topic checkout stays where it was")

    def test_a_symlink_to_the_moved_checkout_is_leveled_in_place(self) -> None:
        """The registered path follows to the live checkout, so ``reset --keep`` runs there and the ref is not moved underneath it."""
        local = self.local_commit("upstream.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        linked, moved = self._move_main_checkout()
        linked.symlink_to(moved, target_is_directory=True)
        self.assertTrue(linked.is_dir())
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn("reset --keep", proc.stdout)
        self.assertNotIn("update-ref", proc.stdout)
        self.assertNotIn(NOT_THERE, proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.sha(self.work, "HEAD"), local, "the topic checkout stays where it was")
        self.assertEqual((moved / "upstream.txt").read_text(), "upstream\n")
        self.assertEqual(self.git(moved, "status", "--short").stdout.strip(), "")
        self.assertTrue(self.backups())


if __name__ == "__main__":
    import unittest

    unittest.main()
