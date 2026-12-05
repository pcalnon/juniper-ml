#!/usr/bin/env python3
"""The registry scan runs only when local main and origin/main are different commits.

``cmd_repair`` prints LEVEL and returns before ``_worktree_registry_hold``. An already-level
main must stay level when ``git worktree list`` has dropped a linked worktree whose ``HEAD``
is still ``ref: refs/heads/main``. Moving that scan above the LEVEL return would refuse a
repair that has nothing to move.

The same drop when local main is only behind is not a fast-forward. ``ahead == 0`` still
reaches the scan. Skipping the scan unless ``snap.ahead`` would ``update-ref`` main forward
and leave that checkout one commit behind its own branch. The diverged suites do not reach
this arm: they take the backup path, and that guard would leave them green.
"""

from __future__ import annotations

from pathlib import Path

from tests.test_local_main_sync import GitWorld


class LevelAndBehindTests(GitWorld):
    """LEVEL skips the registry scan; only-behind does not. Same throwaway origin/seed/work fixture."""

    def _drop_linked_main(self) -> tuple[str, Path, Path]:
        """Primary on ``topic``, ``main`` checked out in a linked worktree, then omitted from the list."""
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        gitdir = Path(self.git(linked, "rev-parse", "--absolute-git-dir").stdout.strip())
        self.assertEqual((gitdir / "HEAD").read_text(encoding="utf-8").strip(), "ref: refs/heads/main")
        local = self.sha(self.work, "main")
        (gitdir / "gitdir").write_bytes(b"")
        listed = self.git(self.work, "worktree", "list", "--porcelain").stdout
        self.assertNotIn(str(linked), listed, "the fixture must drop the worktree, or the per-checkout check is what runs")
        return local, linked, gitdir

    def test_an_already_level_main_does_not_consult_a_dropped_checkout(self) -> None:
        """A dropped checkout of main must not turn a no-op repair into a refusal.

        The scan would refuse this fixture: ``HEAD`` is ``ref: refs/heads/main`` and the
        ``gitdir`` file is empty, so the worktree is absent from the list. LEVEL returns
        first. Both a dry run and ``--apply`` exit 0, create no backup, and leave the checkout.
        """
        local, linked, _gitdir = self._drop_linked_main()
        self.assertEqual(self.counts(), (0, 0))
        for args in (("repair", "--no-fetch"), ("repair", "--apply", "--no-fetch")):
            proc = self.tool(*args)
            self.assert_tool(proc, 0)
            self.assertIn("not checked out in any worktree", proc.stdout)
            self.assertIn("LEVEL: local main is origin/main. Nothing to do.", proc.stdout)
            self.assertNotIn("REFUSED:", proc.stdout)
            self.assertNotIn("has main checked out", proc.stdout)
            self.assertNotIn("update-ref", proc.stdout)
            self.assertNotIn("Plan:", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.sha(linked, "HEAD"), local)
        self.assertEqual(self.backups(), [])
        self.assertEqual(self.git(linked, "status", "--porcelain=v1").stdout, "")

    def test_a_dropped_checkout_of_an_only_behind_main_is_not_fast_forwarded(self) -> None:
        """Only-behind still reaches the scan. The ref is not moved with ``merge --ff-only`` or ``update-ref``."""
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        local, linked, _gitdir = self._drop_linked_main()
        self.assertNotEqual(local, upstream)
        self.assertEqual(self.counts(), (0, 1))
        needle = "has main checked out, but its gitdir file is missing, empty, or unreadable"
        for args in (("repair", "--no-fetch"), ("repair", "--apply", "--no-fetch")):
            proc = self.tool(*args)
            self.assert_tool(proc, 1)
            self.assertIn("not checked out in any worktree", proc.stdout)
            self.assertIn(needle, proc.stdout)
            self.assertIn("Nothing was changed", proc.stdout)
            self.assertNotIn("merge --ff-only", proc.stdout)
            self.assertNotIn("update-ref", proc.stdout)
            self.assertNotIn("Plan:", proc.stdout)
            self.assertNotIn("LEVEL:", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), local, "main's ref must stay; the checkout still has it")
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.sha(linked, "HEAD"), local)
        self.assertEqual(self.backups(), [])
        self.assertEqual(self.git(linked, "status", "--porcelain=v1").stdout, "")


if __name__ == "__main__":
    import unittest

    unittest.main()
