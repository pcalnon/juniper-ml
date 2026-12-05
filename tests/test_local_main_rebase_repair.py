#!/usr/bin/env python3
"""A rebase of main detaches HEAD, and repair must still refuse it.

``repair`` refuses an operation in progress only in the checkout ``main_checkout`` returns. A rebase's
worktree list says ``detached``, not ``branch refs/heads/main``, so before the lookup also read
``rebase-merge/head-name`` and ``rebase-apply/head-name`` the tool reported main checked out nowhere
and ``git update-ref`` moved ``refs/heads/main`` while the rebase was still running. ``IN_PROGRESS``
already names both directories; the refusal never reached them.

A plain ``git switch --detach``, and a rebase of some other branch, are still "checked out nowhere":
repair levels main with ``update-ref`` and leaves that worktree alone.
"""

from __future__ import annotations

from tests.test_local_main_sync import GitWorld


class RebaseRepairTests(GitWorld):
    """``repair`` during a rebase, on the same throwaway origin/seed/work fixture."""

    def _conflict(self) -> str:
        """One local commit and one upstream commit that both add ``upstream.txt``. Returns the local sha."""
        local = self.local_commit("upstream.txt", "local\n", "local only")
        self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        return local

    def _rebase_stops(self, *args: str) -> None:
        proc = self.git(self.work, "rebase", *args, "origin/main", check=False)
        self.assertNotEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("CONFLICT", proc.stdout + proc.stderr)

    def _assert_refused(self, local: str, marker: str) -> None:
        self.assertTrue((self.work / ".git" / marker).is_dir())
        dry = self.tool("repair", "--no-fetch")
        self.assert_tool(dry, 1)
        self.assertIn("checked out in ", dry.stdout)
        self.assertNotIn("not checked out in any worktree", dry.stdout)
        self.assertIn(f"an operation in progress ({marker})", dry.stdout)
        self.assertIn("Nothing was changed", dry.stdout)
        self.assertNotIn("update-ref", dry.stdout)
        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 1)
        self.assertIn(f"an operation in progress ({marker})", applied.stdout)
        self.assertEqual(self.sha(self.work, "main"), local, "main's ref must stay where the rebase started it")
        self.assertEqual(self.backups(), [])
        self.assertTrue((self.work / ".git" / marker).is_dir(), "the rebase is left for its owner to finish or abort")
        self.assertIn("<<<<<<<", (self.work / "upstream.txt").read_text())

    def test_a_merge_backend_rebase_of_main_is_refused(self) -> None:
        local = self._conflict()
        self._rebase_stops()
        self.assertEqual((self.work / ".git" / "rebase-merge" / "head-name").read_text().strip(), "refs/heads/main")
        self._assert_refused(local, "rebase-merge")

    def test_an_apply_backend_rebase_of_main_is_refused(self) -> None:
        local = self._conflict()
        self._rebase_stops("--apply")
        self.assertEqual((self.work / ".git" / "rebase-apply" / "head-name").read_text().strip(), "refs/heads/main")
        self._assert_refused(local, "rebase-apply")

    def test_a_plain_detach_still_moves_main_with_update_ref(self) -> None:
        """Not every detached HEAD is a rebase of main. This one has no ``head-name`` at all."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "--detach", "-q")
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn("not checked out in any worktree", proc.stdout)
        self.assertIn("update-ref", proc.stdout)
        self.assertEqual(self.sha(self.work, "HEAD"), local, "the detached HEAD stays where it was")
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertTrue(self.backups())

    def test_a_rebase_of_another_branch_does_not_hold_main(self) -> None:
        """``head-name`` is ``refs/heads/topic``. Repair still levels main and leaves the rebase."""
        local = self._conflict()
        self.git(self.work, "switch", "-q", "-c", "topic")
        self._rebase_stops()
        self.assertEqual((self.work / ".git" / "rebase-merge" / "head-name").read_text().strip(), "refs/heads/topic")
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn("not checked out in any worktree", proc.stdout)
        self.assertIn("update-ref", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), self.sha(self.work, "origin/main"))
        self.assertNotEqual(self.sha(self.work, "main"), local)
        self.assertTrue((self.work / ".git" / "rebase-merge").is_dir())
        self.assertIn("<<<<<<<", (self.work / "upstream.txt").read_text())


if __name__ == "__main__":
    import unittest

    unittest.main()
