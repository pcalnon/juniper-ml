#!/usr/bin/env python3
"""
Project:     Juniper
Sub-Project: juniper-ml
Application: tests
Author:      Paul Calnon (authored via Amp)
Version:     0.1.0
License:     MIT License

Every juniper-ml script that reads the timestamp in juniper-cascor's log records reads all three of its shapes.

Logging plan PR 2.4 (``notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`` §1 decision D2, §2 row
2.4) must merge before cascor's PR 2.5 changes the record timestamp, so no parser on ``main`` ever skips a line cascor's
``main`` writes. The shapes:

  * ``(2026-09-01 05:35:59)``       old Path A: local time, whole seconds
  * ``(2026-09-01 05:35:56,045)``   old Paths B/C: local time, comma milliseconds
  * ``(2026-09-01T10:35:59.045Z)``  new (PR 2.5): UTC, dot milliseconds

One test per parser. Each feeds a line of every shape and checks the VALUE the script extracts (a datetime, epoch
seconds or an envelope shape), not only that a regex matches: a pattern that matches but captures the wrong span, or a
parse that drops the milliseconds or the zone, fails here. ``util/ad-hoc`` is outside every pre-commit Python hook, so
this suite is the only check on these readers. The census that finds them is
``util/ad-hoc/2026-09-22_p04_log_marker_census.py`` (its ENVELOPE_TIMESTAMP rows), plus the two scripts it excludes by
rule (the shape survey and the excerpt cutter).
"""

from __future__ import annotations

import importlib.util
import os
import re
import sys
import time
import unittest
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
AD_HOC = REPO_ROOT / "util" / "ad-hoc"

OLD_A = "(2026-09-01 05:35:59)"
OLD_BC = "(2026-09-01 05:35:56,045)"
NEW = "(2026-09-01T10:35:59.045Z)"


def _load(filename: str):
    name = "ts_reader_" + re.sub(r"\W", "_", filename.removesuffix(".py"))
    spec = importlib.util.spec_from_file_location(name, AD_HOC / filename)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _record(stamp: str, message: str = "Training completed.", func: str = "fit:1936", sentinel: str = "") -> str:
    return f"{sentinel}[cascade_correlation.py: {func}] {stamp} [INFO] {message}"


class _FixedZone:
    """Run a block with the process in America/Chicago (CDT, UTC-5, on 2026-09-01), so 05:35 local is 10:35Z."""

    def __enter__(self):
        self.saved = os.environ.get("TZ")
        os.environ["TZ"] = "America/Chicago"
        time.tzset()

    def __exit__(self, *exc):
        if self.saved is None:
            os.environ.pop("TZ", None)
        else:
            os.environ["TZ"] = self.saved
        time.tzset()


class TestH2hCollect(unittest.TestCase):
    def test_fit_start_reads_every_shape(self):
        mod = _load("2026-08-16_h2h_collect.py")
        want = {OLD_A: datetime(2026, 9, 1, 5, 35, 59), OLD_BC: datetime(2026, 9, 1, 5, 35, 56, 45000), NEW: datetime(2026, 9, 1, 10, 35, 59, 45000)}
        for stamp, expected in want.items():
            with self.subTest(stamp=stamp):
                line = _record(stamp, "Starting main training loop with max_epochs: 10, max_iterations: 5, early stopping: True", func="fit:1918")
                m = mod.RE_FIT_START.search(line)
                self.assertIsNotNone(m)
                self.assertEqual(mod._dt(m.group(1)), expected)
                self.assertEqual(m.groups()[1:], ("10", "5", "True"))
                end = mod.RE_FIT_END.search(_record(stamp))
                self.assertEqual(mod._dt(end.group(1)), expected)


class TestH2hPhaseSplit(unittest.TestCase):
    def test_events_read_every_shape(self):
        mod = _load("2026-08-16_h2h_phase_split.py")
        want = {OLD_A: datetime(2026, 9, 1, 5, 35, 59), OLD_BC: datetime(2026, 9, 1, 5, 35, 56, 45000), NEW: datetime(2026, 9, 1, 10, 35, 59, 45000)}
        for stamp, expected in want.items():
            with self.subTest(stamp=stamp):
                m = mod.TS.search(_record(stamp, "fit: Training completed."))
                self.assertIsNotNone(m)
                self.assertEqual(mod._dt(m.group(1)), expected)


class TestDeterminismNrun(unittest.TestCase):
    def test_timing_skeleton_reads_every_shape(self):
        mod = _load("2026-08-20_determinism_nrun.py")
        want = {OLD_A: datetime(2026, 9, 1, 5, 35, 59), OLD_BC: datetime(2026, 9, 1, 5, 35, 56, 45000), NEW: datetime(2026, 9, 1, 10, 35, 59, 45000)}
        for stamp, expected in want.items():
            with self.subTest(stamp=stamp):
                m = mod.TS.search(_record(stamp))
                self.assertIsNotNone(m)
                self.assertEqual(mod._dt(m.group(1)), expected)


class TestG4OverheadDecomposition(unittest.TestCase):
    def test_reads_every_shape_at_second_resolution(self):
        mod = _load("2026-08-25_g4_overhead_decomposition.py")
        want = {OLD_A: datetime(2026, 9, 1, 5, 35, 59), OLD_BC: datetime(2026, 9, 1, 5, 35, 56), NEW: datetime(2026, 9, 1, 10, 35, 59)}
        for stamp, expected in want.items():
            with self.subTest(stamp=stamp):
                m = mod.TS.search(_record(stamp, "fit: Training completed."))
                self.assertIsNotNone(m)
                self.assertEqual(mod._dt(m), expected)


class TestT6StopEvidenceScan(unittest.TestCase):
    def test_epoch_seconds_for_every_shape(self):
        mod = _load("2026-08-26_t6_stop_evidence_scan.py")
        utc = datetime(2026, 9, 1, 10, 35, 59, 45000, tzinfo=timezone.utc).timestamp()
        with _FixedZone():
            got = {stamp: mod._ts(mod.PARENT_TS.search(_record(stamp, sentinel=s))) for stamp, s in ((OLD_A, "+"), (OLD_BC, ""), (NEW, ""))}
        self.assertAlmostEqual(got[NEW], utc, places=3)
        self.assertAlmostEqual(got[OLD_A], utc - 0.045, places=3)  # 05:35:59 CDT is 10:35:59Z
        self.assertAlmostEqual(got[OLD_BC], utc - 3.0, places=3)


class TestStopDuringTrainingReproHeredoc(unittest.TestCase):
    def test_epoch_seconds_for_every_shape(self):
        text = (AD_HOC / "2026-08-25_cascor_stop_during_training_repro.bash").read_text(encoding="utf-8")
        block = re.search(r"^TS = re\.compile\(.*\)\ndef parse_ts\(m\):\n    return .*$", text, re.MULTILINE)
        self.assertIsNotNone(block, "the report heredoc's TS / parse_ts block moved; update this extraction")
        ns: dict = {"re": re, "datetime": datetime}
        exec(block.group(0), ns)  # noqa: S102  # nosec B102 -- the repo's own heredoc, extracted so it can be tested
        utc = datetime(2026, 9, 1, 10, 35, 59, 45000, tzinfo=timezone.utc).timestamp()
        with _FixedZone():
            got = {stamp: (ns["TS"].search(_record(stamp)).group(0), ns["parse_ts"](ns["TS"].search(_record(stamp)))) for stamp in (OLD_A, OLD_BC, NEW)}
        for stamp in (OLD_A, OLD_BC, NEW):
            self.assertEqual(got[stamp][0], stamp)
        self.assertAlmostEqual(got[NEW][1], utc, places=3)
        self.assertAlmostEqual(got[OLD_A][1], utc - 0.045, places=3)
        self.assertAlmostEqual(got[OLD_BC][1], utc - 3.0, places=3)


class TestLogShapeSurvey(unittest.TestCase):
    def test_classifies_every_shape(self):
        mod = _load("2026-09-22_p04_log_shape_survey.py")
        cases = [
            (_record(OLD_A, sentinel="+"), "A_FILE", OLD_A),
            (_record(OLD_BC), "STD_FILE_MS", OLD_BC),
            (_record(NEW, sentinel="+"), "A_FILE_UTC", NEW),
            (_record(NEW), "STD_FILE_UTC", NEW),
            (f"+[cascade_correlation.py: 1936] {NEW} [INFO] Training completed.", "A_CONSOLE_UTC", NEW),
        ]
        for line, shape, stamp in cases:
            with self.subTest(line=line):
                got, m = mod.classify(line)
                self.assertEqual(got, shape)
                self.assertEqual(f"({m.group('ts')})", stamp)
                self.assertEqual(m.group("msg"), "Training completed.")


class TestReferenceCaptureExcerpt(unittest.TestCase):
    def test_shape_of_every_shape(self):
        mod = _load("2026-09-22_p04_reference_capture_excerpt.py")
        cases = [
            (_record(OLD_A, sentinel="+"), "A_FILE"),
            (_record(OLD_A), "STD_FILE_S"),
            (_record(OLD_BC), "STD_FILE_MS"),
            (_record(NEW, sentinel="+"), "A_FILE_UTC"),
            (_record(NEW), "STD_FILE_UTC"),
            (f"+[cascade_correlation.py: 1936] {NEW} [INFO] Training completed.", "A_CONSOLE_UTC"),
        ]
        for line, shape in cases:
            with self.subTest(line=line):
                self.assertEqual(mod.shape_of(line), shape)


if __name__ == "__main__":
    unittest.main()
