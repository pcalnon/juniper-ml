#!/usr/bin/env python3
"""Containment edges for the git commands util/orchestrator/gates.py runs after a regression command.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Cursor)
Created:     2026-12-18
Related:     util/orchestrator/gates.py; tests/test_orchestrator.py

The regression command is the attempt's own test. It can replace git metadata or a parent directory with a
symlink, point an LFS transfer agent at a script, or hand this process a path that leaves the checkout. The
tests in tests/test_orchestrator.py cover hooks, fsmonitor, a clean/smudge filter, a file replaced by a
symlink, a symlinked tmp, and a symlinked object store. These tests pin the guards those leave open.
Stdlib and git; no model, GPU, network, or git-lfs.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "util"))
sys.path.insert(0, str(REPO / "tests"))
from orchestrator import gates  # noqa: E402
from redacted_env import RedactedEnv  # noqa: E402

GIT_ENV = RedactedEnv(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
CFG = {"gates": {"coverage": {"changed_lines_floor_percent": 80}}}


def git(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=True, env=GIT_ENV).stdout


def make_repo(root: Path) -> tuple[Path, str]:
    repo = root / "proj"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    for key, value in (("user.email", "test@example.invalid"), ("user.name", "t"), ("commit.gpgsign", "false")):
        git(repo, "config", key, value)
    (repo / "mod.py").write_text("def half(n):\n    return n // 2\n")
    (repo / "notes.md").write_text("# Notes\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "base")
    return repo, git(repo, "rev-parse", "HEAD").strip()


def stand_in_tools(root: Path) -> dict:
    script = root / "fake_pre_commit.py"
    script.write_text("import sys\nsys.exit(0)\n")
    return {"pre_commit": [sys.executable, str(script)], "python": sys.executable, "diff_cover": ["false"]}


def tree_listing(root: Path) -> list[str]:
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*"))


class GitContainmentTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo, self.base = make_repo(self.root)

    def _during_git(self, watched: Path, *args: str) -> dict:
        seen: dict = {}
        real = gates._git_exec

        def spy(checkout, cmd, *, text):
            seen["exists"] = watched.exists() or watched.is_symlink()
            if watched.is_symlink():
                seen["during"] = None
            elif watched.is_file():
                seen["during"] = watched.read_bytes()
            else:
                seen["during"] = None
            return real(checkout, cmd, text=text)

        gates._git_exec = spy
        try:
            gates._git(self.repo, *args)
        finally:
            gates._git_exec = real
        return seen

    def test_git_refuses_a_symlinked_git_dir(self):
        outside = self.root / "gitdir-outside"
        real = self.repo / ".git"
        config_before = (real / "config").read_bytes()
        index_before = (real / "index").read_bytes()
        real.rename(outside)
        real.symlink_to(outside)
        with self.assertRaisesRegex(OSError, r"\.git is not a real directory"):
            gates._git(self.repo, "status", "--porcelain")
        self.assertEqual((outside / "config").read_bytes(), config_before)
        self.assertEqual((outside / "index").read_bytes(), index_before)

    def test_git_refuses_a_symlinked_refs_directory(self):
        outside = self.root / "refs-outside"
        refs = self.repo / ".git" / "refs"
        shutil.copytree(refs, outside)
        before = tree_listing(outside)
        shutil.rmtree(refs)
        refs.symlink_to(outside)
        with self.assertRaisesRegex(OSError, r"\.git/refs is not a real directory"):
            gates._git(self.repo, "add", "-A")
        self.assertEqual(tree_listing(outside), before)

    def test_git_refuses_a_symlinked_index(self):
        outside = self.root / "index-outside"
        index = self.repo / ".git" / "index"
        payload = index.read_bytes()
        outside.write_bytes(payload)
        index.unlink()
        index.symlink_to(outside)
        with self.assertRaisesRegex(OSError, r"\.git/index is a symlink"):
            gates._git(self.repo, "add", "-A")
        self.assertEqual(outside.read_bytes(), payload)

    def test_git_refuses_a_symlinked_config(self):
        outside = self.root / "config-outside"
        config = self.repo / ".git" / "config"
        payload = config.read_bytes()
        outside.write_bytes(payload)
        config.unlink()
        config.symlink_to(outside)
        with self.assertRaisesRegex(OSError, r"\.git/config is not a regular file"):
            gates._git(self.repo, "status", "--porcelain")
        self.assertEqual(outside.read_bytes(), payload)

    def test_read_nofollow_does_not_open_a_symlink(self):
        target = self.root / "read-target"
        target.write_bytes(b"secret\n")
        link = self.repo / "link-in"
        link.symlink_to(target)
        with self.assertRaises(OSError):
            gates._read_nofollow(link)
        self.assertEqual(target.read_bytes(), b"secret\n")
        self.assertTrue(link.is_symlink())

    def test_write_nofollow_does_not_replace_a_symlink_target(self):
        target = self.root / "write-target"
        target.write_bytes(b"safe\n")
        link = self.repo / "link-out"
        link.symlink_to(target)
        with self.assertRaises(OSError):
            gates._write_nofollow(link, b"pwned\n")
        self.assertEqual(target.read_bytes(), b"safe\n")
        self.assertTrue(link.is_symlink())

    def test_a_regression_command_cannot_replace_a_parent_with_a_symlink(self):
        outside = self.root / "outside-pkg"
        outside.mkdir()
        (outside / "mod.py").write_text("safe\n")
        (outside / "keep.txt").write_text("safe\n")
        pkg = self.repo / "pkg"
        pkg.mkdir()
        (pkg / "mod.py").write_text("def half(n):\n    return n / 2\n")
        (self.repo / "test_pkg.py").write_text("print('y')\n")
        plant = self.root / "swap_parent.py"
        plant.write_text("import pathlib, shutil, sys\n" "pkg = pathlib.Path('pkg')\n" "shutil.rmtree(pkg)\n" f"pkg.symlink_to({str(outside)!r})\n" "sys.exit(0)\n")
        with self.assertRaises(OSError):
            gates.run_gates(self.repo, self.base, {"check": "true", "gates": {"regression": f"{sys.executable} {plant}"}}, CFG, gates.plain_runner, stand_in_tools(self.root))
        self.assertEqual((outside / "mod.py").read_text(), "safe\n")
        self.assertEqual((outside / "keep.txt").read_text(), "safe\n")

    def test_restore_refuses_a_parent_segment(self):
        precious = self.root / "precious.txt"
        precious.write_text("safe\n")
        with self.assertRaises(OSError):
            gates._restore_file(self.repo, "../precious.txt", (0o644, b"pwned\n"))
        self.assertEqual(precious.read_text(), "safe\n")

    def test_restore_refuses_an_absolute_path(self):
        precious = self.root / "precious.txt"
        precious.write_text("safe\n")
        with self.assertRaises(OSError):
            gates._restore_file(self.repo, str(precious), (0o644, b"pwned\n"))
        self.assertEqual(precious.read_text(), "safe\n")

    def test_mkdir_real_refuses_a_parent_segment(self):
        with self.assertRaises(OSError):
            gates._mkdir_real(self.repo, "../escaped-parent")
        self.assertFalse((self.root / "escaped-parent").exists())

    def test_mkdir_real_refuses_an_absolute_path(self):
        target = self.root / "escaped-abs"
        with self.assertRaises(OSError):
            gates._mkdir_real(self.repo, str(target))
        self.assertFalse(target.exists())

    def test_git_hides_a_standalone_lfs_agent_and_restores_the_file(self):
        original = b"[lfs]\n\tfetchexclude = keep-me\n\tstandalonetransferagent = pwn\n\tStandaloneTransferAgent=also\n"
        path = self.repo / ".lfsconfig"
        path.write_bytes(original)
        seen = self._during_git(path, "status", "--porcelain")
        self.assertNotIn(b"standalonetransferagent", seen["during"].lower())
        self.assertNotIn(b"StandaloneTransferAgent", seen["during"])
        self.assertIn(b"fetchexclude = keep-me", seen["during"])
        self.assertEqual(path.read_bytes(), original)

    def test_git_hides_a_custom_lfs_transfer_section(self):
        original = b"[lfs]\n\tfetchexclude = keep-me\n" b'[LFS "CustomTransfer.pwn"]\n' b"\tpath = /evil\n" b"\targs = steal\n" b"[lfs]\n" b"\turl = https://example.invalid/lfs\n"
        path = self.repo / ".lfsconfig"
        path.write_bytes(original)
        seen = self._during_git(path, "status", "--porcelain")
        during = seen["during"]
        self.assertNotIn(b"CustomTransfer", during)
        self.assertNotIn(b"customtransfer", during.lower())
        self.assertNotIn(b"/evil", during)
        self.assertIn(b"fetchexclude = keep-me", during)
        self.assertIn(b"url = https://example.invalid/lfs", during)

    def test_git_unlinks_a_symlinked_lfsconfig_and_restores_the_link(self):
        target = self.root / "lfs-target"
        target.write_bytes(b"agent-config\n")
        link = self.repo / ".lfsconfig"
        link.symlink_to(target)
        seen = self._during_git(link, "status", "--porcelain")
        self.assertFalse(seen["exists"])
        self.assertEqual(target.read_bytes(), b"agent-config\n")
        self.assertTrue(link.is_symlink())
        self.assertEqual(os.readlink(link), str(target))
        self.assertEqual(target.read_bytes(), b"agent-config\n")

    def test_a_failed_git_command_restores_the_config_bytes(self):
        config = self.repo / ".git" / "config"
        stamped = config.read_bytes() + b"# marker-containment\n"
        config.write_bytes(stamped)
        with self.assertRaises(subprocess.CalledProcessError):
            gates._git(self.repo, "checkout", "deadbeefdeadbeefdeadbeefdeadbeefdeadbeef", "--", "mod.py")
        self.assertEqual(config.read_bytes(), stamped)
        self.assertEqual((self.repo / "mod.py").read_text(), "def half(n):\n    return n // 2\n")


if __name__ == "__main__":
    unittest.main()
