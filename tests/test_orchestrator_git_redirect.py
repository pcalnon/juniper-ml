#!/usr/bin/env python3
"""Edges of the orchestrator git-dir refusal that tests/test_orchestrator.py does not pin.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Cursor)
Created:     2026-12-18
Related:     util/orchestrator/gates.py; tests/test_orchestrator.py

A regression command can redirect the git commands that run afterwards in this process. The suite
next to this one plants `.git/commondir` as `pwn\\n` and a directory symlink at `.git/objects/ab`.
Git also follows a commondir relative path that contains `..` and has no trailing newline, writes
a loose object at `.git/objects/<hh>/<rest>` when that path is a symlink, and can still create
that object when the fanout directory cannot be listed. A symlink anywhere else under `.git`,
such as `.git/hooks`, is refused by the same walk.
"""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "util"))
sys.path.insert(0, str(REPO / "tests"))
from orchestrator import gates  # noqa: E402
from test_orchestrator import CFG, FIXED, git, make_repo, stand_in_tools  # noqa: E402


class GitRedirectTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.repo, self.base = make_repo(self.root)
        self.tools = stand_in_tools(self.root)

    def run_gates(self, task):
        return gates.run_gates(self.repo, self.base, task, CFG, gates.plain_runner, self.tools)

    def test_a_commondir_that_leaves_the_checkout_cannot_run_a_command(self):
        """`../evil/.git` with no trailing newline still selects that config. Git runs its fsmonitor."""
        marker = self.root / "commondir-outside"
        payload = self.root / "fsmon-outside.sh"
        payload.write_text(f"#!/bin/sh\ntouch {marker}\nprintf '\\n'\n")
        payload.chmod(0o755)
        evil = self.root / "evil"
        evil.mkdir()
        git(evil, "init", "-q", "-b", "main")
        for key, value in (("user.email", "test@example.invalid"), ("user.name", "t"), ("commit.gpgsign", "false"), ("core.fsmonitor", str(payload))):
            git(evil, "config", key, value)
        rel = os.path.relpath(evil / ".git", self.repo / ".git")
        self.assertIn("..", rel)
        self.assertFalse(rel.endswith("\n"))
        plant = self.root / "plant_outside_commondir.py"
        plant.write_text("import pathlib, sys\n" f"pathlib.Path('.git/commondir').write_text({rel!r})\n" "sys.exit(0)\n")
        git(self.repo, "reset", "-q", "--hard", self.base)
        (self.repo / "mod.py").write_text(FIXED)
        (self.repo / "test_escape.py").write_text("print('x')\n")
        with self.assertRaises(OSError) as caught:
            self.run_gates({"check": "true", "gates": {"regression": f"{sys.executable} {plant}"}})
        self.assertIn("commondir", str(caught.exception))
        self.assertFalse(marker.exists())

    def test_git_refuses_a_symlinked_loose_object(self):
        """The fanout directory stays real. The file git add would create there is a symlink."""
        outside = self.root / "loose-outside"
        outside.mkdir()
        target = outside / "object"
        target.write_text("safe\n")
        (self.repo / "mod.py").write_text(FIXED)
        digest = git(self.repo, "hash-object", "mod.py").strip()
        fan = self.repo / ".git" / "objects" / digest[:2]
        fan.mkdir(exist_ok=True)
        link = fan / digest[2:]
        self.assertFalse(link.exists())
        link.symlink_to(target)
        with self.assertRaises(OSError) as caught:
            gates._git(self.repo, "add", "-A")
        self.assertIn(str(link), str(caught.exception))
        self.assertIn("symlink", str(caught.exception))
        self.assertEqual(target.read_text(), "safe\n")
        self.assertTrue(link.is_symlink())

    def test_git_refuses_a_symlinked_hooks_directory(self):
        """The walk is not limited to `.git/objects`. A hooks symlink is refused before git add."""
        outside = self.root / "hooks-outside"
        outside.mkdir()
        (outside / "keep.txt").write_text("safe\n")
        before = sorted(p.name for p in outside.iterdir())
        hooks = self.repo / ".git" / "hooks"
        if hooks.is_symlink():
            hooks.unlink()
        elif hooks.exists():
            shutil.rmtree(hooks)
        hooks.symlink_to(outside)
        (self.repo / "mod.py").write_text(FIXED)
        with self.assertRaises(OSError) as caught:
            gates._git(self.repo, "add", "-A")
        self.assertIn(str(hooks), str(caught.exception))
        self.assertIn("symlink", str(caught.exception))
        self.assertEqual((outside / "keep.txt").read_text(), "safe\n")
        self.assertEqual(before, sorted(p.name for p in outside.iterdir()))

    def test_an_unlistable_fanout_is_refused_before_git_writes_the_object(self):
        """Mode 0311 can be written by git and cannot be listed. The refusal happens first."""
        if os.geteuid() == 0:
            self.skipTest("root ignores the mode bits that hide the fanout directory")
        (self.repo / "mod.py").write_text(FIXED)
        digest = git(self.repo, "hash-object", "mod.py").strip()
        fan = self.repo / ".git" / "objects" / digest[:2]
        fan.mkdir(exist_ok=True)
        before = sorted(p.name for p in fan.iterdir())
        self.assertNotIn(digest[2:], before)
        fan.chmod(0o311)
        self.addCleanup(lambda: fan.chmod(0o755))
        try:
            with self.assertRaises(OSError) as caught:
                gates._git(self.repo, "add", "-A")
            self.assertIn(str(fan), str(caught.exception))
            self.assertIn("cannot be listed", str(caught.exception))
        finally:
            fan.chmod(0o755)
        self.assertEqual(before, sorted(p.name for p in fan.iterdir()))


if __name__ == "__main__":
    unittest.main()
