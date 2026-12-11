#!/usr/bin/env python3
"""What ``status`` reports past the main suite's cases: renames, binaries, the 40-commit window, a failed fetch.

Project:     Juniper
Sub-Project: juniper-ml
Application: regression tests
Author:      Paul Calnon (authored via Claude Code)
License:     MIT License

These pin ``util/local_main_sync.py`` behavior that was already right on main, each against a mutant the other
suites leave green:

- ``landing_effects`` asks git for a name-status and a numstat with ``--no-renames`` and pairs the records two fields
  at a time. A rename is three fields, so without the flag the next file's status pairs with the wrong path; a binary
  file's numstat is ``-``, and parsing only digits reports ``+? -?``. (From #2861.)
- ``LIST_LIMIT`` is 40: ``git log --max-count`` returns the newest commits and the tool reverses that window so the
  list reads oldest first, with the count of older commits above it. Dropping the reverse, printing "0 older" at a
  full window, or asking for the oldest window all leave the main suite green. (From #2868.)
- ``take_snapshot`` fetches before it compares. A failed fetch leaves the remote-tracking ref where it was; when that
  stale ref is level with local main and the real origin/main is ahead, swallowing the error would report LEVEL and
  skip the fast-forward. ``status`` and ``repair --apply`` exit 2 instead. (From #2904.)

Same fixture and git isolation as ``tests/test_local_main_sync.py``.
"""

from __future__ import annotations

from tests.test_local_main_sync import BYPASS, GitWorld, load_tool


class RenameAndBinaryReportTests(GitWorld):
    """From #2861."""

    def setUp(self) -> None:
        super().setUp()
        # Rename detection stays on, so a diff that drops --no-renames really does see a rename.
        self.git(self.work, "config", "diff.renames", "true")

    def _push_seed(self, message: str) -> str:
        self.commit_all(self.seed, message)
        self.git(self.seed, "push", "-q", "origin", "HEAD:main")
        return self.sha(self.seed, "HEAD")

    def test_a_rename_is_a_delete_and_an_add_and_the_next_file_keeps_its_counts(self) -> None:
        self.write(self.seed, "old-name.txt", "same line\n")
        self.write(self.seed, "keep.txt", "one\n")
        upstream = self._push_seed("add the files a local rename must not hide (#9)")
        self.git(self.work, "pull", "-q", "origin")
        self.git(self.work, "mv", "old-name.txt", "new-name.txt")
        self.write(self.work, "keep.txt", "one\ntwo\n")
        self.commit_all(self.work, "rename old-name and extend keep", extra=BYPASS)
        proc = self.tool("status")
        self.assert_tool(proc, 1)
        self.assertIn("delete   old-name.txt  (1 line(s))", proc.stdout)
        self.assertIn("add      new-name.txt  (+1 -0)", proc.stdout)
        self.assertIn("modify   keep.txt  (+1 -0)", proc.stdout)
        self.assertIn(f"last changed on origin/main by {upstream[:7]}", proc.stdout)
        self.assertIn("2 of these file(s) hold work already on origin/main", proc.stdout)
        self.assertNotIn("old-name.txt => new-name.txt", proc.stdout)
        self.assertNotIn("modify   old-name.txt", proc.stdout)

    def test_a_binary_overwrite_keeps_gits_dash_counts_and_names_the_upstream_commit(self) -> None:
        (self.seed / "data.bin").write_bytes(b"upstream\x00v1")
        upstream = self._push_seed("add the binary a local copy would replace (#10)")
        self.git(self.work, "pull", "-q", "origin")
        (self.work / "data.bin").write_bytes(b"local\x00v2")
        self.commit_all(self.work, "replace the binary", extra=BYPASS)
        proc = self.tool("status")
        self.assert_tool(proc, 1)
        self.assertIn("modify   data.bin  (+- --)", proc.stdout)
        self.assertIn(f"last changed on origin/main by {upstream[:7]}", proc.stdout)
        self.assertIn("1 of these file(s) hold work already on origin/main: landing the local commits would undo or overwrite it.", proc.stdout)
        self.assertNotIn("+? -?", proc.stdout)


class CommitWindowTests(GitWorld):
    """From #2868."""

    def _subjects(self, count: int) -> None:
        for i in range(count):
            self.local_commit(f"only/local-{i:02d}.txt", f"{i}\n", f"local-{i:02d}")

    def _listed(self, stdout: str) -> list[str]:
        return [line.split(None, 2)[2] for line in stdout.splitlines() if line.startswith("  + ")]

    def test_a_full_window_lists_every_commit_oldest_first(self) -> None:
        tool = load_tool()
        self.assertEqual(tool.LIST_LIMIT, 40)
        self._subjects(tool.LIST_LIMIT)
        proc = self.tool("status", "--no-fetch")
        self.assert_tool(proc, 1)
        self.assertEqual(self._listed(proc.stdout), [f"local-{i:02d}" for i in range(tool.LIST_LIMIT)])
        self.assertNotIn("not shown", proc.stdout)
        self.assertIn("oldest first", proc.stdout)

    def test_one_past_the_cap_hides_the_oldest_commit_and_counts_it(self) -> None:
        tool = load_tool()
        self._subjects(tool.LIST_LIMIT + 1)
        proc = self.tool("status", "--no-fetch")
        self.assert_tool(proc, 1)
        self.assertEqual(self._listed(proc.stdout), [f"local-{i:02d}" for i in range(1, tool.LIST_LIMIT + 1)])
        self.assertIn("  ... 1 older commit(s) not shown", proc.stdout)
        self.assertLess(proc.stdout.index("older commit(s) not shown"), proc.stdout.index("\n  + "))


class FailedFetchTests(GitWorld):
    """From #2904: a fetch error is not a level main, even when the stale remote-tracking ref is."""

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
