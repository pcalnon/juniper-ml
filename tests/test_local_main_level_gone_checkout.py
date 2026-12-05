#!/usr/bin/env python3
"""A level main ignores a gone checkout, and moving that directory back lets repair reset it.

``repair`` returns LEVEL before it asks whether the listed checkout is a directory. That
order is load-bearing. The same early return already runs before the unlisted-worktree
registry scan (``tests/test_local_main_level_and_behind.py``, on another branch). It does
not pin this check. A listed path whose directory was moved is still ``branch
refs/heads/main``. Looking at ``is_dir`` first would refuse a repair that has nothing to
move, and a later ``--apply`` that then fast-forwarded or ``update-ref``'d would stage the
revert this refusal exists to prevent. While the two refs are the same commit, ``status``,
a dry run, and ``--apply`` all exit 0. The moved checkout stays clean.

The refusal for a diverged main tells the operator to move the directory back onto the
registered path. ``git worktree repair`` (``tests/test_local_main_rebase_repair.py``)
rewrites the registration to the new path and resets there. Putting the directory back
does not rewrite it: the list still names the original path, and the next ``repair
--apply`` runs ``reset --keep`` at that path. An empty directory left at the registered
path is a different case (``tests/test_local_main_placeholder_checkout.py``).
"""

from __future__ import annotations

from pathlib import Path

from tests.test_local_main_sync import GitWorld


class LevelGoneCheckoutTests(GitWorld):
    """The gone-directory check must not run when main is already level, and move-back recovers it."""

    def _move_linked_main(self) -> tuple[Path, Path]:
        """Primary on ``topic``, ``main`` checked out in a linked worktree, then that directory moved."""
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        moved = self.root / "linked-moved"
        linked.rename(moved)
        listed = self.git(self.work, "worktree", "list", "--porcelain").stdout
        self.assertIn(str(linked), listed)
        self.assertNotIn(str(moved), listed)
        self.assertFalse(linked.exists())
        return linked, moved

    def test_a_level_main_does_not_refuse_a_moved_checkout(self) -> None:
        """The directory check sits below the LEVEL return. A no-op must stay a no-op."""
        linked, moved = self._move_linked_main()
        level = self.sha(self.work, "main")
        self.assertEqual(level, self.sha(self.work, "origin/main"))

        status = self.tool("status", "--no-fetch")
        self.assert_tool(status, 0)
        self.assertIn("LEVEL: local main is origin/main.", status.stdout)
        self.assertIn(f"checked out in {linked}", status.stdout)
        self.assertNotIn("not checked out in any worktree", status.stdout)
        self.assertNotIn("No such file or directory", status.stderr)

        dry = self.tool("repair", "--no-fetch")
        self.assert_tool(dry, 0)
        self.assertIn("LEVEL: local main is origin/main. Nothing to do.", dry.stdout)
        self.assertNotIn("REFUSED", dry.stdout)
        self.assertNotIn("that directory is gone", dry.stdout)
        self.assertNotIn("update-ref", dry.stdout)
        self.assertNotIn("Plan:", dry.stdout)
        self.assertNotIn("reset --keep", dry.stdout)

        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 0)
        self.assertIn("LEVEL: local main is origin/main. Nothing to do.", applied.stdout)
        self.assertNotIn("REFUSED", applied.stdout)
        self.assertNotIn("update-ref", applied.stdout)
        self.assertEqual(self.sha(self.work, "main"), level)
        self.assertEqual(self.backups(), [])
        self.assertEqual(self.git(moved, "status", "--porcelain=v1").stdout, "")
        self.assertEqual(self.sha(moved, "HEAD"), level, "the moved checkout's HEAD stays on the level commit")

    def test_moving_the_directory_back_lets_repair_reset_there(self) -> None:
        """The recovery the refusal names, without ``git worktree repair`` rewriting the registration."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        linked, moved = self._move_linked_main()

        refused = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(refused, 1)
        self.assertIn("that directory is gone", refused.stdout)
        self.assertIn("move it back", refused.stdout)
        self.assertNotIn("update-ref", refused.stdout)
        self.assertNotIn("reset --keep", refused.stdout)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.backups(), [])
        self.assertEqual(self.git(moved, "status", "--porcelain=v1").stdout, "")

        moved.rename(linked)
        listed = self.git(self.work, "worktree", "list", "--porcelain").stdout
        self.assertIn(str(linked), listed)
        self.assertNotIn(str(moved), listed)
        self.assertTrue((linked / ".git").is_file(), "moving it back restores the checkout git already had registered")

        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(f"git -C {linked} reset --keep origin/main", proc.stdout)
        self.assertNotIn(str(moved), proc.stdout)
        self.assertNotIn("update-ref", proc.stdout)
        self.assertEqual(self.sha(linked, "HEAD"), upstream)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.git(linked, "status", "--porcelain=v1").stdout, "")
        self.assertTrue((linked / "upstream.txt").is_file())
        self.assertFalse((linked / "local.txt").exists())
        self.assertTrue(self.backups())
        self.assertEqual(self.sha(self.work, "HEAD"), local, "the topic checkout stays where it was")


if __name__ == "__main__":
    import unittest

    unittest.main()
