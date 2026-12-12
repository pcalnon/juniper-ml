#!/usr/bin/env python3
"""The guard's hooks: the pre-rebase branch argument, its uncountable refusal, and the exact bypass token.

Project:     Juniper
Sub-Project: juniper-ml
Application: regression tests
Author:      Paul Calnon (authored via Claude Code)
License:     MIT License

``util/git_hooks/pre-rebase`` judges ``$2`` when git rebases a named branch rather than HEAD, strips one
``refs/heads/`` prefix before comparing that name to ``main``, and refuses when it cannot count the commits (``ahead``
stays ``unknown``). Both hooks let a command through only when ``JUNIPER_ALLOW_COMMIT_ON_MAIN`` is exactly ``1``.

``tests/test_local_main_sync.py`` rebases the current branch, so ``$2`` is empty there; every rebase in it names a
real upstream; its bypass test sends ``1``. So each of these mutants leaves it green: ignoring ``$2``, dropping the
prefix strip, turning a failed ``git rev-list`` into ``ahead=0``, comparing the bypass with ``-eq`` (``01`` is then 1),
or accepting any non-empty value (``true``, ``yes``). A trailing space is not ``1`` either. Exact ``1`` still lets a
diverged rebase through, so a hook that refuses every rebase of main fails here too.

Carried from #2811 (the three pre-rebase cases) and #2885 (the bypass lookalikes), with #2811's two bypass tests
merged into #2885's: one lookalike list, ``0`` from #2811 added. Same fixture and git isolation as
``tests/test_local_main_sync.py``; the hooks are installed with ``guard --apply`` into each throwaway clone.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from tests.test_local_main_sync import GitWorld

# Values that are not the documented bypass. ``01`` is 1 under ``-eq`` and is not under ``=``.
LOOKALIKES = ("true", "yes", "0", "01", "1 ")


class HookEdgeWorld(GitWorld):
    def setUp(self) -> None:
        super().setUp()
        proc = self.tool("guard", "--apply")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.head = self.sha(self.work, "main")

    def installed_hook(self, name: str, *args: str) -> subprocess.CompletedProcess:
        """Run the copy ``guard --apply`` installed, the way git would, with the arguments given."""
        hooks = Path(self.git(self.work, "rev-parse", "--path-format=absolute", "--git-path", "hooks").stdout.strip())
        return subprocess.run([str(hooks / name), *args], cwd=self.work, env=self.env, capture_output=True, text=True)

    def diverge(self) -> str:
        """One local commit on main and one commit on origin/main that this clone has fetched."""
        local = self.local_commit("l.txt", "l\n", "local")
        self.land("u.txt", "u\n", "upstream u")
        self.git(self.work, "fetch", "-q", "origin")
        return local


class PreRebaseArgumentTests(HookEdgeWorld):
    """From #2811."""

    def test_rebasing_main_by_name_from_another_branch_is_refused_when_main_is_ahead(self) -> None:
        """``git rebase <upstream> main`` from a topic branch refuses and moves nothing. Ignoring ``$2`` and reading
        HEAD would judge the topic branch, which the guard leaves alone."""
        local = self.diverge()
        self.git(self.work, "switch", "-q", "-c", "topic")
        proc = self.git(self.work, "rebase", "origin/main", "main", check=False)
        self.assertNotEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("refusing to rebase 'main': it holds 1 commit(s)", proc.stderr)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.git(self.work, "symbolic-ref", "--short", "HEAD").stdout.strip(), "topic")

    def test_rebasing_main_by_name_when_it_is_only_behind_still_fast_forwards(self) -> None:
        """The same named rebase passes when main holds nothing its upstream lacks; a hook that refused every named
        rebase of main would still pass the ahead case."""
        upstream = self.land("u.txt", "u\n", "upstream u")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        proc = self.git(self.work, "rebase", "-q", "origin/main", "main", check=False)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.sha(self.work, "main"), upstream)

    def test_a_full_ref_names_main_and_an_uncountable_rebase_is_refused(self) -> None:
        """``refs/heads/main`` is main and ``refs/heads/topic`` is not; a count the hook cannot make is a refusal."""
        local = self.diverge()
        self.git(self.work, "switch", "-q", "-c", "topic")
        named = self.installed_hook("pre-rebase", "origin/main", "refs/heads/main")
        self.assertNotEqual(named.returncode, 0, named.stderr)
        self.assertIn("refusing to rebase 'main': it holds 1 commit(s)", named.stderr)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.git(self.work, "switch", "-q", "main")
        other = self.installed_hook("pre-rebase", "origin/main", "refs/heads/topic")
        self.assertEqual(other.returncode, 0, other.stderr)
        self.git(self.work, "reset", "--hard", "-q", self.head)
        missing = self.installed_hook("pre-rebase", "does-not-exist")
        self.assertNotEqual(missing.returncode, 0, missing.stderr)
        self.assertIn("it holds unknown commit(s) that does-not-exist lacks", missing.stderr)
        omitted = self.installed_hook("pre-rebase")
        self.assertNotEqual(omitted.returncode, 0, omitted.stderr)
        self.assertIn("it holds unknown commit(s) that the upstream lacks", omitted.stderr)
        self.assertEqual(self.sha(self.work, "main"), self.head)


class BypassExactTests(HookEdgeWorld):
    """From #2885, with #2811's two bypass tests merged in."""

    def test_a_lookalike_does_not_commit_on_main_and_the_digit_one_does(self) -> None:
        for value in LOOKALIKES:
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
        local = self.diverge()
        for value in LOOKALIKES:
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


if __name__ == "__main__":
    import unittest

    unittest.main()
