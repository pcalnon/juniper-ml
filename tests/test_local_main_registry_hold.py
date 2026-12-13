#!/usr/bin/env python3
"""``repair`` reads the worktree registry itself: what holds main there, and what refuses because it cannot be read.

Project:     Juniper
Sub-Project: juniper-ml
Application: regression tests
Author:      Paul Calnon (authored via Claude Code)
License:     MIT License

``git worktree list`` omits a linked worktree whose ``gitdir`` file is missing, empty or unreadable, and shows one
whose file holds only whitespace at its admin directory (git 2.53). Neither stops that worktree holding main, so
``util/local_main_sync.py`` scans every admin dir (the common dir and each ``worktrees/<id>``): it holds main when
its ``HEAD`` is a symbolic ref to exactly ``refs/heads/main``, or its ``rebase-merge/head-name`` or
``rebase-apply/head-name`` is exactly ``refs/heads/main``. A missing ``HEAD`` or ``head-name`` holds nothing; one that
cannot be read or decoded, or a registry that cannot be listed, refuses, because absence of proof is not proof. A
holder whose ``gitdir`` file is missing, empty or blank has no known directory and is refused, with a merge in
progress there too. Two holders are refused, and so is a repository whose refs are not stored as files, as git itself
reports it (``git rev-parse --show-ref-format``), whatever ``git config`` reads. A ``HEAD`` that is a symlink naming
``refs/heads/main`` (``core.preferSymlinkRefs``) is a checkout of main; a bare repository's own ``HEAD`` and a stray
file in the registry hold nothing. An admin dir or a registered path that cannot be searched refuses the same way on
every Python (3.12's and 3.13's ``Path.is_dir`` raised there; 3.14's read False).

Each wrong arm either moves ``refs/heads/main`` under a live rebase or checkout (``update-ref``), or refuses a repair
that should level main. Carried from #2882 (the rebase half), #2886 (the ``HEAD`` half) and #2874 (an undecodable
``gitdir``), de-duplicated and rewritten to the carrier's refusal texts; NEW marks a case no pull request covered;
"From the CODE lens" marks a test the session-23 code review wrote, and a bracketed id the finding of that review a
test answers. Same fixture and git isolation as ``tests/test_local_main_sync.py``.
"""

from __future__ import annotations

import contextlib
import os
import shutil
import stat
from pathlib import Path

from tests.test_local_main_sync import GitWorld

REBASING = "a rebase of main is in progress"
UNPROVEN = "so a checkout or rebase of main could not be ruled out"
NOTHING = "Nothing was changed."


class RegistryWorld(GitWorld):
    """Fixture builders and checks shared by the cases below."""

    def conflict(self) -> str:
        """One local commit and one upstream commit that both add ``upstream.txt``. Returns the local sha."""
        local = self.local_commit("upstream.txt", "local\n", "local only")
        self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        return local

    def leave_main(self) -> None:
        """Check ``topic`` out in the primary, so a repair that does not refuse uses ``update-ref``."""
        self.git(self.work, "switch", "-q", "-c", "topic")
        self.assertEqual(self.git(self.work, "symbolic-ref", "--short", "HEAD").stdout.strip(), "topic")

    def common(self) -> Path:
        return Path(self.git(self.work, "rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip())

    def git_dir(self, checkout: Path) -> Path:
        return Path(self.git(checkout, "rev-parse", "--absolute-git-dir").stdout.strip())

    def assert_omitted(self, linked: Path) -> None:
        listed = self.git(self.work, "worktree", "list", "--porcelain").stdout
        self.assertNotIn(str(linked), listed, "the fixture must drop the worktree from `git worktree list`")

    def restore_mode(self, path: Path) -> None:
        """Give ``path`` its mode back at cleanup, so the temporary tree can be deleted; a test may have removed it."""
        mode = path.stat().st_mode

        def restore() -> None:
            with contextlib.suppress(FileNotFoundError):
                path.chmod(mode)

        self.addCleanup(restore)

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
            procs.append(proc)
        self.assertEqual(self.sha(self.work, "main"), local, "a refusal must leave main where it was")
        self.assertEqual(self.backups(), [], "a refusal must not leave a backup branch")
        return procs

    def reftable_with_linked_main(self) -> tuple[Path, Path, str]:
        """A reftable clone whose main holds one local commit and lacks one upstream commit, the clone on ``topic`` and
        main in a linked worktree. Skips where git cannot clone into the reftable format. Returns (clone, linked,
        local)."""
        work = self.root / "work-reftable"
        proc = self.git(self.root, "clone", "-q", "--ref-format=reftable", str(self.origin), str(work), check=False)
        if proc.returncode != 0 and ("ref-format" in proc.stderr or "reftable" in proc.stderr):
            self.skipTest(f"this git cannot clone into the reftable format: {proc.stderr.strip()}")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.identify(work)
        self.write(work, "local.txt", "local\n")
        self.commit_all(work, "local only", extra={"JUNIPER_ALLOW_COMMIT_ON_MAIN": "1"})
        local = self.sha(work, "main")
        self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(work, "fetch", "-q", "origin")
        self.git(work, "switch", "-q", "-c", "topic")
        linked = self.root / "linked-reftable"
        self.git(work, "worktree", "add", "-q", str(linked), "main")
        admin = self.git_dir(linked)
        self.assertNotIn("refs/heads/main", (admin / "HEAD").read_text(), "the fixture's HEAD file must not name main")
        return work, linked, local

    def assert_reftable_refused(self, work: Path, linked: Path, local: str, extra: dict | None = None) -> None:
        """A dry run and --apply both refuse the reftable repository and leave main and the linked checkout alone."""
        for args in (("repair", "--no-fetch"), ("repair", "--apply", "--no-fetch")):
            refused = self.tool(*args, repo=work, extra=extra)
            self.assert_tool(refused, 1)
            self.assertIn("stores its refs as reftable (extensions.refStorage)", refused.stdout)
            self.assertIn(UNPROVEN, refused.stdout)
            self.assertNotIn("update-ref", refused.stdout)
        self.assertEqual(self.sha(work, "main"), local)
        self.assertEqual(self.sha(linked, "HEAD"), local)
        self.assertEqual(self.git(linked, "status", "--porcelain=v1").stdout, "")
        self.assertEqual(self.git(linked, "diff", "--cached", "--name-status").stdout, "")
        shutil.rmtree(linked)
        self.git(work, "worktree", "prune")

    def assert_main_moved(self, local: str, upstream: str) -> None:
        """No worktree holds main: ``update-ref`` levels it and the primary's ``topic`` stays."""
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn("(not checked out in any worktree)", proc.stdout)
        self.assertIn("update-ref", proc.stdout)
        self.assertNotIn("REFUSED", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertNotEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.sha(self.work, "HEAD"), self.sha(self.work, "topic"))
        self.assertTrue(self.backups())


class RebaseHoldTests(RegistryWorld):
    """The ``rebase-*/head-name`` half of the scan, for worktrees the list omits (#2882)."""

    def _linked_rebase_of_main(self, *rebase_args: str) -> tuple[str, Path, Path]:
        """A conflicted rebase of main in a linked worktree. Returns (local sha, checkout, its git dir)."""
        local = self.conflict()
        self.leave_main()
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        proc = self.git(linked, "rebase", *rebase_args, "origin/main", check=False)
        self.assertNotEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("CONFLICT", proc.stdout + proc.stderr)
        gitdir = self.git_dir(linked)
        marker = "rebase-apply" if rebase_args else "rebase-merge"
        self.assertEqual((gitdir / marker / "head-name").read_text().strip(), "refs/heads/main")
        return local, linked, gitdir

    def test_a_missing_gitdir_file_does_not_hide_a_rebase_of_main(self) -> None:
        """From #2882. Deleting ``gitdir`` omits the worktree; ``head-name`` is still there. Its directory is unknown,
        so the refusal names the worktree by its admin dir [claims n9]."""
        local, linked, gitdir = self._linked_rebase_of_main()
        (gitdir / "gitdir").unlink()
        self.assert_omitted(linked)
        for proc in self.assert_refused(f"{REBASING} in the worktree registered in {gitdir} (rebase-merge)", local):
            self.assertIn(f"(rebase of main in progress in the worktree registered in {gitdir} (rebase-merge))", proc.stdout)
        self.assertTrue((gitdir / "rebase-merge").is_dir())
        self.assertIn("<<<<<<<", (linked / "upstream.txt").read_text())

    def test_an_unreadable_gitdir_file_does_not_hide_a_rebase_of_main(self) -> None:
        """From #2882. Mode 000 on ``gitdir`` omits the worktree too. The rebase is reported before the file that
        cannot be read, because the scan reports a holder's unreadable ``gitdir`` only after its rebase check."""
        local, linked, gitdir = self._linked_rebase_of_main()
        record = gitdir / "gitdir"
        self.restore_mode(record)
        record.chmod(0)
        self.assertFalse(os.access(record, os.R_OK), "mode 000 must be unreadable, or this is not the PermissionError arm")
        self.assert_omitted(linked)
        self.assert_refused(f"{REBASING} in the worktree registered in {gitdir} (rebase-merge)", local)
        record.chmod(stat.S_IRUSR | stat.S_IWUSR)
        self.assertIn("<<<<<<<", (linked / "upstream.txt").read_text())

    def test_a_dropped_apply_backend_rebase_of_main_is_refused(self) -> None:
        """From #2882. The apply backend's ``head-name`` lives under ``rebase-apply``."""
        local, linked, gitdir = self._linked_rebase_of_main("--apply")
        (gitdir / "gitdir").write_bytes(b"")
        self.assert_omitted(linked)
        self.assertTrue((gitdir / "rebase-apply").is_dir())
        self.assert_refused(f"{REBASING} in the worktree registered in {gitdir} (rebase-apply)", local)
        self.assertIn("<<<<<<<", (linked / "upstream.txt").read_text())

    def test_an_undecodable_head_name_refuses_rather_than_moving_main(self) -> None:
        """From #2882. A byte that is not UTF-8 is not ``refs/heads/main``, and not proof that the rebase is of another branch."""
        local, linked, gitdir = self._linked_rebase_of_main()
        (gitdir / "gitdir").write_bytes(b"")
        self.assert_omitted(linked)
        head_name = gitdir / "rebase-merge" / "head-name"
        head_name.write_bytes(b"\xff")
        for proc in self.assert_refused(f"{head_name} could not be read (UnicodeDecodeError), {UNPROVEN}", local):
            self.assertIn(f"(could not be determined: {head_name} could not be read (UnicodeDecodeError))", proc.stdout)
        self.assertTrue((gitdir / "rebase-merge").is_dir())

    def test_an_unreadable_head_name_refuses_rather_than_moving_main(self) -> None:
        """From #2882. ``PermissionError`` is not ``FileNotFoundError``; continuing on every ``OSError`` would ``update-ref``."""
        local, linked, gitdir = self._linked_rebase_of_main()
        (gitdir / "gitdir").write_bytes(b"")
        self.assert_omitted(linked)
        head_name = gitdir / "rebase-merge" / "head-name"
        self.restore_mode(head_name)
        head_name.chmod(0)
        self.assertFalse(os.access(head_name, os.R_OK), "mode 000 must be unreadable, or this is not the PermissionError arm")
        self.assert_refused(f"{head_name} could not be read (PermissionError), {UNPROVEN}", local)
        head_name.chmod(stat.S_IRUSR | stat.S_IWUSR)

    def test_a_dropped_worktree_rebasing_another_branch_does_not_hold_main(self) -> None:
        """From #2882. ``head-name`` is ``refs/heads/other``: the scan keeps looking instead of refusing every marker."""
        local = self.conflict()
        self.leave_main()
        upstream = self.sha(self.work, "origin/main")
        self.git(self.work, "branch", "other", local)
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "other")
        proc = self.git(linked, "rebase", "origin/main", check=False)
        self.assertNotEqual(proc.returncode, 0, proc.stderr)
        gitdir = self.git_dir(linked)
        self.assertEqual((gitdir / "rebase-merge" / "head-name").read_text().strip(), "refs/heads/other")
        (gitdir / "gitdir").write_bytes(b"")
        self.assert_omitted(linked)
        self.assert_main_moved(local, upstream)
        self.assertTrue((gitdir / "rebase-merge").is_dir())
        self.assertIn("<<<<<<<", (linked / "upstream.txt").read_text())

    def test_a_dropped_worktree_rebasing_mainline_does_not_hold_main(self) -> None:
        """NEW. ``head-name`` is ``refs/heads/mainline``, which starts with ``refs/heads/main`` and is another branch:
        a prefix match would refuse a repair that should level main (the ``head-name`` side of #2886's ``mainline``)."""
        local = self.conflict()
        self.leave_main()
        upstream = self.sha(self.work, "origin/main")
        self.git(self.work, "branch", "mainline", local)
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "mainline")
        proc = self.git(linked, "rebase", "origin/main", check=False)
        self.assertNotEqual(proc.returncode, 0, proc.stderr)
        gitdir = self.git_dir(linked)
        self.assertEqual((gitdir / "rebase-merge" / "head-name").read_text().strip(), "refs/heads/mainline")
        (gitdir / "gitdir").write_bytes(b"")
        self.assert_omitted(linked)
        self.assert_main_moved(local, upstream)
        self.assertTrue((gitdir / "rebase-merge").is_dir())

    def test_a_topic_marker_checked_before_an_apply_hold_of_main_still_refuses(self) -> None:
        """From #2882. One admin dir: ``rebase-merge`` names topic, ``rebase-apply`` names main. The first miss must not end the scan."""
        local = self.conflict()
        self.leave_main()
        hold = self.common() / "worktrees" / "hold"
        (hold / "rebase-merge").mkdir(parents=True)
        (hold / "rebase-merge" / "head-name").write_text("refs/heads/topic\n")
        (hold / "rebase-apply").mkdir()
        (hold / "rebase-apply" / "head-name").write_text("refs/heads/main\n")
        (hold / "gitdir").write_bytes(b"")
        self.assert_refused(f"{REBASING} in the worktree registered in {hold} (rebase-apply)", local)

    def test_a_marker_directory_without_head_name_does_not_hold_main(self) -> None:
        """From #2882. A missing ``head-name`` is not an unreadable one; refusing it would block repair on an empty marker."""
        local = self.conflict()
        self.leave_main()
        upstream = self.sha(self.work, "origin/main")
        hold = self.common() / "worktrees" / "hold"
        (hold / "rebase-merge").mkdir(parents=True)
        (hold / "rebase-apply").mkdir()
        (hold / "gitdir").write_bytes(b"")
        self.assert_main_moved(local, upstream)

    def test_an_unreadable_worktree_registry_refuses_repair(self) -> None:
        """From #2882. A registry the scan cannot list proves nothing about main; continuing would ``update-ref``."""
        local = self.conflict()
        self.leave_main()
        registry = self.common() / "worktrees"
        registry.mkdir(exist_ok=True)
        self.restore_mode(registry)
        registry.chmod(0)
        self.assertFalse(os.access(registry, os.R_OK), "mode 000 must be unreadable, or this is not the PermissionError arm")
        try:
            for proc in self.assert_refused(f"the worktree registry {registry} could not be listed (PermissionError), {UNPROVEN}", local):
                self.assertIn("(could not be determined: the worktree registry", proc.stdout)
            status = self.tool("status", "--no-fetch")
            self.assert_tool(status, 1)
            self.assertIn("(could not be determined: the worktree registry", status.stdout)
        finally:
            registry.chmod(0o755)


class CheckoutHoldTests(RegistryWorld):
    """The ``HEAD`` half of the scan, and a holder whose directory is unknown (#2886, #2874)."""

    def _linked_main(self) -> tuple[str, str, Path, Path]:
        """Local main diverged, primary on ``topic``, ``main`` checked out in a linked worktree."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.leave_main()
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        gitdir = self.git_dir(linked)
        self.assertEqual((gitdir / "HEAD").read_text(encoding="utf-8").strip(), "ref: refs/heads/main")
        return local, upstream, linked, gitdir

    def test_a_missing_gitdir_file_does_not_hide_a_checkout_of_main(self) -> None:
        """From #2886. Deleting ``gitdir`` is a missing file, not an empty read; the checkout is still on main.
        ``status`` names that holder; it does not say main is checked out nowhere."""
        local, upstream, linked, gitdir = self._linked_main()
        (gitdir / "gitdir").unlink()
        self.assert_omitted(linked)
        for proc in self.assert_refused("its gitdir file is missing, so `git worktree list` omits it and its directory is unknown", local):
            self.assertIn("Run `git worktree repair` inside that checkout", proc.stdout)
        status = self.tool("status", "--no-fetch")
        self.assert_tool(status, 1)
        self.assertIn(f"(checked out by the worktree registered in {gitdir}, whose gitdir file is missing)", status.stdout)
        self.assertNotIn("not checked out in any worktree", status.stdout)
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.git(linked, "status", "--porcelain=v1").stdout, "")

    def test_a_whitespace_gitdir_file_is_not_a_blank_path_to_reset(self) -> None:
        """From #2886, rewritten. A ``gitdir`` of only whitespace names no directory. #2886 also pinned what
        ``git worktree list`` prints for it, which is git-version-specific (git 2.53 shows the admin dir, prunable),
        so this asserts only the refusal and that nothing moved."""
        local, upstream, linked, gitdir = self._linked_main()
        (gitdir / "gitdir").write_bytes(b"   \n")
        for proc in self.assert_refused("its gitdir file holds only whitespace", local):
            self.assertNotIn("reset --keep", proc.stdout)
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.git(linked, "status", "--porcelain=v1").stdout, "")
        self.assertEqual(self.sha(self.work, "HEAD"), self.sha(self.work, "topic"))

    def test_an_undecodable_head_on_an_unlisted_worktree_is_refused(self) -> None:
        """From #2886. A ``HEAD`` that is not UTF-8 is not proof the checkout is on some other branch."""
        local, _upstream, linked, gitdir = self._linked_main()
        (gitdir / "gitdir").write_bytes(b"")
        (gitdir / "HEAD").write_bytes(b"\xff")
        self.assert_omitted(linked)
        self.assert_refused(f"{gitdir / 'HEAD'} could not be read (UnicodeDecodeError), {UNPROVEN}", local)

    def test_an_unreadable_head_on_an_unlisted_worktree_is_refused(self) -> None:
        """From #2886. ``PermissionError`` must refuse; continuing on every ``OSError`` would ``update-ref`` unread."""
        local, _upstream, linked, gitdir = self._linked_main()
        (gitdir / "gitdir").write_bytes(b"")
        head = gitdir / "HEAD"
        self.restore_mode(head)
        head.chmod(0)
        self.assertFalse(os.access(head, os.R_OK), "mode 000 must be unreadable, or this is not the PermissionError arm")
        self.assert_omitted(linked)
        try:
            self.assert_refused(f"{head} could not be read (PermissionError), {UNPROVEN}", local)
        finally:
            head.chmod(stat.S_IRUSR | stat.S_IWUSR)

    def test_a_missing_head_on_an_unlisted_worktree_does_not_hold_main(self) -> None:
        """From #2886. A missing ``HEAD`` is ``FileNotFoundError``, which must not take the fail-closed arm."""
        local, upstream, linked, gitdir = self._linked_main()
        (gitdir / "gitdir").write_bytes(b"")
        (gitdir / "HEAD").unlink()
        self.assert_omitted(linked)
        self.assert_main_moved(local, upstream)

    def test_an_unlisted_worktree_on_mainline_still_moves_main(self) -> None:
        """From #2886. ``ref: refs/heads/mainline`` contains ``refs/heads/main`` and is another branch."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.leave_main()
        self.git(self.work, "branch", "mainline")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "mainline")
        gitdir = self.git_dir(linked)
        self.assertEqual((gitdir / "HEAD").read_text(encoding="utf-8").strip(), "ref: refs/heads/mainline")
        (gitdir / "gitdir").write_bytes(b"")
        self.assert_omitted(linked)
        self.assert_main_moved(local, upstream)

    def test_a_merge_on_main_in_an_unlisted_worktree_is_refused(self) -> None:
        """From #2886. A conflicted merge keeps ``HEAD`` on main and adds ``MERGE_HEAD``. The holder's directory is
        unknown, and that refusal comes first: the registration has to come back before the merge can be finished."""
        local = self.local_commit("upstream.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.leave_main()
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        gitdir = self.git_dir(linked)
        proc = self.git(linked, "merge", "--no-edit", "origin/main", check=False)
        self.assertNotEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue((gitdir / "MERGE_HEAD").is_file())
        (gitdir / "gitdir").write_bytes(b"")
        self.assert_omitted(linked)
        self.assert_refused("its gitdir file is empty, so `git worktree list` omits it and its directory is unknown", local)
        self.assertTrue((gitdir / "MERGE_HEAD").is_file(), "the merge is left for its owner to finish or abort")
        self.assertIn("<<<<<<<", (linked / "upstream.txt").read_text())
        self.assertNotEqual(self.sha(self.work, "main"), upstream)

    def test_an_undecodable_gitdir_registration_is_refused(self) -> None:
        """From #2874. The ``gitdir`` file of a checkout of main is not UTF-8 (git still lists a garbled path).
        ``status`` names the holder and does not stop on the path; ``repair`` refuses before any plan."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.leave_main()
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        gitdir = self.git_dir(linked)
        (gitdir / "gitdir").write_bytes(b"/no/such/linked/.git\xff")
        status = self.tool("status", "--no-fetch")
        self.assert_tool(status, 1)
        self.assertIn(f"(checked out by the worktree registered in {gitdir}, whose gitdir file could not be read)", status.stdout)
        self.assertNotIn("not checked out in any worktree", status.stdout)
        self.assertNotIn("No such file or directory", status.stderr)
        for proc in self.assert_refused(f"{gitdir / 'gitdir'} could not be read (UnicodeDecodeError), {UNPROVEN}", local):
            self.assertNotIn("reset --keep", proc.stdout)
            self.assertNotIn("REFUSED by git", proc.stdout)
        self.assertNotEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.sha(self.work, "HEAD"), self.sha(self.work, "topic"), "the topic checkout stays where it was")

    def test_a_symlinked_head_naming_main_holds_main(self) -> None:
        """From the CODE lens [CL-1]. ``core.preferSymlinkRefs=true`` writes HEAD as a symlink to ``refs/heads/main``,
        which git reads as a checkout of main; read through, it is main's commit. ``update-ref`` under that checkout
        would leave its index a staged revert of origin/main, so the primary is reset instead."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        head = self.work / ".git" / "HEAD"
        head.unlink()
        head.symlink_to("refs/heads/main")
        self.assertEqual(self.git(self.work, "symbolic-ref", "HEAD").stdout.strip(), "refs/heads/main")
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(f"(checked out in {self.work})", proc.stdout)
        self.assertIn(f"git -C {self.work} reset --keep origin/main", proc.stdout)
        self.assertNotIn("update-ref", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.git(self.work, "diff", "--cached", "--name-status").stdout, "")
        self.assertEqual([b.split()[1] for b in self.backups()], [local])

    def test_a_symlinked_head_in_a_linked_worktree_holds_main(self) -> None:
        """NEW [CL-1, its linked half]. git writes a linked worktree's symlinked HEAD as ``refs/heads/main`` relative to
        its admin dir, where nothing is, so read through it is missing; git still reads it as main."""
        _local, upstream, linked, gitdir = self._linked_main()
        head = gitdir / "HEAD"
        head.unlink()
        head.symlink_to("refs/heads/main")
        self.assertFalse(head.exists(), "the link must dangle, as the one git writes does")
        self.assertEqual(self.git(linked, "symbolic-ref", "HEAD").stdout.strip(), "refs/heads/main")
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 0)
        self.assertIn(f"git -C {linked} reset --keep origin/main", proc.stdout)
        self.assertNotIn("update-ref", proc.stdout)
        self.assertEqual(self.sha(linked, "HEAD"), upstream)
        self.assertEqual(self.git(linked, "diff", "--cached", "--name-status").stdout, "")

    def test_a_symlinked_head_naming_another_branch_does_not_hold_main(self) -> None:
        """NEW [CL-1, its control]. A HEAD symlink to ``refs/heads/mainline`` is another branch: main is held nowhere."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.leave_main()
        self.git(self.work, "branch", "mainline")
        head = self.work / ".git" / "HEAD"
        head.unlink()
        head.symlink_to("refs/heads/mainline")
        self.assertEqual(self.git(self.work, "symbolic-ref", "HEAD").stdout.strip(), "refs/heads/mainline")
        self.assert_main_moved(local, upstream)

    def test_a_bare_repository_with_main_in_a_linked_worktree_is_reset_there(self) -> None:
        """From the CODE lens [CL-6]. A bare repository's own HEAD names main but is no checkout, so the scan skips it;
        main's only holder is the linked worktree, which is reset."""
        hub = self.root / "hub.git"
        self.git(self.root, "clone", "-q", "--bare", str(self.origin), str(hub))
        wt = self.root / "wt-main"
        self.git(hub, "worktree", "add", "-q", str(wt), "main")
        self.identify(wt)
        self.write(wt, "local.txt", "local\n")
        self.commit_all(wt, "local only", extra={"JUNIPER_ALLOW_COMMIT_ON_MAIN": "1"})
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.assertEqual(self.git(hub, "symbolic-ref", "HEAD").stdout.strip(), "refs/heads/main")
        proc = self.tool("repair", "--apply", repo=hub)
        self.assert_tool(proc, 0)
        self.assertIn(f"git -C {wt} reset --keep origin/main", proc.stdout)
        self.assertEqual(self.sha(wt, "HEAD"), upstream)
        self.assertEqual(self.git(wt, "status", "--porcelain=v1").stdout, "")

    def test_an_unreadable_admin_dir_refuses_on_every_python(self) -> None:
        """NEW [claims m2]. Mode 000 on a linked checkout's admin dir: ``Path.is_dir`` raised there on Python 3.12 and
        3.13 (exit 2, a raw ``PermissionError``) and read as False on 3.14. Now every interpreter refuses with the
        unreadable-file text, and a level main still exits 0 first."""
        local, upstream, linked, gitdir = self._linked_main()
        self.restore_mode(gitdir)
        gitdir.chmod(0)
        self.assertFalse(os.access(gitdir, os.X_OK), "mode 000 must deny search, or this is not the PermissionError arm")
        try:
            for proc in self.assert_refused(f"{gitdir / 'rebase-merge'} could not be read (PermissionError), {UNPROVEN}", local):
                self.assertIn(f"(could not be determined: {gitdir / 'rebase-merge'} could not be read (PermissionError))", proc.stdout)
                self.assertNotIn("Traceback", proc.stderr)
            status = self.tool("status", "--no-fetch")
            self.assert_tool(status, 1)
            gitdir.chmod(stat.S_IRWXU)
            self.git(linked, "reset", "-q", "--hard", upstream)
            gitdir.chmod(0)
            self.assertEqual(self.sha(self.work, "main"), upstream)
            for args in (("status", "--no-fetch"), ("repair", "--no-fetch"), ("repair", "--apply", "--no-fetch")):
                level = self.tool(*args)
                self.assert_tool(level, 0)
                self.assertIn("LEVEL: local main is origin/main", level.stdout)
        finally:
            gitdir.chmod(stat.S_IRWXU)

    def test_an_unreadable_parent_of_the_registered_path_refuses_on_every_python(self) -> None:
        """NEW [claims m2, its registered-path half]. A checkout of main under a directory that cannot be searched:
        ``Path.is_dir`` raised on Python 3.12 and 3.13 and read as False on 3.14 (``which is not there``). Now every
        interpreter refuses with the unreadable-file text."""
        local = self.local_commit("local.txt", "local\n", "local only")
        self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.leave_main()
        parent = self.root / "locked"
        linked = parent / "linked"
        self.git(self.work, "worktree", "add", "-q", str(linked), "main")
        self.restore_mode(parent)
        parent.chmod(0)
        self.assertFalse(os.access(parent, os.X_OK), "mode 000 must deny search, or this is not the PermissionError arm")
        try:
            for proc in self.assert_refused(f"{linked} could not be read (PermissionError), {UNPROVEN}", local):
                self.assertIn(f"(could not be determined: {linked} could not be read (PermissionError))", proc.stdout)
                self.assertNotIn("which is not there", proc.stdout)
        finally:
            parent.chmod(stat.S_IRWXU)
        self.assertEqual(self.sha(linked, "HEAD"), local)

    def test_a_stray_file_in_the_worktree_registry_holds_nothing(self) -> None:
        """NEW [CL-9]. A file under ``worktrees/`` (a ``.DS_Store``) is no admin dir; read as one, its
        ``HEAD`` would fail and refuse every repair."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.leave_main()
        registry = self.common() / "worktrees"
        registry.mkdir(exist_ok=True)
        (registry / ".DS_Store").write_text("junk\n")
        self.assert_main_moved(local, upstream)


class MoreThanOneHolderTests(RegistryWorld):
    """NEW: rules no pull request covered."""

    def test_two_worktrees_holding_main_are_refused(self) -> None:
        """NEW. ``git worktree add --force`` checks main out a second time; a reset in either leaves the other's
        index behind its branch, so neither is chosen."""
        local = self.local_commit("local.txt", "local\n", "local only")
        self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", "--force", str(linked), "main")
        admins = f"{self.common()}, {self.common() / 'worktrees' / 'linked'}"
        for proc in self.assert_refused(f"more than one worktree holds main ({admins})", local):
            self.assertIn(f"(held by more than one worktree: {admins})", proc.stdout)
        self.assertEqual(self.sha(linked, "HEAD"), local)
        self.assertEqual(self.git(self.work, "status", "--porcelain=v1").stdout, "")
        self.assertEqual(self.git(linked, "status", "--porcelain=v1").stdout, "")

    def test_a_reftable_repository_is_refused(self) -> None:
        """NEW. Under ``extensions.refStorage=reftable`` every worktree's HEAD file reads ``ref: refs/heads/.invalid``
        (git 2.53), so the scan cannot see a checkout of main and must not report main checked out nowhere."""
        work, linked, local = self.reftable_with_linked_main()
        self.assert_reftable_refused(work, linked, local)


class RefFormatTests(RegistryWorld):
    """From the CODE lens [CL-3]: the ref format is git's own answer, not what ``git config`` reads."""

    def test_a_reftable_setting_outside_the_repository_does_not_refuse_a_files_repository(self) -> None:
        """From the CODE lens [CL-3a], with ``GIT_CONFIG_COUNT`` and ``GIT_CONFIG_PARAMETERS`` added. git reads
        ``extensions.*`` from the repository's own config only: a global value, ``GIT_CONFIG_COUNT`` or
        ``GIT_CONFIG_PARAMETERS`` does not make a files repository reftable."""
        local = self.local_commit("local.txt", "local\n", "local only")
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        self.git(self.work, "fetch", "-q", "origin")
        self.leave_main()
        cfg = self.root / "global.gitconfig"
        cfg.write_text("[extensions]\n\trefStorage = reftable\n")
        settings = {
            "global config": {"GIT_CONFIG_GLOBAL": str(cfg)},
            "GIT_CONFIG_COUNT": {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "extensions.refStorage", "GIT_CONFIG_VALUE_0": "reftable"},
            "GIT_CONFIG_PARAMETERS": {"GIT_CONFIG_PARAMETERS": "'extensions.refStorage'='reftable'"},
        }
        for name, extra in settings.items():
            with self.subTest(setting=name):
                self.assertEqual(self.git(self.work, "config", "--get", "extensions.refStorage", extra=extra).stdout.strip(), "reftable")
                self.assertEqual(self.git(self.work, "rev-parse", "--show-ref-format", extra=extra).stdout.strip(), "files")
                proc = self.tool("repair", "--no-fetch", extra=extra)
                self.assert_tool(proc, 0)
                self.assertNotIn("REFUSED", proc.stdout)
                self.assertIn("update-ref", proc.stdout)
        proc = self.tool("repair", "--apply", "--no-fetch", extra=settings["global config"])
        self.assert_tool(proc, 0)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertNotEqual(self.sha(self.work, "main"), local)

    def test_an_inherited_git_config_does_not_hide_a_reftable_repository(self) -> None:
        """From the CODE lens [CL-3b]. ``GIT_CONFIG`` makes ``git config --get`` read only that file, which hid reftable
        from the previous check; the scan then read every HEAD as ``.invalid`` and moved main with ``update-ref``
        under the linked checkout of main."""
        work, linked, local = self.reftable_with_linked_main()
        empty = self.root / "empty.gitconfig"
        empty.write_text("")
        self.assertEqual(self.git(work, "config", "--get", "extensions.refStorage", check=False, extra={"GIT_CONFIG": str(empty)}).stdout, "")
        self.assert_reftable_refused(work, linked, local, extra={"GIT_CONFIG": str(empty)})


if __name__ == "__main__":
    import unittest

    unittest.main()
