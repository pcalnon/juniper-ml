#!/usr/bin/env python3
"""Repair must not move main when a listed checkout's git dir cannot be read.

``repair`` treats ``operations_in_progress`` returning None as a refusal. None means the git dir
was not read, not that nothing is in progress. The removed-directory suite reads a readable
``worktrees/<id>/gitdir``. This suite is the other branch: the worktree list still says
``branch refs/heads/main``, and that file cannot be decoded,
so neither ``rev-parse`` nor the admin lookup can name the git dir.

Git still prints the registration when the file is not valid UTF-8. A mode ``000`` ``gitdir`` file
does not: git omits the worktree, and repair would then report main checked out nowhere. This
fixture keeps the ``branch`` line, which is what the refusal is about.

The listed path is not a directory. Dropping the None check, or treating None as an empty marker
list, used to fall through to ``update-ref``. The missing-directory path now refuses too, and this
refusal is the one that names the unreadable git dir. Both a dry run and ``--apply`` must refuse,
leave main where it is, and create no backup.
"""

from __future__ import annotations

from pathlib import Path

from tests.test_local_main_sync import GitWorld


class UnreadableGitdirTests(GitWorld):
    """A worktree list entry for main whose per-worktree git dir cannot be read."""

    def test_an_undecodable_gitdir_registration_is_refused(self) -> None:
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        gitdir = Path(self.git(linked, "rev-parse", "--absolute-git-dir").stdout.strip())
        # A trailing byte that is not UTF-8. Git still lists ``branch refs/heads/main``.
        # Python's read of this file raises UnicodeDecodeError, so the admin lookup misses.
        (gitdir / "gitdir").write_bytes(b"/no/such/linked/.git\xff")

        status = self.tool("status", "--no-fetch")
        self.assert_tool(status, 1)
        self.assertIn("checked out in ", status.stdout)
        self.assertNotIn("not checked out in any worktree", status.stdout)
        self.assertNotIn("No such file or directory", status.stderr)

        refusal = "its git dir could not be read, so an in-progress rebase of main could not be ruled out. Nothing was changed."
        dry = self.tool("repair", "--no-fetch")
        self.assert_tool(dry, 1)
        self.assertIn("checked out in ", dry.stdout)
        self.assertNotIn("not checked out in any worktree", dry.stdout)
        self.assertIn(refusal, dry.stdout)
        self.assertNotIn("update-ref", dry.stdout)
        self.assertNotIn("its directory is gone", dry.stdout)
        self.assertNotIn("reset --keep", dry.stdout)

        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 1)
        self.assertIn(refusal, applied.stdout)
        self.assertNotIn("update-ref", applied.stdout)
        self.assertNotIn("REFUSED by git", applied.stdout)
        self.assertEqual(self.sha(self.work, "main"), local, "main's ref must stay; the git dir was never read")
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.backups(), [])
        self.assertEqual(self.sha(self.work, "HEAD"), local, "the topic checkout stays where it was")


if __name__ == "__main__":
    import unittest

    unittest.main()
