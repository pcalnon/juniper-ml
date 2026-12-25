#!/usr/bin/env python3
"""Regression gate: timestamped lockfile snapshots are never rewritten after they are added.

``conf/requirements_ci_<stamp>.txt`` and ``conf/conda_environment_ci_<stamp>.yaml`` are historical
records of past CI environments. Dependabot's pip updater rewrote all 30 pip snapshots between
juniper-ml#899 and #2971. Two defences pinned here:

  - ``.github/dependabot.yml`` excludes the pip snapshots and still updates ``conf/requirements_ci.txt``.
  - ``util/lockfile_snapshot_check.py`` fails when a snapshot differs from the blob it was added with,
    and ``--restore`` puts the added content back.

Run: python3 -m unittest -v tests/test_lockfile_snapshot_check.py

Project: juniper-ml
Author: Paul Calnon (authored via Amp)
Created: 2026-12-21
"""

from __future__ import annotations

import fnmatch
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "util" / "lockfile_snapshot_check.py"

PIP_A = "conf/requirements_ci_2026-05-25_09-31-00.txt"
PIP_B = "conf/requirements_ci_2026-06-01_09-59-07.txt"
CONDA_A = "conf/conda_environment_ci_2026-05-25_09-31-00.yaml"


def _git(cwd: Path, *args: str) -> str:
    cp = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, timeout=60)
    if cp.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} failed ({cp.returncode}): {cp.stderr.strip()}")
    return cp.stdout


def _write(repo: Path, rel: str, content: str) -> None:
    target = repo / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def _commit(repo: Path, msg: str) -> None:
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", msg)


def _run(root: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), "--root", str(root), *extra], capture_output=True, text=True, timeout=120)


class LockfileSnapshotCheckTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="lockfile-snapshot-check-"))
        self.addCleanup(lambda: subprocess.run(["rm", "-rf", str(self.tmp)], check=False))
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        _git(self.repo, "init", "-q", "-b", "main")
        for key, value in (("user.email", "tests@example.invalid"), ("user.name", "Snapshot Tests"), ("commit.gpgsign", "false")):
            _git(self.repo, "config", key, value)
        # Week 1: the live files exist and get their first snapshots (pre-rewrite copies).
        _write(self.repo, "conf/requirements_ci.txt", "pip==26.1\nPyYAML==6.0.2\n")
        _write(self.repo, PIP_A, "# Last Modified: 2026-05-18\npip==26.0\nPyYAML==6.0.1\n")
        _write(self.repo, CONDA_A, "dependencies:\n  - python=3.14.0\n")
        _commit(self.repo, "lockfile refresh 1")
        # Week 2: the live file moves and a second snapshot lands.
        _write(self.repo, PIP_B, "# Last Modified: 2026-05-25\npip==26.1\nPyYAML==6.0.2\n")
        _write(self.repo, "conf/requirements_ci.txt", "pip==26.2\nPyYAML==6.0.3\n")
        _commit(self.repo, "lockfile refresh 2")

    def assert_exit(self, cp: subprocess.CompletedProcess, code: int) -> None:
        self.assertEqual(cp.returncode, code, f"stdout:\n{cp.stdout}\nstderr:\n{cp.stderr}")

    def test_untouched_snapshots_pass_while_the_live_file_moves(self) -> None:
        _write(self.repo, "conf/requirements_ci.txt", "pip==26.3\nPyYAML==6.0.4\n")
        _commit(self.repo, "dependabot bumps the live file only")
        cp = _run(self.repo)
        self.assert_exit(cp, 0)
        self.assertIn("OK: 3 lockfile snapshots", cp.stdout)

    def test_a_committed_bump_inside_one_snapshot_fails_and_names_only_that_file(self) -> None:
        _write(self.repo, PIP_A, "# Last Modified: 2026-05-18\npip==26.0\nPyYAML==6.0.5\n")
        _write(self.repo, "conf/requirements_ci.txt", "pip==26.2\nPyYAML==6.0.5\n")
        _commit(self.repo, "dependabot bumps pyyaml everywhere")
        cp = _run(self.repo)
        self.assert_exit(cp, 1)
        self.assertIn(f"CHANGED: {PIP_A}", cp.stdout)
        self.assertNotIn(PIP_B, cp.stdout)
        self.assertNotIn("conf/requirements_ci.txt", cp.stdout)

    def test_an_uncommitted_edit_and_a_conda_snapshot_are_both_caught(self) -> None:
        _write(self.repo, CONDA_A, "dependencies:\n  - python=3.14.2\n")
        cp = _run(self.repo)
        self.assert_exit(cp, 1)
        self.assertIn(f"CHANGED: {CONDA_A}", cp.stdout)

    def test_a_deleted_snapshot_is_missing(self) -> None:
        (self.repo / PIP_B).unlink()
        _commit(self.repo, "delete a snapshot")
        cp = _run(self.repo)
        self.assert_exit(cp, 1)
        self.assertIn(f"MISSING: {PIP_B}", cp.stdout)

    def test_restore_puts_back_the_added_bytes_for_changed_and_missing_snapshots(self) -> None:
        original_a = (self.repo / PIP_A).read_bytes()
        original_b = (self.repo / PIP_B).read_bytes()
        _write(self.repo, PIP_A, "# Last Modified: 2026-05-18\npip==26.3\nPyYAML==6.0.5\n")
        (self.repo / PIP_B).unlink()
        _commit(self.repo, "damage")
        cp = _run(self.repo, "--restore")
        self.assert_exit(cp, 0)
        self.assertIn(f"RESTORED: {PIP_A}", cp.stdout)
        self.assertIn(f"RESTORED: {PIP_B}", cp.stdout)
        self.assertEqual((self.repo / PIP_A).read_bytes(), original_a)
        self.assertEqual((self.repo / PIP_B).read_bytes(), original_b)
        self.assertEqual(_git(self.repo, "status", "--porcelain", "--", CONDA_A), "")

    def test_a_snapshot_edited_then_restored_in_a_later_commit_passes(self) -> None:
        original = (self.repo / PIP_A).read_text(encoding="utf-8")
        _write(self.repo, PIP_A, original.replace("PyYAML==6.0.1", "PyYAML==6.0.5"))
        _commit(self.repo, "damage")
        _write(self.repo, PIP_A, original)
        _commit(self.repo, "repair")
        self.assert_exit(_run(self.repo), 0)

    def test_a_shallow_head_history_refuses_instead_of_passing(self) -> None:
        # Committed damage: in a depth-1 clone HEAD looks like the commit that added every snapshot,
        # so a check that trusted the truncated history would bless the tampered content.
        _write(self.repo, PIP_A, "tampered\n")
        _commit(self.repo, "damage")
        clone = self.tmp / "shallow"
        _git(self.tmp, "clone", "-q", "--depth=1", f"file://{self.repo}", str(clone))
        cp = _run(clone)
        self.assert_exit(cp, 2)
        self.assertIn("shallow", cp.stderr)

    def test_a_shallow_graft_off_head_history_is_ignored(self) -> None:
        _git(self.repo, "checkout", "-q", "-b", "side")
        for n in range(2):
            _write(self.repo, f"side{n}.txt", f"{n}\n")
            _commit(self.repo, f"side {n}")
        _git(self.repo, "checkout", "-q", "main")
        clone = self.tmp / "full"
        _git(self.tmp, "clone", "-q", "--single-branch", "--branch", "main", f"file://{self.repo}", str(clone))
        _git(clone, "fetch", "-q", "--depth=1", "origin", "side")
        self.assertEqual(_git(clone, "rev-parse", "--is-shallow-repository").strip(), "true")
        self.assert_exit(_run(clone), 0)
        _write(clone, PIP_A, "tampered\n")
        self.assert_exit(_run(clone), 1)

    def test_ref_judges_the_commit_not_the_working_tree(self) -> None:
        clean = _git(self.repo, "rev-parse", "HEAD").strip()
        content = (self.repo / PIP_B).read_bytes()
        (self.repo / PIP_B).unlink()
        _commit(self.repo, "delete a snapshot")
        (self.repo / PIP_B).write_bytes(content)  # put back in the working tree only
        self.assert_exit(_run(self.repo), 0)
        cp = _run(self.repo, "--ref", "HEAD")
        self.assert_exit(cp, 1)
        self.assertIn(f"MISSING: {PIP_B} was added on this history and no longer exists in HEAD", cp.stdout)
        self.assert_exit(_run(self.repo, "--ref", clean), 0)
        _write(self.repo, PIP_A, "tampered\n")
        self.assert_exit(_run(self.repo, "--ref", clean), 0)  # an edited working tree does not move a commit's verdict

    def test_ref_refuses_restore(self) -> None:
        cp = _run(self.repo, "--ref", "HEAD", "--restore")
        self.assert_exit(cp, 2)
        self.assertIn("cannot be combined with --ref", cp.stderr)

    def test_the_pre_push_hook_entry_fails_a_pushed_commit_that_deletes_a_snapshot(self) -> None:
        """The hook as configured: its entry run as pre-commit runs it (shlex-split, no shell) with PRE_COMMIT_TO_REF."""
        doc = yaml.safe_load((REPO_ROOT / ".pre-commit-config.yaml").read_text(encoding="utf-8"))
        hooks = {h["id"]: h for repo in doc["repos"] for h in repo["hooks"]}
        hook = hooks["lockfile-snapshots-push"]
        self.assertEqual((hook["stages"], hook["pass_filenames"], hook["always_run"]), (["pre-push"], False, True))
        (self.repo / "util").mkdir()
        shutil.copy2(SCRIPT, self.repo / "util" / SCRIPT.name)  # the entry runs util/lockfile_snapshot_check.py of the checkout
        _commit(self.repo, "add the check")
        clean = _git(self.repo, "rev-parse", "HEAD").strip()
        content = (self.repo / PIP_B).read_bytes()
        (self.repo / PIP_B).unlink()
        _commit(self.repo, "delete a snapshot")
        (self.repo / PIP_B).write_bytes(content)

        def push(ref: str) -> subprocess.CompletedProcess:
            env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "PRE_COMMIT_"))}
            env["PRE_COMMIT_TO_REF"] = ref
            return subprocess.run(shlex.split(hook["entry"]), cwd=self.repo, env=env, capture_output=True, text=True, timeout=120)

        cp = push(_git(self.repo, "rev-parse", "HEAD").strip())
        self.assert_exit(cp, 1)
        self.assertIn(f"MISSING: {PIP_B}", cp.stdout)
        self.assert_exit(push(clean), 0)


class DependabotExcludesSnapshotsTest(unittest.TestCase):
    """The pip updater must skip every snapshot and still update the live file."""

    def test_pip_entry_excludes_every_snapshot_but_not_the_live_file(self) -> None:
        doc = yaml.safe_load((REPO_ROOT / ".github" / "dependabot.yml").read_text(encoding="utf-8"))
        pip = [u for u in doc["updates"] if u["package-ecosystem"] == "pip"]
        self.assertEqual(len(pip), 1)
        self.assertEqual(pip[0]["directory"], "/")
        patterns = pip[0].get("exclude-paths", [])
        snapshots = sorted(p.relative_to(REPO_ROOT).as_posix() for p in (REPO_ROOT / "conf").glob("requirements_ci_*.txt"))
        self.assertTrue(snapshots, "expected committed pip snapshots under conf/")
        for path in snapshots:
            self.assertTrue(any(fnmatch.fnmatchcase(path, pat) for pat in patterns), f"{path} is not excluded by {patterns}")
        for live in ("conf/requirements_ci.txt",):
            self.assertFalse(any(fnmatch.fnmatchcase(live, pat) for pat in patterns), f"{live} must stay in Dependabot's scope")


if __name__ == "__main__":
    unittest.main()
