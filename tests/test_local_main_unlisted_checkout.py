#!/usr/bin/env python3
"""Repair must not move main when a dropped worktree still has it checked out.

``git worktree list`` omits a linked worktree whose ``gitdir`` file is missing, empty, or not a
path it can use. ``_worktree_registry_hold`` then reads that admin directory's ``HEAD``. The tests
next to the fix cover an empty ``gitdir`` and a mode-000 ``gitdir``, both with ``HEAD`` still
exactly ``ref: refs/heads/main``. They do not cover the other arms of that read:

- deleting ``gitdir`` (``OSError``, not an empty read);
- a ``gitdir`` of only spaces, which git still lists as ``branch refs/heads/main`` with a blank
  worktree path (``Path("")`` is ``.``, and ``.`` is a directory, so the missing-directory
  ``update-ref`` plan does not apply);
- a ``HEAD`` that is not valid UTF-8, or that this process cannot read (fail closed);
- a missing ``HEAD`` (``FileNotFoundError`` is an ``OSError``, and it must not take the fail-closed
  arm);
- a ``HEAD`` of ``ref: refs/heads/mainline``, which contains ``refs/heads/main`` but is not it;
- a conflicted merge, which leaves ``HEAD`` symbolic to main and keeps ``MERGE_HEAD``.

A wrong arm either ``update-ref``s main under that checkout, or refuses a repair that should level
main.
"""

from __future__ import annotations

import os
import stat
from pathlib import Path

from tests.test_local_main_sync import GitWorld


class UnlistedCheckoutTests(GitWorld):
    """The ``HEAD`` half of the registry scan, on the same throwaway origin/seed/work fixture."""

    def _linked_main(self) -> tuple[str, str, Path, Path]:
        """Local main diverged, primary on ``topic``, ``main`` checked out in a linked worktree."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        gitdir = Path(self.git(linked, "rev-parse", "--absolute-git-dir").stdout.strip())
        self.assertEqual((gitdir / "HEAD").read_text(encoding="utf-8").strip(), "ref: refs/heads/main")
        return local, upstream, linked, gitdir

    def _assert_omitted(self, linked: Path) -> None:
        listed = self.git(self.work, "worktree", "list", "--porcelain").stdout
        self.assertNotIn(str(linked), listed, "the fixture must drop the worktree, or the per-checkout check is what refuses")

    def _assert_checkout_held(self, local: str, upstream: str, linked: Path, *, clean: bool) -> None:
        self._assert_omitted(linked)
        dry = self.tool("repair", "--no-fetch")
        self.assert_tool(dry, 1)
        self.assertIn("has main checked out", dry.stdout)
        self.assertIn("Nothing was changed", dry.stdout)
        self.assertNotIn("update-ref", dry.stdout)
        self.assertNotIn("Plan:", dry.stdout)
        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 1)
        self.assertIn("has main checked out", applied.stdout)
        self.assertNotIn("update-ref", applied.stdout)
        self.assertEqual(self.sha(self.work, "main"), local, "main's ref must stay; the checkout still has it")
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.backups(), [])
        if clean:
            self.assertEqual(self.git(linked, "status", "--porcelain=v1").stdout, "")

    def _assert_head_unreadable(self, local: str, upstream: str, linked: Path) -> None:
        self._assert_omitted(linked)
        needle = "its HEAD could not be read"
        dry = self.tool("repair", "--no-fetch")
        self.assert_tool(dry, 1)
        self.assertIn(needle, dry.stdout)
        self.assertIn("a checkout of main could not be ruled out", dry.stdout)
        self.assertNotIn("update-ref", dry.stdout)
        self.assertNotIn("Plan:", dry.stdout)
        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 1)
        self.assertIn(needle, applied.stdout)
        self.assertNotIn("update-ref", applied.stdout)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.backups(), [])

    def _assert_main_moved(self, local: str, upstream: str, linked: Path) -> None:
        self._assert_omitted(linked)
        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 0)
        self.assertIn("update-ref", applied.stdout)
        self.assertNotIn("has main checked out", applied.stdout)
        self.assertNotIn("HEAD could not be read", applied.stdout)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertNotEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.sha(self.work, "HEAD"), self.sha(self.work, "topic"))
        self.assertTrue(self.backups())

    def _restore(self, path: Path, mode: int) -> None:
        def restore() -> None:
            try:
                path.chmod(mode)
            except OSError:
                pass

        self.addCleanup(restore)

    def test_a_missing_gitdir_file_does_not_hide_a_checkout_of_main(self) -> None:
        """Deleting ``gitdir`` is an ``OSError``, not an empty read. The checkout is still on main."""
        local, upstream, linked, gitdir = self._linked_main()
        (gitdir / "gitdir").unlink()
        self.assertFalse((gitdir / "gitdir").exists())
        self._assert_checkout_held(local, upstream, linked, clean=True)

    def test_a_whitespace_gitdir_file_is_not_a_blank_path_to_reset(self) -> None:
        """Git keeps the registration and leaves the worktree path blank.

        ``Path("")`` is ``.``, and ``.`` is a directory, so a failed git-dir lookup must refuse on
        its own. Treating that failure as "nothing in progress" would ``reset --keep`` in the
        tool's cwd. An empty ``gitdir`` file is a different shape: git drops the registration and
        the ``HEAD`` scan refuses it.
        """
        local, upstream, linked, gitdir = self._linked_main()
        (gitdir / "gitdir").write_bytes(b"   \n")
        porcelain = self.git(self.work, "worktree", "list", "--porcelain").stdout
        self.assertNotIn(str(linked), porcelain)
        self.assertIn("worktree \n", porcelain)
        self.assertIn("branch refs/heads/main\n", porcelain)
        needle = "is registered as a worktree but its git dir could not be read"
        dry = self.tool("repair", "--no-fetch")
        self.assert_tool(dry, 1)
        self.assertIn("checked out in .", dry.stdout)
        self.assertIn(needle, dry.stdout)
        self.assertNotIn("update-ref", dry.stdout)
        self.assertNotIn("reset --keep", dry.stdout)
        self.assertNotIn("its directory is gone", dry.stdout)
        self.assertNotIn("Plan:", dry.stdout)
        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 1)
        self.assertIn(needle, applied.stdout)
        self.assertNotIn("update-ref", applied.stdout)
        self.assertNotIn("reset --keep", applied.stdout)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.backups(), [])
        self.assertEqual(self.git(linked, "status", "--porcelain=v1").stdout, "")

    def test_an_undecodable_head_on_an_unlisted_worktree_is_refused(self) -> None:
        """A ``HEAD`` that is not UTF-8 is not proof the checkout is some other branch."""
        local, upstream, linked, gitdir = self._linked_main()
        (gitdir / "gitdir").write_bytes(b"")
        (gitdir / "HEAD").write_bytes(b"\xff")
        self._assert_head_unreadable(local, upstream, linked)

    def test_an_unreadable_head_on_an_unlisted_worktree_is_refused(self) -> None:
        """``PermissionError`` is an ``OSError``, and it is not ``FileNotFoundError``.

        Continuing on every ``OSError`` would ``update-ref`` while the bytes of ``HEAD`` were never
        read. The byte that is not UTF-8 does not exercise this arm.
        """
        local, upstream, linked, gitdir = self._linked_main()
        (gitdir / "gitdir").write_bytes(b"")
        head = gitdir / "HEAD"
        self._restore(head, head.stat().st_mode)
        head.chmod(0)
        self.assertFalse(os.access(head, os.R_OK), "mode 000 must be unreadable, or this is not the PermissionError arm")
        try:
            self._assert_head_unreadable(local, upstream, linked)
        finally:
            head.chmod(stat.S_IRUSR | stat.S_IWUSR)

    def test_a_missing_head_on_an_unlisted_worktree_does_not_hold_main(self) -> None:
        """A missing ``HEAD`` is ``FileNotFoundError``. That subclass of ``OSError`` must not refuse."""
        local, upstream, linked, gitdir = self._linked_main()
        (gitdir / "gitdir").write_bytes(b"")
        (gitdir / "HEAD").unlink()
        self.assertFalse((gitdir / "HEAD").exists())
        self._assert_main_moved(local, upstream, linked)

    def test_an_unlisted_worktree_on_mainline_still_moves_main(self) -> None:
        """``ref: refs/heads/mainline`` contains ``refs/heads/main`` and is not that ref."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        self.git(self.work, "branch", "mainline")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "mainline")
        gitdir = Path(self.git(linked, "rev-parse", "--absolute-git-dir").stdout.strip())
        self.assertEqual((gitdir / "HEAD").read_text(encoding="utf-8").strip(), "ref: refs/heads/mainline")
        (gitdir / "gitdir").write_bytes(b"")
        self._assert_main_moved(local, upstream, linked)

    def test_a_merge_on_main_in_an_unlisted_worktree_is_refused(self) -> None:
        """A merge leaves ``HEAD`` as ``ref: refs/heads/main`` and adds ``MERGE_HEAD``.

        The per-checkout check never sees an omitted worktree, so it cannot refuse on ``MERGE_HEAD``.
        Moving the ref would leave the conflicted index as a commit on top of upstream.
        """
        local = self.local_commit("upstream.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        gitdir = Path(self.git(linked, "rev-parse", "--absolute-git-dir").stdout.strip())
        proc = self.git(linked, "merge", "--no-edit", "origin/main", check=False)
        self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue((gitdir / "MERGE_HEAD").is_file())
        self.assertEqual((gitdir / "HEAD").read_text(encoding="utf-8").strip(), "ref: refs/heads/main")
        self.assertIn("<<<<<<<", (linked / "upstream.txt").read_text())
        (gitdir / "gitdir").write_bytes(b"")
        self._assert_checkout_held(local, upstream, linked, clean=False)
        self.assertTrue((gitdir / "MERGE_HEAD").is_file(), "the merge is left for its owner to finish or abort")
        self.assertIn("<<<<<<<", (linked / "upstream.txt").read_text())
        self.assertNotEqual(self.sha(self.work, "main"), upstream)


if __name__ == "__main__":
    import unittest

    unittest.main()
