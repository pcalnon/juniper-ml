"""Pin that a lost test is not waived by Allow-Symbol-Loss, only by Allow-Test-Loss.

juniper-cascor#837 replaced a test with a differently named one and waived the loss
with an ``Allow-Symbol-Loss`` trailer on an empty commit. The owner ruled on 2026-12-26
that a test is never deleted or replaced under a waiver, and that the screen refuses one.

The boundary matters in both directions. A screen that refuses too little lets a lost
test through under the generic trailer. A screen that refuses too much (every symbol in
a test file, or every ``test*`` name anywhere) pushes helpers and fakes onto the
owner-approval trailer and trains authors to reach for it.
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
_TEST_FILE_BASE = "def make_fake():\n    return 1\n\n\nclass FakeServer:\n    def start(self):\n        return 1\n\n\nclass TestGate:\n    def helper(self):\n        return 1\n\n    def test_only_last_goes_remote(self):\n        assert 1\n\n    def test_stays(self):\n        assert 2\n\n\ndef test_module_level():\n    assert 3\n"
_TEST_FILE_HEAD = "class TestGate:\n    def test_stays(self):\n        assert 2\n\n    def test_a_differently_named_replacement(self):\n        assert 1\n"
_LOST_TESTS = ("method:TestGate.test_only_last_goes_remote", "func:test_module_level")
_LOST_HELPERS = ("func:make_fake", "class:FakeServer", "method:FakeServer.start", "method:TestGate.helper")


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
    _git(root, "commit", "-q", "--allow-empty", "-m", message)


def _run(root: Path, *extra: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        rc = cli_main(["--base", "HEAD~1", "--head", "HEAD", "--repo-root", str(root), *extra])
    return rc, out.getvalue(), err.getvalue()


def _screen(path: str, base: str, head: str | None, message: str, *extra: str) -> tuple[int, dict, dict]:
    """Commit ``base`` then ``head`` (``None`` deletes the file) under ``message``; return (rc, findings by symbol, stats)."""
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        _init_repo(root)
        _write(root, path, base)
        _write(root, "util/anchor.py", "def anchor():\n    return 1\n")
        _commit(root, "base")
        if head is None:
            (root / path).unlink()
        else:
            _write(root, path, head)
        _commit(root, message)
        rc, out, err = _run(root, "--json", *extra)
        report = json.loads(out)
        return rc, {finding["symbol"]: finding for finding in report["findings"]}, report["stats"]


class TestSymbolPredicateTest(unittest.TestCase):
    def test_which_symbols_count_as_tests(self) -> None:
        tests = (
            ("tests/test_x.py", "func:test_a"),
            ("tests/test_x.py", "method:TestA.test_a"),
            ("tests/test_x.py", "class:TestA"),
            ("tests/test_x.py", "class:GateTests"),
            ("tests/test_x.py", "class:GateTestCase"),
            ("src/tests/unit/api/test_x.py", "method:TestA.test_a"),
            ("src/pkg/test_x.py", "func:test_a"),
            ("src/pkg/x_test.py", "func:test_a"),
            ("tests/helpers.py", "func:test_a"),
        )
        not_tests = (
            ("tests/test_x.py", "func:make_fake"),
            ("tests/test_x.py", "method:TestA.setUp"),
            ("tests/test_x.py", "method:TestA.helper"),
            ("tests/test_x.py", "class:FakeServer"),
            ("tests/test_x.py", "class:Contest"),
            ("tests/test_x.py", "const:TEST_TIMEOUT"),
            ("tests/test_x.py", "import:test_support"),
            ("util/h.py", "func:test_connection"),
            ("src/pkg/testing_utils.py", "func:test_connection"),
            ("src/latest/mod.py", "class:TestA"),
            ("tests/run_tests.bash", "func:test_a"),
        )
        for path, key in tests:
            self.assertTrue(slc.is_test_symbol(path, key), msg=f"{path} :: {key}")
        for path, key in not_tests:
            self.assertFalse(slc.is_test_symbol(path, key), msg=f"{path} :: {key}")


class LostTestWaiverTest(unittest.TestCase):
    def test_allow_symbol_loss_does_not_waive_a_replaced_test(self) -> None:
        """The #837 shape: a test deleted, a differently named one added, the generic trailer written."""
        names = ", ".join(key.split(":", 1)[1] for key in _LOST_TESTS + _LOST_HELPERS)
        rc, by, stats = _screen("tests/test_gate.py", _TEST_FILE_BASE, _TEST_FILE_HEAD, f"replace the gate test\n\nAllow-Symbol-Loss: {names}")
        self.assertEqual(rc, 1)
        for key in _LOST_TESTS:
            self.assertEqual((by[key]["verdict"], by[key]["severity"]), ("LOST", "FAIL"), msg=key)
            self.assertIn("waiver_refused", by[key]["detail"], msg=key)
        for key in _LOST_HELPERS:
            self.assertEqual((by[key]["verdict"], by[key]["severity"]), ("WAIVED", "WAIVED"), msg=key)
        self.assertEqual(stats["fail_count"], 2)
        self.assertEqual(stats["test_waivers_refused"], sorted(f"tests/test_gate.py :: {key}" for key in _LOST_TESTS))
        self.assertEqual(stats["lost_tests"], stats["test_waivers_refused"])
        self.assertNotIn("method:TestGate.test_stays", by)

    def test_allow_test_loss_waives_the_lost_tests_and_nothing_else(self) -> None:
        names = ", ".join(key.split(":", 1)[1] for key in _LOST_TESTS + _LOST_HELPERS)
        rc, by, stats = _screen("tests/test_gate.py", _TEST_FILE_BASE, _TEST_FILE_HEAD, f"remove the gate test\n\nAllow-Test-Loss: {names}")
        self.assertEqual(rc, 1)
        for key in _LOST_TESTS:
            self.assertEqual((by[key]["verdict"], by[key]["severity"]), ("WAIVED", "WAIVED"), msg=key)
            self.assertEqual(by[key]["detail"]["waived_by"], "Allow-Test-Loss trailer")
        for key in _LOST_HELPERS:
            self.assertEqual((by[key]["verdict"], by[key]["severity"]), ("LOST", "FAIL"), msg=key)
        self.assertEqual(stats["lost_tests"], [])
        self.assertEqual(stats["test_waivers_refused"], [])

    def test_both_trailers_together_clear_a_mixed_removal(self) -> None:
        tests = ", ".join(key.split(":", 1)[1] for key in _LOST_TESTS)
        helpers = ", ".join(key.split(":", 1)[1] for key in _LOST_HELPERS)
        rc, by, stats = _screen("tests/test_gate.py", _TEST_FILE_BASE, _TEST_FILE_HEAD, f"remove\n\nAllow-Test-Loss: {tests}\nAllow-Symbol-Loss: {helpers}")
        self.assertEqual(rc, 0)
        self.assertEqual(stats["fail_count"], 0)
        self.assertEqual({finding["severity"] for finding in by.values()}, {"WAIVED"})

    def test_an_unwaived_lost_test_is_reported_as_one(self) -> None:
        rc, by, stats = _screen("tests/test_gate.py", _TEST_FILE_BASE, _TEST_FILE_HEAD, "replace the gate test")
        self.assertEqual(rc, 1)
        self.assertEqual(stats["lost_tests"], sorted(f"tests/test_gate.py :: {key}" for key in _LOST_TESTS))
        self.assertEqual(stats["test_waivers_refused"], [])
        self.assertNotIn("waiver_refused", by[_LOST_TESTS[0]]["detail"])

    def test_a_deleted_test_file_needs_allow_test_loss_for_each_test(self) -> None:
        base = "class TestGone:\n    def test_a(self):\n        assert 1\n\n    def test_b(self):\n        assert 2\n"
        rc, by, stats = _screen("tests/test_gone.py", base, None, "delete the file\n\nAllow-Symbol-Loss: TestGone, TestGone.test_a, TestGone.test_b")
        self.assertEqual(rc, 1)
        self.assertEqual(stats["fail_count"], 3)
        rc, by, stats = _screen("tests/test_gone.py", base, None, "delete the file\n\nAllow-Test-Loss: TestGone, TestGone.test_a\nAllow-Test-Loss: method:TestGone.test_b")
        self.assertEqual(rc, 0)
        self.assertEqual(sorted(by), ["class:TestGone", "method:TestGone.test_a", "method:TestGone.test_b"])

    def test_a_test_named_function_outside_a_test_file_keeps_the_generic_trailer(self) -> None:
        base = "def test_connection():\n    return 1\n\n\ndef keep():\n    return 2\n"
        head = "def keep():\n    return 2\n"
        rc, by, stats = _screen("util/h.py", base, head, "drop\n\nAllow-Symbol-Loss: test_connection")
        self.assertEqual(rc, 0)
        self.assertEqual(by["func:test_connection"]["severity"], "WAIVED")
        rc, by, stats = _screen("util/h.py", base, head, "drop\n\nAllow-Test-Loss: test_connection")
        self.assertEqual(rc, 1)
        self.assertEqual(by["func:test_connection"]["severity"], "FAIL")

    def test_a_weakened_test_keeps_the_generic_trailer(self) -> None:
        """Only LOST is refused. A test shrunk in place is WEAKENED, and its hatch does not move."""
        base = "class TestA:\n    def test_big(self):\n        a = 1\n        b = 2\n        c = 3\n        d = 4\n        e = 5\n        assert a + b + c + d + e\n"
        head = "class TestA:\n    def test_big(self):\n        assert 15\n"
        rc, by, stats = _screen("tests/test_a.py", base, head, "shrink")
        self.assertEqual((rc, by["method:TestA.test_big"]["verdict"]), (1, "WEAKENED"))
        self.assertEqual(stats["lost_tests"], [])
        rc, by, stats = _screen("tests/test_a.py", base, head, "shrink\n\nAllow-Symbol-Loss: TestA.test_big, TestA")
        self.assertEqual(rc, 0)
        rc, by, stats = _screen("tests/test_a.py", base, head, "shrink\n\nAllow-Test-Loss: TestA.test_big, TestA")
        self.assertEqual(rc, 1)

    def test_a_renamed_test_keeps_the_generic_trailer(self) -> None:
        """Same body, new test name, same file: nothing the test checked is gone."""
        base = "class TestA:\n    def test_old_name(self):\n        a = 1\n        b = 2\n        assert a + b == 3\n"
        head = "class TestA:\n    def test_new_name(self):\n        a = 1\n        b = 2\n        assert a + b == 3\n"
        rc, by, stats = _screen("tests/test_a.py", base, head, "rename")
        self.assertEqual((rc, by["method:TestA.test_old_name"]["verdict"]), (1, "LOST"))
        self.assertEqual(by["method:TestA.test_old_name"]["detail"]["renamed_to"], ["method:TestA.test_new_name"])
        self.assertEqual(stats["lost_tests"], [])
        rc, by, stats = _screen("tests/test_a.py", base, head, "rename\n\nAllow-Symbol-Loss: TestA.test_old_name")
        self.assertEqual(rc, 0)
        self.assertEqual(stats["test_waivers_refused"], [])

    def test_a_rename_that_changes_the_body_or_stops_the_test_running_is_a_lost_test(self) -> None:
        base = "class TestA:\n    def test_old_name(self):\n        a = 1\n        b = 2\n        assert a + b == 3\n"
        heads = {
            "body changed": "class TestA:\n    def test_new_name(self):\n        a = 1\n        b = 2\n        assert a + b >= 0\n",
            "no longer collected": "class TestA:\n    def disabled_old_name(self):\n        a = 1\n        b = 2\n        assert a + b == 3\n",
            "moved onto a name that already existed": "class TestA:\n    pass\n",
        }
        for label, head in heads.items():
            with self.subTest(label):
                rc, by, stats = _screen("tests/test_a.py", base, head, "rename\n\nAllow-Symbol-Loss: TestA.test_old_name")
                self.assertEqual(rc, 1)
                self.assertNotIn("renamed_to", by["method:TestA.test_old_name"]["detail"])
                self.assertEqual(stats["test_waivers_refused"], ["tests/test_a.py :: method:TestA.test_old_name"])

    def test_a_test_loss_wildcard_is_rejected(self) -> None:
        rc, by, stats = _screen("tests/test_gate.py", _TEST_FILE_BASE, _TEST_FILE_HEAD, "remove\n\nAllow-Test-Loss: *")
        self.assertEqual(rc, 1)
        self.assertTrue(stats["wildcard_rejected"])
        self.assertEqual(by[_LOST_TESTS[0]]["severity"], "FAIL")

    def test_advisory_mode_does_not_let_a_lost_test_through(self) -> None:
        """A consumer workflow passes ``--advisory`` when the PR carries the ``allow-symbol-loss`` label."""
        rc, by, stats = _screen("tests/test_gate.py", _TEST_FILE_BASE, _TEST_FILE_HEAD, "replace the gate test", "--advisory")
        self.assertEqual(rc, 1)
        self.assertEqual(stats["lost_tests"], sorted(f"tests/test_gate.py :: {key}" for key in _LOST_TESTS))

    def test_advisory_mode_still_downgrades_when_no_lost_test_remains(self) -> None:
        """The other direction: a lost helper in a test file, and lost tests the owner's trailer waived, stay advisory."""
        rc, by, stats = _screen("tests/test_gate.py", "def make_fake():\n    return 1\n\n\ndef test_a():\n    assert 1\n", "def test_a():\n    assert 1\n", "drop a helper", "--advisory")
        self.assertEqual(by["func:make_fake"]["severity"], "FAIL")
        self.assertEqual(rc, 0)
        rc, by, stats = _screen("tests/test_gate.py", _TEST_FILE_BASE, _TEST_FILE_HEAD, f"remove\n\nAllow-Test-Loss: {', '.join(key.split(':', 1)[1] for key in _LOST_TESTS)}", "--advisory")
        self.assertEqual(stats["lost_tests"], [])
        self.assertEqual(stats["fail_count"], len(_LOST_HELPERS))
        self.assertEqual(rc, 0)

    def test_the_scope_glob_layout_is_covered(self) -> None:
        """cascor screens ``src/**/*.py``, with its tests under ``src/tests/``."""
        base = "class TestA:\n    def test_a(self):\n        assert 1\n\n    def test_b(self):\n        assert 2\n"
        head = "class TestA:\n    def test_b(self):\n        assert 2\n"
        rc, by, stats = _screen("src/tests/unit/test_a.py", base, head, "drop\n\nAllow-Symbol-Loss: TestA.test_a", "--scope", "src/**/*.py")
        self.assertEqual(rc, 1)
        self.assertEqual(stats["test_waivers_refused"], ["src/tests/unit/test_a.py :: method:TestA.test_a"])


class LostTestHumanOutputTest(unittest.TestCase):
    def test_the_human_report_names_the_refusal_and_the_way_out(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            _init_repo(root)
            _write(root, "tests/test_gate.py", _TEST_FILE_BASE)
            _commit(root, "base")
            _write(root, "tests/test_gate.py", _TEST_FILE_HEAD)
            _commit(root, "replace\n\nAllow-Symbol-Loss: TestGate.test_only_last_goes_remote")
            rc, out, err = _run(root)
            self.assertEqual(rc, 1, msg=err)
            self.assertIn("REFUSED: Allow-Symbol-Loss does not waive a lost test: tests/test_gate.py :: method:TestGate.test_only_last_goes_remote", out)
            self.assertIn("Lost tests among them: 2.", out)
            self.assertIn("Allow-Test-Loss: <qualified.symbol>", out)
            rc, out, err = _run(root, "--advisory")
            self.assertEqual(rc, 1, msg=err)
            self.assertIn("NOT DOWNGRADED (--advisory): 2 lost test(s) remain", out)
            self.assertNotIn("downgraded to WARN-only", out)
            _commit(root, "approve\n\nAllow-Test-Loss: TestGate.test_only_last_goes_remote, test_module_level\nAllow-Symbol-Loss: make_fake, FakeServer, FakeServer.start, TestGate.helper")
            out_io, err_io = io.StringIO(), io.StringIO()
            with redirect_stdout(out_io), redirect_stderr(err_io):
                rc = cli_main(["--base", "HEAD~2", "--head", "HEAD", "--repo-root", str(root)])
            self.assertEqual(rc, 0, msg=out_io.getvalue())
            self.assertIn("waived (Allow-Test-Loss; needs the owner's approval, quoted in the PR body): TestGate.test_only_last_goes_remote, test_module_level", out_io.getvalue())
            self.assertNotIn("Lost tests among them", out_io.getvalue())


if __name__ == "__main__":
    unittest.main()
