#!/usr/bin/env python3
"""A rebase of main detaches HEAD, and repair must still refuse it.

``repair`` refuses an operation in progress only in the checkout ``main_checkout`` returns. A rebase's
worktree list says ``detached``, not ``branch refs/heads/main``, so before the lookup also read
``rebase-merge/head-name`` and ``rebase-apply/head-name`` the tool reported main checked out nowhere
and ``git update-ref`` moved ``refs/heads/main`` while the rebase was still running. ``IN_PROGRESS``
already names both directories; the refusal never reached them.

A plain ``git switch --detach``, and a rebase of some other branch, are still "checked out nowhere":
repair levels main with ``update-ref`` and leaves that worktree alone.

A detached worktree whose directory has been removed stays in ``git worktree list`` until prune. The
lookup must not die on that path, and must still refuse when the removed worktree is the one rebasing
main (its ``head-name`` remains under the common git dir). An inherited ``GIT_DIR`` names one git dir;
the lookup ignores it, or a rebase in another worktree is invisible and ``update-ref`` moves main.

``git worktree list`` also drops a worktree whose ``gitdir`` file is missing, empty, or unreadable. The
rebase marker remains under the common git dir. Repair must still refuse, or ``update-ref`` moves main
and ``git rebase --continue`` cannot lock it. The same drop while that worktree's ``HEAD`` is
``ref: refs/heads/main`` must also refuse: the checkout is still on main, and moving the ref leaves its
index as a staged revert of upstream. The next commit records that revert. A dropped worktree whose
``HEAD`` names another branch is still leveled with ``update-ref``. A linked worktree with a readable
``gitdir`` that has main checked out is leveled with ``reset --keep``. A registration that still says
``branch refs/heads/main`` after the directory was moved or deleted is refused: ``mv`` leaves a live
checkout, and ``update-ref`` would stage a revert of upstream there. ``git worktree repair`` in the moved
directory lets a later repair ``reset --keep`` there. After ``git worktree prune``, repair levels a deleted
one with ``update-ref``. A directory created again at that path is refused when it is not a worktree of
this repository: an empty directory would make ``reset`` walk up into the enclosing checkout, and a
different clone there would have its own branch moved to ``origin/main``.
"""

from __future__ import annotations

import shutil
from pathlib import Path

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

    def test_a_deleted_detached_worktree_does_not_block_repair(self) -> None:
        """``git -C`` on a removed path raises FileNotFoundError. Status and repair must still run."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        stale = self.root / "stale"
        self.git(self.work, "worktree", "add", "--detach", "-q", str(stale), "HEAD")
        shutil.rmtree(stale)
        status = self.tool("status", "--no-fetch")
        self.assert_tool(status, 1)
        self.assertIn("not checked out in any worktree", status.stdout)
        self.assertNotIn("No such file or directory", status.stderr)
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn("not checked out in any worktree", proc.stdout)
        self.assertIn("update-ref", proc.stdout)
        self.assertEqual(self.sha(self.work, "HEAD"), local, "the topic checkout stays where it was")
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertTrue(self.backups())

    def test_a_removed_worktree_that_had_main_checked_out_is_refused_until_pruned(self) -> None:
        """Deleting the directory looks the same as moving it. The ref stays until prune drops the registration."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        shutil.rmtree(linked)
        dry = self.tool("repair", "--no-fetch")
        self.assert_tool(dry, 1)
        self.assertIn("that directory is gone", dry.stdout)
        self.assertIn("Nothing was changed", dry.stdout)
        self.assertNotIn("update-ref", dry.stdout)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.backups(), [])
        self.git(self.work, "worktree", "prune")
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn("update-ref", proc.stdout)
        self.assertNotIn("reset --keep origin/main", proc.stdout)
        self.assertEqual(self.sha(self.work, "HEAD"), local, "the topic checkout stays where it was")
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertTrue(self.backups())

    def test_a_removed_worktree_rebasing_main_is_still_refused(self) -> None:
        """Deleting the directory does not delete ``worktrees/<id>/rebase-merge/head-name``."""
        local = self._conflict()
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        self._rebase_stops_in(linked)
        gitdir = Path(self.git(linked, "rev-parse", "--absolute-git-dir").stdout.strip())
        shutil.rmtree(linked)
        self.assertEqual((gitdir / "rebase-merge" / "head-name").read_text().strip(), "refs/heads/main")
        dry = self.tool("repair", "--no-fetch")
        self.assert_tool(dry, 1)
        self.assertIn(str(linked), dry.stdout)
        self.assertIn("an operation in progress (rebase-merge)", dry.stdout)
        self.assertNotIn("update-ref", dry.stdout)
        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 1)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.backups(), [])
        self.assertTrue((gitdir / "rebase-merge").is_dir())

    def test_a_truncated_gitdir_file_does_not_hide_a_rebase_of_main(self) -> None:
        """An empty ``gitdir`` file makes ``git worktree list`` omit the worktree. The rebase stays on disk."""
        local = self._conflict()
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        self._rebase_stops_in(linked)
        gitdir = Path(self.git(linked, "rev-parse", "--absolute-git-dir").stdout.strip())
        (gitdir / "gitdir").write_bytes(b"")
        self.assertNotIn(str(linked), self.git(self.work, "worktree", "list", "--porcelain").stdout)
        self.assertEqual((gitdir / "rebase-merge" / "head-name").read_text().strip(), "refs/heads/main")
        dry = self.tool("repair", "--no-fetch")
        self.assert_tool(dry, 1)
        self.assertIn("REFUSED:", dry.stdout)
        self.assertIn("an operation in progress (rebase-merge)", dry.stdout)
        self.assertIn("Nothing was changed", dry.stdout)
        self.assertNotIn("update-ref", dry.stdout)
        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 1)
        self.assertEqual(self.sha(self.work, "main"), local, "main's ref must stay where the rebase started it")
        self.assertEqual(self.backups(), [])
        self.assertTrue((gitdir / "rebase-merge").is_dir())
        self.assertIn("<<<<<<<", (linked / "upstream.txt").read_text())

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

    def test_a_truncated_gitdir_file_does_not_hide_a_checkout_of_main(self) -> None:
        """An empty ``gitdir`` file drops the worktree. ``HEAD`` still says main, so the ref must not move."""
        local, upstream, linked, gitdir = self._diverge_onto_linked_main()
        (gitdir / "gitdir").write_bytes(b"")
        self.assertNotIn(str(linked), self.git(self.work, "worktree", "list", "--porcelain").stdout)
        self.assertEqual((gitdir / "HEAD").read_text().strip(), "ref: refs/heads/main")
        dry = self.tool("repair", "--no-fetch")
        self.assert_tool(dry, 1)
        self.assertIn("has main checked out", dry.stdout)
        self.assertIn("Nothing was changed", dry.stdout)
        self.assertNotIn("update-ref", dry.stdout)
        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 1)
        self.assertEqual(self.sha(self.work, "main"), local, "main's ref must stay; the checkout still has it")
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.backups(), [])
        self.assertEqual(self.git(linked, "status", "--porcelain=v1").stdout, "")

    def test_an_unreadable_gitdir_file_does_not_hide_a_checkout_of_main(self) -> None:
        """Mode 000 on ``gitdir`` also drops the worktree. Prune would delete the live admin dir."""
        local, _upstream, linked, gitdir = self._diverge_onto_linked_main()
        record = gitdir / "gitdir"
        record.chmod(0)
        try:
            self.assertNotIn(str(linked), self.git(self.work, "worktree", "list", "--porcelain").stdout)
            applied = self.tool("repair", "--apply", "--no-fetch")
            self.assert_tool(applied, 1)
            self.assertIn("has main checked out", applied.stdout)
            self.assertNotIn("update-ref", applied.stdout)
            self.assertEqual(self.sha(self.work, "main"), local)
            self.assertEqual(self.backups(), [])
            self.assertEqual(self.git(linked, "status", "--porcelain=v1").stdout, "")
        finally:
            record.chmod(0o644)

    def test_an_unlisted_worktree_on_another_branch_still_moves_main(self) -> None:
        """A dropped worktree whose ``HEAD`` is not main does not hold the ref."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        self.git(self.work, "branch", "side")
        side = self.root / "side"
        self.git(self.work, "worktree", "add", "-q", str(side), "side")
        side_gitdir = Path(self.git(side, "rev-parse", "--absolute-git-dir").stdout.strip())
        (side_gitdir / "gitdir").write_bytes(b"")
        self.assertNotIn(str(side), self.git(self.work, "worktree", "list", "--porcelain").stdout)
        self.assertEqual((side_gitdir / "HEAD").read_text().strip(), "ref: refs/heads/side")
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn("update-ref", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertNotEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.sha(self.work, "HEAD"), self.sha(self.work, "topic"))
        self.assertTrue(self.backups())

    def test_a_linked_worktree_with_a_readable_gitdir_still_resets_main(self) -> None:
        """The registry check must not refuse a listed checkout of main. ``reset --keep`` runs there."""
        _local, upstream, linked, gitdir = self._diverge_onto_linked_main()
        self.assertIn(str(linked), self.git(self.work, "worktree", "list", "--porcelain").stdout)
        self.assertTrue((gitdir / "gitdir").read_bytes().strip())
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(f"git -C {linked} reset --keep origin/main", proc.stdout)
        self.assertNotIn("has main checked out, but its gitdir", proc.stdout)
        self.assertEqual(self.sha(linked, "HEAD"), upstream)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertTrue(self.backups())
        self.assertTrue((linked / "upstream.txt").is_file())
        self.assertFalse((linked / "local.txt").exists())

    def test_a_moved_worktree_that_has_main_checked_out_is_refused(self) -> None:
        """``mv`` keeps a live checkout whose ``HEAD`` is main. ``update-ref`` would stage a revert there."""
        local, upstream, linked, _gitdir = self._diverge_onto_linked_main()
        moved = self.root / "linked-moved"
        linked.rename(moved)
        listed = self.git(self.work, "worktree", "list", "--porcelain").stdout
        self.assertIn(str(linked), listed)
        self.assertNotIn(str(moved), listed)
        dry = self.tool("repair", "--no-fetch")
        self.assert_tool(dry, 1)
        self.assertIn("that directory is gone", dry.stdout)
        self.assertIn("Nothing was changed", dry.stdout)
        self.assertNotIn("update-ref", dry.stdout)
        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 1)
        self.assertEqual(self.sha(self.work, "main"), local, "main's ref must stay; the moved checkout still has it")
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.backups(), [])
        self.assertEqual(self.git(moved, "status", "--porcelain=v1").stdout, "")
        self.git(moved, "worktree", "repair")
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(f"git -C {moved} reset --keep origin/main", proc.stdout)
        self.assertEqual(self.sha(moved, "HEAD"), upstream)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.git(moved, "status", "--porcelain=v1").stdout, "")
        self.assertTrue((moved / "upstream.txt").is_file())
        self.assertFalse((moved / "local.txt").exists())
        self.assertTrue(self.backups())

    def test_a_different_clone_at_the_registered_path_is_not_reset(self) -> None:
        """The old path exists again as another clone. ``reset --keep`` would move that clone's branch."""
        local, upstream, linked, _gitdir = self._diverge_onto_linked_main()
        self.write(self.work, "topic.txt", "topic\n")
        self.commit_all(self.work, "topic only")
        topic = self.sha(self.work, "HEAD")
        moved = self.root / "linked-moved"
        linked.rename(moved)
        self.git(self.root, "clone", "-q", str(self.origin), str(linked))
        self.identify(linked)
        self.git(linked, "switch", "-q", "-c", "feature")
        self.write(linked, "foreign.txt", "keep\n")
        self.commit_all(linked, "foreign only")
        foreign = self.sha(linked, "HEAD")
        listed = self.git(self.work, "worktree", "list", "--porcelain").stdout
        self.assertIn(str(linked), listed)
        self.assertIn("branch refs/heads/main", listed)
        for args in (("repair", "--no-fetch"), ("repair", "--apply", "--no-fetch")):
            proc = self.tool(*args)
            self.assert_tool(proc, 1)
            self.assertIn("not a worktree of this repository", proc.stdout)
            self.assertIn("Nothing was changed", proc.stdout)
            self.assertNotIn("Plan:", proc.stdout)
            self.assertNotIn("reset --keep", proc.stdout)
            self.assertNotIn("update-ref", proc.stdout)
        self.assertEqual(self.sha(linked, "HEAD"), foreign)
        self.assertEqual(self.sha(linked, "feature"), foreign)
        self.assertTrue((linked / "foreign.txt").is_file())
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.sha(self.work, "topic"), topic)
        self.assertTrue((self.work / "topic.txt").is_file())
        self.assertEqual(self.backups(), [])
        self.git(moved, "worktree", "repair")
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(f"git -C {moved} reset --keep origin/main", proc.stdout)
        self.assertEqual(self.sha(moved, "HEAD"), upstream)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.sha(linked, "HEAD"), foreign, "the other clone's branch stays")
        self.assertTrue((linked / "foreign.txt").is_file())
        self.assertEqual(self.sha(self.work, "topic"), topic)
        self.assertTrue(self.backups())

    def test_a_recreated_nested_directory_does_not_reset_the_enclosing_branch(self) -> None:
        """The old path is a directory again, with no ``.git``. ``reset`` would move ``topic``."""
        local, upstream, inside, topic = self._diverge_onto_nested_main()
        moved = self.root / "inside-moved"
        inside.rename(moved)
        inside.mkdir()
        dry = self.tool("repair", "--no-fetch")
        self.assert_tool(dry, 1)
        self.assertIn("not a worktree of this repository", dry.stdout)
        self.assertNotIn("reset --keep", dry.stdout)
        self.assertNotIn("update-ref", dry.stdout)
        applied = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(applied, 1)
        self.assertEqual(self.sha(self.work, "topic"), topic)
        self.assertEqual(self.sha(self.work, "HEAD"), topic)
        self.assertTrue((self.work / "topic.txt").is_file())
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.backups(), [])
        self.git(moved, "worktree", "repair")
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(f"git -C {moved} reset --keep origin/main", proc.stdout)
        self.assertEqual(self.sha(moved, "HEAD"), upstream)
        self.assertEqual(self.sha(self.work, "topic"), topic)
        self.assertTrue((self.work / "topic.txt").is_file())

    def test_a_nested_worktree_that_has_main_checked_out_still_resets_there(self) -> None:
        """A real ``.git`` file inside the clone is that worktree. ``reset`` must not touch ``topic``."""
        _local, upstream, inside, topic = self._diverge_onto_nested_main()
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(f"git -C {inside} reset --keep origin/main", proc.stdout)
        self.assertEqual(self.sha(inside, "HEAD"), upstream)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.sha(self.work, "topic"), topic)
        self.assertEqual(self.sha(self.work, "HEAD"), topic)
        self.assertTrue((self.work / "topic.txt").is_file())
        self.assertTrue((inside / "upstream.txt").is_file())
        self.assertFalse((inside / "local.txt").exists())

    def _diverge_onto_nested_main(self) -> tuple[str, str, Path, str]:
        """Local main diverged, primary on ``topic`` with its own commit, ``main`` checked out inside the clone."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        self.write(self.work, "topic.txt", "topic\n")
        self.commit_all(self.work, "topic only")
        topic = self.sha(self.work, "HEAD")
        inside = self.work / ".worktrees" / "inside"
        self.git(self.work, "worktree", "add", "-q", str(inside), "main")
        return local, upstream, inside, topic

    def test_an_inherited_git_dir_does_not_hide_a_linked_rebase_of_main(self) -> None:
        """``GIT_DIR`` pointing at the primary git dir used to make the linked rebase invisible."""
        local = self._conflict()
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        self._rebase_stops_in(linked)
        primary = self.git(self.work, "rev-parse", "--absolute-git-dir").stdout.strip()
        proc = self.tool("repair", "--apply", "--no-fetch", extra={"GIT_DIR": primary})
        self.assert_tool(proc, 1)
        self.assertIn("an operation in progress (rebase-merge)", proc.stdout)
        self.assertNotIn("update-ref", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.backups(), [])
        self.assertIn("<<<<<<<", (linked / "upstream.txt").read_text())

    def _rebase_stops_in(self, repo: Path) -> None:
        proc = self.git(repo, "rebase", "origin/main", check=False)
        self.assertNotEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("CONFLICT", proc.stdout + proc.stderr)


if __name__ == "__main__":
    import unittest

    unittest.main()
