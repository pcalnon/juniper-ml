#!/usr/bin/env python3
"""The pre-rebase hook's branch argument, its uncountable refusal, and the bypass token.

Project:     Juniper
Sub-Project: juniper-ml
Application: regression tests
Author:      Paul Calnon (authored via Claude Code)
License:     MIT License

``util/git_hooks/pre-rebase`` judges ``$2`` when git is rebasing a named branch rather than HEAD, strips one
``refs/heads/`` prefix before comparing that name to ``main``, and refuses when it cannot count the commits
(``ahead`` stays ``unknown``). Both hooks bypass only for ``JUNIPER_ALLOW_COMMIT_ON_MAIN=1``.

``tests/test_local_main_sync.py`` rebases the current branch, so ``$2`` is empty there. Git 2.43 passes the short
name ``main``, so deleting the prefix strip stays green. Every rebase in that suite names a real upstream, so
turning a failed ``git rev-list`` into ``ahead=0``, or starting from ``0`` when no upstream is passed, stays green.
The bypass test sets ``1``, so a check for any non-empty value stays green too.

The throwaway repositories come from that suite's harness. This file adds no cases to it: that file is already
open in another change.
"""

from __future__ import annotations

import importlib.util
import subprocess
import unittest
from pathlib import Path


def _harness():
    """The repository fixture in the sibling suite, loaded by path so this file stays a separate unittest target."""
    path = Path(__file__).with_name("test_local_main_sync.py")
    spec = importlib.util.spec_from_file_location("local_main_sync_harness", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"could not load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_H = _harness()


class RebaseGuardTests(_H.GitWorld):
    """Decisions the installed-hook suite leaves green if they are deleted."""

    def setUp(self) -> None:
        super().setUp()
        proc = self.tool("guard", "--apply")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.head = self.sha(self.work, "main")

    def installed_hook(self, name: str, *args: str) -> subprocess.CompletedProcess[str]:
        """Run the copy ``guard --apply`` installed, the way git would, with the arguments given."""
        hooks = Path(self.git(self.work, "rev-parse", "--path-format=absolute", "--git-path", "hooks").stdout.strip())
        return subprocess.run([str(hooks / name), *args], cwd=self.work, env=self.env, capture_output=True, text=True)

    def diverge(self) -> str:
        """One local commit on main and one commit on origin/main that this clone has fetched."""
        local = self.local_commit("l.txt", "l\n", "local")
        self.land("u.txt", "u\n", "upstream u")
        self.git(self.work, "fetch", "-q", "origin")
        return local

    def test_rebasing_main_by_name_from_another_branch_is_refused_when_main_is_ahead(self) -> None:
        """``git rebase <upstream> main`` from a topic branch still refuses, and does not move main.

        Git 2.43 passes the short name as ``$2``. Ignoring ``$2`` and reading HEAD leaves this rebase allowed:
        HEAD is the topic branch, which the guard does not care about, and the suite's topic-rebase test stays green.
        """
        local = self.diverge()
        self.git(self.work, "switch", "-q", "-c", "topic")
        proc = self.git(self.work, "rebase", "origin/main", "main", check=False)
        self.assertNotEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("refusing to rebase 'main': it holds 1 commit(s)", proc.stderr)
        self.assertEqual(self.sha(self.work, "main"), local)
        self.assertEqual(self.git(self.work, "symbolic-ref", "--short", "HEAD").stdout.strip(), "topic")

    def test_rebasing_main_by_name_when_it_is_only_behind_still_fast_forwards(self) -> None:
        """The same named rebase is allowed when main holds nothing the upstream lacks.

        The ahead test would also pass if every named rebase of main were refused. The suite already allows a
        behind-only rebase of the current branch; this is that case with ``$2`` set.
        """
        upstream = self.land("u.txt", "u\n", "upstream u")
        self.git(self.work, "fetch", "-q", "origin")
        self.git(self.work, "switch", "-q", "-c", "topic")
        proc = self.git(self.work, "rebase", "-q", "origin/main", "main", check=False)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(self.sha(self.work, "main"), upstream)

    def test_a_full_ref_names_main_and_an_uncountable_rebase_is_refused(self) -> None:
        """``refs/heads/main`` is main, a different full ref is not, and a count the hook cannot make is a refusal.

        Git 2.43 passes the short name, so dropping ``${2#refs/heads/}`` stays green there. A failed ``git rev-list``
        that sets ``ahead=0``, or an initial ``ahead=0`` when no upstream is passed, lets the rebase through; the
        suite never takes either path.
        """
        local = self.diverge()
        self.git(self.work, "switch", "-q", "-c", "topic")
        named = self.installed_hook("pre-rebase", "origin/main", "refs/heads/main")
        self.assertNotEqual(named.returncode, 0, named.stderr)
        self.assertIn("refusing to rebase 'main': it holds 1 commit(s)", named.stderr)
        self.assertEqual(self.sha(self.work, "main"), local)

        self.git(self.work, "switch", "-q", "main")
        other = self.installed_hook("pre-rebase", "origin/main", "refs/heads/topic")
        self.assertEqual(other.returncode, 0, other.stderr)
        self.assertEqual(self.sha(self.work, "main"), local)

        self.git(self.work, "reset", "--hard", "-q", self.head)
        missing = self.installed_hook("pre-rebase", "does-not-exist")
        self.assertNotEqual(missing.returncode, 0, missing.stderr)
        self.assertIn("it holds unknown commit(s) that does-not-exist lacks", missing.stderr)
        omitted = self.installed_hook("pre-rebase")
        self.assertNotEqual(omitted.returncode, 0, omitted.stderr)
        self.assertIn("it holds unknown commit(s) that the upstream lacks", omitted.stderr)
        self.assertEqual(self.sha(self.work, "main"), self.head)

    def test_only_the_digit_one_bypasses_the_commit_hook(self) -> None:
        """``true`` and ``0`` are not the bypass. Any non-empty value would let both through; ``1`` already does."""
        self.write(self.work, "x.txt", "x\n")
        self.git(self.work, "add", "x.txt")
        for value in ("true", "0"):
            proc = self.git(self.work, "commit", "-q", "-m", "x", check=False, extra={"JUNIPER_ALLOW_COMMIT_ON_MAIN": value})
            self.assertNotEqual(proc.returncode, 0, f"{value}: {proc.stderr}")
            self.assertIn("refusing to commit on 'main'", proc.stderr)
        self.assertEqual(self.sha(self.work, "main"), self.head)
        self.assertEqual(self.git(self.work, "status", "--porcelain").stdout, "A  x.txt\n")

    def test_only_the_digit_one_bypasses_the_rebase_hook(self) -> None:
        """The rebase hook has its own copy of the comparison. ``1`` lets the replay through; ``true`` does not."""
        local = self.diverge()
        refused = self.git(self.work, "rebase", "origin/main", check=False, extra={"JUNIPER_ALLOW_COMMIT_ON_MAIN": "true"})
        self.assertNotEqual(refused.returncode, 0, refused.stderr)
        self.assertIn("refusing to rebase 'main': it holds 1 commit(s)", refused.stderr)
        self.assertEqual(self.sha(self.work, "main"), local)
        allowed = self.git(self.work, "rebase", "-q", "origin/main", check=False, extra={"JUNIPER_ALLOW_COMMIT_ON_MAIN": "1"})
        self.assertEqual(allowed.returncode, 0, allowed.stderr)
        self.assertNotIn("refusing to rebase", allowed.stderr)
        self.assertNotEqual(self.sha(self.work, "main"), local)


if __name__ == "__main__":
    unittest.main()
