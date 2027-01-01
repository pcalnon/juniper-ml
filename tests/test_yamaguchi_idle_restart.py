#!/usr/bin/env python3
"""``util/ad-hoc/yamaguchi_idle_restart.py``: Duplicati is restarted only when it is provably idle.

Project:     Juniper
Sub-Project: juniper-ml
Application: regression tests
Author:      Paul Calnon
License:     MIT License

A restart during a backup throws away up to a day of work, so each condition is broken alone, from a
state that does restart, and must stop the restart by itself. An answer that cannot be judged must
stop it too, with exit 1. No server and no systemctl is reached.
"""

from __future__ import annotations

import datetime as dt
import io
import os
import subprocess
import tempfile
import unittest
import unittest.mock as mock
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from tests.duplicati_api_stub import FIXTURE_MARKER, STUB_BASE, FakeDuplicati, load_ad_hoc, write_credential

ir = load_ad_hoc("yamaguchi_idle_restart")
api = ir.api

STARTED = 1_798_720_424
STATE = "/api/v1/serverstate"


def due_in(minutes: float) -> list:
    when = dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=minutes)
    # .NET writes seven fractional digits and a Z.
    return [{"Item1": "7", "Item2": when.strftime("%Y-%m-%dT%H:%M:%S.%f") + "0Z"}]


class IdleRestartTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        cred = write_credential(Path(tmp.name) / "web-credential", f"{api.CRED_KEY}={FIXTURE_MARKER}\n")
        self.fake = FakeDuplicati()
        self.active_state = "active"
        self.restarts = 0
        for patcher in (
            mock.patch.dict(os.environ, {api.CRED_FILE_ENV: str(cred)}),
            mock.patch("urllib.request.urlopen", self.fake.urlopen),
            mock.patch.object(api, "BASE", STUB_BASE),
            mock.patch.object(ir.subprocess, "run", self.systemctl),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)
        # Three jobs: only the middle one has finished anything since the start.
        self.fake.route("GET", "/api/v1/backups", 200, [{"Backup": {"ID": "2"}}, {"Backup": {"ID": "7"}}, {"Backup": {"ID": "9"}}])
        self.serve_log("2", STARTED - 500)
        self.serve_log("7", STARTED + 1)
        self.serve_log("9", STARTED - 500)
        self.serve_state()

    def systemctl(self, argv, **_kwargs):
        if argv[1] == "try-restart":
            self.assertEqual(argv, ["systemctl", "try-restart", "duplicati.service"])
            self.restarts += 1
            return subprocess.CompletedProcess(argv, 0)
        out = f"ActiveState={self.active_state}\nActiveEnterTimestamp=@{STARTED}\nMemoryCurrent=1073741824\nMemorySwapCurrent=[not set]\n"
        return subprocess.CompletedProcess(argv, 0, stdout=out)

    def serve_log(self, job: str, *timestamps: int) -> None:
        self.fake.route("GET", f"/api/v1/backup/{job}/log", 200, [{"ID": 1, "Timestamp": t} for t in timestamps])

    def serve_state(self, drop: str | None = None, **changes) -> None:
        state = {"ProgramState": "Running", "ActiveTask": None, "SchedulerQueueIds": [], "ProposedSchedule": due_in(61), **changes}
        state.pop(drop, None)
        self.fake.route("GET", STATE, 200, state)

    def log_requests(self) -> list:
        return [path for _method, path in self.fake.paths() if path.endswith("/log")]

    def run_main(self, *argv: str) -> tuple[int, str]:
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(out):
            code = ir.main(list(argv))
        self.assertNotIn(FIXTURE_MARKER, out.getvalue())
        return code, out.getvalue()

    def assert_not_restarted(self, code: int, reason: str) -> None:
        got, out = self.run_main()
        self.assertEqual((got, self.restarts), (code, 0), out)
        self.assertIn(reason, out)

    def test_restarts_once_when_idle_and_reads_the_state_last(self) -> None:
        code, out = self.run_main()
        self.assertEqual((code, self.restarts), (0, 1), out)
        self.assertEqual(self.fake.paths()[-1], ("GET", STATE))

    def test_restarts_when_no_run_is_scheduled(self) -> None:
        self.serve_state(ProposedSchedule=[])
        self.run_main()
        self.assertEqual(self.restarts, 1)

    def test_check_restarts_nothing(self) -> None:
        code, out = self.run_main("--check")
        self.assertEqual((code, self.restarts), (0, 0))
        self.assertIn("would restart", out)

    def test_each_state_that_is_not_idle_stops_the_restart(self) -> None:
        for reason, change in (
            ("a task is running", {"ActiveTask": {"Item1": 4, "Item2": "7"}}),
            ("a task is queued", {"SchedulerQueueIds": [{"Item1": 5, "Item2": "7"}]}),
            ("the server is Paused", {"ProgramState": "Paused"}),
            ("is due at", {"ProposedSchedule": due_in(59)}),
            ("is due at", {"ProposedSchedule": due_in(-5)}),
            ("is due at", {"ProposedSchedule": due_in(600) + due_in(5)}),
        ):
            with self.subTest(change=change):
                self.serve_state(**change)
                self.assert_not_restarted(0, reason)

    def test_a_running_backup_is_refused_without_touching_its_locked_database(self) -> None:
        # 2.4.0.0 answers a log request with this 400 while a backup runs.
        self.fake.route("GET", "/api/v1/backup/7/log", 400, {"HelpId": "DatabaseLocked"})
        self.serve_state(ActiveTask={"Item1": 4, "Item2": "7"})
        self.assert_not_restarted(0, "a task is running")
        self.assertEqual(self.log_requests(), [])

    def test_a_backup_that_starts_during_the_check_stops_the_restart(self) -> None:
        idle = {"ProgramState": "Running", "ActiveTask": None, "SchedulerQueueIds": [], "ProposedSchedule": []}
        busy = {**idle, "ActiveTask": {"Item1": 4, "Item2": "7"}}
        self.fake.route("GET", STATE, handler=lambda _query: (200, busy if self.log_requests() else idle))
        self.assert_not_restarted(0, "a task is running")
        self.assertNotEqual(self.log_requests(), [])

    def test_nothing_finished_since_the_start_stops_the_restart(self) -> None:
        self.serve_log("7", STARTED)
        self.assert_not_restarted(0, "no operation has finished")
        self.serve_log("7")
        self.assert_not_restarted(0, "no operation has finished")

    def test_a_stopped_service_is_left_stopped(self) -> None:
        self.active_state = "inactive"
        self.assert_not_restarted(0, "duplicati.service is inactive")
        self.assertEqual(self.fake.requests, [])

    def test_a_state_that_cannot_be_judged_stops_the_restart_and_fails(self) -> None:
        for key in ("ProgramState", "ActiveTask", "SchedulerQueueIds", "ProposedSchedule"):
            with self.subTest(missing=key):
                self.serve_state(drop=key)
                self.assert_not_restarted(1, key)
        for change in ({"SchedulerQueueIds": None}, {"ProposedSchedule": None}, {"ProposedSchedule": [{"Item1": "7", "Item2": "soon"}]}):
            with self.subTest(change=change):
                self.serve_state(**change)
                self.assert_not_restarted(1, "cannot judge")
        for path in (STATE, "/api/v1/backups", "/api/v1/backup/7/log"):
            with self.subTest(http_500=path):
                self.setUp()
                self.fake.route("GET", path, 500, {"Error": "stub"})
                self.assert_not_restarted(1, path)

    def test_a_refused_login_stops_the_restart_and_fails(self) -> None:
        self.fake.route("POST", "/api/v1/auth/login", 401, {"Error": "stub"})
        with self.assertRaises(SystemExit) as caught:
            self.run_main()
        self.assertNotIn(caught.exception.code, (0, None))
        self.assertEqual(self.restarts, 0)

    def test_a_server_too_busy_to_answer_is_not_restarted(self) -> None:
        with mock.patch("urllib.request.urlopen", side_effect=TimeoutError("timed out")):
            self.assert_not_restarted(0, "did not answer")


if __name__ == "__main__":
    unittest.main()
