#!/usr/bin/env python3
"""``guard`` and the hook file forms ``hook_state`` must not call current: directories, symlinks, a lost execute bit.

Project:     Juniper
Sub-Project: juniper-ml
Application: regression tests
Author:      Paul Calnon (authored via Claude Code)
License:     MIT License

``hook_state`` in ``util/local_main_sync.py`` calls a hook ``current`` only when it is a regular file whose bytes equal
``util/git_hooks/<name>`` and that the user can execute. A symlink is ``foreign`` before anything reads the path it
names; a byte-identical copy that is not executable is ``stale``; a directory at a hook name raises on the read and is
``foreign``. One foreign hook refuses the whole install before any write; ``--remove`` leaves a foreign file alone.
These pin behavior already right on main. ``tests/test_local_main_sync.py`` already fails a dropped symlink or execute-bit
check; these cases add the forms it does not reach:

- a directory at a hook name, empty or holding a file (from #2872): treating the read error as missing or stale
  makes ``guard --apply`` write the other hook first and then fail on ``os.replace``;
- one installed hook that lost its execute bit (from #2904): git skips it and a commit on main lands; ``status``
  calls it stale, a dry run leaves the mode alone, and ``--apply`` rewrites only that hook;
- a symlink to the hook source, which is mode 100644 in this repository (from #2904): following the link would call
  it stale and replace the link with a copy;
- a dangling symlink, and ``guard --remove`` with a symlink to an executable copy (from #2866; its other two cases
  duplicate ``tests/test_local_main_sync.py`` and #2904).

Same fixture and git isolation as ``tests/test_local_main_sync.py``.
"""

from __future__ import annotations

import os
from pathlib import Path

from tests.test_local_main_sync import HOOK_SOURCES, GitWorld


class HookStateWorld(GitWorld):
    def hooks(self) -> Path:
        return Path(self.git(self.work, "rev-parse", "--path-format=absolute", "--git-path", "hooks").stdout.strip())

    def config(self, key: str) -> str | None:
        proc = self.git(self.work, "config", "--local", "--get", key, check=False)
        return proc.stdout.strip() if proc.returncode == 0 else None

    def assert_install_refused(self, proc) -> None:
        """One foreign hook: nothing installed, neither setting written."""
        self.assert_tool(proc, 1)
        self.assertIn("REFUSED: nothing was changed.", proc.stdout)
        self.assertIn("not one this tool installed", proc.stdout)
        self.assertNotIn("install hook", proc.stdout)
        self.assertNotIn("update hook", proc.stdout)
        self.assertIsNone(self.config("branch.main.rebase"))
        self.assertIsNone(self.config("branch.main.mergeoptions"))


class HookDirectoryTests(HookStateWorld):
    """From #2872."""

    def test_an_empty_directory_is_not_replaced_by_the_hook(self) -> None:
        hooks = self.hooks()
        occupied = hooks / "prepare-commit-msg"
        occupied.mkdir()
        status = self.tool("status", "--no-fetch")
        self.assert_tool(status, 0)
        self.assertIn("hook prepare-commit-msg foreign", status.stdout)
        proc = self.tool("guard", "--apply")
        self.assert_install_refused(proc)
        self.assertIn(f"{occupied} already exists and is not one this tool installed", proc.stdout)
        self.assertTrue(occupied.is_dir())
        self.assertFalse(any(occupied.iterdir()))
        self.assertFalse((hooks / "pre-rebase").exists(), "one foreign hook refuses the whole install")
        self.assertFalse(any(hooks.glob(".prepare-commit-msg.local_main_sync.*")))

    def test_a_directory_holding_a_file_is_left_byte_for_byte(self) -> None:
        hooks = self.hooks()
        occupied = hooks / "pre-rebase"
        occupied.mkdir()
        payload = occupied / "keep.txt"
        payload.write_bytes(b"keep\n")
        self.assert_install_refused(self.tool("guard", "--apply"))
        self.assertTrue(occupied.is_dir())
        self.assertEqual(payload.read_bytes(), b"keep\n")
        self.assertFalse((hooks / "prepare-commit-msg").exists())


class HookFormTests(HookStateWorld):
    """From #2904 (the first two) and #2866 (the last two)."""

    def test_a_non_executable_hook_is_stale_until_guard_rewrites_it(self) -> None:
        """From #2904. Only one hook lost its bit, with both settings installed: the status line names just that
        hook, the dry run leaves the mode alone (and a commit still lands), and ``--apply`` rewrites only it."""
        self.assert_tool(self.tool("guard", "--apply"), 0)
        hook = self.hooks() / "prepare-commit-msg"
        other = self.hooks() / "pre-rebase"
        other_bytes = other.read_bytes()
        hook.chmod(0o644)
        self.assertFalse(os.access(hook, os.X_OK))
        status = self.tool("status", "--no-fetch")
        self.assert_tool(status, 0)
        self.assertIn("Guard: not installed: hook prepare-commit-msg stale\n", status.stdout)
        self.write(self.work, "landed.txt", "landed\n")
        self.assertEqual(self.commit_all(self.work, "lands: git skips a hook it cannot execute", check=False).returncode, 0)
        dry = self.tool("guard")
        self.assert_tool(dry, 0)
        self.assertIn(f"update hook {hook}", dry.stdout)
        self.assertNotIn(f"update hook {other}", dry.stdout)
        self.assertFalse(os.access(hook, os.X_OK), "a dry run must not chmod the hook")
        self.write(self.work, "still.txt", "still\n")
        self.assertEqual(self.commit_all(self.work, "still lands after the dry run", check=False).returncode, 0)
        after_dry = self.sha(self.work, "main")
        applied = self.tool("guard", "--apply")
        self.assert_tool(applied, 0)
        self.assertTrue(os.access(hook, os.X_OK))
        self.assertEqual(hook.read_bytes(), (HOOK_SOURCES / "prepare-commit-msg").read_bytes())
        self.assertEqual(other.read_bytes(), other_bytes)
        self.write(self.work, "refused.txt", "refused\n")
        refused = self.commit_all(self.work, "refused once the hook runs", check=False)
        self.assertNotEqual(refused.returncode, 0, refused.stderr)
        self.assertIn("refusing to commit on 'main'", refused.stderr)
        self.assertEqual(self.sha(self.work, "main"), after_dry)
        self.assertIn("refused.txt", self.git(self.work, "status", "--porcelain").stdout, "the staged change survives the refusal")

    def test_a_symlink_to_the_hook_source_is_foreign_and_blocks_install(self) -> None:
        """From #2904. The link names ``util/git_hooks/prepare-commit-msg`` itself, whose mode in this repository is
        not executable: following it would call the hook stale and replace the link with a copy."""
        source = HOOK_SOURCES / "prepare-commit-msg"
        hook = self.hooks() / "prepare-commit-msg"
        hook.symlink_to(source)
        self.assertEqual(hook.read_bytes(), source.read_bytes(), "the fixture follows to the real hook")
        status = self.tool("status", "--no-fetch")
        self.assert_tool(status, 0)
        self.assertIn("hook prepare-commit-msg foreign", status.stdout)
        self.assert_install_refused(self.tool("guard", "--apply"))
        self.assertTrue(hook.is_symlink())
        self.assertEqual(hook.readlink(), source)
        self.assertFalse((self.hooks() / "pre-rebase").exists())

    def test_a_dangling_symlink_refuses_the_install_and_is_left_in_place(self) -> None:
        """From #2866. A link whose target is absent is foreign too, for the install and for ``--remove``."""
        link = self.hooks() / "prepare-commit-msg"
        link.symlink_to(self.hooks() / "missing-hook-target")
        self.assert_install_refused(self.tool("guard", "--apply"))
        self.assertTrue(link.is_symlink())
        self.assertFalse(link.exists())
        removed = self.tool("guard", "--remove", "--apply")
        self.assert_tool(removed, 0)
        self.assertIn(f"note: hook {link} is not one this tool installed; left alone", removed.stdout)
        self.assertTrue(link.is_symlink())

    def test_remove_leaves_a_symlink_to_an_executable_copy_of_the_hook(self) -> None:
        """From #2866. ``--remove`` deletes only a current or stale copy; a link to the real hook is neither."""
        real = self.root / "real-prepare-commit-msg"
        real.write_bytes((HOOK_SOURCES / "prepare-commit-msg").read_bytes())
        real.chmod(0o755)
        link = self.hooks() / "prepare-commit-msg"
        link.symlink_to(real)
        removed = self.tool("guard", "--remove", "--apply")
        self.assert_tool(removed, 0)
        self.assertIn(f"hook {link} is not one this tool installed; left alone", removed.stdout)
        self.assertNotIn(f"remove hook {link}", removed.stdout)
        self.assertTrue(link.is_symlink())
        self.assertEqual(link.read_bytes(), real.read_bytes())


if __name__ == "__main__":
    import unittest

    unittest.main()
