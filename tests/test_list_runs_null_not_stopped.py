"""A JSON ``null`` ``not_stopped`` is an empty teardown record, so the run is ``down``.

``classify`` reads the field with ``.get("not_stopped") or []``. ``null`` is
therefore the same as a missing or empty value: ``down``, and ``--prune --yes``
deletes the directory even when a recorded pid is still alive.

``.get("not_stopped", [])`` does not collapse ``null``. The key is present, so
the default is unused, ``None`` falls through to the pidfiles, and a live
recorded pid classifies the run ``up?``. Prune then prints
``SKIP (live recorded pid)`` and leaves the directory. The missing-key suite
and the empty-list suite both still pass, because neither stores ``null``.

Hermetic ``RUN_ROOT`` only. The live-pid arm spawns ``sleep``, the same way
``tests/test_list_runs_classify_guards.py`` does. No launcher, no services.
"""

from __future__ import annotations

import importlib.util
import io
import json
import subprocess
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MODULE_PATH = REPO_ROOT / "util" / "experiments" / "list_runs.py"

spec = importlib.util.spec_from_file_location("list_runs_null_not_stopped", MODULE_PATH)
list_runs = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(list_runs)


def _mk_run(root: Path, run_id: str) -> Path:
    run = root / run_id
    (run / "logs").mkdir(parents=True)
    (run / "ports.json").write_text(json.dumps({"run_id": run_id, "experiment": "exp", "data": 8110}))
    return run


def _write_teardown(run: Path, not_stopped: object) -> None:
    (run / "teardown.json").write_text(
        json.dumps(
            {
                "run_id": run.name,
                "services_stopped": ["juniper-data"],
                "not_stopped": not_stopped,
                "ports_released": [8110],
            }
        )
    )


def _proc_cmdline(pid: int) -> str:
    return Path(f"/proc/{pid}/cmdline").read_bytes().decode().replace("\0", " ")


class _LiveProc:
    """Own a short-lived sleep so a pidfile can record a real /proc entry."""

    def __enter__(self) -> "_LiveProc":
        self.proc = subprocess.Popen(["sleep", "60"])
        time.sleep(0.1)
        return self

    def __exit__(self, *exc: object) -> None:
        self.proc.kill()
        self.proc.wait()

    @property
    def pid(self) -> int:
        return self.proc.pid

    @property
    def cmdline(self) -> str:
        return _proc_cmdline(self.pid)


def _record_pid(run: Path, proc: _LiveProc) -> None:
    (run / "svc.pid").write_text(f"{proc.pid}\n")
    (run / "svc.cmdline").write_text(proc.cmdline)


class NullNotStoppedTest(unittest.TestCase):
    def test_a_null_not_stopped_is_down_with_or_without_a_live_pid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, _LiveProc() as proc:
            root = Path(tmp)
            live = _mk_run(root, "20260801T000000Z-aaaa")
            _write_teardown(live, None)
            self.assertIn('"not_stopped": null', (live / "teardown.json").read_text())
            _record_pid(live, proc)
            self.assertEqual(list_runs.classify(live), "down")

            quiet = _mk_run(root, "20260801T000001Z-bbbb")
            _write_teardown(quiet, None)
            self.assertEqual(list_runs.classify(quiet), "down")

    def test_state_down_includes_a_null_record_and_the_survivor_filter_does_not(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            null_run = _mk_run(root, "20200101T000000Z-aaaa")
            _write_teardown(null_run, None)
            _mk_run(root, "20200101T000001Z-bbbb")
            survivor = _mk_run(root, "20200101T000002Z-cccc")
            _write_teardown(survivor, ["juniper-data"])

            def listed(state: str) -> list[str]:
                buf = io.StringIO()
                with redirect_stdout(buf):
                    rc = list_runs.main(["--run-root", str(root), "--json", "--state", state])
                self.assertEqual(rc, 0)
                return [row["run_id"] for row in json.loads(buf.getvalue())["runs"]]

            self.assertEqual(listed("down"), [null_run.name])
            self.assertEqual(listed("stale"), ["20200101T000001Z-bbbb"])
            self.assertEqual(listed("not_stopped"), [survivor.name])

    def test_prune_deletes_a_null_record_even_when_its_pid_is_live(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, _LiveProc() as proc:
            root = Path(tmp)
            null_run = _mk_run(root, "20200101T000000Z-aaaa")
            _write_teardown(null_run, None)
            _record_pid(null_run, proc)
            live = _mk_run(root, "20200101T000001Z-bbbb")
            _record_pid(live, proc)

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = list_runs.main(["--run-root", str(root), "--prune", "--older-than", "1", "--yes"])
            out = buf.getvalue()
            self.assertEqual(rc, 0)
            self.assertFalse(null_run.exists(), out)
            self.assertTrue(live.is_dir(), out)
            self.assertIn(f"PRUNED: {null_run.name} [down]", out)
            self.assertNotIn(f"SKIP (live recorded pid): {null_run.name}", out)
            self.assertIn(f"SKIP (live recorded pid): {live.name}", out)


if __name__ == "__main__":
    unittest.main()
