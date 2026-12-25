#!/usr/bin/env python3
"""Regression gate for util/build_observability_venv.py, which builds the observability lane's venv.

  - Its installs are the CI job's: .github/workflows/ci-observability.yml's test job carries both pip specs.
  - Run from a linked worktree, it builds under the PRIMARY checkout's tmp/, at util/run_tests.py's path.
  - A directory at that path without pyvenv.cfg is never removed, even with --recreate.

The real build needs the network and is not run here; build it with the script and run the lane.

Run: python3 -m unittest -v tests/test_build_observability_venv.py

Project: juniper-ml
Author: Paul Calnon (authored via Amp)
Created: 2026-12-24
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "util" / "build_observability_venv.py"
VENV_REL = Path("tmp") / "pyvenv" / "observability-py3.14"  # docs/REFERENCE.md, "The observability lane's own venv"


def _env() -> dict[str, str]:
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def _git(cwd: Path, *args: str) -> None:
    env = _env()
    env["GIT_CEILING_DIRECTORIES"] = str(cwd.parent)
    subprocess.run(["git", "-C", str(cwd), *args], env=env, capture_output=True, text=True, check=True, timeout=60)


def _run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), *args], env=_env(), capture_output=True, text=True, timeout=120)


def _load_script():
    import importlib.util

    spec = importlib.util.spec_from_file_location("build_observability_venv_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class InstallsMatchTheCiJobTest(unittest.TestCase):
    def test_both_specs_are_what_ci_observability_installs(self) -> None:
        module = _load_script()
        doc = yaml.safe_load((REPO_ROOT / ".github" / "workflows" / "ci-observability.yml").read_text(encoding="utf-8"))
        runs = "\n".join(step.get("run", "") for step in doc["jobs"]["test"]["steps"])
        for spec in (module.PIP_SPEC, module.CI_TOOLS_SPEC):
            self.assertIn(f'"{spec}"', runs, f"ci-observability.yml's test job no longer installs {spec}; update the script to match")
        self.assertIn(module.SENTRY_CHECK, runs, "the script's sentry-sdk check must be the CI job's")


class FixtureCheckoutTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="build-observability-venv-"))
        self.addCleanup(lambda: subprocess.run(["rm", "-rf", str(self.tmp)], check=False))
        self.primary = self.tmp / "primary"
        self.primary.mkdir()
        _git(self.primary, "init", "-q", "-b", "main")
        _git(self.primary, "-c", "user.email=t@example.invalid", "-c", "user.name=t", "-c", "commit.gpgsign=false", "commit", "-q", "--allow-empty", "-m", "base")

    def test_a_linked_worktree_builds_under_the_primary(self) -> None:
        linked = self.tmp / "linked"
        _git(self.primary, "worktree", "add", "-q", "--detach", str(linked))
        cp = _run("--checkout", str(linked), "--dry-run")
        self.assertEqual(cp.returncode, 0, cp.stdout + cp.stderr)
        venv = self.primary.resolve() / VENV_REL
        self.assertIn(f"venv      {venv} (create)", cp.stdout)
        self.assertIn(f"/usr/bin/python3.14 -m venv {venv}", cp.stdout)
        self.assertIn(f"(cd {self.primary.resolve() / 'juniper-observability'} && {venv / 'bin' / 'python'} -m pip install -e .[test]", cp.stdout)
        self.assertNotIn(str(linked / "tmp"), cp.stdout)
        self.assertFalse((self.primary / "tmp").exists() or (linked / "tmp").exists(), "--dry-run must write nothing")

    def test_a_directory_that_is_not_a_venv_is_never_removed(self) -> None:
        squatter = self.primary / VENV_REL
        squatter.mkdir(parents=True)
        (squatter / "keep.txt").write_text("not a venv\n", encoding="utf-8")
        for extra in ((), ("--recreate",)):
            with self.subTest(extra=extra):
                cp = _run("--checkout", str(self.primary), *extra)
                self.assertEqual(cp.returncode, 2, cp.stdout + cp.stderr)
                self.assertIn("holds no pyvenv.cfg", cp.stderr)
                self.assertTrue((squatter / "keep.txt").is_file())

    def test_an_existing_venv_is_reused_and_recreate_rebuilds_it(self) -> None:
        venv = self.primary / VENV_REL
        venv.mkdir(parents=True)
        (venv / "pyvenv.cfg").write_text("home = /usr/bin\n", encoding="utf-8")
        reuse = _run("--checkout", str(self.primary), "--dry-run")
        self.assertIn("(reuse)", reuse.stdout)
        self.assertNotIn("-m venv", reuse.stdout)
        recreate = _run("--checkout", str(self.primary), "--dry-run", "--recreate")
        self.assertIn("(recreate)", recreate.stdout)
        self.assertIn(f"$ rm -rf {venv.resolve()}", recreate.stdout)
        self.assertIn("-m venv", recreate.stdout)
        self.assertTrue((venv / "pyvenv.cfg").is_file(), "--dry-run must remove nothing")


if __name__ == "__main__":
    unittest.main()
