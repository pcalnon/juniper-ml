#!/usr/bin/env python3
"""Regression tests for the spelling sweep's ``verify``.

Project:     Juniper
Sub-Project: juniper-ml
Application: regression tests
Author:      Paul Calnon (authored via Cursor Agent)
License:     MIT License

``util/ad-hoc/2026-11-28_british_spelling_sweep.py`` ``verify`` proves a working-tree diff
against a base is mapped respellings only. The diff's pathspec is ``*.md``, ``*.markdown``
and ``*.txt``. A ``.tsv`` is outside it, so a changed ``statuses.tsv`` does not count, and a
clean checkout of a commit that already holds the respellings reports none (the diff against
``HEAD`` is empty). A paired change passes only when the letter-runs match except a British
word that became its mapped American form in the same case, every non-letter character
matches, and neither side gains or loses a letter-run. A ``--pinned`` path fails even when
its edit is such a respelling.

The classification hole checks never call ``verify``. These cases run it on one throwaway
repository. Stdlib only; needs git.
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import os
import subprocess
import tempfile
import unittest
import unittest.mock
from pathlib import Path
from types import ModuleType

from tests.redacted_env import RedactedEnv


def _repo_root() -> Path:
    for candidate in [Path(__file__).resolve(), *Path(__file__).resolve().parents]:
        if (candidate / ".github" / "workflows").is_dir():
            return candidate
    raise AssertionError("could not locate repo root (no .github/workflows/ in any ancestor)")


_TOOL = _repo_root() / "util" / "ad-hoc" / "2026-11-28_british_spelling_sweep.py"

_BASE_FILES = {
    "docs/note.md": "The colour is set.\n",
    "docs/count.md": "saw colour 1 time\n",
    "docs/also.markdown": "A normaliser ran.\n",
    "docs/pinned.md": "The colour stays.\n",
    "notes/plain.txt": "The behaviour holds.\n",
    "reports/e2e/run/statuses.tsv": "row_id\tstatus\tnotes\nr1\topen\tlabelled once\n",
}


def _load():
    spec = importlib.util.spec_from_file_location("british_spelling_sweep_verify_under_test", _TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class SpellingSweepVerifyTest(unittest.TestCase):
    """``verify`` on a throwaway checkout: pathspec, pairing, the base, and a pinned file."""

    tool: ModuleType
    tmp: tempfile.TemporaryDirectory[str]
    repo: Path
    dictionary: Path
    pinned: Path
    env: RedactedEnv
    base: str

    @classmethod
    def setUpClass(cls) -> None:
        cls.tool = _load()
        cls.tmp = tempfile.TemporaryDirectory(prefix="spelling-sweep-verify-")
        root = Path(cls.tmp.name).resolve()
        cls.repo = root / "repo"
        cls.dictionary = root / "dictionary.txt"
        cls.pinned = root / "pinned.tsv"
        cls.dictionary.write_text("colour->color\nbehaviour->behavior\nnormaliser->normalizer\nlabelled->labeled\n")
        cls.pinned.write_text("docs/pinned.md\trecords/SHA256SUMS\n")
        cls.env = RedactedEnv({key: value for key, value in os.environ.items() if not key.startswith("GIT_")})
        cls.env.update({"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CEILING_DIRECTORIES": str(root.parent), "GIT_TERMINAL_PROMPT": "0", "HOME": str(root), "LC_ALL": "C"})
        cls.repo.mkdir()
        cls._git("init", "-q", "-b", "main")
        cls._git("config", "user.name", "Test")
        cls._git("config", "user.email", "test@example.invalid")
        cls._git("config", "commit.gpgsign", "false")
        for name, text in _BASE_FILES.items():
            cls._write(name, text)
        cls._git("add", "-A")
        cls._git("commit", "-q", "-m", "british base")
        cls.base = cls._git("rev-parse", "HEAD").stdout.strip()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    @classmethod
    def _git(cls, *args: str) -> subprocess.CompletedProcess:
        proc = subprocess.run(["git", *args], cwd=cls.repo, env=cls.env, capture_output=True, text=True)
        if proc.returncode != 0:
            raise AssertionError(f"git {' '.join(args)} failed ({proc.returncode}): {proc.stderr}")
        return proc

    @classmethod
    def _write(cls, name: str, text: str) -> None:
        path = cls.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def setUp(self) -> None:
        self._git("reset", "-q", "--hard", self.base)

    def _verify(self, base: str, pinned: Path | None = None) -> tuple[int, str]:
        buf = io.StringIO()
        # verify runs git with the caller's environment: give it the suite's isolated one.
        with unittest.mock.patch.dict(os.environ, self.env, clear=True), contextlib.redirect_stdout(buf):
            rc = self.tool.verify(self.repo, self.dictionary, base, pinned)
        return rc, buf.getvalue()

    def test_head_hides_a_landed_respelling_and_the_pre_sweep_commit_explains_it(self) -> None:
        """Three mapped edits in ``.md``, ``.txt`` and ``.markdown`` are the whole diff.

        The ``.tsv`` edit is not a respelling. Against ``HEAD``, after the commit, the
        working tree matches and the report is empty. Against the pre-sweep commit the
        three respellings are explained and the ``.tsv`` is not mentioned. Widening the
        pathspec to ``*.tsv``, or dropping any of the three suffixes, changes that report.
        """
        self._write("docs/note.md", "The color is set.\n")
        self._write("notes/plain.txt", "The behavior holds.\n")
        self._write("docs/also.markdown", "A normalizer ran.\n")
        self._write("reports/e2e/run/statuses.tsv", "row_id\tstatus\tnotes\nr1\tclosed\tnot the same sentence\n")
        self._git("add", "-A")
        self._git("commit", "-q", "-m", "respell")
        rc, out = self._verify("HEAD")
        self.assertEqual(rc, 0, out)
        self.assertIn("mapped respellings in the diff: 0 (0 distinct pairs); unexplained changes: 0", out)
        rc, out = self._verify(self.base)
        self.assertEqual(rc, 0, out)
        self.assertIn("mapped respellings in the diff: 3 (3 distinct pairs); unexplained changes: 0", out)
        self.assertNotIn("statuses.tsv", out)
        self.assertNotIn("UNEXPLAINED", out)

    def test_wrong_case_a_changed_digit_and_a_deleted_word_are_unexplained(self) -> None:
        """Wrong case, a changed digit, and a deleted word each fail on their own.

        ``Color`` is not ``match_case`` of ``colour`` (the letter-runs and the other
        characters still match). ``1`` to ``2`` keeps the letter-runs mapped and changes a
        non-letter. Deleting ``behaviour`` leaves the other characters matched and the
        letter-runs short by one. An unchanged ``.markdown`` file is not in the report.
        """
        self._write("docs/note.md", "The Color is set.\n")
        self._write("docs/count.md", "saw color 2 time\n")
        self._write("notes/plain.txt", "The holds.\n")
        rc, out = self._verify(self.base)
        self.assertEqual(rc, 1, out)
        self.assertIn("unexplained changes: 3", out)
        for path in ("docs/note.md", "docs/count.md", "notes/plain.txt"):
            self.assertIn(f"UNEXPLAINED {path}:", out)
        self.assertNotIn("docs/also.markdown", out)

    def test_a_pinned_file_stays_unexplained_when_the_edit_is_a_mapped_respelling(self) -> None:
        """A mapped respelling still fails when ``--pinned`` names the file.

        The pairing itself accepts ``colour`` to ``color`` (one mapped pair). The pin adds
        the one unexplained row. Dropping the pin check leaves this edit explained.
        """
        self._write("docs/pinned.md", "The color stays.\n")
        rc, out = self._verify(self.base, self.pinned)
        self.assertEqual(rc, 1, out)
        self.assertIn("mapped respellings in the diff: 1 (1 distinct pairs); unexplained changes: 1", out)
        self.assertIn("UNEXPLAINED docs/pinned.md:", out)
        self.assertIn("a pinned file changed", out)
        self.assertIn("pinned files checked unchanged: 0 of 1", out)

    def test_a_clean_british_tree_reports_no_respellings(self) -> None:
        """British text that the diff did not touch is not a respelling and not a failure."""
        rc, out = self._verify(self.base)
        self.assertEqual(rc, 0, out)
        self.assertIn("mapped respellings in the diff: 0 (0 distinct pairs); unexplained changes: 0", out)
        self.assertNotIn("UNEXPLAINED", out)


if __name__ == "__main__":
    unittest.main()
