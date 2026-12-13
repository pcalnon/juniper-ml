#!/usr/bin/env python3
"""A registered checkout of main whose directory is gone, moved, replaced or dropped: refused, and how to recover.

Project:     Juniper
Sub-Project: juniper-ml
Application: regression tests
Author:      Paul Calnon (authored via Claude Code)
License:     MIT License

``mv`` of a linked worktree leaves its registration naming the old path (``git worktree list`` marks it prunable)
while the moved directory is still a live checkout of main. A deletion looks the same to the registry. On main's
``util/local_main_sync.py`` that path made ``repair`` exit 2 with a raw OS error; a later lineage of the flood's pull
requests moved main with ``update-ref`` instead, which left the moved checkout's index as a staged revert of
origin/main. ``repair`` now refuses, ahead or only behind, before any plan or backup:

- a path that is not there, or not a directory: ``git worktree repair`` in the new location (or moving the directory
  back) lets the next run reset or fast-forward there. A deleted checkout's registration goes by ``git worktree
  remove <path>`` when nothing is at the path, or by deleting its admin directory, which the refusal names, when
  something is; the next run levels main with ``update-ref``. Either, for a moved checkout, deletes the admin
  directory it still uses. ``git worktree prune`` is never advised (the Overtoad's ruling S23-Q4, 2026-12-12);
- a directory recreated at the path is not that worktree (git there fails, or walks up);
- a level main is left alone: LEVEL returns before any of these checks, and the first line still names the holder;
- a holder whose ``gitdir`` file is empty (the list omits it) is refused when main is only behind, too;
- an operation in progress in a moved checkout is refused first, named by the worktree's admin dir, since the old
  path is not where it is (the session-23 code review, CL-4);
- a locked registration: ``git worktree remove`` refuses it, so the refusal names ``git worktree unlock`` first;
  deleting its admin directory needs no unlock (the second review, R2-m1, adapted to S23-Q4);
- from git 2.54 a fetch or a merge starts automatic maintenance, which prunes exactly these registrations; the
  tool's own fetch and fast-forward must not (R2-M1). Those pins re-enable maintenance for the tool's run and skip
  on an older git, which has no such prune.

Carried from #2889 (#2888's and #2891's identical pairs dropped), #2893, #2896, #2900, #2903 and #2890, rewritten to
the carrier's refusal texts. Same fixture and git isolation as ``tests/test_local_main_sync.py``.
"""

from __future__ import annotations

import os
import re
import shutil
import time
from pathlib import Path

from tests.test_local_main_sync import GitWorld

NOT_THERE = "which is not there"
NEVER_MOVED = "Never remove the registration of a worktree you moved: the moved checkout still uses that admin directory and stops being a repository."
NO_PRUNE = "Do not use `git worktree prune`: it also deletes the admin directory of every other unlocked worktree moved with `mv` and not repaired."
NOTHING = "Nothing was changed."


class MissingCheckoutWorld(GitWorld):
    """Fixture builders and checks shared by the cases below."""

    def diverge(self) -> tuple[str, str]:
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        return local, upstream

    def linked_main(self) -> tuple[Path, Path]:
        """Primary on ``topic``; ``main`` checked out at ``linked``. Returns (linked, its git dir)."""
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        return linked, Path(self.git(linked, "rev-parse", "--absolute-git-dir").stdout.strip())

    def move(self, linked: Path) -> Path:
        moved = self.root / "linked-moved"
        linked.rename(moved)
        listed = self.git(self.work, "worktree", "list", "--porcelain").stdout
        self.assertIn(str(linked), listed)
        self.assertNotIn(str(moved), listed)
        return moved

    def assert_refused(self, phrase: str, local: str) -> list:
        """A dry run and --apply both exit 1 with ``phrase``, print no plan, and leave main and the backups alone."""
        procs = []
        for args in (("repair", "--no-fetch"), ("repair", "--apply", "--no-fetch")):
            proc = self.tool(*args)
            self.assert_tool(proc, 1)
            self.assertIn("REFUSED:", proc.stdout)
            self.assertIn(phrase, proc.stdout)
            self.assertIn(NOTHING, proc.stdout)
            self.assertNotIn("Plan:", proc.stdout)
            self.assertNotIn("update-ref", proc.stdout)
            self.assertNotIn("REFUSED by git", proc.stdout)
            self.assertNotIn("No such file or directory", proc.stderr)
            procs.append(proc)
        self.assertEqual(self.sha(self.work, "main"), local, "a refusal must leave main where it was")
        self.assertEqual(self.backups(), [], "a refusal must not leave a backup branch")
        return procs


class GoneCheckoutTests(MissingCheckoutWorld):
    """The registered directory is not there."""

    def test_a_removed_worktree_that_had_main_checked_out_is_refused_until_its_registration_is_removed(self) -> None:
        """From #2889, its recovery step rewritten to the Overtoad's ruling S23-Q4 (2026-12-12). A deletion looks like a
        move, so the ref stays until the registration goes: with nothing at the path, ``git worktree remove <path>``,
        which the refusal names; the next run levels main with ``update-ref``."""
        local, upstream = self.diverge()
        linked, _gitdir = self.linked_main()
        shutil.rmtree(linked)
        for proc in self.assert_refused(f"main is checked out at {linked}, {NOT_THERE}.", local):
            self.assertIn(f"If you deleted it, `git worktree remove {linked}`, then re-run.", proc.stdout)
        self.git(self.work, "worktree", "remove", str(linked))
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn("(not checked out in any worktree)", proc.stdout)
        self.assertIn("update-ref", proc.stdout)
        self.assertNotIn("reset --keep origin/main", proc.stdout)
        self.assertEqual(self.sha(self.work, "HEAD"), local, "the topic checkout stays where it was")
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertTrue(self.backups())

    def test_a_moved_worktree_that_has_main_checked_out_is_refused(self) -> None:
        """From #2889. ``mv`` keeps a live checkout of main; ``git worktree repair`` there lets repair reset it."""
        local, upstream = self.diverge()
        linked, _gitdir = self.linked_main()
        moved = self.move(linked)
        for proc in self.assert_refused(f"main is checked out at {linked}, {NOT_THERE}.", local):
            self.assertIn(f"(checked out at {linked}, which is missing)", proc.stdout)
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

    def test_a_moved_checkout_that_is_only_behind_is_not_fast_forwarded(self) -> None:
        """From #2893. Only behind never reaches ``reset --keep``; treating the gone path as nowhere would
        ``update-ref`` and stage the reverse of the fast-forward. ``git worktree repair <path>`` from the primary
        then lets the fast-forward run in the moved checkout."""
        local = self.sha(self.work, "main")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        linked, _gitdir = self.linked_main()
        moved = self.move(linked)
        self.assertEqual(self.counts(), (0, 1))
        for proc in self.assert_refused(NOT_THERE, local):
            self.assertNotIn("merge --ff-only", proc.stdout)
        self.assertEqual(self.git(moved, "status", "--short").stdout.strip(), "")
        self.git(self.work, "worktree", "repair", str(moved))
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(f"git -C {moved} merge --ff-only origin/main", proc.stdout)
        self.assertNotIn("update-ref", proc.stdout)
        self.assertEqual(self.backups(), [])
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.sha(self.work, "HEAD"), local, "the topic checkout stays where it was")
        self.assertEqual((moved / "upstream.txt").read_text(), "upstream\n")
        self.assertEqual(self.git(moved, "status", "--short").stdout.strip(), "")

    def test_the_refusal_tells_the_user_not_to_prune_a_moved_worktree(self) -> None:
        """From #2896, its wording rewritten to the Overtoad's ruling S23-Q4 (2026-12-12). Removing a moved worktree's
        registration deletes the admin directory it still uses, and the moved checkout stops being a repository; the
        refusal says so, names ``git worktree repair``, and touches no registration itself. It names
        ``git worktree remove <path>`` only for a deleted checkout, and says not to use ``git worktree prune``, which
        also deletes the admin directory of every other unlocked worktree moved with ``mv`` and not repaired."""
        local, _upstream = self.diverge()
        linked, gitdir = self.linked_main()
        moved = self.move(linked)
        for proc in self.assert_refused(NEVER_MOVED, local):
            self.assertIn("run `git worktree repair` in its new location (or move it back)", proc.stdout)
            self.assertIn(f"If you deleted it, `git worktree remove {linked}`, then re-run.", proc.stdout)
            self.assertIn(NO_PRUNE, proc.stdout)
            self.assertNotIn("is locked", proc.stdout)
        self.assertTrue(gitdir.is_dir(), "repair must not remove the registration; that deletes this admin directory")
        self.assertEqual(self.git(moved, "rev-parse", "--is-inside-work-tree").stdout.strip(), "true")
        self.assertEqual(self.git(moved, "status", "--porcelain=v1").stdout, "")
        self.assertEqual(self.sha(moved, "HEAD"), local)

    def test_a_file_at_the_registered_path_is_not_treated_as_the_checkout(self) -> None:
        """From #2893. ``exists`` is true for a file and ``is_dir`` is not; the registration still holds main."""
        local = self.local_commit("upstream.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        linked, gitdir = self.linked_main()
        moved = self.move(linked)
        linked.write_text("occupying the registered path\n")
        for proc in self.assert_refused(f"main is checked out at {linked}, which is not a directory.", local):
            self.assertIn(f"(checked out at {linked}, which is not a directory)", proc.stdout)
            self.assertIn(f"If you deleted it, delete its registration, the directory {gitdir}, then re-run (`git worktree remove` refuses while something is at {linked}).", proc.stdout)
            self.assertIn(NEVER_MOVED, proc.stdout)
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(linked.read_text(), "occupying the registered path\n")
        self.assertEqual((moved / "upstream.txt").read_text(), "local\n")
        self.assertEqual(self.git(moved, "status", "--short").stdout.strip(), "")
        self.assertEqual(self.sha(self.work, "HEAD"), local, "the topic checkout stays where it was")

    def test_a_locked_deleted_checkout_names_the_unlock_step(self) -> None:
        """NEW [R2-m1], adapted to the Overtoad's ruling S23-Q4. ``git worktree remove`` refuses a locked registration
        (measured: "cannot remove a locked working tree", with ``--force`` too), so for a deleted checkout of main
        added with ``--lock`` the refusal names ``git worktree unlock <path>`` first; after both steps the next run
        levels main with ``update-ref``."""
        local, upstream = self.diverge()
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", "--lock", str(linked), "main")
        shutil.rmtree(linked)
        advice = f"If you deleted it, `git worktree unlock {linked}` (its registration is locked, and `git worktree remove` refuses a locked one), then `git worktree remove {linked}`, then re-run."
        for proc in self.assert_refused(f"main is checked out at {linked}, {NOT_THERE}.", local):
            self.assertIn(advice, proc.stdout)
        refused = self.git(self.work, "worktree", "remove", str(linked), check=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("cannot remove a locked working tree", refused.stderr)
        self.assert_refused(advice, local)
        self.git(self.work, "worktree", "unlock", str(linked))
        self.git(self.work, "worktree", "remove", str(linked))
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn("update-ref", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), upstream)

    def test_a_locked_registration_with_a_directory_at_its_path_is_cleared_by_deleting_it(self) -> None:
        """NEW [R2-m1], adapted to the Overtoad's ruling S23-Q4. The same lock on a deleted checkout whose path holds a
        new directory: ``git worktree remove`` refuses anything at the path, so the not-that-worktree refusal names
        the registration's admin dir, with no unlock step (the lock goes with the admin dir). After that the next run
        levels main with ``update-ref``, and the directory at the path is untouched."""
        local, upstream = self.diverge()
        self.git(self.work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", "--lock", str(linked), "main")
        admin = self.work / ".git" / "worktrees" / "linked"
        self.assertTrue((admin / "locked").is_file())
        shutil.rmtree(linked)
        linked.mkdir()
        (linked / "keep.txt").write_text("keep\n")
        for proc in self.assert_refused(f"main is registered as checked out at {linked}, but that directory is not that worktree", local):
            self.assertIn(f"Only if you deleted it, delete its registration, the directory {admin}, then re-run (`git worktree remove` refuses while something is at {linked}).", proc.stdout)
            self.assertNotIn("git worktree unlock", proc.stdout)
        shutil.rmtree(admin)
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn("update-ref", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(sorted(p.name for p in linked.iterdir()), ["keep.txt"])

    def test_no_refusal_advises_git_worktree_prune(self) -> None:
        """NEW [S23-Q4]. The Overtoad ruled (2026-12-12) that no refusal advises ``git worktree prune``: it also
        deletes the admin directory of every other unlocked worktree moved with ``mv``. With nothing, a file and then
        a directory at a deleted checkout's path (the missing-path, not-a-directory and not-that-worktree refusals),
        each refusal names prune once, in the sentence that says not to use it."""
        local, _upstream = self.diverge()
        linked, _gitdir = self.linked_main()
        shutil.rmtree(linked)
        for occupant in ("nothing", "a file", "a directory"):
            if occupant == "a file":
                linked.write_text("a file\n")
            elif occupant == "a directory":
                linked.unlink()
                linked.mkdir()
            with self.subTest(occupant=occupant):
                for proc in self.assert_refused("REFUSED: main is", local):
                    self.assertEqual(proc.stdout.count("git worktree prune"), 1, proc.stdout)
                    self.assertIn(NO_PRUNE, proc.stdout)
                    self.assertNotIn("prune`, then", proc.stdout)

    def test_a_file_left_at_a_deleted_checkouts_path_is_cleared_by_deleting_its_registration(self) -> None:
        """NEW [S23-Q4]. A file at a deleted checkout's path: ``git worktree remove`` refuses it (validation fails), so
        the refusal names the registration's admin dir; deleting that, the next run levels main with ``update-ref``
        and leaves the file alone."""
        local, upstream = self.diverge()
        linked, gitdir = self.linked_main()
        shutil.rmtree(linked)
        linked.write_text("a file\n")
        advice = f"If you deleted it, delete its registration, the directory {gitdir}, then re-run (`git worktree remove` refuses while something is at {linked})."
        for proc in self.assert_refused(f"main is checked out at {linked}, which is not a directory.", local):
            self.assertIn(advice, proc.stdout)
        self.assertNotEqual(self.git(self.work, "worktree", "remove", str(linked), check=False).returncode, 0)
        shutil.rmtree(gitdir)
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn("update-ref", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(linked.read_text(), "a file\n")

    def test_a_dangling_link_at_a_deleted_checkouts_path_is_cleared_by_deleting_its_registration(self) -> None:
        """NEW [S23-Q4]. A symlink to nothing at a deleted checkout's path reads as not there, but ``git worktree
        remove`` refuses it (git sees the link), so the refusal names the registration's admin dir; deleting that,
        the next run levels main with ``update-ref``."""
        local, upstream = self.diverge()
        linked, gitdir = self.linked_main()
        shutil.rmtree(linked)
        linked.symlink_to(self.root / "nowhere")
        for proc in self.assert_refused(f"main is checked out at {linked}, {NOT_THERE}.", local):
            self.assertIn(f"If you deleted it, delete its registration, the directory {gitdir}, then re-run (`git worktree remove` refuses while something is at {linked}).", proc.stdout)
        self.assertNotEqual(self.git(self.work, "worktree", "remove", str(linked), check=False).returncode, 0)
        shutil.rmtree(gitdir)
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn("update-ref", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertTrue(linked.is_symlink())

    def test_a_symlink_to_the_moved_checkout_is_leveled_in_place(self) -> None:
        """From #2893. The registered path follows to the live checkout, so ``reset --keep`` runs there."""
        local = self.local_commit("upstream.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        linked, _gitdir = self.linked_main()
        moved = self.move(linked)
        linked.symlink_to(moved, target_is_directory=True)
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(f"git -C {linked} reset --keep origin/main", proc.stdout)
        self.assertNotIn("REFUSED", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.sha(self.work, "HEAD"), local, "the topic checkout stays where it was")
        self.assertEqual((moved / "upstream.txt").read_text(), "upstream\n")
        self.assertEqual(self.git(moved, "status", "--short").stdout.strip(), "")
        self.assertTrue(self.backups())

    def test_a_recreated_directory_does_not_let_repair_move_main(self) -> None:
        """From #2896. ``mkdir`` of the old path is not the checkout ``mv`` kept: git there is not in a repository
        (the test's ceiling stops the walk), so the path is refused as not that worktree."""
        local, upstream = self.diverge()
        linked, gitdir = self.linked_main()
        moved = self.move(linked)
        linked.mkdir()
        self.assertFalse((linked / ".git").exists())
        self.assertEqual((gitdir / "HEAD").read_text().strip(), "ref: refs/heads/main")
        for proc in self.assert_refused(f"main is registered as checked out at {linked}, but that directory is not that worktree (git fails there:", local):
            self.assertNotIn("LEVEL: local main is origin/main", proc.stdout)
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.sha(moved, "HEAD"), local)
        self.assertEqual(self.git(moved, "status", "--porcelain=v1").stdout, "")
        self.assertEqual((moved / "local.txt").read_text(), "local\n")
        self.assertFalse((moved / "upstream.txt").exists())
        self.assertFalse((linked / "upstream.txt").exists())
        self.assertEqual(self.sha(self.work, "HEAD"), self.sha(self.work, "topic"))

    def _merge_in_progress_then_moved(self) -> tuple[str, Path, Path, Path]:
        """main and upstream both add ``upstream.txt``; a merge of origin/main conflicts in the linked checkout of main,
        which is then moved. Returns (local, linked, its git dir, moved)."""
        local = self.local_commit("upstream.txt", "local\n", "local only")
        self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        linked, gitdir = self.linked_main()
        proc = self.git(linked, "merge", "--no-edit", "origin/main", check=False)
        self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue((gitdir / "MERGE_HEAD").is_file())
        return local, linked, gitdir, self.move(linked)

    def test_a_merge_in_a_moved_checkout_is_refused_first_and_named_by_its_admin_dir(self) -> None:
        """NEW [CL-4]. The operation in progress refuses before the missing path, as before, but it is
        in the moved checkout: the refusal names the worktree by its admin dir, not the old path."""
        local, linked, gitdir, moved = self._merge_in_progress_then_moved()
        for proc in self.assert_refused(f"REFUSED: the worktree registered in {gitdir} has an operation in progress (MERGE_HEAD).", local):
            self.assertIn(f"(checked out at {linked}, which is missing)", proc.stdout)
            self.assertNotIn(f"{linked} has an operation in progress", proc.stdout)
            self.assertNotIn("git worktree", proc.stdout)
        self.assertTrue((gitdir / "MERGE_HEAD").is_file(), "the merge is left for its owner to finish or abort")
        self.assertIn("<<<<<<<", (moved / "upstream.txt").read_text())

    def test_a_merge_in_a_moved_checkout_is_refused_before_another_clone_at_its_path(self) -> None:
        """NEW [CL-4]. Another clone at the old path makes the first line say it is not that worktree;
        the merge is still the moved checkout's, and its refusal comes first, named by the admin dir."""
        local, linked, gitdir, moved = self._merge_in_progress_then_moved()
        self.git(self.root, "clone", "-q", str(self.origin), str(linked))
        for proc in self.assert_refused(f"REFUSED: the worktree registered in {gitdir} has an operation in progress (MERGE_HEAD).", local):
            self.assertIn(f"(registered as checked out at {linked}, which is not that worktree)", proc.stdout)
            self.assertNotIn(f"{linked} has an operation in progress", proc.stdout)
            self.assertNotIn("git worktree", proc.stdout)
        self.assertTrue((gitdir / "MERGE_HEAD").is_file())
        self.assertIn("<<<<<<<", (moved / "upstream.txt").read_text())


class MoveBackTests(MissingCheckoutWorld):
    """A level main ignores a gone checkout; moving the directory back recovers it (#2900, #2903)."""

    def test_a_level_main_does_not_refuse_a_moved_checkout(self) -> None:
        """From #2900. LEVEL returns before the directory check: a no-op stays a no-op. The first line still names
        the holder and says its directory is missing."""
        linked, _gitdir = self.linked_main()
        moved = self.move(linked)
        level = self.sha(self.work, "main")
        self.assertEqual(level, self.sha(self.work, "origin/main"))
        status = self.tool("status", "--no-fetch")
        self.assert_tool(status, 0)
        self.assertIn("LEVEL: local main is origin/main.", status.stdout)
        self.assertIn(f"(checked out at {linked}, which is missing)", status.stdout)
        self.assertNotIn("not checked out in any worktree", status.stdout)
        self.assertNotIn("No such file or directory", status.stderr)
        for args in (("repair", "--no-fetch"), ("repair", "--apply", "--no-fetch")):
            proc = self.tool(*args)
            self.assert_tool(proc, 0)
            self.assertIn("LEVEL: local main is origin/main. Nothing to do.", proc.stdout)
            self.assertNotIn("REFUSED", proc.stdout)
            self.assertNotIn("Plan:", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), level)
        self.assertEqual(self.backups(), [])
        self.assertEqual(self.git(moved, "status", "--porcelain=v1").stdout, "")
        self.assertEqual(self.sha(moved, "HEAD"), level, "the moved checkout's HEAD stays on the level commit")

    def test_moving_the_directory_back_lets_repair_reset_there(self) -> None:
        """From #2900. The other recovery the refusal names: no ``git worktree repair``, the registration is unchanged."""
        local, upstream = self.diverge()
        linked, _gitdir = self.linked_main()
        moved = self.move(linked)
        for proc in self.assert_refused(NOT_THERE, local):
            self.assertIn("(or move it back)", proc.stdout)
        self.assertEqual(self.git(moved, "status", "--porcelain=v1").stdout, "")
        moved.rename(linked)
        self.assertTrue((linked / ".git").is_file(), "moving it back restores the checkout git already had registered")
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(f"git -C {linked} reset --keep origin/main", proc.stdout)
        self.assertNotIn(str(moved), proc.stdout)
        self.assertEqual(self.sha(linked, "HEAD"), upstream)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.git(linked, "status", "--porcelain=v1").stdout, "")
        self.assertTrue((linked / "upstream.txt").is_file())
        self.assertFalse((linked / "local.txt").exists())
        self.assertTrue(self.backups())
        self.assertEqual(self.sha(self.work, "HEAD"), local, "the topic checkout stays where it was")

    def test_moving_an_only_behind_checkout_back_fast_forwards_it(self) -> None:
        """From #2903. Only behind, moved and moved back: ``merge --ff-only`` in that checkout, not ``reset --keep``
        (the ahead path) and not ``update-ref``."""
        behind = self.sha(self.work, "main")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        linked, _gitdir = self.linked_main()
        moved = self.move(linked)
        for proc in self.assert_refused(NOT_THERE, local=behind):
            self.assertNotIn("merge --ff-only", proc.stdout)
        self.assertFalse((moved / "upstream.txt").exists())
        moved.rename(linked)
        plan = f"git -C {linked} merge --ff-only origin/main"
        dry = self.tool("repair", "--no-fetch")
        self.assert_tool(dry, 0)
        self.assertIn(plan, dry.stdout)
        self.assertIn("Dry run: nothing was changed", dry.stdout)
        self.assertEqual(self.sha(self.work, "main"), behind)
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(plan, proc.stdout)
        self.assertNotIn("reset --keep", proc.stdout)
        self.assertNotIn("update-ref", proc.stdout)
        self.assertEqual(self.sha(linked, "HEAD"), upstream)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.sha(self.work, "topic"), behind, "the topic checkout must not fast-forward")
        self.assertEqual((linked / "upstream.txt").read_text(), "upstream\n")
        self.assertFalse((self.work / "upstream.txt").exists())
        self.assertEqual(self.backups(), [])
        reflog = self.git(self.work, "log", "-g", "-1", "--format=%gs", "main").stdout
        self.assertIn("Fast-forward", reflog)


class DroppedCheckoutTests(MissingCheckoutWorld):
    """A linked checkout of main whose ``gitdir`` file is empty, when main is level or only behind (#2890)."""

    def _drop_linked_main(self) -> tuple[str, Path, Path]:
        linked, gitdir = self.linked_main()
        self.assertEqual((gitdir / "HEAD").read_text(encoding="utf-8").strip(), "ref: refs/heads/main")
        local = self.sha(self.work, "main")
        (gitdir / "gitdir").write_bytes(b"")
        self.assertNotIn(str(linked), self.git(self.work, "worktree", "list", "--porcelain").stdout)
        return local, linked, gitdir

    def test_an_already_level_main_does_not_consult_a_dropped_checkout(self) -> None:
        """From #2890, its first-line assertion adapted (ruling S22-Q8, status names the holder). LEVEL returns
        before any refusal; the first line names the holder instead of saying main is checked out nowhere."""
        local, linked, gitdir = self._drop_linked_main()
        self.assertEqual(self.counts(), (0, 0))
        for args in (("repair", "--no-fetch"), ("repair", "--apply", "--no-fetch")):
            proc = self.tool(*args)
            self.assert_tool(proc, 0)
            self.assertIn(f"(checked out by the worktree registered in {gitdir}, whose gitdir file is empty)", proc.stdout)
            self.assertIn("LEVEL: local main is origin/main. Nothing to do.", proc.stdout)
            self.assertNotIn("REFUSED:", proc.stdout)
            self.assertNotIn("Plan:", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.sha(linked, "HEAD"), local)
        self.assertEqual(self.backups(), [])
        self.assertEqual(self.git(linked, "status", "--porcelain=v1").stdout, "")

    def test_a_dropped_checkout_of_an_only_behind_main_is_not_fast_forwarded(self) -> None:
        """From #2890, its first-line assertion adapted. Only behind still reaches the scan: no ``merge --ff-only``,
        no ``update-ref``."""
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        local, linked, gitdir = self._drop_linked_main()
        self.assertNotEqual(local, upstream)
        self.assertEqual(self.counts(), (0, 1))
        for proc in self.assert_refused("its gitdir file is empty, so `git worktree list` omits it and its directory is unknown", local):
            self.assertIn(f"(checked out by the worktree registered in {gitdir}, whose gitdir file is empty)", proc.stdout)
            self.assertNotIn("merge --ff-only", proc.stdout)
            self.assertNotIn("LEVEL:", proc.stdout)
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.sha(linked, "HEAD"), local)
        self.assertEqual(self.git(linked, "status", "--porcelain=v1").stdout, "")


class AutoMaintenanceTests(MissingCheckoutWorld):
    """NEW [R2-M1]. From git 2.54 a fetch or a merge starts automatic maintenance, whose worktree-prune task deletes the
    registration of a checkout whose gitdir file is empty, or that was moved and whose admin index is older than
    gc.worktreePruneExpire. The tool's own fetch and fast-forward must not: it runs every git command with
    ``maintenance.auto=false`` and ``gc.auto=0``. These cases turn maintenance back on, in the foreground, for the tool's
    run only (the fixture keeps it off for its own git commands), and skip on a git that has no such prune."""

    MAINTENANCE_ON = {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "maintenance.autoDetach", "GIT_CONFIG_VALUE_0": "false"}

    def setUp(self) -> None:
        super().setUp()
        version = self.git(self.root, "--version").stdout.split()[2]
        if tuple(int(n) for n in re.findall(r"\d+", version)[:2]) < (2, 54):
            self.skipTest(f"git {version} does not prune worktrees from a fetch or a merge (git 2.54 started that), so there is nothing to pin")

    def test_status_and_a_dry_run_do_not_prune_a_dropped_checkout_of_main(self) -> None:
        """NEW [R2-M1]. T3 says not to prune a checkout of main whose gitdir file is empty; the tool's own fetch, in
        ``status`` and in a dry-run ``repair``, must not prune it either."""
        local = self.local_commit("local.txt", "local\n", "local only")
        self.land("upstream.txt", "upstream\n", "upstream only")
        linked, gitdir = self.linked_main()
        (gitdir / "gitdir").write_bytes(b"")
        status = self.tool("status", extra=self.MAINTENANCE_ON)
        self.assert_tool(status, 1)
        self.assertIn(f"(checked out by the worktree registered in {gitdir}, whose gitdir file is empty)", status.stdout)
        self.assertTrue(gitdir.is_dir(), "the tool's fetch must not prune the registration")
        dry = self.tool("repair", extra=self.MAINTENANCE_ON)
        self.assert_tool(dry, 1)
        self.assertIn("its gitdir file is empty", dry.stdout)
        self.assertTrue(gitdir.is_dir(), "the tool's fetch must not prune the registration")
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.git(linked, "status", "--porcelain=v1").stdout, "")

    def test_an_only_behind_fast_forward_does_not_prune_another_moved_worktree(self) -> None:
        """NEW [R2-M1]. ``repair --apply`` fast-forwards an only-behind main with ``git merge --ff-only``; the maintenance
        that merge would start deletes the admin dir of another worktree moved three months ago. It must not."""
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        other = self.root / "other"
        self.git(self.work, "worktree", "add", "-q", "-b", "side", str(other))
        admin = Path(self.git(other, "rev-parse", "--absolute-git-dir").stdout.strip())
        old = time.time() - 120 * 86400
        for entry in [*admin.iterdir(), admin]:
            os.utime(entry, (old, old))
        moved = self.root / "other-moved"
        other.rename(moved)
        proc = self.tool("repair", "--apply", "--no-fetch", extra=self.MAINTENANCE_ON)
        self.assert_tool(proc, 0)
        self.assertIn(f"git -C {self.work} merge --ff-only origin/main", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertTrue(admin.is_dir(), "the fast-forward's maintenance must not prune another moved worktree")
        self.assertEqual(self.git(moved, "status", "--porcelain=v1").returncode, 0)


if __name__ == "__main__":
    import unittest

    unittest.main()
