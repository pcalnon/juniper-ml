#!/usr/bin/env python3
"""``repair`` moves main only in the checkout that really has it: rebases, walk-ups, other repositories, GIT_DIR.

Project:     Juniper
Sub-Project: juniper-ml
Application: regression tests
Author:      Paul Calnon (authored via Claude Code)
License:     MIT License

``util/local_main_sync.py repair`` used to learn where main is checked out from ``git worktree list`` and then
move it there. A rebase of main detaches HEAD, so the list says ``detached`` and the tool moved main with
``update-ref`` under the running rebase; ``git rebase --continue`` then could not lock main. A registered path that
exists but is not that worktree (its ``.git`` gone, empty, or naming another git dir; a different clone; a work
tree elsewhere) made ``reset --keep`` or ``merge --ff-only`` walk up or across and move another branch. An
inherited ``GIT_DIR``, ``GIT_WORK_TREE``, ``GIT_INDEX_FILE``, ``GIT_COMMON_DIR`` or ``GIT_OBJECT_DIRECTORY`` aimed
every command at another checkout or object store.

The tool now reads the worktree registry itself (``HEAD`` and ``rebase-*/head-name`` of every admin dir), and
before a reset or merge checks that git, started in the registered directory, uses that worktree's git dir, that
directory as its work tree, and main as HEAD. Every git command drops the location variables. Each case below
asserts the exit code, the refs (main, the enclosing branch, another clone's branch), that no backup branch and no
plan are left by a refusal, and one key phrase of the refusal.

Carried from the 2026-12-04/05 Cursor flood (session 23 carrier): #2858, #2865, #2873, #2877, #2880, #2897,
#2898, #2899, #2901, #2902, #2905 and #2907, de-duplicated; each test names its source. NEW marks a case no pull
request covered; "From the CODE lens" marks a test the session-23 code review wrote, and a bracketed id the
finding of that review a test answers. Same fixture and git isolation as ``tests/test_local_main_sync.py``.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from tests.test_local_main_sync import GitWorld

REBASING = "a rebase of main is in progress"
NOT_THAT = "is not that worktree"
OMITTED = "so `git worktree list` omits it and its directory is unknown"
UNPROVEN = "could not be ruled out"
NOTHING = "Nothing was changed."
NEVER_MOVED = "Never remove the registration of a worktree you moved: the moved checkout still uses that admin directory and stops being a repository."
NO_PRUNE = "Do not use `git worktree prune`: it also deletes the admin directory of every other unlocked worktree moved with `mv` and not repaired."


class RepairWorld(GitWorld):
    """Fixture builders and refusal checks shared by the cases below."""

    def conflict(self) -> str:
        """One local commit and one upstream commit that both add ``upstream.txt``. Returns the local sha."""
        local = self.local_commit("upstream.txt", "local\n", "local only")
        self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        return local

    def diverge(self) -> tuple[str, str]:
        """One local commit on main, one upstream commit, fetched. Returns (local, upstream)."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        return local, upstream

    def rebase_stops_in(self, repo: Path, *args: str) -> None:
        proc = self.git(repo, "rebase", *args, "origin/main", check=False)
        self.assertNotEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("CONFLICT", proc.stdout + proc.stderr)

    def git_dir(self, checkout: Path) -> Path:
        return Path(self.git(checkout, "rev-parse", "--absolute-git-dir").stdout.strip())

    def topic_with_commit(self) -> str:
        """The primary leaves main for ``topic`` and commits ``precious.txt`` there. Returns topic's sha."""
        self.git(self.work, "switch", "-q", "-c", "topic")
        self.write(self.work, "precious.txt", "topic only\n")
        self.commit_all(self.work, "precious topic")
        return self.sha(self.work, "HEAD")

    def assert_refused(self, phrase: str, local: str, extra: dict | None = None) -> list:
        """A dry run and --apply both exit 1 with ``phrase``, print no plan, and leave main and the backups alone."""
        procs = []
        for args in (("repair", "--no-fetch"), ("repair", "--apply", "--no-fetch")):
            proc = self.tool(*args, extra=extra)
            self.assert_tool(proc, 1)
            self.assertIn("REFUSED:", proc.stdout)
            self.assertIn(phrase, proc.stdout)
            self.assertIn(NOTHING, proc.stdout)
            self.assertNotIn("Plan:", proc.stdout)
            self.assertNotIn("Traceback", proc.stderr)
            procs.append(proc)
        self.assertEqual(self.sha(self.work, "main"), local, "a refusal must leave main where it was")
        self.assertEqual(self.backups(), [], "a refusal must not leave a backup branch")
        return procs


class RebaseOfMainTests(RepairWorld):
    """A rebase of main detaches HEAD; the registry's ``head-name`` still names main. [C1]"""

    def _assert_rebase_refused(self, local: str, where: Path | str, marker: str, extra: dict | None = None) -> None:
        for proc in self.assert_refused(f"{REBASING} in {where} ({marker})", local, extra=extra):
            self.assertIn(f"(rebase of main in progress in {where} ({marker}))", proc.stdout)
            self.assertIn("`git rebase --continue`", proc.stdout)
            self.assertNotIn("not checked out in any worktree", proc.stdout)

    def test_a_merge_backend_rebase_of_main_is_refused(self) -> None:
        """From #2858. The rebase runs in the primary checkout (scenario A1 of the session-22 lane)."""
        local = self.conflict()
        self.rebase_stops_in(self.work)
        self.assertEqual((self.work / ".git" / "rebase-merge" / "head-name").read_text().strip(), "refs/heads/main")
        self._assert_rebase_refused(local, self.work, "rebase-merge")
        self.assertTrue((self.work / ".git" / "rebase-merge").is_dir(), "the rebase is left for its owner to finish or abort")
        self.assertIn("<<<<<<<", (self.work / "upstream.txt").read_text())

    def test_an_apply_backend_rebase_of_main_is_refused(self) -> None:
        """From #2858. The apply backend keeps its ``head-name`` under ``rebase-apply``."""
        local = self.conflict()
        self.rebase_stops_in(self.work, "--apply")
        self.assertEqual((self.work / ".git" / "rebase-apply" / "head-name").read_text().strip(), "refs/heads/main")
        self._assert_rebase_refused(local, self.work, "rebase-apply")
        self.assertTrue((self.work / ".git" / "rebase-apply").is_dir())

    def test_after_the_refusal_the_rebase_finishes_and_main_lands_on_the_replay(self) -> None:
        """NEW (session 22's post-check, scenario A1). The refusal leaves main where the rebase can still lock it."""
        local = self.conflict()
        self.rebase_stops_in(self.work)
        self.assert_refused(REBASING, local)
        self.write(self.work, "upstream.txt", "resolved\n")
        self.git(self.work, "add", "upstream.txt")
        done = self.git(self.work, "rebase", "--continue", check=False, extra={"GIT_EDITOR": "true"})
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.git(self.work, "symbolic-ref", "HEAD").stdout.strip(), "refs/heads/main")
        self.assertEqual(self.sha(self.work, "main~1"), self.sha(self.work, "origin/main"))

    def test_a_plain_detach_still_moves_main_with_update_ref(self) -> None:
        """From #2858. Not every detached HEAD is a rebase of main; this one has no ``head-name`` at all."""
        local, upstream = self.diverge()
        self.git(self.work, "switch", "--detach", "-q")
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn("not checked out in any worktree", proc.stdout)
        self.assertIn("update-ref", proc.stdout)
        self.assertEqual(self.sha(self.work, "HEAD"), local, "the detached HEAD stays where it was")
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertTrue(self.backups())

    def test_a_rebase_of_another_branch_does_not_hold_main(self) -> None:
        """From #2858. ``head-name`` is ``refs/heads/topic``: repair levels main and leaves that rebase."""
        local = self.conflict()
        self.git(self.work, "switch", "-q", "-c", "topic")
        self.rebase_stops_in(self.work)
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
        """From #2865. A detached worktree whose directory is gone is not a holder; status and repair still run."""
        local, upstream = self.diverge()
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

    def test_a_removed_worktree_rebasing_main_is_still_refused(self) -> None:
        """From #2865. Deleting the directory does not delete ``worktrees/<id>/rebase-merge/head-name``."""
        local = self.conflict()
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        self.rebase_stops_in(linked)
        gitdir = self.git_dir(linked)
        shutil.rmtree(linked)
        self.assertEqual((gitdir / "rebase-merge" / "head-name").read_text().strip(), "refs/heads/main")
        self._assert_rebase_refused(local, linked, "rebase-merge")
        self.assertTrue((gitdir / "rebase-merge").is_dir())

    def test_an_inherited_git_dir_does_not_hide_a_linked_rebase_of_main(self) -> None:
        """From #2865. ``GIT_DIR`` naming the primary's git dir made the linked rebase invisible."""
        local = self.conflict()
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        self.rebase_stops_in(linked)
        primary = self.git(self.work, "rev-parse", "--absolute-git-dir").stdout.strip()
        self._assert_rebase_refused(local, linked, "rebase-merge", extra={"GIT_DIR": primary})
        self.assertIn("<<<<<<<", (linked / "upstream.txt").read_text())

    def test_a_recreated_directory_inside_the_clone_does_not_hide_a_rebase_of_main(self) -> None:
        """From #2873. The recreated directory has no ``.git``, so ``rev-parse`` there reports the clone's git dir."""
        local = self.conflict()
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.work / ".worktrees" / "inside"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        self.rebase_stops_in(linked)
        gitdir = self.git_dir(linked)
        shutil.rmtree(linked)
        linked.mkdir(parents=True)
        walked = self.git(linked, "rev-parse", "--absolute-git-dir").stdout.strip()
        self.assertTrue(os.path.samefile(walked, self.work / ".git"))
        self._assert_rebase_refused(local, linked, "rebase-merge")
        self.assertTrue((gitdir / "rebase-merge").is_dir())

    def test_a_recreated_detached_worktree_inside_the_clone_still_levels_main(self) -> None:
        """From #2873. A walked-up git dir must not refuse a directory that is not rebasing main."""
        local, upstream = self.diverge()
        self.git(self.work, "switch", "-q", "-c", "topic")
        stale = self.work / ".worktrees" / "stale"
        self.git(self.work, "worktree", "add", "--detach", "-q", str(stale), "HEAD")
        shutil.rmtree(stale)
        stale.mkdir(parents=True)
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn("not checked out in any worktree", proc.stdout)
        self.assertIn("update-ref", proc.stdout)
        self.assertEqual(self.sha(self.work, "HEAD"), local, "the topic checkout stays where it was")
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertTrue(self.backups())

    def test_a_truncated_gitdir_file_does_not_hide_a_rebase_of_main(self) -> None:
        """From #2877. An empty ``gitdir`` file makes ``git worktree list`` omit the worktree; the rebase stays on disk.

        The worktree's directory is then unknown, so the refusal names the worktree by its admin dir: in the admin dir
        itself `git rebase --continue` fails ("this operation must be run in a work tree").
        """
        local = self.conflict()
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        self.rebase_stops_in(linked)
        gitdir = self.git_dir(linked)
        (gitdir / "gitdir").write_bytes(b"")
        self.assertNotIn(str(linked), self.git(self.work, "worktree", "list", "--porcelain").stdout)
        self._assert_rebase_refused(local, f"the worktree registered in {gitdir}", "rebase-merge")
        self.assertTrue((gitdir / "rebase-merge").is_dir())
        self.assertIn("<<<<<<<", (linked / "upstream.txt").read_text())


class RelativePathsTests(RepairWorld):
    """NEW (replaces #2873's white-box relative-gitdir test): ``git worktree add --relative-paths`` (git 2.48+)."""

    def add_relative(self, path: Path) -> Path:
        proc = self.git(self.work, "worktree", "add", "-q", "--relative-paths", str(path), "main", check=False)
        if proc.returncode != 0 and "relative-paths" in proc.stderr:
            self.skipTest(f"this git has no `worktree add --relative-paths`: {proc.stderr.strip()}")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        gitdir = self.git_dir(path)
        self.assertFalse(Path((gitdir / "gitdir").read_text().strip()).is_absolute(), "the fixture must store a relative gitdir")
        return gitdir

    def test_a_relative_paths_worktree_rebasing_main_is_refused(self) -> None:
        """NEW (scenario A2r). The relative ``gitdir`` resolves against the admin dir to name the checkout."""
        local = self.conflict()
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        gitdir = self.add_relative(linked)
        self.rebase_stops_in(linked)
        self.assert_refused(f"{REBASING} in {linked} (rebase-merge)", local)
        self.assertTrue((gitdir / "rebase-merge").is_dir())

    def test_a_relative_paths_checkout_of_main_is_reset_there(self) -> None:
        """NEW (scenario F8r). The identity check accepts the checkout a relative registration names."""
        local, upstream = self.diverge()
        topic = self.topic_with_commit()
        linked = self.root / "linked"
        self.add_relative(linked)
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(f"(checked out in {linked})", proc.stdout)
        self.assertIn(f"git -C {linked} reset --keep origin/main", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.sha(linked, "HEAD"), upstream)
        self.assertEqual(self.sha(self.work, "topic"), topic)
        self.assertNotEqual(local, upstream)
        self.assertTrue((linked / "upstream.txt").is_file())
        self.assertFalse((linked / "local.txt").exists())


class UnlistedCheckoutTests(RepairWorld):
    """A linked checkout of main that ``git worktree list`` omits still holds main. [C2]"""

    def _diverge_onto_linked_main(self) -> tuple[str, str, Path, Path]:
        """Local main diverged, primary on ``topic``, ``main`` checked out in a linked worktree."""
        local, upstream = self.diverge()
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        return local, upstream, linked, self.git_dir(linked)

    def test_a_truncated_gitdir_file_does_not_hide_a_checkout_of_main(self) -> None:
        """From #2880. An empty ``gitdir`` drops the worktree from the list; its ``HEAD`` still names main."""
        local, upstream, linked, gitdir = self._diverge_onto_linked_main()
        (gitdir / "gitdir").write_bytes(b"")
        self.assertNotIn(str(linked), self.git(self.work, "worktree", "list", "--porcelain").stdout)
        self.assertEqual((gitdir / "HEAD").read_text().strip(), "ref: refs/heads/main")
        for proc in self.assert_refused(f"its gitdir file is empty, {OMITTED}", local):
            self.assertIn(f"(checked out by the worktree registered in {gitdir}, whose gitdir file is empty)", proc.stdout)
            self.assertIn("Do not `git worktree prune` it", proc.stdout)
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.git(linked, "status", "--porcelain=v1").stdout, "")

    def test_an_unreadable_gitdir_file_does_not_hide_a_checkout_of_main(self) -> None:
        """From #2880. Mode 000 on ``gitdir`` drops the worktree too; the file that cannot be read refuses."""
        local, _upstream, linked, gitdir = self._diverge_onto_linked_main()
        record = gitdir / "gitdir"
        record.chmod(0)
        self.addCleanup(record.chmod, 0o644)
        self.assertFalse(os.access(record, os.R_OK), "mode 000 must be unreadable, or this is not the PermissionError arm")
        self.assertNotIn(str(linked), self.git(self.work, "worktree", "list", "--porcelain").stdout)
        for proc in self.assert_refused(f"{record} could not be read (PermissionError), so a checkout or rebase of main {UNPROVEN}", local):
            self.assertIn(f"(checked out by the worktree registered in {gitdir}, whose gitdir file could not be read)", proc.stdout)
        record.chmod(0o644)
        self.assertEqual(self.git(linked, "status", "--porcelain=v1").stdout, "")

    def test_an_unlisted_worktree_on_another_branch_still_moves_main(self) -> None:
        """From #2880. A dropped worktree whose ``HEAD`` is not main does not hold it."""
        local, upstream = self.diverge()
        self.git(self.work, "switch", "-q", "-c", "topic")
        self.git(self.work, "branch", "side")
        side = self.root / "side"
        self.git(self.work, "worktree", "add", "-q", str(side), "side")
        side_gitdir = self.git_dir(side)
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
        """From #2880. The registry check must not refuse a listed checkout of main: ``reset --keep`` runs there."""
        _local, upstream, linked, gitdir = self._diverge_onto_linked_main()
        self.assertIn(str(linked), self.git(self.work, "worktree", "list", "--porcelain").stdout)
        self.assertTrue((gitdir / "gitdir").read_bytes().strip())
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(f"(checked out in {linked})", proc.stdout)
        self.assertIn(f"git -C {linked} reset --keep origin/main", proc.stdout)
        self.assertNotIn("REFUSED", proc.stdout)
        self.assertEqual(self.sha(linked, "HEAD"), upstream)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertTrue(self.backups())
        self.assertTrue((linked / "upstream.txt").is_file())
        self.assertFalse((linked / "local.txt").exists())


class NotThatWorktreeTests(RepairWorld):
    """The registered path exists but git there works on another worktree, branch or repository. [C4, C5, C6]"""

    def _nested_main(self) -> tuple[str, str, Path, str]:
        """Local main diverged, primary on ``topic`` with its own commit, ``main`` checked out inside the clone."""
        local, upstream = self.diverge()
        topic = self.topic_with_commit()
        inside = self.work / ".worktrees" / "inside"
        self.git(self.work, "worktree", "add", "-q", str(inside), "main")
        return local, upstream, inside, topic

    def _recreated_main(self) -> tuple[str, str, str, Path]:
        """As ``_nested_main``, then that checkout's directory deleted and created again, empty."""
        local, upstream, inside, topic = self._nested_main()
        shutil.rmtree(inside)
        inside.mkdir(parents=True)
        return local, upstream, topic, inside

    def _assert_topic_untouched(self, topic: str) -> None:
        self.assertEqual(self.sha(self.work, "topic"), topic, "the enclosing branch must stay where it was")
        self.assertEqual(self.sha(self.work, "HEAD"), topic)
        self.assertEqual((self.work / "precious.txt").read_text(), "topic only\n")
        self.assertFalse((self.work / "upstream.txt").exists())

    def test_a_nested_worktree_that_has_main_checked_out_still_resets_there(self) -> None:
        """From #2905 (one copy of #2897's, #2898's, #2899's and #2901's). A real ``.git`` file is that worktree."""
        _local, upstream, inside, topic = self._nested_main()
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(f"git -C {inside} reset --keep origin/main", proc.stdout)
        self.assertNotIn(NOT_THAT, proc.stdout)
        self.assertEqual(self.sha(inside, "HEAD"), upstream)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self._assert_topic_untouched(topic)
        self.assertTrue((inside / "upstream.txt").is_file())
        self.assertFalse((inside / "local.txt").exists())

    def test_a_recreated_nested_directory_does_not_reset_the_enclosing_branch(self) -> None:
        """From #2905 (also #2897, #2898, #2901). The old path is a directory again, with no ``.git``: reset there walks up.

        The refusal carries #2898's advice as the Overtoad reworded it (S23-Q4, 2026-12-12): only for a deleted worktree,
        delete its registration, the admin dir it names (``git worktree remove`` refuses while something is at the
        path); never for a moved one; never ``git worktree prune``, which also deletes the admin directory of every
        other unlocked worktree moved with ``mv`` and not repaired.
        """
        local, upstream, inside, topic = self._nested_main()
        moved = self.root / "inside-moved"
        inside.rename(moved)
        inside.mkdir()
        self.assertIn(str(inside), self.git(self.work, "worktree", "list", "--porcelain").stdout)
        for proc in self.assert_refused(f"main is registered as checked out at {inside}, but that directory {NOT_THAT} (git there uses the git dir {self.work / '.git'})", local):
            self.assertIn(f"(registered as checked out at {inside}, which {NOT_THAT})", proc.stdout)
            self.assertIn("run `git worktree repair` in its new location (or move it back)", proc.stdout)
            admin = self.work / ".git" / "worktrees" / inside.name
            self.assertIn(f"Only if you deleted it, delete its registration, the directory {admin}, then re-run (`git worktree remove` refuses while something is at {inside}).", proc.stdout)
            self.assertIn(NEVER_MOVED, proc.stdout)
            self.assertIn(NO_PRUNE, proc.stdout)
        self._assert_topic_untouched(topic)
        self.assertEqual(self.git(moved, "status", "--porcelain=v1").stdout, "")
        self.git(moved, "worktree", "repair")
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(f"git -C {moved} reset --keep origin/main", proc.stdout)
        self.assertEqual(self.sha(moved, "HEAD"), upstream)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self._assert_topic_untouched(topic)

    def test_a_nested_worktree_whose_gitfile_was_removed_does_not_reset_the_parent(self) -> None:
        """From #2901 (also #2898). Without its gitfile the directory is part of the primary checkout."""
        local, _upstream, inside, topic = self._nested_main()
        (inside / ".git").unlink()
        self.assert_refused(NOT_THAT, local)
        self._assert_topic_untouched(topic)
        self.assertEqual(self.git(self.work, "status", "--porcelain=v1", "--untracked-files=no").stdout, "")
        self.assertEqual((inside / "local.txt").read_text(), "local\n")

    def test_a_recreated_main_checkout_inside_the_clone_is_not_fast_forwarded_onto_another_branch(self) -> None:
        """From #2899. Only behind takes ``merge --ff-only``; the empty directory must not fast-forward ``topic``."""
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        local = self.sha(self.work, "main")
        self.git(self.work, "switch", "-q", "-c", "topic")
        topic = self.sha(self.work, "HEAD")
        inside = self.work / ".worktrees" / "inside"
        self.git(self.work, "worktree", "add", "-q", str(inside), "main")
        shutil.rmtree(inside)
        inside.mkdir(parents=True)
        for proc in self.assert_refused(NOT_THAT, local):
            self.assertNotIn("merge --ff-only", proc.stdout)
        self.assertEqual(self.sha(self.work, "HEAD"), topic)
        self.assertNotEqual(self.sha(self.work, "HEAD"), upstream)
        self.assertFalse((self.work / "upstream.txt").exists())

    def test_an_empty_git_directory_does_not_reset_the_enclosing_branch(self) -> None:
        """From #2902. An empty ``.git`` directory exists, and git still walks up past it."""
        local, _upstream, topic, inside = self._recreated_main()
        (inside / ".git").mkdir()
        self.assert_refused(NOT_THAT, local)
        self._assert_topic_untouched(topic)

    def test_a_gitfile_naming_the_enclosing_git_dir_does_not_reset_that_branch(self) -> None:
        """From #2902. ``show-toplevel`` is this path, but the gitfile names the primary's git dir: HEAD is ``topic``."""
        local, _upstream, topic, inside = self._recreated_main()
        primary = self.git(self.work, "rev-parse", "--absolute-git-dir").stdout.strip()
        (inside / ".git").write_text(f"gitdir: {primary}\n")
        toplevel = self.git(inside, "rev-parse", "--path-format=absolute", "--show-toplevel").stdout.strip()
        self.assertEqual(os.path.realpath(toplevel), os.path.realpath(inside))
        self.assertEqual(self.git(inside, "symbolic-ref", "--quiet", "HEAD").stdout.strip(), "refs/heads/topic")
        self.assert_refused(f"git there uses the git dir {primary}", local)
        self._assert_topic_untouched(topic)

    def test_a_symlink_to_the_enclosing_git_dir_does_not_reset_that_branch(self) -> None:
        """From #2907. A ``.git`` symlink naming the primary git dir is the gitfile case again."""
        local, _upstream, topic, inside = self._recreated_main()
        primary = self.git(self.work, "rev-parse", "--absolute-git-dir").stdout.strip()
        (inside / ".git").symlink_to(primary)
        self.assertEqual(self.git(inside, "symbolic-ref", "--quiet", "HEAD").stdout.strip(), "refs/heads/topic")
        self.assert_refused(NOT_THAT, local)
        self._assert_topic_untouched(topic)

    def test_a_work_tree_elsewhere_is_not_this_checkout_of_main(self) -> None:
        """From #2907. The gitfile names another repository, on main, whose ``core.worktree`` is another directory."""
        local, _upstream, topic, inside = self._recreated_main()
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
        (inside / ".git").write_text(f"gitdir: {other_git}\n")
        self.assertEqual(self.git(inside, "symbolic-ref", "--quiet", "HEAD").stdout.strip(), "refs/heads/main")
        self.assert_refused(NOT_THAT, local)
        self._assert_topic_untouched(topic)
        self.assertEqual(self.sha(other, "HEAD"), other_main)
        self.assertEqual(sorted(p.name for p in elsewhere.iterdir()), ["marker.txt"])

    def test_a_bare_git_dir_is_not_a_checkout_of_main(self) -> None:
        """From #2907. The gitfile names a bare repository whose HEAD is main: git fails there, and that refuses."""
        local, _upstream, topic, inside = self._recreated_main()
        bare = self.root / "bare.git"
        self.git(self.root, "init", "-q", "--bare", "-b", "main", str(bare))
        (inside / ".git").write_text(f"gitdir: {bare}\n")
        self.assertEqual(self.git(inside, "symbolic-ref", "--quiet", "HEAD").stdout.strip(), "refs/heads/main")
        self.assert_refused(f"{NOT_THAT} (git fails there:", local)
        self._assert_topic_untouched(topic)

    def test_a_symlinked_checkout_path_still_resets_main(self) -> None:
        """From #2907. The registration names a symlinked path; git's toplevel is the real one, the same directory."""
        local, upstream = self.diverge()
        topic = self.topic_with_commit()
        real = self.root / "real"
        real.mkdir()
        checkout = real / "wt"
        self.git(self.work, "worktree", "add", "-q", str(checkout), "main")
        alias = self.root / "alias"
        alias.symlink_to(real)
        listed = alias / "wt"
        gitdir = self.git_dir(checkout)
        (gitdir / "gitdir").write_text(f"{listed / '.git'}\n")
        self.assertIn(f"worktree {listed}\n", self.git(self.work, "worktree", "list", "--porcelain").stdout)
        toplevel = self.git(listed, "rev-parse", "--path-format=absolute", "--show-toplevel").stdout.strip()
        self.assertNotEqual(os.path.normpath(toplevel), os.path.normpath(listed))
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(f"git -C {listed} reset --keep origin/main", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertNotEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.sha(listed, "HEAD"), upstream)
        self._assert_topic_untouched(topic)
        self.assertTrue(self.backups())

    def test_a_per_worktree_core_worktree_elsewhere_is_not_this_checkout(self) -> None:
        """NEW. The git dir is the registered one, but ``core.worktree`` in that worktree's own config names another
        directory. On main's tool the reset moved main and wrote origin/main's files into that directory."""
        local, _upstream = self.diverge()
        topic = self.topic_with_commit()
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        self.git(self.work, "config", "core.repositoryformatversion", "1")
        self.git(self.work, "config", "extensions.worktreeConfig", "true")
        elsewhere = self.root / "elsewhere"
        elsewhere.mkdir()
        (elsewhere / "keep.txt").write_text("keep\n")
        self.git(linked, "config", "--worktree", "core.worktree", str(elsewhere))
        toplevel = self.git(linked, "rev-parse", "--path-format=absolute", "--show-toplevel").stdout.strip()
        self.assertTrue(os.path.samefile(toplevel, elsewhere), "the fixture must move that worktree's work tree elsewhere")
        self.assert_refused(f"(git there uses the work tree {elsewhere})", local)
        self._assert_topic_untouched(topic)
        self.assertEqual(sorted(p.name for p in elsewhere.iterdir()), ["keep.txt"])

    def test_a_different_clone_at_the_registered_path_is_not_reset(self) -> None:
        """From #2905. The old path exists again as another clone; ``reset --keep`` would move that clone's branch."""
        local, upstream = self.diverge()
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        moved = self.root / "linked-moved"
        linked.rename(moved)
        self.git(self.root, "clone", "-q", str(self.origin), str(linked))
        self.identify(linked)
        self.git(linked, "switch", "-q", "-c", "feature")
        self.write(linked, "foreign.txt", "keep\n")
        self.commit_all(linked, "foreign only")
        foreign = self.sha(linked, "HEAD")
        self.assert_refused(f"(git there uses the git dir {linked / '.git'})", local)
        self.assertEqual(self.sha(linked, "feature"), foreign)
        self.assertTrue((linked / "foreign.txt").is_file())
        self.git(moved, "worktree", "repair")
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(f"git -C {moved} reset --keep origin/main", proc.stdout)
        self.assertEqual(self.sha(moved, "HEAD"), upstream)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.sha(linked, "HEAD"), foreign, "the other clone's branch stays")
        self.assertTrue(self.backups())

    def test_a_different_clone_on_main_at_the_registered_path_is_not_reset(self) -> None:
        """NEW (scenario F5m). That clone is on main too, so HEAD and the toplevel both match; only its git dir does not."""
        local, _upstream = self.diverge()
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        linked.rename(self.root / "linked-moved")
        self.git(self.root, "clone", "-q", str(self.origin), str(linked))
        self.identify(linked)
        self.write(linked, "foreign.txt", "keep\n")
        self.commit_all(linked, "foreign commit on the other clone's main")
        foreign = self.sha(linked, "main")
        self.assertEqual(self.git(linked, "symbolic-ref", "HEAD").stdout.strip(), "refs/heads/main")
        self.assert_refused(f"(git there uses the git dir {linked / '.git'})", local)
        self.assertEqual(self.sha(linked, "main"), foreign, "the other clone's main stays")
        self.assertTrue((linked / "foreign.txt").is_file())

    def test_a_submodule_on_main_is_reset_in_its_work_tree(self) -> None:
        """From the CODE lens [CL-2]. ``git worktree list`` places a submodule's main worktree at its git dir
        (``.git/modules/sub``), whose ``core.worktree`` names the work tree. git started in that git dir works on
        that git dir, so the work tree git reports there is the checkout: the first line names it, and main is reset."""
        sup = self.root / "super"
        self.git(self.root, "init", "-q", "-b", "main", str(sup))
        self.identify(sup)
        self.git(sup, "-c", "protocol.file.allow=always", "submodule", "add", "-q", str(self.origin), "sub")
        self.commit_all(sup, "add sub")
        sub = sup / "sub"
        self.identify(sub)
        self.git(sub, "switch", "-q", "main")
        modules = Path(self.git(sub, "rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip())
        self.assertIn(f"worktree {modules}\n", self.git(sub, "worktree", "list", "--porcelain").stdout)
        self.write(sub, "local.txt", "local\n")
        self.commit_all(sub, "local only", extra={"JUNIPER_ALLOW_COMMIT_ON_MAIN": "1"})
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(sub, "fetch", "-q", "origin")
        proc = self.tool("repair", "--apply", "--no-fetch", repo=sub)
        self.assert_tool(proc, 0)
        self.assertIn(f"(checked out in {sub})", proc.stdout)
        self.assertIn(f"git -C {modules} reset --keep origin/main", proc.stdout)
        self.assertNotIn("REFUSED", proc.stdout)
        self.assertEqual(self.sha(sub, "main"), upstream)
        self.assertTrue((sub / "upstream.txt").is_file())
        self.assertFalse((sub / "local.txt").exists())
        self.assertEqual(self.git(sub, "diff", "--cached", "--name-status").stdout, "")

    def test_a_primary_whose_core_worktree_is_elsewhere_is_still_refused(self) -> None:
        """NEW [CL-2, its control; CL-7]. Only a main worktree listed at its own git dir takes the work tree
        git reports. The primary is listed at its directory, so a ``core.worktree`` elsewhere is not that worktree;
        the refusal gives no ``git worktree`` advice, which applies to linked worktrees only [CL-7]."""
        local, _upstream = self.diverge()
        elsewhere = self.root / "elsewhere"
        elsewhere.mkdir()
        (elsewhere / "keep.txt").write_text("keep\n")
        self.git(self.work, "config", "core.worktree", str(elsewhere))
        self.assertIn(f"worktree {self.work}\n", self.git(self.work, "worktree", "list", "--porcelain").stdout)
        for proc in self.assert_refused(f"main is registered as checked out at {self.work}, but that directory {NOT_THAT} (git there uses the work tree {elsewhere})", local):
            self.assertNotIn("git worktree", proc.stdout)
        self.assertEqual(sorted(p.name for p in elsewhere.iterdir()), ["keep.txt"])

    def test_a_separate_git_dir_main_worktree_is_refused_without_worktree_advice(self) -> None:
        """NEW [CL-7]. ``git worktree list`` places a ``--separate-git-dir`` main worktree at its git
        dir, where git cannot find the work tree. That is refused, as on main's tool; ``git worktree repair`` and
        ``git worktree remove`` act on linked worktrees only, and a main worktree's admin dir is its repository, so
        the refusal offers none of them."""
        store = self.root / "store.git"
        sep = self.root / "sep"
        self.git(self.root, "clone", "-q", f"--separate-git-dir={store}", str(self.origin), str(sep))
        self.identify(sep)
        self.write(sep, "local.txt", "local\n")
        self.commit_all(sep, "local only", extra={"JUNIPER_ALLOW_COMMIT_ON_MAIN": "1"})
        local = self.sha(sep, "main")
        self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(sep, "fetch", "-q", "origin")
        for args in (("repair", "--no-fetch"), ("repair", "--apply", "--no-fetch")):
            proc = self.tool(*args, repo=sep)
            self.assert_tool(proc, 1)
            self.assertIn(f"REFUSED: main is registered as checked out at {store}, but that directory {NOT_THAT} (git fails there: fatal: this operation must be run in a work tree).", proc.stdout)
            self.assertNotIn("git worktree", proc.stdout)
            self.assertIn(NOTHING, proc.stdout)
            self.assertNotIn("Plan:", proc.stdout)
        self.assertEqual(self.sha(sep, "main"), local)
        self.assertEqual(self.git(sep, "status", "--porcelain=v1").stdout, "")


class InheritedLocationTests(RepairWorld):
    """Every git command the tool runs drops the location variables, so ``--repo`` alone names the repository. [C7]"""

    def _behind_on_linked_main(self) -> tuple[str, str, Path]:
        """Only behind; the primary on ``topic`` (cut from the behind main); ``main`` in a linked worktree."""
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        topic = self.sha(self.work, "HEAD")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        return upstream, topic, linked

    def test_an_inherited_git_dir_fast_forwards_the_linked_checkout_not_the_primary(self) -> None:
        """From #2901 (#2899's copy dropped). ``GIT_DIR`` naming the primary made ``merge --ff-only`` move ``topic``."""
        upstream, topic, linked = self._behind_on_linked_main()
        primary = self.git(self.work, "rev-parse", "--absolute-git-dir").stdout.strip()
        proc = self.tool("repair", "--apply", "--no-fetch", extra={"GIT_DIR": primary})
        self.assert_tool(proc, 0)
        self.assertIn(f"git -C {linked} merge --ff-only origin/main", proc.stdout)
        self.assertEqual(self.sha(self.work, "topic"), topic, "the primary's branch must stay")
        self.assertEqual(self.sha(self.work, "HEAD"), topic)
        self.assertEqual(self.sha(linked, "HEAD"), upstream)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertTrue((linked / "upstream.txt").is_file())
        self.assertFalse((self.work / "upstream.txt").exists())
        self.assertEqual(self.backups(), [])

    def test_an_inherited_work_tree_or_index_does_not_redirect_the_reset(self) -> None:
        """NEW (ruling S22-Q8, the wider variable set; scenario G3). ``GIT_WORK_TREE`` or ``GIT_INDEX_FILE`` naming the
        primary's made main's tool reset against the primary's files, and git refused it."""
        local, upstream = self.diverge()
        topic = self.topic_with_commit()
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        variables = {"GIT_WORK_TREE": str(self.work), "GIT_INDEX_FILE": str(self.work / ".git" / "index")}
        for name, value in variables.items():
            with self.subTest(variable=name):
                self.git(linked, "reset", "-q", "--hard", local)
                self.git(self.work, "update-ref", "refs/heads/main", local)
                for backup in self.backups():
                    self.git(self.work, "branch", "-D", backup.split()[0])
                proc = self.tool("repair", "--apply", "--no-fetch", extra={name: value})
                self.assert_tool(proc, 0)
                self.assertIn(f"git -C {linked} reset --keep origin/main", proc.stdout)
                self.assertEqual(self.sha(self.work, "main"), upstream)
                self.assertEqual(self.sha(linked, "HEAD"), upstream)
                self.assertTrue((linked / "upstream.txt").is_file())
                self._assert_primary_untouched(topic)

    def _assert_primary_untouched(self, topic: str) -> None:
        self.assertEqual(self.sha(self.work, "topic"), topic)
        self.assertEqual(self.git(self.work, "status", "--porcelain=v1").stdout, "")
        self.assertFalse((self.work / "upstream.txt").exists())

    def test_an_inherited_git_common_dir_is_dropped(self) -> None:
        """From the CODE lens [CL-5]. ``GIT_COMMON_DIR`` naming another clone mixes the two repositories' refs; the
        repair levels this repository's main and leaves the other clone's alone."""
        _local, upstream = self.diverge()
        self.git(self.work, "switch", "-q", "-c", "topic")
        other = self.root / "other"
        self.git(self.root, "clone", "-q", str(self.origin), str(other))
        other_main = self.sha(other, "main")
        proc = self.tool("repair", "--apply", "--no-fetch", extra={"GIT_COMMON_DIR": str(other / ".git")})
        self.assert_tool(proc, 0)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.sha(other, "main"), other_main)

    def test_an_inherited_object_directory_is_dropped(self) -> None:
        """From the CODE lens [CL-5]. ``GIT_OBJECT_DIRECTORY`` naming an empty directory hides every object."""
        empty = self.root / "no-objects"
        empty.mkdir()
        _local, upstream = self.diverge()
        proc = self.tool("repair", "--apply", "--no-fetch", extra={"GIT_OBJECT_DIRECTORY": str(empty)})
        self.assert_tool(proc, 0)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(sorted(empty.iterdir()), [])

    def test_an_inherited_implicit_work_tree_is_dropped(self) -> None:
        """From the CODE lens [CL-5]. ``GIT_IMPLICIT_WORK_TREE=0`` acts only together with ``GIT_DIR``, which is dropped
        too: this pins that the repair is unchanged by it (no mutant here can fail it)."""
        _local, upstream = self.diverge()
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        proc = self.tool("repair", "--apply", "--no-fetch", extra={"GIT_IMPLICIT_WORK_TREE": "0"})
        self.assert_tool(proc, 0)
        self.assertEqual(self.sha(linked, "HEAD"), upstream)


if __name__ == "__main__":
    import unittest

    unittest.main()
