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
        # The same matcher serves both trailers. Allow-Symbol-Loss does not waive a lost test, so the
        # test-file case names its symbols with Allow-Test-Loss and the helper-file case keeps Allow-Symbol-Loss.
        cases = (
            ("tests/test_x.py", "Allow-Test-Loss", "TestA", "TestB", "test_default", "test_keep"),
            ("util/h.py", "Allow-Symbol-Loss", "A", "B", "default", "keep"),
        )
        for path, trailer, cls_a, cls_b, shared, kept in cases:
            with self.subTest(path=path, trailer=trailer), TemporaryDirectory() as tmp:
                base = f"class {cls_a}:\n    def {shared}(self):\n        assert 1\n\n\nclass {cls_b}:\n    def {shared}(self):\n        assert 2\n\n    def {kept}(self):\n        assert 3\n"
                head = f"class {cls_a}:\n    pass\n\n\nclass {cls_b}:\n    pass\n"
                root = Path(tmp)
                _init_repo(root)
                _write(root, path, base)
                _commit(root, "base")
                _write(root, path, head)
                _commit(root, f"drop the methods\n\n{trailer}: {shared}, {cls_a}, {cls_b}.{kept}")
                rc, report, err = _run_json(root)
                self.assertEqual(rc, 1, msg=err)
                by = {finding["symbol"]: finding for finding in report["findings"]}
                self.assertEqual(by[f"method:{cls_a}.{shared}"]["severity"], "FAIL")
                self.assertEqual(by[f"method:{cls_b}.{shared}"]["severity"], "FAIL")
                self.assertEqual((by[f"method:{cls_b}.{kept}"]["verdict"], by[f"method:{cls_b}.{kept}"]["severity"]), ("WAIVED", "WAIVED"))
                self.assertFalse(report["stats"]["wildcard_rejected"])


if __name__ == "__main__":
    unittest.main()
