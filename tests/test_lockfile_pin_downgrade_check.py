#!/usr/bin/env python3
"""Regression gate: a pin in the live CI lockfile is never lowered without a named waiver.

A Dependabot security update for ``/conf`` sets ``conf/requirements_ci.txt`` to the lowest patched
version of the package an alert names; juniper-ml#3062 moved ``pip`` from 26.3.1 down to 26.2 that way.
``util/lockfile_pin_downgrade_check.py`` must fail such a change, pass every upward move, and honor an
``Allow-Pin-Downgrade`` trailer only for the packages it names. The ``lockfile-pin-downgrade``
pre-commit hook must run it against the pull request's base.

Run: python3 -m unittest -v tests/test_lockfile_pin_downgrade_check.py

Project: juniper-ml
Author: Paul Calnon (authored via Amp)
Created: 2026-12-29
"""

from __future__ import annotations

import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

from tests.redacted_env import RedactedEnv

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "util" / "lockfile_pin_downgrade_check.py"
LIVE = "conf/requirements_ci.txt"
# The trailing comment is not a pin: read as one, it would make every real pip pin look lowered.
BASE_PINS = "juniper-ci-tools==0.11.0\npackaging==26.9\npip==26.3.1\nPyYAML==6.0.5\n# pip==99.0\n"


def _clean_env() -> RedactedEnv:
    """The environment without a surrounding git hook's or pre-commit's variables."""
    return RedactedEnv({k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "PRE_COMMIT_"))})


def _git(cwd: Path, *args: str) -> str:
    cp = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, timeout=60, env=_clean_env())
    if cp.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} failed ({cp.returncode}): {cp.stderr.strip()}")
    return cp.stdout


class LockfilePinDowngradeCheckTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="lockfile-pin-downgrade-"))
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))
        self.repo = self.tmp / "repo"
        (self.repo / "conf").mkdir(parents=True)
        _git(self.repo, "init", "-q", "-b", "main")
        for key, value in (("user.email", "tests@example.invalid"), ("user.name", "Pin Tests"), ("commit.gpgsign", "false")):
            _git(self.repo, "config", key, value)
        (self.repo / "README").write_text("fixture\n", encoding="utf-8")
        self.commit("root")
        self.root_sha = _git(self.repo, "rev-parse", "HEAD").strip()
        self.live(BASE_PINS)
        self.commit("lockfile on main")
        self.base = _git(self.repo, "rev-parse", "HEAD").strip()

    def live(self, content: str) -> None:
        (self.repo / LIVE).write_text(content, encoding="utf-8")

    def commit(self, message: str) -> None:
        _git(self.repo, "add", "-A")
        _git(self.repo, "commit", "-q", "--allow-empty", "-m", message)

    def run_check(self, *extra: str, base: str | None = None) -> subprocess.CompletedProcess:
        cmd = [sys.executable, str(SCRIPT), "--root", str(self.repo), "--base", base or self.base, *extra]
        return subprocess.run(cmd, capture_output=True, text=True, timeout=120, env=_clean_env())

    def assert_exit(self, cp: subprocess.CompletedProcess, code: int) -> None:
        self.assertEqual(cp.returncode, code, f"stdout:\n{cp.stdout}\nstderr:\n{cp.stderr}")

    def test_raised_added_and_removed_pins_pass(self) -> None:
        # packaging 26.9 -> 26.10 is a raise that string comparison calls a downgrade.
        self.live("juniper-ci-tools==0.11.1\npackaging==26.10\npip==26.3.1\nnewpkg==0.0.1\n")
        self.commit("weekly refresh")
        cp = self.run_check()
        self.assert_exit(cp, 0)
        self.assertIn("OK: no pin", cp.stdout)

    def test_the_3062_downgrade_fails_and_names_only_the_lowered_pin(self) -> None:
        self.live(BASE_PINS.replace("pip==26.3.1", "pip==26.2"))
        self.commit("chore(deps): bump pip from 26.1.1 to 26.2 in /conf")
        cp = self.run_check()
        self.assert_exit(cp, 1)
        self.assertIn("LOWERED: pip 26.3.1 -> 26.2 in conf/requirements_ci.txt", cp.stdout)
        self.assertEqual(cp.stdout.count("LOWERED:"), 1, cp.stdout)
        self.assertIn("Allow-Pin-Downgrade", cp.stderr)

    def test_an_uncommitted_downgrade_fails_against_head(self) -> None:
        """A local commit: the hook has no from-ref, so the working tree is judged against HEAD."""
        # 26.9 -> 26.8 while pip 26.3.1 -> 26.10 rises: numeric order, both directions, in one file.
        self.live(BASE_PINS.replace("packaging==26.9", "packaging==26.8").replace("pip==26.3.1", "pip==26.10"))
        cp = self.run_check(base="HEAD")
        self.assert_exit(cp, 1)
        self.assertIn("LOWERED: packaging 26.9 -> 26.8", cp.stdout)
        self.assertEqual(cp.stdout.count("LOWERED:"), 1, cp.stdout)

    def test_a_pin_is_matched_by_its_normalized_name(self) -> None:
        self.live(BASE_PINS.replace("PyYAML==6.0.5", "pyyaml == 6.0.4  # lowered").replace("juniper-ci-tools==0.11.0", "juniper_ci_tools==0.10.1"))
        self.commit("rename and lower")
        cp = self.run_check()
        self.assert_exit(cp, 1)
        self.assertIn("LOWERED: pyyaml 6.0.5 -> 6.0.4", cp.stdout)
        self.assertIn("LOWERED: juniper_ci_tools 0.11.0 -> 0.10.1", cp.stdout)

    def test_a_trailer_waives_only_the_packages_it_names(self) -> None:
        self.live(BASE_PINS.replace("pip==26.3.1", "pip==26.2").replace("PyYAML==6.0.5", "PyYAML==6.0.4"))
        self.commit("roll two pins back\n\nAllow-Pin-Downgrade: pyyaml\nAllow-Pin-Downgrade: *")
        cp = self.run_check()
        self.assert_exit(cp, 1)
        self.assertIn("WAIVED (Allow-Pin-Downgrade): PyYAML 6.0.5 -> 6.0.4", cp.stdout)
        self.assertIn("LOWERED: pip 26.3.1 -> 26.2", cp.stdout)
        # A later commit names the other package: both are waived now.
        self.commit("waive pip too\n\nAllow-Pin-Downgrade: pip, something-else")
        cp = self.run_check()
        self.assert_exit(cp, 0)
        self.assertIn("(2 waived)", cp.stdout)

    def test_a_waiver_on_the_base_side_of_the_range_does_not_count(self) -> None:
        self.commit("an old waiver, already on main\n\nAllow-Pin-Downgrade: pip")
        base = _git(self.repo, "rev-parse", "HEAD").strip()
        self.live(BASE_PINS.replace("pip==26.3.1", "pip==26.2"))
        self.commit("lower pip")
        self.assert_exit(self.run_check(base=base), 1)

    def test_a_base_without_the_lockfile_passes_and_an_unknown_base_is_an_error(self) -> None:
        cp = self.run_check(base=self.root_sha)
        self.assert_exit(cp, 0)
        self.assertIn("nothing to compare", cp.stdout)
        cp = self.run_check(base="0" * 40)
        self.assert_exit(cp, 2)
        self.assertIn("is not in this clone", cp.stderr)

    def test_a_version_that_is_not_pep_440_is_an_error_not_a_pass(self) -> None:
        self.live(BASE_PINS.replace("pip==26.3.1", "pip==not-a-version"))
        cp = self.run_check(base="HEAD")
        self.assert_exit(cp, 2)
        self.assertIn("pip==not-a-version is not a PEP 440 version", cp.stderr)

    def test_the_pre_commit_hook_judges_the_change_against_the_pull_request_base(self) -> None:
        """The hook as configured: its entry run as pre-commit runs it, with PRE_COMMIT_FROM_REF as ci.yml's --from-ref sets it."""
        doc = yaml.safe_load((REPO_ROOT / ".pre-commit-config.yaml").read_text(encoding="utf-8"))
        hooks = {h["id"]: h for repo in doc["repos"] for h in repo["hooks"]}
        hook = hooks["lockfile-pin-downgrade"]
        self.assertFalse(hook["pass_filenames"])
        self.assertNotIn("stages", hook)  # the default stages: ci.yml's `pre-commit run --from-ref` reaches it
        self.assertTrue(re.search(hook["files"], LIVE))
        self.assertFalse(re.search(hook["files"], "conf/requirements_ci_2026-12-28_08-14-04.txt"))
        self.assertTrue(any(dep.startswith("packaging") for dep in hook["additional_dependencies"]))

        (self.repo / "util").mkdir()
        shutil.copy2(SCRIPT, self.repo / "util" / SCRIPT.name)  # the entry runs util/lockfile_pin_downgrade_check.py of the checkout
        self.commit("add the check")
        base = _git(self.repo, "rev-parse", "HEAD").strip()
        self.live(BASE_PINS.replace("pip==26.3.1", "pip==26.2"))
        self.commit("dependabot security update")

        def run_hook(from_ref: str | None) -> subprocess.CompletedProcess:
            env = _clean_env()
            if from_ref:
                env["PRE_COMMIT_FROM_REF"] = from_ref
            entry = [sys.executable if part == "python3" else part for part in shlex.split(hook["entry"])]
            return subprocess.run(entry, cwd=self.repo, env=env, capture_output=True, text=True, timeout=120)

        cp = run_hook(base)
        self.assert_exit(cp, 1)
        self.assertIn("LOWERED: pip 26.3.1 -> 26.2", cp.stdout)
        # With no from-ref (pre-commit run --all-files on main) the committed tree is its own base.
        self.assert_exit(run_hook(None), 0)


if __name__ == "__main__":
    unittest.main()
