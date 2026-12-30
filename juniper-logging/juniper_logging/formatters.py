"""The two record formats: the text line every mode shares, and JSON (LR-03, LR-05, LR-14, LR-51, LR-53).

The text line keeps the fields and order of cascor's file record, with the
ruled timestamp (LR-53, ruling C10)::

    [trainer.py: fit:212] (2026-09-01T10:35:59.045Z) [STATUS] epoch 3 done

Custom and 12-factor mode write the same line (LR-03). Decoration, colour on the
level name, is added only by a console handler writing to a TTY (LR-05, ruling
C2), never in a file or in 12-factor mode. ``one_line`` escapes every line break,
so a traceback stays one line per record on stdout (LR-02), and so does a
message that carries a caller's text: a request string logged with ``%s`` cannot
start what reads as a second record.
"""

from __future__ import annotations

import json
import logging
import time
from typing import Any

from juniper_logging.levels import otel_severity, syslog_severity

_COLOURS = {"TRACE": "2", "VERBOSE": "2", "DEBUG": "36", "INFO": "32", "STATUS": "1;32", "AUDIT": "35", "WARNING": "33", "ERROR": "31", "CRITICAL": "1;31", "FATAL": "1;41"}


# Every character ``str.splitlines`` ends a line at, with the escape ``one_line`` writes in its place. A line feed
# alone is not enough: a terminal or a log viewer may also break a line at a carriage return or at U+2028.
_LINE_BREAKS = str.maketrans({"\n": "\\n", "\r": "\\r", "\v": "\\x0b", "\f": "\\x0c", "\x1c": "\\x1c", "\x1d": "\\x1d", "\x1e": "\\x1e", "\x85": "\\x85", "\u2028": "\\u2028", "\u2029": "\\u2029"})


def utc_timestamp(record: logging.LogRecord) -> str:
    """The record's time as ISO 8601 UTC with milliseconds: ``2026-09-01T10:35:59.045Z``."""
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(record.created)) + f".{int(record.msecs):03d}Z"


class TextFormatter(logging.Formatter):
    """``[file: function:line] (timestamp) [LEVEL] message``, with an optional prefix such as cascor's ``+``."""

    def __init__(self, *, prefix: str = "", one_line: bool = False) -> None:
        super().__init__()
        self.prefix = prefix
        self.one_line = one_line

    def format_line(self, record: logging.LogRecord, *, decorate: bool = False) -> str:
        level = record.levelname
        if decorate:
            level = f"\033[{_COLOURS.get(level, '0')}m{level}\033[0m"
        text = f"{self.prefix}[{record.filename}: {record.funcName}:{record.lineno}] ({utc_timestamp(record)}) [{level}] {record.getMessage()}"
        if record.exc_info:
            record.exc_text = record.exc_text or self.formatException(record.exc_info)
        if record.exc_text:
            text = f"{text}\n{record.exc_text}"
        if record.stack_info:
            text = f"{text}\n{self.formatStack(record.stack_info)}"
        return text.translate(_LINE_BREAKS) if self.one_line else text

    def format(self, record: logging.LogRecord) -> str:
        return self.format_line(record)


class JsonFormatter(logging.Formatter):
    """One JSON object per line, carrying the level's name and number and its OpenTelemetry severity (LR-14).

    juniper-observability's ``JuniperJsonFormatter`` builds on this one, so every
    repo's JSON has the same keys (LR-51). ``channel`` marks a dedicated channel,
    such as ``"audit"`` (LR-90).
    """

    def __init__(self, service: str, *, channel: str | None = None) -> None:
        super().__init__()
        self.service = service
        self.channel = channel

    def fields(self, record: logging.LogRecord) -> dict[str, Any]:
        """The record's keys; a subclass adds its own and calls this first."""
        severity_number, severity_text = otel_severity(record.levelno)
        entry: dict[str, Any] = {
            "timestamp": utc_timestamp(record),
            "level": record.levelname,
            "level_no": record.levelno,
            "severity_number": severity_number,
            "severity_text": severity_text,
            "syslog_severity": syslog_severity(record.levelno),
            "logger": record.name,
            "message": record.getMessage(),
            "service": self.service,
            "file": record.filename,
            "function": record.funcName,
            "line": record.lineno,
        }
        if self.channel:
            entry["channel"] = self.channel
        if record.exc_info and record.exc_info[1] is not None:
            entry["exception"] = self.formatException(record.exc_info)
        return entry

    def format(self, record: logging.LogRecord) -> str:
        return json.dumps(self.fields(record), default=str)
