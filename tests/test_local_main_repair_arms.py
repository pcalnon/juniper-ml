#!/usr/bin/env python3
"""``repair`` arms the main suite does not reach: an operation in progress, a failed backup, the only-behind arms.

Project:     Juniper
Sub-Project: juniper-ml
Application: regression tests
Author:      Paul Calnon (authored via Claude Code)
License:     MIT License

These pin ``util/local_main_sync.py`` behavior that was already right on main; each case fails under a one-line
mutant the other suites leave green.

- ``IN_PROGRESS`` names a cherry-pick, a revert and a bisect as well as the merge ``tests/test_local_main_sync.py``
  stops. Each keeps main checked out in the primary, and its marker sits in that worktree's git dir; dropping any
  one name lets ``repair --apply`` move main and keep a backup branch while that operation is still open. A rebase
  of main is covered by ``tests/test_local_main_rebase_repair.py``. (From #2850.)
- When ``git branch backup/main-*`` itself fails (a branch named ``backup`` is a file at ``refs/heads/backup``, so
  no ``backup/`` name can be locked), ``--apply`` exits 2 and tries nothing else. (From #2895.)
- An only-behind main that no worktree holds is moved with ``update-ref``; a fast-forward would run in the topic
  checkout instead. An only-behind main whose fast-forward git refuses (a local edit to a file it must change)
  stays where it is, with the edit. (From #2895.)

Same fixture and git isolation as ``tests/test_local_main_sync.py``.
"""

from __future__ import annotations

from tests.test_local_main_sync import GitWorld


class InProgressTests(GitWorld):
    """From #2850: the other three markers ``IN_PROGRESS`` names."""

    def _refuse(self, local: str, marker: str) -> None:
        self.assertEqual(self.git(self.work, "branch", "--show-current").stdout.strip(), "main", marker)
        self.assertTrue((self.work / ".git" / marker).exists(), marker)
        proc = self.tool("repair", "--apply")
        self.assert_tool(proc, 1)
        self.assertIn(f"REFUSED: {self.work} has an operation in progress ({marker})", proc.stdout)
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


class RepairStopsTests(GitWorld):
    """From #2895: a failed backup, an only-behind ref move, and a refused fast-forward."""

    def _diverge(self) -> str:
        """work's main holds one commit origin/main lacks, and lacks one of origin/main's."""
        local = self.local_commit("local.txt", "local\n", "local only")
        self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.assertEqual(self.counts(), (1, 1))
        return local

    def test_a_backup_that_cannot_be_created_does_not_level_main(self) -> None:
        """The dry run still prints the plan; ``--apply`` exits 2, says nothing else was tried, and moves nothing."""
        local = self._diverge()
        self.git(self.work, "branch", "backup", "main")
        dry = self.tool("repair", "--no-fetch")
        self.assert_tool(dry, 0)
        self.assertIn("Dry run: nothing was changed", dry.stdout)
        self.assertIn("git branch backup/main-", dry.stdout)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.backups(), [])
        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 2)
        self.assertIn("could not create the backup branch, so nothing else was tried", applied.stderr)
        self.assertNotIn("LEVEL:", applied.stdout)
        self.assertNotIn("REFUSED by git", applied.stdout)
        self.assertEqual(self.sha(self.work, "main"), local, "a failed backup must not be followed by the reset")
        self.assertEqual(self.backups(), [])
        self.assertEqual(self.sha(self.work, "backup"), local, "the branch that blocked the backup stays")
        self.assertTrue((self.work / "local.txt").is_file())
        self.assertFalse((self.work / "upstream.txt").exists())

    def test_an_only_behind_main_checked_out_nowhere_is_moved_with_update_ref(self) -> None:
        """No worktree holds main: the ref moves and the branch that is checked out does not. ``merge --ff-only``
        would run in the topic checkout, cut from the behind main, and fast-forward topic instead."""
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        local = self.sha(self.work, "main")
        self.assertEqual(self.counts(), (0, 1))
        self.git(self.work, "switch", "-q", "-c", "topic")
        self.write(self.work, "topic.txt", "work in progress\n")
        topic = self.sha(self.work, "HEAD")
        dry = self.tool("repair", "--no-fetch")
        self.assert_tool(dry, 0)
        self.assertIn("(not checked out in any worktree)", dry.stdout)
        self.assertIn("git update-ref refs/heads/main", dry.stdout)
        self.assertNotIn("merge --ff-only", dry.stdout)
        self.assertEqual(self.sha(self.work, "main"), local)
        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 0)
        self.assertIn("git update-ref refs/heads/main", applied.stdout)
        self.assertIn(f"LEVEL: local main is origin/main ({upstream[:12]})", applied.stdout)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.sha(self.work, "HEAD"), topic, "the topic checkout must not be fast-forwarded")
        self.assertEqual((self.work / "topic.txt").read_text(), "work in progress\n")
        self.assertEqual(self.backups(), [])
        self.assertFalse((self.work / "upstream.txt").exists(), "update-ref does not touch the topic worktree")

    def test_a_dirty_file_the_fast_forward_must_change_is_left_in_place(self) -> None:
        """Only behind, main checked out, and the fast-forward would overwrite a local edit: git refuses, there is no
        backup to delete, and main and the edit stay."""
        upstream = self.land("README.md", "upstream readme\n", "upstream readme")
        self.git(self.work, "fetch", "-q", "origin")
        local = self.sha(self.work, "main")
        self.assertEqual(self.counts(), (0, 1))
        self.write(self.work, "README.md", "dirty local readme\n")
        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 1)
        self.assertIn("merge --ff-only origin/main", applied.stdout)
        self.assertIn("REFUSED by git", applied.stdout)
        self.assertIn("Nothing was changed", applied.stdout)
        self.assertNotIn("LEVEL:", applied.stdout)
        self.assertNotIn("update-ref", applied.stdout)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.backups(), [])
        self.assertEqual((self.work / "README.md").read_text(), "dirty local readme\n")
        self.assertFalse((self.work / ".git" / "MERGE_HEAD").exists(), "a refused fast-forward must not leave a merge")


if __name__ == "__main__":
    import unittest

    unittest.main()
