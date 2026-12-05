#!/usr/bin/env python3
"""The local-main guard's bypass is the string ``1``, not a value that looks like it.

``util/git_hooks/prepare-commit-msg`` and ``util/git_hooks/pre-rebase`` both exit 0 when
``JUNIPER_ALLOW_COMMIT_ON_MAIN`` is exactly ``1``. ``tests/test_local_main_sync.py`` sends only
that value, so either of these stays green there:

- ``=`` becomes ``-eq``. ``01`` is then 1, and a commit or a rebase of a diverged ``main`` proceeds.
- the comparison accepts ``true`` or ``yes``. The same operations proceed.

A trailing space is not ``1`` either. Exact ``1`` still lets a diverged rebase through, so a hook
that refuses every rebase of ``main`` fails here too.
"""

from __future__ import annotations

import unittest

from tests.test_local_main_sync import GitWorld as _GitWorld

# Values that are not the documented bypass. ``01`` is 1 under ``-eq`` and is not under ``=``.
_LOOKALIKES = ("true", "yes", "01", "1 ")


class BypassExactTests(_GitWorld):
    """Both hooks, installed into a throwaway clone the same way ``guard --apply`` installs them."""

    def setUp(self) -> None:
        super().setUp()
        proc = self.tool("guard", "--apply")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.head = self.sha(self.work, "main")

    def test_a_lookalike_does_not_commit_on_main_and_the_digit_one_does(self) -> None:
        for value in _LOOKALIKES:
            with self.subTest(value=repr(value)):
                self.git(self.work, "reset", "--hard", "-q", self.head)
                self.write(self.work, "x.txt", "x\n")
                proc = self.commit_all(self.work, "should not land", extra={"JUNIPER_ALLOW_COMMIT_ON_MAIN": value}, check=False)
                self.assertNotEqual(proc.returncode, 0, proc.stderr)
                self.assertIn("refusing to commit on 'main'", proc.stderr)
                self.assertEqual(self.sha(self.work, "main"), self.head)
        self.git(self.work, "reset", "--hard", "-q", self.head)
        self.write(self.work, "x.txt", "x\n")
        allowed = self.commit_all(self.work, "deliberate", extra={"JUNIPER_ALLOW_COMMIT_ON_MAIN": "1"}, check=False)
        self.assertEqual(allowed.returncode, 0, allowed.stderr)
        self.assertNotEqual(self.sha(self.work, "main"), self.head)

    def test_a_lookalike_does_not_rebase_a_diverged_main_and_the_digit_one_does(self) -> None:
        local = self.local_commit("l.txt", "l\n", "local")
        self.land("u.txt", "u\n", "upstream")
        self.git(self.work, "fetch", "-q", "origin")
        for value in _LOOKALIKES:
            with self.subTest(value=repr(value)):
                self.git(self.work, "reset", "--hard", "-q", local)
                proc = self.git(self.work, "rebase", "origin/main", extra={"JUNIPER_ALLOW_COMMIT_ON_MAIN": value}, check=False)
                self.assertNotEqual(proc.returncode, 0, proc.stderr)
                self.assertIn("refusing to rebase 'main'", proc.stderr)
                self.assertEqual(self.sha(self.work, "main"), local)
                self.assertFalse((self.work / ".git" / "rebase-merge").exists())
                self.assertFalse((self.work / ".git" / "rebase-apply").exists())
        self.git(self.work, "reset", "--hard", "-q", local)
        allowed = self.git(self.work, "rebase", "origin/main", extra={"JUNIPER_ALLOW_COMMIT_ON_MAIN": "1"}, check=False)
        self.assertEqual(allowed.returncode, 0, allowed.stderr)
        self.assertNotEqual(self.sha(self.work, "main"), local)
        self.assertEqual((self.work / "l.txt").read_text(), "l\n")
        self.assertEqual((self.work / "u.txt").read_text(), "u\n")


del _GitWorld


if __name__ == "__main__":
    unittest.main()
