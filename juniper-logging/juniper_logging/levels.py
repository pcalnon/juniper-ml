"""The Juniper level table: one set of names and numbers for every Juniper logger.

Requirements LR-10 to LR-13, LR-15 and LR-91 in juniper-ml's
``notes/JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md``.

=========  ======  ==========================================================
Name       Number  Note
=========  ======  ==========================================================
TRACE      1
VERBOSE    5
DEBUG      10      stdlib
INFO       20      stdlib
STATUS     22      below AUDIT, so a STATUS threshold keeps audit records (C6)
AUDIT      25      the one definition juniper-service-core and cascor share
WARNING    30      stdlib
ERROR      40      stdlib
CRITICAL   50      stdlib
FATAL      60      not stdlib's ``logging.FATAL``, which is CRITICAL (50)
=========  ======  ==========================================================

Importing this module registers every custom name with ``logging.addLevelName``,
so stdlib handlers, thresholds and ``logging.getLevelName`` know them. Because
``addLevelName(60, "FATAL")`` also rebinds the name, ``logger.setLevel("FATAL")``
means 60 once this module is imported. The constant ``logging.FATAL`` stays 50.

The severity maps are for consumers that know only standard severities (LR-14):
OpenTelemetry's ``SeverityNumber`` and syslog's RFC 5424 severities. A number
between two table entries maps as the nearest table level below it.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping
from types import MappingProxyType

__all__ = [
    "AUDIT",
    "CRITICAL",
    "DEBUG",
    "ERROR",
    "FATAL",
    "INFO",
    "LEVELS",
    "STATUS",
    "TRACE",
    "VERBOSE",
    "WARNING",
    "level_name",
    "level_number",
    "otel_severity",
    "register_levels",
    "syslog_severity",
]

TRACE = 1
VERBOSE = 5
DEBUG = logging.DEBUG
INFO = logging.INFO
STATUS = 22
AUDIT = 25
WARNING = logging.WARNING
ERROR = logging.ERROR
CRITICAL = logging.CRITICAL
FATAL = 60

LEVELS: Mapping[str, int] = MappingProxyType(
    {
        "TRACE": TRACE,
        "VERBOSE": VERBOSE,
        "DEBUG": DEBUG,
        "INFO": INFO,
        "STATUS": STATUS,
        "AUDIT": AUDIT,
        "WARNING": WARNING,
        "ERROR": ERROR,
        "CRITICAL": CRITICAL,
        "FATAL": FATAL,
    }
)
_NAMES = {number: name for name, number in LEVELS.items()}

# OpenTelemetry SeverityNumber and its short name. STATUS is INFO2 and VERBOSE DEBUG2 (LR-14). CRITICAL is FATAL, as
# OpenTelemetry's Python logging bridge maps it; FATAL takes FATAL4 so the two stay apart. AUDIT takes INFO3.
_OTEL = {
    TRACE: (1, "TRACE"),
    VERBOSE: (6, "DEBUG2"),
    DEBUG: (5, "DEBUG"),
    INFO: (9, "INFO"),
    STATUS: (10, "INFO2"),
    AUDIT: (11, "INFO3"),
    WARNING: (13, "WARN"),
    ERROR: (17, "ERROR"),
    CRITICAL: (21, "FATAL"),
    FATAL: (24, "FATAL4"),
}

# RFC 5424 severities. STATUS is NOTICE (5) (LR-14), and so is AUDIT. Syslog's ALERT and EMERGENCY describe the whole
# system, not one process, so FATAL shares CRITICAL (2).
_SYSLOG = {
    TRACE: 7,
    VERBOSE: 7,
    DEBUG: 7,
    INFO: 6,
    STATUS: 5,
    AUDIT: 5,
    WARNING: 4,
    ERROR: 3,
    CRITICAL: 2,
    FATAL: 2,
}


def level_number(level: str | int) -> int:
    """The number of a table level, given its name (any case) or its number.

    Raises ``ValueError`` for anything else (LR-15): a name the table does not hold, such as ``"WARN"``, or a number
    that is not a table level, is a configuration mistake and is never mapped to INFO.
    """
    if isinstance(level, bool):
        raise ValueError(f"not a log level: {level!r}")
    if isinstance(level, int):
        if level in _NAMES:
            return level
        raise ValueError(f"not a Juniper log level number: {level}; the table is {_table()}")
    if isinstance(level, str):
        key = level.strip().upper()
        if key in LEVELS:
            return LEVELS[key]
        raise ValueError(f"unknown log level name: {level!r}; use one of {_table()}")
    raise ValueError(f"not a log level: {level!r}")


def level_name(level: int) -> str:
    """The table name of a level number. Raises ``ValueError`` for a number the table does not hold."""
    try:
        return _NAMES[level]
    except (KeyError, TypeError):
        raise ValueError(f"not a Juniper log level number: {level!r}; the table is {_table()}") from None


def otel_severity(levelno: int) -> tuple[int, str]:
    """OpenTelemetry's ``(SeverityNumber, SeverityText)`` for a record's ``levelno``."""
    return _OTEL[_floor(levelno)]


def syslog_severity(levelno: int) -> int:
    """The RFC 5424 syslog severity (0 to 7) for a record's ``levelno``."""
    return _SYSLOG[_floor(levelno)]


def register_levels() -> None:
    """Register every table name with ``logging.addLevelName``. Importing this module already does; repeating it is harmless."""
    for name, number in LEVELS.items():
        logging.addLevelName(number, name)


def _floor(levelno: int) -> int:
    """The highest table level at or below ``levelno``; TRACE for anything below TRACE."""
    floor = TRACE
    for number in _NAMES:
        if number <= levelno and number > floor:
            floor = number
    return floor


def _table() -> str:
    return ", ".join(f"{name} ({number})" for name, number in LEVELS.items())


register_levels()
