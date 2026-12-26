"""The level table (LR-10 to LR-13, LR-15, LR-91) through the stdlib, as callers meet it."""

from __future__ import annotations

import importlib
import io
import logging
import subprocess
import sys

import pytest

from juniper_logging import levels


def _capture(threshold: int) -> tuple[logging.Logger, io.StringIO]:
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(logging.Formatter("%(levelname)s %(levelno)d %(message)s"))
    logger = logging.getLogger(f"juniper_logging.test.{threshold}.{id(stream)}")
    logger.handlers[:] = [handler]
    logger.propagate = False
    logger.setLevel(threshold)
    return logger, stream


def test_the_table_is_the_ruled_one() -> None:
    assert dict(levels.LEVELS) == {"TRACE": 1, "VERBOSE": 5, "DEBUG": 10, "INFO": 20, "STATUS": 22, "AUDIT": 25, "WARNING": 30, "ERROR": 40, "CRITICAL": 50, "FATAL": 60}


def test_importing_the_package_registers_every_name_in_a_fresh_interpreter() -> None:
    code = "import logging, juniper_logging; print(*(logging.getLevelName(n) for n in (1, 5, 22, 25, 50, 60)), logging.getLevelName('STATUS'), logging.getLevelName('FATAL'))"
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout.split()
    assert out == ["TRACE", "VERBOSE", "STATUS", "AUDIT", "CRITICAL", "FATAL", "22", "60"]


def test_fatal_is_60_and_critical_stays_50() -> None:
    logger, stream = _capture(levels.TRACE)
    logger.log(levels.FATAL, "f")
    logger.critical("c")
    assert stream.getvalue().splitlines() == ["FATAL 60 f", "CRITICAL 50 c"]
    assert logging.CRITICAL == 50  # the stdlib constant is untouched


def test_status_threshold_keeps_audit_and_drops_info() -> None:
    logger, stream = _capture(levels.STATUS)
    logger.info("i")
    logger.log(levels.STATUS, "s")
    logger.log(levels.AUDIT, "a")
    assert stream.getvalue().splitlines() == ["STATUS 22 s", "AUDIT 25 a"]


def test_audit_threshold_drops_status() -> None:
    logger, stream = _capture(levels.AUDIT)
    logger.log(levels.STATUS, "s")
    logger.log(levels.AUDIT, "a")
    assert stream.getvalue().splitlines() == ["AUDIT 25 a"]


def test_a_stdlib_threshold_set_by_name_uses_the_table() -> None:
    logger, _ = _capture(levels.INFO)
    logger.setLevel("VERBOSE")
    assert logger.getEffectiveLevel() == 5
    logger.setLevel("FATAL")
    assert logger.getEffectiveLevel() == 60


@pytest.mark.parametrize(("given", "expected"), [("status", 22), (" Verbose ", 5), ("FATAL", 60), (22, 22), (1, 1)])
def test_level_number_accepts_table_names_and_numbers(given: str | int, expected: int) -> None:
    assert levels.level_number(given) == expected


@pytest.mark.parametrize("given", ["WARN", "bogus", "", "22", 15, 0, True, None, 2.0])
def test_level_number_refuses_everything_else(given: object) -> None:
    with pytest.raises(ValueError):
        levels.level_number(given)  # type: ignore[arg-type]


def test_an_unknown_name_error_lists_the_table() -> None:
    with pytest.raises(ValueError, match=r"STATUS \(22\)"):
        levels.level_number("NOTICE")


def test_level_name_round_trips_and_refuses_off_table_numbers() -> None:
    assert [levels.level_name(n) for n in levels.LEVELS.values()] == list(levels.LEVELS)
    with pytest.raises(ValueError):
        levels.level_name(15)


@pytest.mark.parametrize(
    ("levelno", "otel", "syslog"),
    [
        (levels.TRACE, (1, "TRACE"), 7),
        (levels.VERBOSE, (6, "DEBUG2"), 7),
        (levels.DEBUG, (5, "DEBUG"), 7),
        (15, (5, "DEBUG"), 7),  # between DEBUG and INFO: maps as DEBUG, not up to INFO
        (levels.INFO, (9, "INFO"), 6),
        (levels.STATUS, (10, "INFO2"), 5),
        (levels.AUDIT, (11, "INFO3"), 5),
        (levels.WARNING, (13, "WARN"), 4),
        (levels.ERROR, (17, "ERROR"), 3),
        (levels.CRITICAL, (21, "FATAL"), 2),
        (levels.FATAL, (24, "FATAL4"), 2),
        (0, (1, "TRACE"), 7),
        (99, (24, "FATAL4"), 2),
    ],
)
def test_severity_maps(levelno: int, otel: tuple[int, str], syslog: int) -> None:
    assert levels.otel_severity(levelno) == otel
    assert levels.syslog_severity(levelno) == syslog


def test_the_package_re_exports_the_table() -> None:
    package = importlib.import_module("juniper_logging")
    assert package.STATUS == 22 and package.level_number is levels.level_number
