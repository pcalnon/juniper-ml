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
the lookup ignores it, or a rebase in another worktree is invisible and ``update-ref`` moves main. The repair
commands ignore it too, or ``merge --ff-only`` fast-forwards the branch that git dir has checked out.

A directory created again at a registered checkout of main, inside the clone and with no ``.git`` file, is refused.
``reset`` or ``merge`` there walks up into the clone and moves the branch checked out there. An empty ``.git``
directory is not a repository, so git walks up the same way. A ``.git`` file that names the enclosing git dir
keeps this path as the toplevel while ``HEAD`` is still the enclosing branch. A ``.git`` symlink to that git dir
is refused the same way. ``HEAD`` being ``refs/heads/main`` is not enough on its own: a bare git dir has no work
tree, so ``show-toplevel`` fails, and a repository whose ``core.worktree`` is a different directory reports that
path. Both are refused. A checkout registered under a symlink path, whose ``show-toplevel`` is the real path,
still resets, because ``realpath`` makes the two the same directory.

``git worktree list`` also drops a worktree whose ``gitdir`` file is missing, empty, or unreadable. The
rebase marker remains under the common git dir. Repair must still refuse, or ``update-ref`` moves main
and ``git rebase --continue`` cannot lock it. The same drop while that worktree's ``HEAD`` is
``ref: refs/heads/main`` must also refuse: the checkout is still on main, and moving the ref leaves its
index as a staged revert of upstream. The next commit records that revert. A dropped worktree whose
``HEAD`` names another branch is still leveled with ``update-ref``. A linked worktree with a readable
``gitdir`` that has main checked out is leveled with ``reset --keep``.
"""

from __future__ import annotations

import os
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

    def test_a_removed_worktree_that_had_main_checked_out_is_moved_with_update_ref(self) -> None:
        """The list still says ``branch refs/heads/main`` after the directory is deleted. reset cannot run there."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        shutil.rmtree(linked)
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn("its directory is gone", proc.stdout)
        self.assertIn("git update-ref", proc.stdout)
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

    def test_a_recreated_main_checkout_inside_the_clone_does_not_reset_the_enclosing_branch(self) -> None:
        """The directory exists again, with no ``.git``, so git would walk up into the primary checkout."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        self.write(self.work, "precious.txt", "topic only\n")
        self.commit_all(self.work, "precious topic")
        topic = self.sha(self.work, "HEAD")
        linked = self.work / ".worktrees" / "inside"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        shutil.rmtree(linked)
        linked.mkdir(parents=True)
        self.assertFalse((linked / ".git").exists())
        self.assertIn(str(linked), self.git(self.work, "worktree", "list", "--porcelain").stdout)
        for args in (("repair", "--no-fetch"), ("repair", "--apply", "--no-fetch")):
            proc = self.tool(*args)
            self.assert_tool(proc, 1)
            self.assertIn("has no .git file", proc.stdout)
            self.assertIn("Nothing was changed", proc.stdout)
            self.assertNotIn("update-ref", proc.stdout)
            self.assertNotIn("reset --keep", proc.stdout)
            self.assertNotIn("merge --ff-only", proc.stdout)
            self.assertNotIn("Plan:", proc.stdout)
        self.assertEqual(self.sha(self.work, "HEAD"), topic, "the topic commit must stay on the branch, not only in the reflog")
        self.assertTrue((self.work / "precious.txt").is_file())
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.backups(), [])

    def test_a_recreated_main_checkout_inside_the_clone_is_not_fast_forwarded_onto_another_branch(self) -> None:
        """Only-behind takes ``merge --ff-only``. The same empty directory must not fast-forward ``topic``."""
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        local = self.sha(self.work, "main")
        self.git(self.work, "switch", "-q", "-c", "topic")
        topic = self.sha(self.work, "HEAD")
        linked = self.work / ".worktrees" / "inside"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        shutil.rmtree(linked)
        linked.mkdir(parents=True)
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 1)
        self.assertIn("has no .git file", proc.stdout)
        self.assertNotIn("merge --ff-only", proc.stdout)
        self.assertEqual(self.sha(self.work, "HEAD"), topic)
        self.assertNotEqual(self.sha(self.work, "HEAD"), upstream)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertFalse((self.work / "upstream.txt").exists())
        self.assertEqual(self.backups(), [])

    def test_an_empty_git_directory_does_not_reset_the_enclosing_branch(self) -> None:
        """An empty ``.git`` exists, so the missing-file check passes, and git still walks up."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        self.write(self.work, "precious.txt", "topic only\n")
        self.commit_all(self.work, "precious topic")
        topic = self.sha(self.work, "HEAD")
        linked = self.work / ".worktrees" / "inside"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        shutil.rmtree(linked)
        linked.mkdir(parents=True)
        (linked / ".git").mkdir()
        self.assertTrue((linked / ".git").is_dir())
        for args in (("repair", "--no-fetch"), ("repair", "--apply", "--no-fetch")):
            proc = self.tool(*args)
            self.assert_tool(proc, 1)
            self.assertIn("do not use that directory as a checkout of main", proc.stdout)
            self.assertIn("Nothing was changed", proc.stdout)
            self.assertNotIn("reset --keep", proc.stdout)
            self.assertNotIn("merge --ff-only", proc.stdout)
            self.assertNotIn("Plan:", proc.stdout)
        self.assertEqual(self.sha(self.work, "HEAD"), topic, "the topic commit must stay on the branch, not only in the reflog")
        self.assertTrue((self.work / "precious.txt").is_file())
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.backups(), [])

    def test_a_gitfile_naming_the_enclosing_git_dir_does_not_reset_that_branch(self) -> None:
        """``show-toplevel`` is this path, but the gitfile names the primary git dir, so ``HEAD`` is ``topic``."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        self.write(self.work, "precious.txt", "topic only\n")
        self.commit_all(self.work, "precious topic")
        topic = self.sha(self.work, "HEAD")
        linked = self.work / ".worktrees" / "inside"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        primary = self.git(self.work, "rev-parse", "--absolute-git-dir").stdout.strip()
        shutil.rmtree(linked)
        linked.mkdir(parents=True)
        (linked / ".git").write_text(f"gitdir: {primary}\n")
        toplevel = self.git(linked, "rev-parse", "--path-format=absolute", "--show-toplevel").stdout.strip()
        self.assertEqual(os.path.realpath(toplevel), os.path.realpath(linked))
        self.assertEqual(self.git(linked, "symbolic-ref", "--quiet", "HEAD").stdout.strip(), "refs/heads/topic")
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 1)
        self.assertIn("do not use that directory as a checkout of main", proc.stdout)
        self.assertNotIn("reset --keep", proc.stdout)
        self.assertEqual(self.sha(self.work, "HEAD"), topic)
        self.assertTrue((self.work / "precious.txt").is_file())
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.backups(), [])

    def _topic_over_recreated_main(self) -> tuple[str, str, str, Path]:
        """Diverged main, primary on ``topic``, and the registered checkout of main recreated empty."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        self.write(self.work, "precious.txt", "topic only\n")
        self.commit_all(self.work, "precious topic")
        topic = self.sha(self.work, "HEAD")
        linked = self.work / ".worktrees" / "inside"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        shutil.rmtree(linked)
        linked.mkdir(parents=True)
        return local, upstream, topic, linked

    def _assert_not_this_checkout(self, local: str, upstream: str, topic: str) -> None:
        for args in (("repair", "--no-fetch"), ("repair", "--apply", "--no-fetch")):
            proc = self.tool(*args)
            self.assert_tool(proc, 1)
            self.assertIn("do not use that directory as a checkout of main", proc.stdout)
            self.assertIn("Nothing was changed", proc.stdout)
            self.assertNotIn("reset --keep", proc.stdout)
            self.assertNotIn("merge --ff-only", proc.stdout)
            self.assertNotIn("Plan:", proc.stdout)
            self.assertNotIn("Traceback", proc.stderr)
        self.assertEqual(self.sha(self.work, "HEAD"), topic, "the topic commit must stay on the branch, not only in the reflog")
        self.assertTrue((self.work / "precious.txt").is_file())
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.backups(), [])

    def test_a_symlink_to_the_enclosing_git_dir_does_not_reset_that_branch(self) -> None:
        """A ``.git`` symlink names the primary git dir. ``HEAD`` is ``topic``, the same as a gitfile."""
        local, upstream, topic, linked = self._topic_over_recreated_main()
        primary = self.git(self.work, "rev-parse", "--absolute-git-dir").stdout.strip()
        (linked / ".git").symlink_to(primary)
        self.assertTrue((linked / ".git").is_symlink())
        self.assertEqual(self.git(linked, "symbolic-ref", "--quiet", "HEAD").stdout.strip(), "refs/heads/topic")
        self._assert_not_this_checkout(local, upstream, topic)

    def test_a_work_tree_elsewhere_is_not_this_checkout_of_main(self) -> None:
        """``HEAD`` is main, and ``show-toplevel`` is another directory. The realpath check is what refuses."""
        local, upstream, topic, linked = self._topic_over_recreated_main()
        other = self.root / "other"
        self.git(self.root, "init", "-q", "-b", "main", str(other))
        self.identify(other)
        self.write(other, "other.txt", "other\n")
        self.commit_all(other, "other")
        other_main = self.sha(other, "HEAD")
        other_git = self.git(other, "rev-parse", "--absolute-git-dir").stdout.strip()
        elsewhere = self.root / "elsewhere"
        elsewhere.mkdir()
        (elsewhere / "marker.txt").write_text("keep\n")
        self.git(other, "config", "core.worktree", str(elsewhere))
        (linked / ".git").write_text(f"gitdir: {other_git}\n")
        self.assertEqual(self.git(linked, "symbolic-ref", "--quiet", "HEAD").stdout.strip(), "refs/heads/main")
        toplevel = self.git(linked, "rev-parse", "--path-format=absolute", "--show-toplevel").stdout.strip()
        self.assertEqual(os.path.realpath(toplevel), os.path.realpath(elsewhere))
        self.assertNotEqual(os.path.realpath(toplevel), os.path.realpath(linked))
        self._assert_not_this_checkout(local, upstream, topic)
        self.assertEqual(self.sha(other, "HEAD"), other_main)
        self.assertEqual((elsewhere / "marker.txt").read_text(), "keep\n")

    def test_a_bare_git_dir_is_not_a_checkout_of_main(self) -> None:
        """``HEAD`` is main, and ``show-toplevel`` fails. An empty toplevel must refuse, not raise."""
        local, upstream, topic, linked = self._topic_over_recreated_main()
        bare = self.root / "bare.git"
        self.git(self.root, "init", "-q", "--bare", "-b", "main", str(bare))
        (linked / ".git").write_text(f"gitdir: {bare}\n")
        self.assertEqual(self.git(linked, "symbolic-ref", "--quiet", "HEAD").stdout.strip(), "refs/heads/main")
        top = self.git(linked, "rev-parse", "--path-format=absolute", "--show-toplevel", check=False)
        self.assertNotEqual(top.returncode, 0)
        self.assertEqual(top.stdout.strip(), "")
        self._assert_not_this_checkout(local, upstream, topic)
        unborn = self.git(bare, "rev-parse", "--verify", "--quiet", "refs/heads/main", check=False)
        self.assertNotEqual(unborn.returncode, 0)
        self.assertEqual(unborn.stdout.strip(), "")

    def test_a_symlinked_checkout_path_still_resets_main(self) -> None:
        """The list records the symlink path and ``show-toplevel`` is the real path. ``realpath`` still resets."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        self.write(self.work, "precious.txt", "topic only\n")
        self.commit_all(self.work, "precious topic")
        topic = self.sha(self.work, "HEAD")
        real = self.root / "real"
        real.mkdir()
        checkout = real / "wt"
        self.git(self.work, "worktree", "add", "-q", str(checkout), "main")
        alias = self.root / "alias"
        alias.symlink_to(real)
        listed = alias / "wt"
        gitdir = Path(self.git(checkout, "rev-parse", "--absolute-git-dir").stdout.strip())
        (gitdir / "gitdir").write_text(f"{listed / '.git'}\n")
        porcelain = self.git(self.work, "worktree", "list", "--porcelain").stdout
        self.assertIn(f"worktree {listed}\n", porcelain)
        self.assertEqual(self.git(listed, "symbolic-ref", "--quiet", "HEAD").stdout.strip(), "refs/heads/main")
        toplevel = self.git(listed, "rev-parse", "--path-format=absolute", "--show-toplevel").stdout.strip()
        self.assertEqual(os.path.realpath(toplevel), os.path.realpath(listed))
        self.assertNotEqual(os.path.normpath(toplevel), os.path.normpath(listed))
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(f"git -C {listed} reset --keep origin/main", proc.stdout)
        self.assertEqual(self.sha(self.work, "HEAD"), topic)
        self.assertTrue((self.work / "precious.txt").is_file())
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertNotEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.sha(listed, "HEAD"), upstream)
        self.assertTrue((listed / "upstream.txt").is_file())
        self.assertFalse((listed / "local.txt").exists())
        self.assertTrue(self.backups())

    def test_an_inherited_git_dir_does_not_fast_forward_the_primary_branch(self) -> None:
        """``GIT_DIR`` pointing at the primary git dir used to make ``merge --ff-only`` move ``topic``."""
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        topic = self.sha(self.work, "HEAD")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        primary = self.git(self.work, "rev-parse", "--absolute-git-dir").stdout.strip()
        proc = self.tool("repair", "--apply", "--no-fetch", extra={"GIT_DIR": primary})
        self.assert_tool(proc, 0)
        self.assertIn(f"git -C {linked} merge --ff-only origin/main", proc.stdout)
        self.assertEqual(self.sha(self.work, "HEAD"), topic, "topic stays; GIT_DIR must not retarget the fast-forward")
        self.assertNotEqual(self.sha(self.work, "HEAD"), upstream)
        self.assertFalse((self.work / "upstream.txt").exists())
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.sha(linked, "HEAD"), upstream)
        self.assertEqual(self.git(linked, "status", "--porcelain=v1").stdout, "")
        self.assertEqual(self.backups(), [])

    def test_a_linked_worktree_inside_the_clone_still_resets_main(self) -> None:
        """A real ``.git`` file inside the clone is the main checkout. ``reset --keep`` runs there, not on ``topic``."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        topic = self.sha(self.work, "HEAD")
        linked = self.work / ".worktrees" / "inside"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        self.assertTrue((linked / ".git").is_file())
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(f"git -C {linked} reset --keep origin/main", proc.stdout)
        self.assertEqual(self.sha(self.work, "HEAD"), topic)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertNotEqual(self.sha(self.work, "main"), local)
        self.assertTrue((self.work / "local.txt").is_file())
        self.assertEqual(self.sha(linked, "HEAD"), upstream)
        self.assertTrue((linked / "upstream.txt").is_file())
        self.assertFalse((linked / "local.txt").exists())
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
