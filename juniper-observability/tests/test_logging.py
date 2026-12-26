"""Tests for ``JuniperJsonFormatter`` and ``configure_logging``."""

import json
import logging
import os
import re
import sys
from pathlib import Path

import juniper_logging
import juniper_logging.sinks
import pytest

from juniper_observability import (
    LOG_FORMAT_JSON,
    JuniperJsonFormatter,
    configure_logging,
    request_id_var,
)


class TestJuniperJsonFormatter:
    def test_format_emits_documented_keys(self):
        formatter = JuniperJsonFormatter(service="juniper-test")
        record = logging.LogRecord(
            name="test.logger",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="Test message",
            args=None,
            exc_info=None,
        )
        parsed = json.loads(formatter.format(record))
        assert parsed["level"] == "INFO"
        assert parsed["level_no"] == 20
        assert parsed["logger"] == "test.logger"
        assert parsed["message"] == "Test message"
        assert parsed["service"] == "juniper-test"
        assert "timestamp" in parsed
        assert "request_id" in parsed

    def test_format_includes_request_id_from_contextvar(self):
        formatter = JuniperJsonFormatter(service="juniper-test")
        token = request_id_var.set("abc-123")
        try:
            record = logging.LogRecord(name="t", level=logging.INFO, pathname="", lineno=0, msg="hi", args=None, exc_info=None)
            parsed = json.loads(formatter.format(record))
            assert parsed["request_id"] == "abc-123"
        finally:
            request_id_var.reset(token)

    def test_format_empty_request_id_when_unset(self):
        formatter = JuniperJsonFormatter(service="juniper-test")
        record = logging.LogRecord(name="t", level=logging.INFO, pathname="", lineno=0, msg="hi", args=None, exc_info=None)
        parsed = json.loads(formatter.format(record))
        assert parsed["request_id"] == ""

    def test_format_includes_exception_info(self):
        formatter = JuniperJsonFormatter(service="juniper-test")
        try:
            raise ValueError("test error")
        except ValueError:
            exc_info = sys.exc_info()
            record = logging.LogRecord(name="t", level=logging.ERROR, pathname="", lineno=0, msg="error", args=None, exc_info=exc_info)
            parsed = json.loads(formatter.format(record))
        assert "exception" in parsed
        assert "ValueError" in parsed["exception"]

    def test_format_omits_exception_when_exc_info_none(self):
        formatter = JuniperJsonFormatter(service="juniper-test")
        record = logging.LogRecord(name="t", level=logging.INFO, pathname="", lineno=0, msg="ok", args=None, exc_info=None)
        parsed = json.loads(formatter.format(record))
        assert "exception" not in parsed

    def test_format_omits_exception_when_exc_info_tuple_is_none_values(self):
        formatter = JuniperJsonFormatter(service="juniper-test")
        record = logging.LogRecord(name="t", level=logging.INFO, pathname="", lineno=0, msg="ok", args=None, exc_info=(None, None, None))
        parsed = json.loads(formatter.format(record))
        assert "exception" not in parsed


@pytest.fixture
def _isolated_root_logger(monkeypatch, tmp_path):
    """Capture and restore the root logger between tests, with a clean logging environment.

    The default mode on a host is custom, which writes a file under ``$XDG_STATE_HOME``; the fixture points that at
    ``tmp_path``, and lets ``tmp_path`` be a log directory on runners that put it under the system temp directory.
    """
    for name in ("MODE", "FORMAT", "LEVEL", "CONSOLE", "DIR", "FILE"):
        monkeypatch.delenv(f"JUNIPER_LOG_{name}", raising=False)
        monkeypatch.delenv(f"JUNIPER_TEST_LOG_{name}", raising=False)
    for name in ("INVOCATION_ID", "JOURNAL_STREAM", "KUBERNETES_SERVICE_HOST"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "state"))
    monkeypatch.setattr(juniper_logging.sinks, "_forbidden_roots", lambda: [Path(sys.prefix).resolve()])
    root = logging.getLogger()
    saved_handlers = root.handlers[:]
    saved_level = root.level
    yield root
    for logger in (root, juniper_logging.audit_logger("test")):
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
            if handler not in saved_handlers:
                handler.close()
    for handler in saved_handlers:
        root.addHandler(handler)
    root.setLevel(saved_level)


class TestConfigureLogging:
    def test_json_mode_writes_juniper_json_to_stdout(self, _isolated_root_logger, capsys):
        configure_logging("INFO", LOG_FORMAT_JSON, "juniper-test", mode="12factor")
        root = logging.getLogger()
        assert len(root.handlers) == 1
        assert isinstance(root.handlers[0].formatter, JuniperJsonFormatter)
        logging.getLogger("svc").info("hello")
        entries = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
        assert (entries[-1]["message"], entries[-1]["service"], entries[-1]["level_no"], entries[-1]["request_id"]) == ("hello", "juniper-test", 20, "")

    def test_text_mode_writes_the_shared_text_line(self, _isolated_root_logger, capsys):
        configure_logging("INFO", "text", "juniper-test", mode="12factor")
        assert isinstance(logging.getLogger().handlers[0].formatter, juniper_logging.TextFormatter)
        logging.getLogger("svc").warning("careful")
        assert re.fullmatch(r"\[test_logging\.py: test_text_mode_writes_the_shared_text_line:\d+\] \(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z\) \[WARNING\] careful", capsys.readouterr().out.splitlines()[-1])

    def test_an_unknown_level_or_format_raises(self, _isolated_root_logger):
        with pytest.raises(ValueError, match="BOGUS"):
            configure_logging("BOGUS", "text", mode="12factor")
        with pytest.raises(ValueError, match="plain"):
            configure_logging("INFO", "plain", mode="12factor")

    def test_level_and_format_are_case_insensitive_and_take_the_full_table(self, _isolated_root_logger):
        assert configure_logging("debug", "JSON", "juniper-test", mode="12factor").format == "json"
        assert logging.getLogger().level == logging.DEBUG
        configure_logging("status", "text", "juniper-test", mode="12factor")
        assert logging.getLogger().level == juniper_logging.STATUS

    def test_replaces_existing_handlers(self, _isolated_root_logger):
        root = logging.getLogger()
        root.addHandler(logging.StreamHandler())
        root.addHandler(logging.StreamHandler())
        configure_logging("INFO", "text", mode="12factor")
        assert len(root.handlers) == 1

    def test_the_root_level_filters_records(self, _isolated_root_logger, capsys):
        configure_logging("WARNING", "text", "juniper-test", mode="12factor")
        logging.getLogger("svc").info("dropped")
        logging.getLogger("svc").error("kept")
        out = capsys.readouterr().out
        assert "dropped" not in out and "kept" in out

    def test_unset_arguments_resolve_from_the_service_variables(self, _isolated_root_logger, monkeypatch, capsys):
        monkeypatch.setenv("JUNIPER_TEST_LOG_MODE", "12factor")
        monkeypatch.setenv("JUNIPER_LOG_LEVEL", "ERROR")
        setup = configure_logging(None, None, "juniper-test")
        assert (setup.mode, setup.level, setup.format, setup.file) == ("12factor", logging.ERROR, "text", None)
        assert setup.resolutions["mode"].source == "JUNIPER_TEST_LOG_MODE"

    def test_custom_mode_writes_the_process_file_and_the_console(self, _isolated_root_logger, tmp_path, capsys):
        setup = configure_logging("INFO", "text", "juniper-test", mode="custom")
        logging.getLogger("svc").info("to both")
        assert setup.file == tmp_path / "state" / "juniper" / "test" / "logs" / f"test.{os.getpid()}.log"
        assert setup.file.read_text().splitlines()[-1].endswith("[INFO] to both")
        assert capsys.readouterr().out.splitlines()[-1].endswith("[INFO] to both")
