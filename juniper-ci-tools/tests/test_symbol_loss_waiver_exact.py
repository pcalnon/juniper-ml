"""Pin that Allow-Symbol-Loss is an exact name, not a prefix or a suffix.

``_waives`` accepts a trailer token only when it is the finding's full key
(``method:TestA.test_default``) or the kind-stripped qualified name
(``TestA.test_default``). ``test_symbol_loss_check.py`` covers those two hits,
a different class's method, and a lone ``*``.

A matcher that also accepts a suffix would let ``Allow-Symbol-Loss: test_default``
waive every method of that name. A matcher that also accepts a prefix would let
``TestA`` waive every method of that class. Either one turns the escape hatch
into a blanket waiver, and both leave the existing exact-match tests green.
"""

from __future__ import annotations

import io
import json
import subprocess
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

import juniper_ci_tools.symbol_loss_check as slc
from juniper_ci_tools.cli_symbol_loss_check import main as cli_main

_TIMEOUT = 30


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=True, timeout=_TIMEOUT)


def _init_repo(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    _git(root, "init", "-q", "-b", "main")
    _git(root, "config", "user.email", "tests@example.invalid")
    _git(root, "config", "user.name", "Test User")
    _git(root, "config", "commit.gpgsign", "false")


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _commit(root: Path, message: str) -> None:
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", message)


def _run_json(root: Path) -> tuple[int, dict, str]:
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        rc = cli_main(["--base", "HEAD~1", "--head", "HEAD", "--repo-root", str(root), "--json"])
    return rc, json.loads(out.getvalue()), err.getvalue()


class WaiverExactnessTest(unittest.TestCase):
    def test_a_suffix_or_a_prefix_does_not_match(self) -> None:
        key = "method:TestA.test_default"
        self.assertFalse(slc._waives(key, {"test_default"}))
        self.assertFalse(slc._waives(key, {"TestA"}))
        self.assertFalse(slc._waives("func:gone", {"func:go*"}))
        self.assertFalse(slc._waives("func:gone", {"go"}))
        self.assertTrue(slc._waives(key, {"TestA.test_default"}))

    def test_a_bare_method_or_class_name_in_the_trailer_waives_nothing(self) -> None:
        base = "class TestA:\n    def test_default(self):\n        assert 1\n\n\nclass TestB:\n    def test_default(self):\n        assert 2\n\n    def test_keep(self):\n        assert 3\n"
        head = "class TestA:\n    pass\n\n\nclass TestB:\n    pass\n"
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            _init_repo(root)
            _write(root, "tests/test_x.py", base)
            _commit(root, "base")
            _write(root, "tests/test_x.py", head)
            _commit(root, "drop the methods\n\nAllow-Symbol-Loss: test_default, TestA, TestB.test_keep")
            rc, report, err = _run_json(root)
            self.assertEqual(rc, 1, msg=err)
            by = {finding["symbol"]: finding for finding in report["findings"]}
            self.assertEqual(by["method:TestA.test_default"]["severity"], "FAIL")
            self.assertEqual(by["method:TestB.test_default"]["severity"], "FAIL")
            self.assertEqual((by["method:TestB.test_keep"]["verdict"], by["method:TestB.test_keep"]["severity"]), ("WAIVED", "WAIVED"))
            self.assertFalse(report["stats"]["wildcard_rejected"])


if __name__ == "__main__":
    unittest.main()
