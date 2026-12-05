#!/usr/bin/env python3
"""A moved checkout of main stays put when the registered path is not that checkout.

``repair`` refuses when the path ``git worktree list`` still records for ``main`` is not a
directory. Two neighbors of that refusal are not the same check.

An empty directory recreated at the registered path makes ``is_dir`` true, so the refusal
does not run. ``reset --keep`` cannot run there either: the directory is not a repository.
The checkout ``mv`` left behind still has ``HEAD`` on ``main``. Falling back to
``update-ref``, which is what a missing directory used to do, stages a revert of upstream
in that checkout and leaves the backup branch behind. ``--apply`` must refuse, leave
``main`` and that checkout where they are, and create no backup.

The refusal for a path that is actually gone must tell the user not to prune a worktree
they moved. ``git worktree prune`` deletes the admin directory, and the moved checkout
stops being a repository. The old note told them to prune, then moved the ref.
"""

from __future__ import annotations

from pathlib import Path

from tests.test_local_main_sync import GitWorld


class PlaceholderCheckoutTests(GitWorld):
    """The registered path exists again, or the refusal has to warn against prune."""

    def _diverge_onto_linked_main(self) -> tuple[str, str, Path, Path]:
        """Local main diverged, primary on ``topic``, ``main`` checked out in a linked worktree."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        gitdir = Path(self.git(linked, "rev-parse", "--absolute-git-dir").stdout.strip())
        return local, upstream, linked, gitdir

    def test_a_recreated_directory_does_not_let_repair_move_main(self) -> None:
        """``mkdir`` of the old path is not the checkout ``mv`` kept. ``update-ref`` must not run."""
        local, upstream, linked, gitdir = self._diverge_onto_linked_main()
        moved = self.root / "linked-moved"
        linked.rename(moved)
        linked.mkdir()
        self.assertTrue(linked.is_dir())
        self.assertFalse((linked / ".git").exists())
        self.assertEqual((gitdir / "HEAD").read_text().strip(), "ref: refs/heads/main")

        dry = self.tool("repair", "--no-fetch")
        self.assertNotIn("update-ref", dry.stdout)
        self.assertNotIn("will be moved", dry.stdout)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.backups(), [])

        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 1)
        self.assertNotIn("update-ref", applied.stdout)
        self.assertNotIn("LEVEL: local main is origin/main", applied.stdout)
        self.assertEqual(self.sha(self.work, "main"), local, "main's ref must stay; the moved checkout still has it")
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.sha(moved, "HEAD"), local)
        self.assertEqual(self.backups(), [], "a refused repair must not leave its backup branch behind")
        self.assertEqual(self.git(moved, "status", "--porcelain=v1").stdout, "")
        self.assertEqual((moved / "local.txt").read_text(), "local\n")
        self.assertFalse((moved / "upstream.txt").exists())
        self.assertFalse((linked / "upstream.txt").exists())
        self.assertEqual(self.sha(self.work, "HEAD"), self.sha(self.work, "topic"))

    def test_the_refusal_tells_the_user_not_to_prune_a_moved_worktree(self) -> None:
        """Prune deletes the admin directory. The old note recommended it, then moved the ref."""
        local, upstream, linked, gitdir = self._diverge_onto_linked_main()
        moved = self.root / "linked-moved"
        linked.rename(moved)
        self.assertFalse(linked.exists())
        self.assertTrue(gitdir.is_dir())

        warning = "Do not prune a moved worktree"
        for args in (("repair", "--no-fetch"), ("repair", "--apply", "--no-fetch")):
            proc = self.tool(*args)
            self.assert_tool(proc, 1)
            self.assertIn("that directory is gone", proc.stdout)
            self.assertIn(warning, proc.stdout)
            self.assertIn("git worktree repair", proc.stdout)
            self.assertNotIn("will be moved", proc.stdout)
            self.assertNotIn("update-ref", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.backups(), [])
        self.assertTrue(gitdir.is_dir(), "repair must not prune; prune would delete this admin directory")
        self.assertEqual(self.git(moved, "rev-parse", "--is-inside-work-tree").stdout.strip(), "true")
        self.assertEqual(self.git(moved, "status", "--porcelain=v1").stdout, "")
        self.assertEqual(self.sha(moved, "HEAD"), local)


if __name__ == "__main__":
    import unittest

    unittest.main()
