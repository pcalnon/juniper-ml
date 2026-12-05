#!/usr/bin/env python3
"""Repair must still refuse a rebase of main that ``git worktree list`` cannot see.

``_rebase_hold_in_registry`` is the scan that runs after the per-checkout check. Git omits a linked
worktree whose ``gitdir`` file is missing or unreadable, the same way it omits an empty one. The
rebase marker stays under ``worktrees/<id>/``. The one test on the empty-file merge backend does not
reach the other arms: the apply backend, a ``head-name`` that cannot be read, a marker that names
another branch, a marker directory with no ``head-name``, or a registry directory that cannot be
listed. Each of those, done wrong, either moves ``refs/heads/main`` under a live rebase or refuses
a repair that should level main.

The refusal from this scan says ``on main``. The per-checkout refusal does not, so a test that only
matched ``an operation in progress`` would stay green if the scan were deleted and the worktree were
still listed.
"""

from __future__ import annotations

import stat
from pathlib import Path

from tests.test_local_main_sync import GitWorld


class RegistryHoldTests(GitWorld):
    """The registry scan, on the same throwaway origin/seed/work fixture."""

    def _conflict(self) -> str:
        """One local commit and one upstream commit that both add ``upstream.txt``. Returns the local sha."""
        local = self.local_commit("upstream.txt", "local\n", "local only")
        self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        return local

    def _leave_main(self, local: str) -> str:
        """Check ``topic`` out in the primary worktree so a repair that does not refuse uses ``update-ref``."""
        self.git(self.work, "switch", "-q", "-c", "topic")
        self.assertNotEqual(self.git(self.work, "symbolic-ref", "--short", "HEAD").stdout.strip(), "main")
        return local

    def _common(self) -> Path:
        return Path(self.git(self.work, "rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip())

    def _linked_rebase_of_main(self, *rebase_args: str) -> tuple[str, Path, Path]:
        """A conflicted rebase of main in a linked worktree. Returns (local sha, checkout, git dir)."""
        local = self._leave_main(self._conflict())
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        proc = self.git(linked, "rebase", *rebase_args, "origin/main", check=False)
        self.assertNotEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("CONFLICT", proc.stdout + proc.stderr)
        gitdir = Path(self.git(linked, "rev-parse", "--absolute-git-dir").stdout.strip())
        self.assertEqual((gitdir / "rebase-merge" / "head-name").read_text().strip() if not rebase_args else (gitdir / "rebase-apply" / "head-name").read_text().strip(), "refs/heads/main")
        return local, linked, gitdir

    def _assert_omitted(self, linked: Path) -> None:
        listed = self.git(self.work, "worktree", "list", "--porcelain").stdout
        self.assertNotIn(str(linked), listed, "the fixture must drop the worktree, or the per-checkout check is what refuses")

    def _assert_registry_refused(self, local: str, needle: str) -> None:
        dry = self.tool("repair", "--no-fetch")
        self.assert_tool(dry, 1)
        self.assertIn("REFUSED:", dry.stdout)
        self.assertIn(needle, dry.stdout)
        self.assertNotIn("update-ref", dry.stdout)
        self.assertNotIn("Plan:", dry.stdout)
        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 1)
        self.assertIn(needle, applied.stdout)
        self.assertEqual(self.sha(self.work, "main"), local, "main's ref must stay where the rebase started it")
        self.assertEqual(self.backups(), [])

    def _restore(self, path: Path, mode: int) -> None:
        def restore() -> None:
            try:
                path.chmod(mode)
            except OSError:
                pass

        self.addCleanup(restore)

    def test_a_missing_gitdir_file_does_not_hide_a_rebase_of_main(self) -> None:
        """Deleting ``gitdir`` makes ``git worktree list`` omit the worktree. ``head-name`` is still there."""
        local, linked, gitdir = self._linked_rebase_of_main()
        (gitdir / "gitdir").unlink()
        self._assert_omitted(linked)
        self._assert_registry_refused(local, "an operation in progress (rebase-merge) on main")
        self.assertTrue((gitdir / "rebase-merge").is_dir())
        self.assertIn("<<<<<<<", (linked / "upstream.txt").read_text())

    def test_an_unreadable_gitdir_file_does_not_hide_a_rebase_of_main(self) -> None:
        """Mode 000 on ``gitdir`` omits the worktree too. An empty-file-only check would not see it."""
        local, linked, gitdir = self._linked_rebase_of_main()
        gitdir_file = gitdir / "gitdir"
        self._restore(gitdir_file, gitdir_file.stat().st_mode)
        gitdir_file.chmod(0)
        self._assert_omitted(linked)
        self._assert_registry_refused(local, "an operation in progress (rebase-merge) on main")
        gitdir_file.chmod(stat.S_IRUSR | stat.S_IWUSR)
        self.assertIn("<<<<<<<", (linked / "upstream.txt").read_text())

    def test_a_dropped_apply_backend_rebase_of_main_is_refused(self) -> None:
        """The visible apply-backend test never reaches the scan. Dropping ``rebase-apply`` there still passes it."""
        local, linked, gitdir = self._linked_rebase_of_main("--apply")
        (gitdir / "gitdir").write_bytes(b"")
        self._assert_omitted(linked)
        self.assertTrue((gitdir / "rebase-apply").is_dir())
        self._assert_registry_refused(local, "an operation in progress (rebase-apply) on main")
        self.assertIn("<<<<<<<", (linked / "upstream.txt").read_text())

    def test_an_undecodable_head_name_refuses_rather_than_moving_main(self) -> None:
        """A byte that is not UTF-8 is not ``refs/heads/main`` and not proof that the rebase is some other branch."""
        local, linked, gitdir = self._linked_rebase_of_main()
        (gitdir / "gitdir").write_bytes(b"")
        self._assert_omitted(linked)
        (gitdir / "rebase-merge" / "head-name").write_bytes(b"\xff")
        self._assert_registry_refused(local, "its head-name could not be read")
        self.assertTrue((gitdir / "rebase-merge").is_dir())

    def test_an_unreadable_head_name_refuses_rather_than_moving_main(self) -> None:
        """``PermissionError`` is not ``FileNotFoundError``. Continuing on every ``OSError`` would ``update-ref``."""
        local, linked, gitdir = self._linked_rebase_of_main()
        (gitdir / "gitdir").write_bytes(b"")
        self._assert_omitted(linked)
        head = gitdir / "rebase-merge" / "head-name"
        self._restore(head, head.stat().st_mode)
        head.chmod(0)
        self._assert_registry_refused(local, "its head-name could not be read")
        head.chmod(stat.S_IRUSR | stat.S_IWUSR)

    def test_a_dropped_worktree_rebasing_another_branch_does_not_hold_main(self) -> None:
        """``head-name`` is ``refs/heads/other``. The scan must keep looking, not refuse every marker."""
        local = self._leave_main(self._conflict())
        upstream = self.sha(self.work, "origin/main")
        self.git(self.work, "branch", "other")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "other")
        proc = self.git(linked, "rebase", "origin/main", check=False)
        self.assertNotEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("CONFLICT", proc.stdout + proc.stderr)
        gitdir = Path(self.git(linked, "rev-parse", "--absolute-git-dir").stdout.strip())
        self.assertEqual((gitdir / "rebase-merge" / "head-name").read_text().strip(), "refs/heads/other")
        (gitdir / "gitdir").write_bytes(b"")
        self._assert_omitted(linked)
        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 0)
        self.assertIn("update-ref", applied.stdout)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertNotEqual(self.sha(self.work, "main"), local)
        self.assertTrue((gitdir / "rebase-merge").is_dir())
        self.assertIn("<<<<<<<", (linked / "upstream.txt").read_text())
        self.assertTrue(self.backups())

    def test_a_topic_marker_checked_before_an_apply_hold_of_main_still_refuses(self) -> None:
        """Same admin directory: ``rebase-merge`` names topic, ``rebase-apply`` names main. The first miss must not stop the scan."""
        local = self._leave_main(self._conflict())
        hold = self._common() / "worktrees" / "hold"
        (hold / "rebase-merge").mkdir(parents=True)
        (hold / "rebase-merge" / "head-name").write_text("refs/heads/topic\n")
        (hold / "rebase-apply").mkdir()
        (hold / "rebase-apply" / "head-name").write_text("refs/heads/main\n")
        (hold / "gitdir").write_bytes(b"")
        self._assert_registry_refused(local, "an operation in progress (rebase-apply) on main")

    def test_a_marker_directory_without_head_name_does_not_hold_main(self) -> None:
        """A missing ``head-name`` is not an unreadable one. Refusing it would block repair on an empty marker directory."""
        local = self._leave_main(self._conflict())
        upstream = self.sha(self.work, "origin/main")
        hold = self._common() / "worktrees" / "hold"
        (hold / "rebase-merge").mkdir(parents=True)
        (hold / "rebase-apply").mkdir()
        (hold / "gitdir").write_bytes(b"")
        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 0)
        self.assertIn("update-ref", applied.stdout)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertNotEqual(self.sha(self.work, "main"), local)
        self.assertTrue(self.backups())

    def test_an_unreadable_worktree_registry_refuses_repair(self) -> None:
        """If the scan cannot list ``worktrees/``, it cannot prove main is free. Continuing would ``update-ref``."""
        local = self._leave_main(self._conflict())
        registry = self._common() / "worktrees"
        registry.mkdir(exist_ok=True)
        mode = registry.stat().st_mode
        self._restore(registry, mode)
        registry.chmod(0)
        try:
            self._assert_registry_refused(local, "the worktree registry could not be read")
        finally:
            registry.chmod(mode)


if __name__ == "__main__":
    import unittest

    unittest.main()
