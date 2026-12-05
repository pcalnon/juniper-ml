#!/usr/bin/env python3
"""A guard that git will not run, and a fetch that did not happen, must not look safe.

``hook_state`` calls a hook ``current`` only when its bytes match the source and it is
executable. Git skips a hook whose mode has no execute bit, so a commit on ``main``
succeeds while the file still reads as ours. ``status`` has to say that hook is stale,
a dry run must leave the mode alone, and ``guard --apply`` must rewrite it so the next
commit is refused.

A symlink is ``foreign`` before its target is read. Pointing it at the real hook (the
bytes match; the source in this repo is mode 644) must still refuse ``guard --apply``
and leave the other hook and the two settings uninstalled. Following the symlink and
treating a match as ours would either report the guard installed or replace the link.

``take_snapshot`` fetches before it compares. A failed fetch leaves the remote-tracking
ref where it was. When that ref is already level with local ``main``, and the real
``origin/main`` is ahead, swallowing the error reports LEVEL and skips the fast-forward.
``status`` and ``repair --apply`` must exit 2 instead. ``--no-fetch`` on the same clone
really is LEVEL, and restoring the remote lets repair fast-forward.
"""

from __future__ import annotations

import os
from pathlib import Path

from tests.test_local_main_sync import HOOK_SOURCES, GitWorld


class HookStateTests(GitWorld):
    """The two ``hook_state`` arms the install suite does not reach."""

    def hooks(self) -> Path:
        return self.work / ".git" / "hooks"

    def test_a_non_executable_hook_is_stale_until_guard_rewrites_it(self) -> None:
        """Git will not run it, so the commit lands until ``guard --apply`` restores the mode."""
        self.assert_tool(self.tool("guard", "--apply"), 0)
        hook = self.hooks() / "prepare-commit-msg"
        others = self.hooks() / "pre-rebase"
        others_bytes = others.read_bytes()
        hook.chmod(0o644)
        self.assertFalse(os.access(hook, os.X_OK))
        self.assertEqual(hook.read_bytes(), (HOOK_SOURCES / "prepare-commit-msg").read_bytes())

        status = self.tool("status", "--no-fetch")
        self.assert_tool(status, 0)
        self.assertIn("Guard: not installed: hook prepare-commit-msg stale", status.stdout)
        self.assertNotIn("Guard: installed", status.stdout)

        self.write(self.work, "landed.txt", "landed\n")
        landed = self.commit_all(self.work, "lands because the hook is not executable", check=False)
        self.assertEqual(landed.returncode, 0, landed.stderr)
        moved = self.sha(self.work, "main")
        self.assertNotEqual(moved, self.sha(self.work, "origin/main"))

        dry = self.tool("guard")
        self.assert_tool(dry, 0)
        self.assertIn(f"update hook {hook}", dry.stdout)
        self.assertIn("Dry run: nothing was changed", dry.stdout)
        self.assertFalse(os.access(hook, os.X_OK), "a dry run must not chmod the hook")
        self.write(self.work, "still.txt", "still\n")
        still = self.commit_all(self.work, "still lands after the dry run", check=False)
        self.assertEqual(still.returncode, 0, still.stderr)
        after_dry = self.sha(self.work, "main")
        self.assertNotEqual(after_dry, moved)

        applied = self.tool("guard", "--apply")
        self.assert_tool(applied, 0)
        self.assertIn(f"update hook {hook}", applied.stdout)
        self.assertTrue(os.access(hook, os.X_OK))
        self.assertEqual(hook.read_bytes(), (HOOK_SOURCES / "prepare-commit-msg").read_bytes())
        self.assertEqual(others.read_bytes(), others_bytes)
        self.assertEqual(self.git(self.work, "config", "--get", "branch.main.rebase").stdout.strip(), "false")

        self.write(self.work, "refused.txt", "refused\n")
        refused = self.commit_all(self.work, "refused once the hook runs", check=False)
        self.assertNotEqual(refused.returncode, 0, refused.stderr)
        self.assertIn("refusing to commit on 'main'", refused.stderr)
        self.assertEqual(self.sha(self.work, "main"), after_dry)
        self.assertIn("refused.txt", self.git(self.work, "status", "--porcelain").stdout, "the staged change survives the refusal")

    def test_a_symlink_to_the_real_hook_is_foreign_and_blocks_install(self) -> None:
        """The target's bytes must not matter. Following the link would call this hook current or stale."""
        source = HOOK_SOURCES / "prepare-commit-msg"
        hook = self.hooks() / "prepare-commit-msg"
        hook.symlink_to(source)
        self.assertEqual(hook.read_bytes(), source.read_bytes(), "the fixture follows to the real hook")

        status = self.tool("status", "--no-fetch")
        self.assert_tool(status, 0)
        self.assertIn("hook prepare-commit-msg foreign", status.stdout)
        self.assertNotIn("Guard: installed", status.stdout)

        proc = self.tool("guard", "--apply")
        self.assert_tool(proc, 1)
        self.assertIn("REFUSED: nothing was changed.", proc.stdout)
        self.assertIn("not one this tool installed", proc.stdout)
        self.assertNotIn("install hook", proc.stdout)
        self.assertNotIn("update hook", proc.stdout)
        self.assertTrue(hook.is_symlink())
        self.assertEqual(hook.readlink(), source)
        self.assertFalse((self.hooks() / "pre-rebase").exists())
        self.assertNotEqual(self.git(self.work, "config", "--get", "branch.main.rebase", check=False).returncode, 0)
        self.assertNotEqual(self.git(self.work, "config", "--get", "branch.main.mergeoptions", check=False).returncode, 0)


class FailedFetchTests(GitWorld):
    """A fetch error is not a level main, even when the stale remote-tracking ref is."""

    def test_a_failed_fetch_of_a_stale_level_ref_is_not_level(self) -> None:
        upstream = self.land("upstream.txt", "upstream\n", "upstream only")
        stale = self.sha(self.work, "origin/main")
        self.assertEqual(self.sha(self.work, "main"), stale)
        self.assertNotEqual(stale, upstream)
        self.git(self.work, "remote", "set-url", "origin", str(self.root / "not-a-remote"))

        status = self.tool("status")
        self.assert_tool(status, 2)
        self.assertIn("git fetch", status.stderr)
        self.assertNotIn("LEVEL:", status.stdout)
        self.assertNotIn("BEHIND:", status.stdout)

        repair = self.tool("repair", "--apply")
        self.assert_tool(repair, 2)
        self.assertIn("git fetch", repair.stderr)
        self.assertNotIn("LEVEL:", repair.stdout)
        self.assertNotIn("merge --ff-only", repair.stdout)
        self.assertNotIn("update-ref", repair.stdout)
        self.assertEqual(self.sha(self.work, "main"), stale)
        self.assertEqual(self.sha(self.work, "origin/main"), stale)
        self.assertEqual(self.backups(), [])

        no_fetch = self.tool("status", "--no-fetch")
        self.assert_tool(no_fetch, 0)
        self.assertIn("LEVEL: local main is origin/main.", no_fetch.stdout)
        self.assertIn("not fetched: --no-fetch", no_fetch.stdout)

        self.git(self.work, "remote", "set-url", "origin", str(self.origin))
        fixed = self.tool("repair", "--apply")
        self.assert_tool(fixed, 0)
        self.assertIn("merge --ff-only origin/main", fixed.stdout)
        self.assertEqual(self.sha(self.work, "main"), upstream)
        self.assertEqual(self.backups(), [])
        self.assertTrue((self.work / "upstream.txt").is_file())


if __name__ == "__main__":
    import unittest

    unittest.main()
