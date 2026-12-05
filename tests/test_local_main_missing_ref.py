#!/usr/bin/env python3
"""A missing main ref is not LEVEL.

``status`` and ``repair`` both treat ``ahead == 0`` and ``behind == 0`` as level. Those counts stay
at zero when ``take_snapshot`` returns early because ``refs/heads/main`` or ``refs/remotes/origin/main``
does not exist. Without the explicit checks, a checkout that deleted local ``main`` (or that skipped
the fetch after the remote-tracking ref was removed) is reported level, and ``repair --apply`` is told
there is nothing to do.

Same fixture and git isolation as ``tests/test_local_main_sync.py``.
"""

from __future__ import annotations

from tests.test_local_main_sync import GitWorld


class MissingRefTests(GitWorld):
    """``status`` and ``repair`` when local main, or origin/main, is absent."""

    def _ref_present(self, ref: str) -> bool:
        return self.git(self.work, "rev-parse", "--verify", "--quiet", ref, check=False).returncode == 0

    def _drop_local_main(self) -> None:
        """Leave the clone on ``topic`` with an uncommitted file, and delete ``refs/heads/main``."""
        self.git(self.work, "switch", "-q", "-c", "topic")
        self.write(self.work, "topic.txt", "kept\n")
        self.git(self.work, "branch", "-D", "main")
        self.assertFalse(self._ref_present("refs/heads/main"))

    def test_status_does_not_call_a_missing_local_main_level(self) -> None:
        self._drop_local_main()
        proc = self.tool("status")
        self.assert_tool(proc, 0)
        self.assertIn("local main:   missing", proc.stdout)
        self.assertIn("There is no local main. `git switch main` makes one that tracks origin/main.", proc.stdout)
        self.assertNotIn("LEVEL:", proc.stdout)
        self.assertNotIn("BEHIND:", proc.stdout)
        self.assertNotIn("DIVERGED:", proc.stdout)
        self.assertEqual(self.git(self.work, "symbolic-ref", "--short", "HEAD").stdout.strip(), "topic")
        self.assertEqual((self.work / "topic.txt").read_text(), "kept\n")
        self.assertFalse(self._ref_present("refs/heads/main"))

    def test_repair_apply_does_not_create_a_missing_local_main(self) -> None:
        self._drop_local_main()
        proc = self.tool("repair", "--apply")
        self.assert_tool(proc, 0)
        self.assertIn("There is no local main, so there is nothing to repair.", proc.stdout)
        self.assertNotIn("LEVEL:", proc.stdout)
        self.assertNotIn("Nothing to do", proc.stdout)
        self.assertNotIn("update-ref", proc.stdout)
        self.assertNotIn("Plan:", proc.stdout)
        self.assertEqual(self.git(self.work, "symbolic-ref", "--short", "HEAD").stdout.strip(), "topic")
        self.assertEqual((self.work / "topic.txt").read_text(), "kept\n")
        self.assertFalse(self._ref_present("refs/heads/main"))
        self.assertEqual(self.backups(), [])

    def test_repair_apply_refuses_when_origin_main_is_absent(self) -> None:
        local = self.sha(self.work, "main")
        self.git(self.work, "update-ref", "-d", "refs/remotes/origin/main")
        proc = self.tool("repair", "--apply", "--no-fetch")
        self.assert_tool(proc, 2)
        self.assertIn("refs/remotes/origin/main does not exist", proc.stderr)
        self.assertIn("origin/main:  missing", proc.stdout)
        self.assertNotIn("LEVEL:", proc.stdout)
        self.assertNotIn("Nothing to do", proc.stdout)
        self.assertNotIn("Plan:", proc.stdout)
        self.assertNotIn("update-ref", proc.stdout)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertFalse(self._ref_present("refs/remotes/origin/main"))
        self.assertEqual(self.backups(), [])
