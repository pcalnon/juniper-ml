#!/usr/bin/env python3
"""Regression tests for util/local_main_sync.py and the two hooks it installs from util/git_hooks/.

Project:     Juniper
Sub-Project: juniper-ml
Application: regression tests
Author:      Paul Calnon (authored via Claude Code)
License:     MIT License

On 2026-11-29 juniper-ml's local main held two commits that origin/main lacked, and both would have deleted work
that pull requests had landed (notes/JUNIPER_2026-11-29_JUNIPER-ML_LOCAL-MAIN-DIVERGENCE-ROOT-CAUSE.md). This suite
replays both halves of that on throwaway repositories, then pins the three answers:

- ``status`` says whether local main is level, behind or diverged, lists at most 40 local-only commits (the
  newest, oldest first; older subjects are a count above the list, a window that
  tests/test_local_main_status_report.py pins), and names the upstream commit that each file change would undo.
  That file report is the net of every local-only commit, so a hidden subject still counts in it. A level or
  behind-only main exits 0, a diverged one 1;
- ``repair`` keeps local-only commits on a backup branch and levels main (``reset --keep``, a fast-forward, or
  ``update-ref`` when main is not checked out), keeping untracked files and unrelated edits; without ``--apply``,
  when git refuses, or while an operation is in progress, it changes nothing;
- ``guard`` installs the hooks and the fast-forward-only pull settings, refuses a foreign hook or a conflicting
  setting without changing anything, and ``--remove`` takes out only its own. The installed hooks refuse commit
  (with --no-verify too), amend, revert, cherry-pick, merge, and a rebase of a main holding local commits; they
  let through topic branches, a detached HEAD, a fast-forward pull and the documented bypass.

Every repository lives under a fresh temporary directory: a bare "origin", a "seed" clone that plays GitHub (a
pull request lands as one commit on its main), and the "work" clone whose main is under test, with
``pull.rebase=true`` as the primary checkout had it. Git runs with GIT_CONFIG_GLOBAL set to the null device,
GIT_CONFIG_NOSYSTEM=1 and a ceiling above the temporary root, so the host's signing, hooks and pull settings
cannot reach it.
"""

from __future__ import annotations

import datetime as dt
import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
TOOL = REPO_ROOT / "util" / "local_main_sync.py"
HOOK_SOURCES = REPO_ROOT / "util" / "git_hooks"
HOOK_NAMES = ("prepare-commit-msg", "pre-rebase")
BYPASS = {"JUNIPER_ALLOW_COMMIT_ON_MAIN": "1"}
HANDOFF = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-26_flood4.md"
APPROVAL = "line 1\nline 2\n\n\nmerge approval granted for this work arc.\n"


def load_tool():
    """The tool as a module, for the one test that needs a fixed clock."""
    spec = importlib.util.spec_from_file_location("local_main_sync_under_test", TOOL)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # @dataclass resolves annotations through sys.modules
    spec.loader.exec_module(module)
    return module


class GitWorld(unittest.TestCase):
    """origin (bare), seed (plays GitHub) and work (the checkout under test), level at one seed commit."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory(prefix="local-main-sync-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_") and key != "JUNIPER_ALLOW_COMMIT_ON_MAIN"}
        # maintenance.auto=false: from git 2.54 (CI runs 2.56.1) a fetch or merge starts auto-maintenance, whose
        # worktree-prune task deletes a registration with an empty or missing gitdir file, which several cases build.
        self.env.update({"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CEILING_DIRECTORIES": str(self.root.parent), "GIT_TERMINAL_PROMPT": "0", "HOME": str(self.root), "LC_ALL": "C", "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "maintenance.auto", "GIT_CONFIG_VALUE_0": "false"})
        self.origin, self.seed, self.work = self.root / "origin.git", self.root / "seed", self.root / "work"
        self.git(self.root, "init", "-q", "--bare", "-b", "main", str(self.origin))
        self.git(self.root, "clone", "-q", str(self.origin), str(self.seed))
        self.identify(self.seed)
        self.write(self.seed, "README.md", "seed\n")
        self.commit_all(self.seed, "seed")
        self.git(self.seed, "push", "-q", "origin", "HEAD:main")
        self.git(self.root, "clone", "-q", str(self.origin), str(self.work))
        self.identify(self.work)
        self.git(self.work, "config", "pull.rebase", "true")

    # --- helpers -----------------------------------------------------------------------------------------------

    def git(self, cwd: Path, *args: str, check: bool = True, extra: dict | None = None) -> subprocess.CompletedProcess:
        env = dict(self.env, **(extra or {}))
        proc = subprocess.run(["git", *args], cwd=cwd, env=env, capture_output=True, text=True)
        if check and proc.returncode != 0:
            self.fail(f"git {' '.join(args)} in {cwd} failed ({proc.returncode}): {proc.stderr}")
        return proc

    def identify(self, repo: Path) -> None:
        self.git(repo, "config", "user.name", "Test")
        self.git(repo, "config", "user.email", "test@example.invalid")
        self.git(repo, "config", "commit.gpgsign", "false")

    def write(self, repo: Path, name: str, text: str) -> None:
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def commit_all(self, repo: Path, message: str, extra: dict | None = None, check: bool = True) -> subprocess.CompletedProcess:
        self.git(repo, "add", "-A")
        return self.git(repo, "commit", "-q", "-m", message, extra=extra, check=check)

    def land(self, name: str, text: str, message: str) -> str:
        """A pull request lands upstream: one commit on origin's main, made in seed (the only other pusher)."""
        self.write(self.seed, name, text)
        self.commit_all(self.seed, message)
        self.git(self.seed, "push", "-q", "origin", "HEAD:main")
        return self.sha(self.seed, "HEAD")

    def local_commit(self, name: str, text: str, message: str) -> str:
        """A commit on work's main, made past any guard."""
        self.write(self.work, name, text)
        self.commit_all(self.work, message, extra=BYPASS)
        return self.sha(self.work, "HEAD")

    def sha(self, repo: Path, ref: str) -> str:
        return self.git(repo, "rev-parse", ref).stdout.strip()

    def counts(self) -> tuple[int, int]:
        """(ahead, behind) of work's main against origin's main, after a fetch."""
        self.git(self.work, "fetch", "-q", "origin")
        ahead, behind = self.git(self.work, "rev-list", "--left-right", "--count", "main...origin/main").stdout.split()
        return int(ahead), int(behind)

    def tool(self, *args: str, repo: Path | None = None, extra: dict | None = None) -> subprocess.CompletedProcess:
        """Run the tool on ``repo`` (work by default); ``extra`` adds variables, such as an inherited GIT_DIR."""
        return subprocess.run([sys.executable, str(TOOL), "--repo", str(repo or self.work), *args], cwd=self.root, env=dict(self.env, **(extra or {})), capture_output=True, text=True)

    def backups(self) -> list[str]:
        return self.git(self.work, "for-each-ref", "--format=%(refname:short) %(objectname)", "refs/heads/backup/").stdout.split("\n")[:-1]

    def assert_tool(self, proc: subprocess.CompletedProcess, code: int) -> None:
        self.assertEqual(proc.returncode, code, f"exit {proc.returncode}\nstdout:\n{proc.stdout}\nstderr:\n{proc.stderr}")


class IncidentReplayTests(GitWorld):
    """The 2026-11-29 sequences, step by step, and what status says about each result."""

    def test_rebase_keeps_the_lone_revert_once_its_original_lands_and_status_names_that_pull_request(self) -> None:
        self.land(HANDOFF, "line 1\nline 2\n", "docs(handoff): flood-4 session 17 (#2683)")
        self.git(self.work, "pull", "-q", "origin")
        self.write(self.work, HANDOFF, APPROVAL)
        self.commit_all(self.work, "adding handoff prompt for flood-4 work arc", extra=BYPASS)
        self.git(self.work, "revert", "--no-edit", "HEAD", extra=BYPASS)
        self.assertEqual(self.counts(), (2, 0))
        landed = self.land(HANDOFF, APPROVAL, "adding handoff prompt for flood-4 work arc (#2701)")
        self.git(self.work, "pull", "-q", "origin")
        self.assertEqual(self.counts(), (1, 0), "the rebase must drop the original as already upstream and keep its revert")
        self.assertTrue(self.git(self.work, "log", "-1", "--format=%s").stdout.startswith('Revert "adding handoff prompt'))
        self.assertNotIn("merge approval", (self.work / HANDOFF).read_text(), "the lone revert now undoes the merged pull request")
        proc = self.tool("status")
        self.assert_tool(proc, 1)
        self.assertIn("DIVERGED: local main holds 1 commit(s) that origin/main lacks.", proc.stdout)
        self.assertRegex(proc.stdout, r'\n  \+ [0-9a-f]{7,} Revert "adding handoff prompt for flood-4 work arc"\n')
        self.assertIn(f"modify   {HANDOFF}  (+0 -3)", proc.stdout)
        self.assertIn(f"last changed on origin/main by {landed[:7]}", proc.stdout)
        self.assertIn("(#2701)", proc.stdout)
        self.assertIn("1 of these file(s) hold work already on origin/main: landing the local commits would undo or overwrite it.", proc.stdout)

    def test_a_merged_pull_request_branch_then_deleted_becomes_a_deletion_of_the_landed_file(self) -> None:
        name = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_r-obs-sc-2.md"
        self.git(self.seed, "switch", "-q", "-c", "docs/r-obs-sc-2-r15-floors-merged-handoff")
        self.write(self.seed, name, "".join(f"handoff line {i}\n" for i in range(123)))
        self.commit_all(self.seed, "docs(handoff): R-OBS-SC-2")
        self.git(self.seed, "push", "-q", "origin", "HEAD")
        self.git(self.seed, "switch", "-q", "main")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "merge", "--no-ff", "--no-edit", "origin/docs/r-obs-sc-2-r15-floors-merged-handoff", extra=BYPASS)
        self.git(self.work, "rm", "-q", name)
        self.commit_all(self.work, "removing problem handoff so i can get local main pushing to origin again", extra=BYPASS)
        self.git(self.seed, "merge", "-q", "--squash", "docs/r-obs-sc-2-r15-floors-merged-handoff")
        self.commit_all(self.seed, "docs(handoff): R-OBS-SC-2 (#2705)")
        self.git(self.seed, "push", "-q", "origin", "HEAD:main")
        self.git(self.work, "pull", "-q", "origin")
        self.assertEqual(self.counts(), (1, 0), "the rebase must drop the merge and the branch commit, and keep the deletion")
        proc = self.tool("status")
        self.assert_tool(proc, 1)
        self.assertIn(f"delete   {name}  (123 line(s))", proc.stdout)
        self.assertIn("(#2705)", proc.stdout)

    def test_once_origin_main_moves_on_only_the_local_commits_are_blamed(self) -> None:
        """Measured on the real primary, 2026-11-30: #2712 landed after the incident, and comparing the two trees blamed
        the local commits for reverting it. A merge of the two does not."""
        self.land(HANDOFF, "line 1\nline 2\n", "docs(handoff): flood-4 session 17 (#2683)")
        self.git(self.work, "pull", "-q", "origin")
        self.local_commit(HANDOFF, "line 1\n", "Revert part of the handoff")
        self.land("CHANGELOG.md", "a later pull request\n", "docs(changelog): ruling 2 (#2712)")
        proc = self.tool("status")
        self.assert_tool(proc, 1)
        self.assertIn("and lacks 1 of origin/main's", proc.stdout)
        self.assertIn(f"modify   {HANDOFF}  (+0 -1)", proc.stdout)
        self.assertNotIn("CHANGELOG.md", proc.stdout, "an upstream-only change must not be blamed on the local commits")


class StatusTests(GitWorld):
    def test_level_exits_zero(self) -> None:
        proc = self.tool("status")
        self.assert_tool(proc, 0)
        self.assertIn("LEVEL: local main is origin/main.", proc.stdout)
        self.assertIn("fetched just now", proc.stdout)

    def test_no_subcommand_is_status(self) -> None:
        proc = self.tool()
        self.assert_tool(proc, 0)
        self.assertIn("LEVEL", proc.stdout)

    def test_behind_only_exits_zero_and_says_a_fast_forward_levels_it(self) -> None:
        self.land("a.txt", "a\n", "upstream a")
        proc = self.tool("status")
        self.assert_tool(proc, 0)
        self.assertIn("BEHIND: local main lacks 1 commit(s) of origin/main and holds none of its own", proc.stdout)

    def test_no_fetch_reads_origin_main_as_it_stands(self) -> None:
        self.land("a.txt", "a\n", "upstream a")
        for args in (("--no-fetch", "status"), ("status", "--no-fetch")):
            proc = self.tool(*args)
            self.assert_tool(proc, 0)
            self.assertIn("LEVEL", proc.stdout, args)
            self.assertIn("not fetched: --no-fetch", proc.stdout, args)
        self.assertIn("BEHIND", self.tool("status").stdout, "a fetching status must see the commit --no-fetch did not")

    def test_local_commits_that_net_to_nothing_are_reported_as_losing_nothing(self) -> None:
        self.local_commit("x.txt", "x\n", "local x")
        self.git(self.work, "revert", "--no-edit", "HEAD", extra=BYPASS)
        proc = self.tool("status")
        self.assert_tool(proc, 1)
        self.assertIn("DIVERGED: local main holds 2 commit(s)", proc.stdout)
        self.assertIn("Landing them would change no file on origin/main", proc.stdout)
        self.assertIn("Repairing loses nothing.", proc.stdout)

    def test_a_change_a_pull_request_already_landed_loses_nothing(self) -> None:
        self.local_commit("x.txt", "x\n", "local x")
        self.land("x.txt", "x\n", "the same change as a pull request (#1)")
        proc = self.tool("status")
        self.assert_tool(proc, 1)
        self.assertRegex(proc.stdout, r"\n  = [0-9a-f]{7,} local x\n")
        self.assertIn("Landing them would change no file on origin/main", proc.stdout)

    def test_a_local_change_that_conflicts_with_origin_main_is_a_conflict(self) -> None:
        self.local_commit("README.md", "local's line\n", "local README")
        upstream = self.land("README.md", "upstream's line\n", "upstream README (#3)")
        proc = self.tool("status")
        self.assert_tool(proc, 1)
        self.assertIn("conflict README.md  (both sides changed it)", proc.stdout)
        self.assertIn(f"last changed on origin/main by {upstream[:7]}", proc.stdout)

    def test_a_change_already_landed_upstream_is_marked_equal_and_a_merge_is_marked(self) -> None:
        self.local_commit("x.txt", "x\n", "local x")
        self.land("x.txt", "x\n", "the same change as a pull request (#1)")
        self.git(self.work, "switch", "-q", "-c", "side", "origin/main")
        self.write(self.work, "side.txt", "side\n")
        self.commit_all(self.work, "side commit")
        self.git(self.work, "switch", "-q", "main")
        self.git(self.work, "merge", "--no-ff", "--no-edit", "side", extra=BYPASS)
        proc = self.tool("status")
        self.assert_tool(proc, 1)
        self.assertIn("lacks 1 of origin/main's", proc.stdout)
        self.assertRegex(proc.stdout, r"\n  = [0-9a-f]{7,} local x\n")
        self.assertRegex(proc.stdout, r"\n  M [0-9a-f]{7,} Merge branch 'side'")

    def test_a_file_only_local_main_has_is_an_add(self) -> None:
        self.local_commit("new.txt", "one\ntwo\n", "local new")
        proc = self.tool("status")
        self.assert_tool(proc, 1)
        self.assertIn("add      new.txt  (+2 -0)", proc.stdout)
        self.assertIn("These files exist only on local main", proc.stdout)

    def test_missing_origin_main_exits_two(self) -> None:
        self.git(self.work, "update-ref", "-d", "refs/remotes/origin/main")
        proc = self.tool("--no-fetch")
        self.assert_tool(proc, 2)
        self.assertIn("refs/remotes/origin/main does not exist", proc.stderr)

    def test_a_directory_outside_any_repository_exits_two(self) -> None:
        plain = self.root / "plain"
        plain.mkdir()
        proc = self.tool("status", repo=plain)
        self.assert_tool(proc, 2)
        self.assertIn("ERROR:", proc.stderr)


class RepairTests(GitWorld):
    def diverge(self) -> str:
        """work's main: one local commit; origin's main: one commit work lacks. Returns the local commit's sha."""
        local = self.local_commit("local.txt", "local\n", "local only")
        self.land("upstream.txt", "upstream\n", "upstream only")
        return local

    def test_level_has_nothing_to_do(self) -> None:
        proc = self.tool("repair", "--apply")
        self.assert_tool(proc, 0)
        self.assertIn("Nothing to do", proc.stdout)

    def test_without_apply_it_changes_nothing(self) -> None:
        local = self.diverge()
        proc = self.tool("repair")
        self.assert_tool(proc, 0)
        self.assertIn("Dry run: nothing was changed", proc.stdout)
        self.assertIn("reset --keep origin/main", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.backups(), [])

    def test_apply_keeps_the_commits_on_a_backup_branch_and_levels_main(self) -> None:
        local = self.diverge()
        self.write(self.work, "untracked.txt", "mine\n")
        self.write(self.work, "README.md", "an edit the reset does not touch\n")
        proc = self.tool("repair", "--apply")
        self.assert_tool(proc, 0)
        self.assertEqual(self.counts(), (0, 0))
        backups = self.backups()
        self.assertEqual(len(backups), 1, backups)
        name, target = backups[0].split()
        self.assertRegex(name, r"^backup/main-\d{8}T\d{6}Z$")
        self.assertEqual(target, local)
        self.assertEqual((self.work / "untracked.txt").read_text(), "mine\n")
        self.assertEqual((self.work / "README.md").read_text(), "an edit the reset does not touch\n")
        self.assertTrue((self.work / "upstream.txt").exists())
        self.assertFalse((self.work / "local.txt").exists())
        self.assertIn(f"kept on {name}", proc.stdout)
        self.assertIn(f"git reset --keep {name}", proc.stdout)

    def test_a_backup_name_already_taken_gets_a_numbered_one(self) -> None:
        tool = load_tool()
        moment = dt.datetime(2026, 11, 30, 1, 2, 3, tzinfo=dt.UTC)
        with unittest.mock.patch.dict(os.environ, self.env, clear=True):
            git = tool.Git(self.work)
            self.assertEqual(tool.backup_branch(git, moment), "backup/main-20261130T010203Z")
            self.git(self.work, "branch", "backup/main-20261130T010203Z")
            self.assertEqual(tool.backup_branch(git, moment), "backup/main-20261130T010203Z-1")
            self.git(self.work, "branch", "backup/main-20261130T010203Z-1")
            self.assertEqual(tool.backup_branch(git, moment), "backup/main-20261130T010203Z-2")

    def test_behind_only_fast_forwards_and_makes_no_backup(self) -> None:
        self.land("upstream.txt", "upstream\n", "upstream only")
        proc = self.tool("repair", "--apply")
        self.assert_tool(proc, 0)
        self.assertIn("merge --ff-only origin/main", proc.stdout)
        self.assertEqual(self.counts(), (0, 0))
        self.assertEqual(self.backups(), [])

    def test_an_edit_to_a_file_the_reset_must_change_refuses_and_changes_nothing(self) -> None:
        local = self.diverge()
        self.write(self.work, "local.txt", "edited after committing\n")
        proc = self.tool("repair", "--apply")
        self.assert_tool(proc, 1)
        self.assertIn("REFUSED by git", proc.stdout)
        self.assertIn("Nothing was changed", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.backups(), [], "a refused repair must not leave its backup branch behind")
        self.assertEqual((self.work / "local.txt").read_text(), "edited after committing\n")

    def test_an_untracked_file_in_the_way_refuses_and_changes_nothing(self) -> None:
        local = self.diverge()
        self.write(self.work, "upstream.txt", "an untracked file origin/main also adds\n")
        proc = self.tool("repair", "--apply")
        self.assert_tool(proc, 1)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertEqual((self.work / "upstream.txt").read_text(), "an untracked file origin/main also adds\n")

    def test_an_operation_in_progress_refuses_and_changes_nothing(self) -> None:
        self.git(self.work, "switch", "-q", "-c", "side")
        self.write(self.work, "README.md", "side's line\n")
        self.commit_all(self.work, "side edit")
        self.git(self.work, "switch", "-q", "main")
        local = self.local_commit("README.md", "main's line\n", "main edit")
        self.git(self.work, "merge", "side", check=False, extra=BYPASS)
        self.assertTrue((self.work / ".git" / "MERGE_HEAD").exists(), "the fixture needs a conflicted merge in progress")
        proc = self.tool("repair", "--apply")
        self.assert_tool(proc, 1)
        self.assertIn("an operation in progress (MERGE_HEAD)", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.backups(), [])

    def test_main_checked_out_nowhere_is_moved_with_update_ref(self) -> None:
        local = self.diverge()
        self.git(self.work, "switch", "-q", "-c", "topic")
        self.write(self.work, "topic.txt", "work in progress\n")
        proc = self.tool("repair", "--apply")
        self.assert_tool(proc, 0)
        self.assertIn("main is not checked out anywhere", proc.stdout)
        self.assertEqual(self.counts(), (0, 0))
        self.assertEqual(self.git(self.work, "symbolic-ref", "--short", "HEAD").stdout.strip(), "topic")
        self.assertEqual((self.work / "topic.txt").read_text(), "work in progress\n")
        self.assertEqual(self.backups()[0].split()[1], local)

    def test_run_from_a_linked_worktree_it_levels_main_in_the_checkout_that_has_it(self) -> None:
        self.diverge()
        linked = self.root / "linked"
        self.git(self.work, "worktree", "add", "-q", "-b", "elsewhere", str(linked))
        proc = self.tool("repair", "--apply", repo=linked)
        self.assert_tool(proc, 0)
        self.assertIn(f"checked out in {self.work}", proc.stdout)
        self.assertEqual(self.counts(), (0, 0))
        self.assertTrue((self.work / "upstream.txt").exists(), "the reset must run in the checkout that has main")


class GuardInstallTests(GitWorld):
    def hooks(self) -> Path:
        return self.work / ".git" / "hooks"

    def config(self, key: str) -> str | None:
        proc = self.git(self.work, "config", "--get", key, check=False)
        return proc.stdout.strip() if proc.returncode == 0 else None

    def test_without_apply_it_writes_nothing(self) -> None:
        proc = self.tool("guard")
        self.assert_tool(proc, 0)
        self.assertIn("Dry run: nothing was changed", proc.stdout)
        for name in HOOK_NAMES:
            self.assertFalse((self.hooks() / name).exists())
        self.assertIsNone(self.config("branch.main.rebase"))

    def test_apply_installs_executable_copies_and_the_settings_and_is_idempotent(self) -> None:
        self.assert_tool(self.tool("guard", "--apply"), 0)
        for name in HOOK_NAMES:
            installed = self.hooks() / name
            self.assertEqual(installed.read_bytes(), (HOOK_SOURCES / name).read_bytes())
            self.assertTrue(os.access(installed, os.X_OK), name)
        self.assertEqual(self.config("branch.main.rebase"), "false")
        self.assertEqual(self.config("branch.main.mergeoptions"), "--ff-only")
        again = self.tool("guard", "--apply")
        self.assert_tool(again, 0)
        self.assertIn("Guard already installed", again.stdout)
        self.assertIn("Guard: installed", self.tool("status").stdout)

    def test_status_reports_a_missing_guard(self) -> None:
        proc = self.tool("status")
        self.assertIn("Guard: not installed: hook prepare-commit-msg missing; hook pre-rebase missing; branch.main.rebase unset; branch.main.mergeoptions unset", proc.stdout)

    def test_a_foreign_hook_refuses_and_nothing_is_changed(self) -> None:
        foreign = self.hooks() / "prepare-commit-msg"
        foreign.write_text("#!/bin/sh\nexit 0\n")
        proc = self.tool("guard", "--apply")
        self.assert_tool(proc, 1)
        self.assertIn("REFUSED: nothing was changed.", proc.stdout)
        self.assertEqual(foreign.read_text(), "#!/bin/sh\nexit 0\n")
        self.assertFalse((self.hooks() / "pre-rebase").exists())
        self.assertIsNone(self.config("branch.main.mergeoptions"))

    def test_an_older_copy_of_its_own_hook_is_updated(self) -> None:
        stale = self.hooks() / "pre-rebase"
        stale.write_text("#!/bin/sh\n# juniper-local-main-guard: pre-rebase (an older version)\nexit 0\n")
        proc = self.tool("guard", "--apply")
        self.assert_tool(proc, 0)
        self.assertIn("update hook", proc.stdout)
        self.assertEqual(stale.read_bytes(), (HOOK_SOURCES / "pre-rebase").read_bytes())

    def test_a_byte_identical_hook_without_the_execute_bit_is_not_installed(self) -> None:
        """Git skips a hook that is not executable, so a copy that lost +x is stale, not current.

        ``guard --apply`` writes each hook 0755, and the install test only checks that file. Dropping the
        ``os.X_OK`` check in ``hook_state`` leaves this copy reported as current: the plan never says
        ``update hook``, ``--apply`` does not restore the bit, and a commit on main still succeeds.
        """
        for name in HOOK_NAMES:
            dest = self.hooks() / name
            dest.write_bytes((HOOK_SOURCES / name).read_bytes())
            dest.chmod(0o644)
        status = self.tool("status")
        for name in HOOK_NAMES:
            self.assertIn(f"hook {name} stale", status.stdout)
        self.write(self.work, "slipped.txt", "slipped\n")
        self.git(self.work, "add", "slipped.txt")
        slipped = self.git(self.work, "commit", "-q", "-m", "slipped past a non-executable hook")
        self.assertEqual(slipped.returncode, 0, slipped.stderr)
        plan = self.tool("guard")
        self.assert_tool(plan, 0)
        for name in HOOK_NAMES:
            self.assertIn(f"update hook {self.hooks() / name}", plan.stdout)
        self.assertIn("Dry run: nothing was changed", plan.stdout)
        for name in HOOK_NAMES:
            self.assertEqual((self.hooks() / name).stat().st_mode & 0o111, 0)
        applied = self.tool("guard", "--apply")
        self.assert_tool(applied, 0)
        for name in HOOK_NAMES:
            installed = self.hooks() / name
            self.assertEqual(installed.read_bytes(), (HOOK_SOURCES / name).read_bytes())
            self.assertTrue(os.access(installed, os.X_OK), name)
            self.assertFalse(installed.is_symlink(), name)
        head = self.sha(self.work, "main")
        self.write(self.work, "blocked.txt", "blocked\n")
        self.git(self.work, "add", "blocked.txt")
        refused = self.git(self.work, "commit", "-q", "-m", "blocked", check=False)
        self.assertNotEqual(refused.returncode, 0, refused.stderr)
        self.assertIn("refusing to commit on 'main'", refused.stderr)
        self.assertEqual(self.sha(self.work, "main"), head)

    def test_a_symlink_to_an_executable_copy_of_the_hook_is_foreign(self) -> None:
        """A symlink is foreign before the byte compare, even when its target is the current hook and executable.

        ``os.access`` and ``read_bytes`` follow the link. Without the ``is_symlink`` check both hooks here are
        current, so ``guard --apply`` sets the config and leaves the link to be retargeted later.
        """
        target = self.root / "prepare-commit-msg.real"
        target.write_bytes((HOOK_SOURCES / "prepare-commit-msg").read_bytes())
        target.chmod(0o755)
        link = self.hooks() / "prepare-commit-msg"
        link.symlink_to(target)
        sibling = self.hooks() / "pre-rebase"
        sibling.write_bytes((HOOK_SOURCES / "pre-rebase").read_bytes())
        sibling.chmod(0o755)
        sibling_bytes = sibling.read_bytes()
        proc = self.tool("guard", "--apply")
        self.assert_tool(proc, 1)
        self.assertIn("REFUSED: nothing was changed.", proc.stdout)
        self.assertIn(f"{link} already exists and is not one this tool installed", proc.stdout)
        self.assertTrue(link.is_symlink())
        self.assertEqual(os.readlink(link), str(target))
        self.assertEqual(sibling.read_bytes(), sibling_bytes)
        self.assertEqual(sibling.stat().st_mode & 0o777, 0o755)
        self.assertIsNone(self.config("branch.main.rebase"))
        self.assertIsNone(self.config("branch.main.mergeoptions"))
        self.assertIn("hook prepare-commit-msg foreign", self.tool("status").stdout)

    def test_a_conflicting_setting_refuses_and_nothing_is_changed(self) -> None:
        self.git(self.work, "config", "branch.main.mergeoptions", "--no-ff")
        proc = self.tool("guard", "--apply")
        self.assert_tool(proc, 1)
        self.assertIn("branch.main.mergeoptions is already '--no-ff'", proc.stdout)
        self.assertFalse((self.hooks() / "prepare-commit-msg").exists())
        self.assertIsNone(self.config("branch.main.rebase"))

    def test_core_hooks_path_is_where_it_installs(self) -> None:
        elsewhere = self.root / "shared-hooks"
        elsewhere.mkdir()
        self.git(self.work, "config", "core.hooksPath", str(elsewhere))
        self.assert_tool(self.tool("guard", "--apply"), 0)
        for name in HOOK_NAMES:
            self.assertTrue((elsewhere / name).exists(), name)
            self.assertFalse((self.hooks() / name).exists(), name)

    def test_remove_takes_out_only_what_it_installed(self) -> None:
        self.assert_tool(self.tool("guard", "--apply"), 0)
        self.git(self.work, "config", "branch.main.mergeoptions", "--no-ff")
        proc = self.tool("guard", "--remove", "--apply")
        self.assert_tool(proc, 0)
        self.assertIn("left alone", proc.stdout)
        for name in HOOK_NAMES:
            self.assertFalse((self.hooks() / name).exists(), name)
        self.assertIsNone(self.config("branch.main.rebase"))
        self.assertEqual(self.config("branch.main.mergeoptions"), "--no-ff")

    def test_remove_leaves_a_foreign_hook_that_has_one_of_its_names(self) -> None:
        self.assert_tool(self.tool("guard", "--apply"), 0)
        foreign = self.hooks() / "prepare-commit-msg"
        foreign.write_text("#!/bin/sh\n# someone else's hook\nexit 0\n")
        plan = self.tool("guard", "--remove")
        self.assert_tool(plan, 0)
        self.assertNotIn(f"remove hook {foreign}", plan.stdout)
        self.assertIn(f"note: hook {foreign} is not one this tool installed; left alone", plan.stdout)
        self.assert_tool(self.tool("guard", "--remove", "--apply"), 0)
        self.assertEqual(foreign.read_text(), "#!/bin/sh\n# someone else's hook\nexit 0\n")
        self.assertFalse((self.hooks() / "pre-rebase").exists())

    def test_the_hook_sources_are_posix_sh_and_carry_the_marker(self) -> None:
        for name in HOOK_NAMES:
            text = (HOOK_SOURCES / name).read_text()
            self.assertTrue(text.startswith("#!/bin/sh\n"), name)
            self.assertIn(f"juniper-local-main-guard: {name}", text)
            syntax = subprocess.run(["sh", "-n", str(HOOK_SOURCES / name)], capture_output=True, text=True)
            self.assertEqual(syntax.returncode, 0, syntax.stderr)


class GuardedRepositoryTests(GitWorld):
    """The installed hooks and settings, against every way the incident put a commit on main."""

    def setUp(self) -> None:
        super().setUp()
        proc = self.tool("guard", "--apply")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.head = self.sha(self.work, "main")

    def assert_refused(self, proc: subprocess.CompletedProcess, words: str) -> None:
        self.assertNotEqual(proc.returncode, 0, proc.stderr)
        self.assertIn(words, proc.stderr)
        self.assertEqual(self.sha(self.work, "main"), self.head, "main must not move")

    def side_commit(self) -> str:
        self.git(self.work, "switch", "-q", "-c", "side")
        self.write(self.work, "side.txt", "side\n")
        self.commit_all(self.work, "side commit")
        self.git(self.work, "switch", "-q", "main")
        return self.sha(self.work, "side")

    def test_commit_on_main_is_refused_and_no_verify_does_not_skip_it(self) -> None:
        self.write(self.work, "x.txt", "x\n")
        self.git(self.work, "add", "x.txt")
        self.assert_refused(self.git(self.work, "commit", "-q", "-m", "x", check=False), "refusing to commit on 'main'")
        self.assert_refused(self.git(self.work, "commit", "-q", "--no-verify", "-m", "x", check=False), "refusing to commit on 'main'")
        self.assertEqual(self.git(self.work, "status", "--porcelain").stdout, "A  x.txt\n", "the staged change must survive")

    def test_outside_juniper_ml_a_refusal_points_at_juniper_mls_copy_of_the_tool(self) -> None:
        self.write(self.work, "x.txt", "x\n")
        self.git(self.work, "add", "x.txt")
        proc = self.git(self.work, "commit", "-q", "-m", "x", check=False)
        self.assertIn("Check local main:  python3 ~/Development/python/Juniper/juniper-ml/util/local_main_sync.py --repo . status\n", proc.stderr)

    def test_inside_juniper_ml_a_refusal_points_at_the_tool_in_place(self) -> None:
        self.write(self.work, "util/local_main_sync.py", "# stands in for juniper-ml's tool\n")
        self.write(self.work, "x.txt", "x\n")
        self.git(self.work, "add", "x.txt")
        proc = self.git(self.work, "commit", "-q", "-m", "x", check=False)
        self.assertIn("Check local main:  python3 util/local_main_sync.py status\n", proc.stderr)
        self.assertNotIn("--repo .", proc.stderr)

    def test_amend_on_main_is_refused(self) -> None:
        self.assert_refused(self.git(self.work, "commit", "--amend", "-q", "-m", "reworded", check=False), "refusing to commit on 'main'")

    def test_revert_on_main_is_refused_and_reset_merge_backs_it_out(self) -> None:
        self.assert_refused(self.git(self.work, "revert", "--no-edit", "HEAD", check=False), "refusing to commit on 'main'")
        self.git(self.work, "reset", "--merge")
        self.assertEqual(self.git(self.work, "status", "--porcelain").stdout, "")

    def test_cherry_pick_onto_main_is_refused_and_aborts_cleanly(self) -> None:
        side = self.side_commit()
        self.assert_refused(self.git(self.work, "cherry-pick", side, check=False), "refusing to commit on 'main'")
        self.git(self.work, "cherry-pick", "--abort")
        self.assertEqual(self.git(self.work, "status", "--porcelain").stdout, "")

    def test_a_merge_commit_on_main_is_refused_and_aborts_cleanly(self) -> None:
        self.side_commit()
        self.assert_refused(self.git(self.work, "merge", "--no-ff", "--no-edit", "side", check=False), "refusing to commit on 'main'")
        self.git(self.work, "merge", "--abort")
        self.assertEqual(self.git(self.work, "status", "--porcelain").stdout, "")

    def test_a_fast_forward_merge_makes_no_commit_so_only_status_catches_it(self) -> None:
        """The guard's known gap: `git merge <branch>` that fast-forwards main runs no commit hook at all."""
        side = self.side_commit()
        proc = self.git(self.work, "merge", "-q", "side", check=False)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.sha(self.work, "main"), side)
        status = self.tool("status")
        self.assert_tool(status, 1)
        self.assertIn("DIVERGED: local main holds 1 commit(s)", status.stdout)

    def test_the_bypass_lets_one_command_through(self) -> None:
        self.write(self.work, "x.txt", "x\n")
        proc = self.commit_all(self.work, "deliberate", extra=BYPASS, check=False)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotEqual(self.sha(self.work, "main"), self.head)

    def test_a_topic_branch_and_a_detached_head_commit_freely(self) -> None:
        self.git(self.work, "switch", "-q", "-c", "topic")
        self.write(self.work, "t.txt", "t\n")
        self.assertEqual(self.commit_all(self.work, "topic commit", check=False).returncode, 0)
        self.git(self.work, "switch", "-q", "--detach", "main")
        self.write(self.work, "d.txt", "d\n")
        self.assertEqual(self.commit_all(self.work, "detached commit", check=False).returncode, 0)
        self.assertEqual(self.sha(self.work, "main"), self.head)

    def test_pull_on_main_fast_forwards_when_it_is_only_behind(self) -> None:
        upstream = self.land("u.txt", "u\n", "upstream u")
        proc = self.git(self.work, "pull", "-q", "origin", check=False)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.sha(self.work, "main"), upstream)

    def test_pull_on_a_diverged_main_is_refused_instead_of_replaying_the_local_commit(self) -> None:
        local = self.local_commit("l.txt", "l\n", "local")
        self.land("u.txt", "u\n", "upstream u")
        proc = self.git(self.work, "pull", "origin", check=False)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("Not possible to fast-forward", proc.stderr)
        self.assertEqual(self.sha(self.work, "main"), local)

    def test_an_explicit_rebase_of_a_diverged_main_meets_the_pre_rebase_hook(self) -> None:
        local = self.local_commit("l.txt", "l\n", "local")
        self.land("u.txt", "u\n", "upstream u")
        proc = self.git(self.work, "pull", "--rebase", "origin", check=False)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("refusing to rebase 'main': it holds 1 commit(s)", proc.stderr)
        self.assertIn("See what they are:       python3 ~/Development/python/Juniper/juniper-ml/util/local_main_sync.py --repo . status\n", proc.stderr)
        self.assertIn("Keep them, reset main:   python3 ~/Development/python/Juniper/juniper-ml/util/local_main_sync.py --repo . repair --apply\n", proc.stderr)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertFalse((self.work / ".git" / "rebase-merge").exists())
        self.write(self.work, "util/local_main_sync.py", "# stands in for juniper-ml's tool\n")
        proc = self.git(self.work, "rebase", "origin/main", check=False)
        self.assertIn("refusing to rebase 'main'", proc.stderr)
        self.assertIn("See what they are:       python3 util/local_main_sync.py status\n", proc.stderr)
        self.assertEqual(self.sha(self.work, "main"), local)

    def test_rebasing_a_main_that_is_only_behind_is_let_through(self) -> None:
        first = self.land("u.txt", "u\n", "upstream u")
        self.git(self.work, "fetch", "-q", "origin")
        proc = self.git(self.work, "rebase", "-q", "origin/main", check=False)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.sha(self.work, "main"), first)
        second = self.land("v.txt", "v\n", "upstream v")
        proc = self.git(self.work, "pull", "-q", "--rebase", "origin", check=False)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.sha(self.work, "main"), second)

    def test_rebasing_a_topic_branch_is_not_the_guards_business(self) -> None:
        """Even while main itself holds a local commit: the hook judges the branch being rebased, not main."""
        self.local_commit("l.txt", "l\n", "local")
        self.git(self.work, "switch", "-q", "-c", "topic")
        self.write(self.work, "t.txt", "t\n")
        self.commit_all(self.work, "topic commit")
        self.land("u.txt", "u\n", "upstream u")
        self.git(self.work, "fetch", "-q", "origin")
        proc = self.git(self.work, "rebase", "-q", "origin/main", check=False)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.git(self.work, "switch", "-q", "main")
        self.git(self.work, "switch", "-q", "-c", "other")
        proc = self.git(self.work, "rebase", "-q", "origin/main", "topic", check=False)
        self.assertEqual(proc.returncode, 0, f"rebasing a named topic branch ($2) must pass too: {proc.stderr}")


if __name__ == "__main__":
    unittest.main()
