#!/usr/bin/env python3
"""A directory occupying a hook name is foreign, so guard --apply changes nothing.

``hook_state`` reads the hook as bytes. A directory raises ``IsADirectoryError``, an ``OSError``,
and that handler returns ``foreign``. One foreign hook refuses the whole install before any hook
is written. Treating the error as missing or stale makes ``status`` call the directory missing or
stale, and ``guard --apply`` starts installing: the other hook is written first when the directory
is the later name, then ``os.replace`` raises and the command exits 2. The existing guard suite
plants only regular files, so that change leaves it green.
"""

from __future__ import annotations

from pathlib import Path

from tests.test_local_main_sync import GitWorld


class HookDirectoryTests(GitWorld):
    """``guard --apply`` against a directory that sits where a hook file would."""

    def _hooks(self) -> Path:
        raw = self.git(self.work, "rev-parse", "--git-path", "hooks").stdout.strip()
        path = Path(raw)
        return path if path.is_absolute() else self.work / path

    def test_an_empty_directory_is_not_replaced_by_the_hook(self) -> None:
        hooks = self._hooks()
        occupied = hooks / "prepare-commit-msg"
        occupied.mkdir()
        status = self.tool("status", "--no-fetch")
        self.assert_tool(status, 0)
        self.assertIn("hook prepare-commit-msg foreign", status.stdout)
        proc = self.tool("guard", "--apply")
        self.assert_tool(proc, 1)
        self.assertIn("REFUSED: nothing was changed.", proc.stdout)
        self.assertIn(f"{occupied} already exists and is not one this tool installed", proc.stdout)
        self.assertTrue(occupied.is_dir())
        self.assertFalse(any(occupied.iterdir()))
        self.assertFalse((hooks / "pre-rebase").exists(), "one foreign hook refuses the whole install")
        self.assertFalse(any(hooks.glob(".prepare-commit-msg.local_main_sync.*")))
        self.assertNotEqual(self.git(self.work, "config", "--local", "--get", "branch.main.rebase", check=False).returncode, 0)

    def test_a_directory_holding_a_file_is_left_byte_for_byte(self) -> None:
        hooks = self._hooks()
        occupied = hooks / "pre-rebase"
        occupied.mkdir()
        payload = occupied / "keep.txt"
        payload.write_bytes(b"keep\n")
        proc = self.tool("guard", "--apply")
        self.assert_tool(proc, 1)
        self.assertIn("REFUSED: nothing was changed.", proc.stdout)
        self.assertIn("not one this tool installed", proc.stdout)
        self.assertTrue(occupied.is_dir())
        self.assertEqual(payload.read_bytes(), b"keep\n")
        self.assertFalse((hooks / "prepare-commit-msg").exists())
        self.assertNotEqual(self.git(self.work, "config", "--local", "--get", "branch.main.mergeoptions", check=False).returncode, 0)


if __name__ == "__main__":
    import unittest

    unittest.main()
