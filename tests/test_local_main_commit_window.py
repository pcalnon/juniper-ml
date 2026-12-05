#!/usr/bin/env python3
"""status keeps the newest window of local-only commits and counts the older ones it hides.

``LIST_LIMIT`` is 40. ``git log --max-count`` returns the newest commits, and the tool reverses
that window so the list reads oldest first. The line above the list names how many older commits
were left out. On 2026-11-29 the commits that would have deleted landed work were the old ones;
past the cap they exist only as that count. The existing suite never reaches the cap, so dropping
the reverse, printing "0 older" at a full window, or asking ``git log`` for the oldest window
all leave it green.
"""

from __future__ import annotations

from tests.test_local_main_sync import GitWorld, load_tool


class CommitWindowTests(GitWorld):
    """The cap, on the same throwaway origin/seed/work fixture."""

    def _subjects(self, count: int) -> None:
        for i in range(count):
            self.local_commit(f"only/local-{i:02d}.txt", f"{i}\n", f"local-{i:02d}")

    def _listed(self, stdout: str) -> list[str]:
        subjects = []
        for line in stdout.splitlines():
            if line.startswith("  + "):
                subjects.append(line.split(None, 2)[2])
        return subjects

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


if __name__ == "__main__":
    import unittest

    unittest.main()
