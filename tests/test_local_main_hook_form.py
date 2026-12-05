#!/usr/bin/env python3
"""Hook forms the local-main guard's foreign-file case does not reach.

``hook_state`` reports ``foreign`` for every symlink before it reads what the link
names, and ``stale`` for a byte-identical copy that is not executable. The guard
suite plants only a regular file whose text differs, so either check can be dropped
and that suite stays green: a symlink aimed at the real hook would then count as
installed, and a mode-0644 copy would be left where git will not run it.
"""

from __future__ import annotations

import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
TOOL = REPO_ROOT / "util" / "local_main_sync.py"
HOOK_SOURCES = REPO_ROOT / "util" / "git_hooks"
HOOK = "prepare-commit-msg"


class HookFormTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory(prefix="local-main-hook-form-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        self.env.update({"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CEILING_DIRECTORIES": str(self.root.parent), "GIT_TERMINAL_PROMPT": "0", "HOME": str(self.root), "LC_ALL": "C"})
        self.work = self.root / "work"
        self.git("init", "-q", "-b", "main", str(self.work))
        self.hooks = self.work / ".git" / "hooks"
        self.assertTrue(self.hooks.is_dir())

    def git(self, *args: str) -> subprocess.CompletedProcess:
        proc = subprocess.run(["git", *args], cwd=self.root, env=self.env, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return proc

    def tool(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(TOOL), "--repo", str(self.work), *args], cwd=self.root, env=self.env, capture_output=True, text=True)

    def config(self, key: str) -> str | None:
        proc = subprocess.run(["git", "config", "--get", key], cwd=self.work, env=self.env, capture_output=True, text=True)
        return proc.stdout.strip() if proc.returncode == 0 else None

    def assert_refused(self, proc: subprocess.CompletedProcess) -> None:
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("REFUSED: nothing was changed.", proc.stdout)
        self.assertIn("not one this tool installed", proc.stdout)
        self.assertFalse((self.hooks / "pre-rebase").exists())
        self.assertIsNone(self.config("branch.main.rebase"))
        self.assertIsNone(self.config("branch.main.mergeoptions"))

    def test_a_byte_identical_hook_that_is_not_executable_is_replaced(self) -> None:
        source = (HOOK_SOURCES / HOOK).read_bytes()
        installed = self.hooks / HOOK
        installed.write_bytes(source)
        installed.chmod(0o644)
        self.assertEqual(installed.stat().st_mode & 0o111, 0)

        proc = self.tool("guard", "--apply")

        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn(f"update hook {installed}", proc.stdout)
        self.assertEqual(installed.read_bytes(), source)
        self.assertFalse(installed.is_symlink())
        self.assertNotEqual(installed.stat().st_mode & stat.S_IXUSR, 0)
        self.assertEqual((self.hooks / "pre-rebase").read_bytes(), (HOOK_SOURCES / "pre-rebase").read_bytes())
        self.assertEqual(self.config("branch.main.rebase"), "false")

    def test_a_dangling_symlink_refuses_the_install_and_is_left_in_place(self) -> None:
        link = self.hooks / HOOK
        link.symlink_to(self.hooks / "missing-hook-target")

        self.assert_refused(self.tool("guard", "--apply"))
        self.assertTrue(link.is_symlink())
        self.assertFalse(link.exists())

        removed = self.tool("guard", "--remove", "--apply")
        self.assertEqual(removed.returncode, 0, removed.stdout + removed.stderr)
        self.assertIn("left alone", removed.stdout)
        self.assertTrue(link.is_symlink())

    def test_a_symlink_at_the_real_hook_is_still_foreign(self) -> None:
        real = self.root / "real-prepare-commit-msg"
        real.write_bytes((HOOK_SOURCES / HOOK).read_bytes())
        real.chmod(0o755)
        link = self.hooks / HOOK
        link.symlink_to(real)

        self.assert_refused(self.tool("guard", "--apply"))
        self.assertTrue(link.is_symlink())
        self.assertEqual(link.read_bytes(), real.read_bytes())

        removed = self.tool("guard", "--remove", "--apply")
        self.assertEqual(removed.returncode, 0, removed.stdout + removed.stderr)
        self.assertIn(f"hook {link} is not one this tool installed; left alone", removed.stdout)
        self.assertTrue(link.is_symlink())


if __name__ == "__main__":
    unittest.main()
