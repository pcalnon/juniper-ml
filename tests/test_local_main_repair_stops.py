#!/usr/bin/env python3
"""Three ``repair`` arms the suites on main do not reach.

``repair --apply`` keeps local-only commits on ``backup/main-<time>`` and only then levels
``main``. ``tests/test_local_main_sync.py`` creates that branch, and when ``reset --keep``
refuses it deletes the branch it just created. Neither path is the one where ``git branch``
itself fails. A branch named ``backup`` is a file at ``refs/heads/backup``, so every
``backup/main-*`` name fails to lock. Continuing into the reset would level ``main`` and
leave the local commits with no backup branch.

An only-behind ``main`` that is checked out nowhere is the other half of the same branch.
The fast-forward suite keeps ``main`` checked out, so it takes ``merge --ff-only``. The
``update-ref`` suite is diverged, so ``ahead`` is not 0. Guarding the absent-checkout arm
with ``snap.ahead`` still leaves both of those green, and then fast-forwards whatever
branch is checked out now.

An only-behind ``main`` that is checked out, with a local edit to a file the fast-forward
must change, is the third. The dirty-tree refusals in the other suite are diverged, so
they take ``reset --keep`` and then delete a backup. This arm has no backup. Forcing the
ref forward after ``merge --ff-only`` refuses would move ``main`` and keep the edit.
"""

from __future__ import annotations

from tests.test_local_main_sync import GitWorld


class RepairStopsTests(GitWorld):
    """A failed backup, an only-behind ref move, and a refused fast-forward. Same throwaway repos."""

    def _diverge(self) -> str:
        """work's main holds one commit origin/main lacks, and lacks one of origin/main's."""
        local = self.local_commit("local.txt", "local\n", "local only")
        self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.assertEqual(self.counts(), (1, 1))
        return local

    def test_a_backup_that_cannot_be_created_does_not_level_main(self) -> None:
        """``git branch backup/main-*`` cannot lock when ``refs/heads/backup`` is already a branch.

        The dry run still prints the plan and changes nothing. ``--apply`` exits 2, says nothing
        else was tried, and leaves ``main`` and the blocking branch where they were. No
        ``backup/`` ref appears.
        """
        local = self._diverge()
        self.git(self.work, "branch", "backup", "main")
        self.assertEqual(self.sha(self.work, "backup"), local)

        dry = self.tool("repair", "--no-fetch")
        self.assert_tool(dry, 0)
        self.assertIn("Dry run: nothing was changed", dry.stdout)
        self.assertIn("git branch backup/main-", dry.stdout)
        self.assertNotIn("could not create the backup branch", dry.stderr)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.backups(), [])

        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 2)
        self.assertIn("could not create the backup branch, so nothing else was tried", applied.stderr)
        self.assertNotIn("LEVEL:", applied.stdout)
        self.assertNotIn("REFUSED by git", applied.stdout)
        self.assertEqual(self.sha(self.work, "main"), local, "a failed backup must not be followed by the reset")
        self.assertNotEqual(self.sha(self.work, "main"), self.sha(self.work, "origin/main"))
        self.assertEqual(self.backups(), [])
        self.assertEqual(self.sha(self.work, "backup"), local, "the branch that blocked the backup stays")
        self.assertTrue((self.work / "local.txt").is_file())
        self.assertFalse((self.work / "upstream.txt").exists())

    def test_an_only_behind_main_checked_out_nowhere_is_moved_with_update_ref(self) -> None:
        """No worktree has ``main``. The ref moves. The branch that is checked out does not.

        ``merge --ff-only`` here would run in the topic checkout. Topic was cut from the
        behind ``main``, so the fast-forward would succeed and move topic, and ``main``
        would stay behind.
        """
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        local = self.sha(self.work, "main")
        self.assertNotEqual(local, upstream)
        self.assertEqual(self.counts(), (0, 1))
        self.git(self.work, "switch", "-q", "-c", "topic")
        self.write(self.work, "topic.txt", "work in progress\n")
        topic = self.sha(self.work, "HEAD")

        dry = self.tool("repair", "--no-fetch")
        self.assert_tool(dry, 0)
        self.assertIn("not checked out in any worktree", dry.stdout)
        self.assertIn("git update-ref refs/heads/main", dry.stdout)
        self.assertNotIn("merge --ff-only", dry.stdout)
        self.assertNotIn("reset --keep", dry.stdout)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.sha(self.work, "HEAD"), topic)

        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 0)
        self.assertIn("git update-ref refs/heads/main", applied.stdout)
        self.assertNotIn("merge --ff-only", applied.stdout)
        self.assertIn(f"LEVEL: local main is origin/main ({upstream[:12]})", applied.stdout)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.sha(self.work, "HEAD"), topic, "the topic checkout must not be fast-forwarded")
        self.assertEqual(self.git(self.work, "symbolic-ref", "--short", "HEAD").stdout.strip(), "topic")
        self.assertEqual((self.work / "topic.txt").read_text(), "work in progress\n")
        self.assertEqual(self.backups(), [])
        self.assertFalse((self.work / "upstream.txt").exists(), "update-ref does not touch the topic worktree")

    def test_a_dirty_file_the_fast_forward_must_change_is_left_in_place(self) -> None:
        """Only-behind, ``main`` checked out, and the fast-forward would overwrite a local edit.

        ``merge --ff-only`` refuses. There is no backup to delete. ``main`` stays, and so does
        the edit. Moving the ref with ``update-ref`` after that refusal would still exit past
        the post-check, because the ref would then equal ``origin/main``.
        """
        upstream = self.land("README.md", "upstream readme\n", "upstream readme")
        self.git(self.work, "fetch", "-q", "origin")
        local = self.sha(self.work, "main")
        self.assertNotEqual(local, upstream)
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
