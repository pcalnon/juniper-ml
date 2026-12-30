"""Formats, sinks and the two modes (PR 1.4), checked through real loggers, files and processes."""

from __future__ import annotations

import calendar
import io
import json
import logging
import os
import subprocess
import sys
import textwrap
from collections.abc import Iterator
from pathlib import Path

import pytest

from juniper_logging import STATUS, configure
from juniper_logging import sinks as sinks_module
from juniper_logging.configure import audit_logger, default_mode
from juniper_logging.formatters import JsonFormatter, TextFormatter
from juniper_logging.sinks import BestEffortFileHandler, StdoutHandler, check_log_dir, default_log_dir

ENV = ("JUNIPER_LOG_MODE", "JUNIPER_LOG_FORMAT", "JUNIPER_LOG_LEVEL", "JUNIPER_LOG_CONSOLE", "JUNIPER_LOG_DIR", "JUNIPER_LOG_FILE", "INVOCATION_ID", "JOURNAL_STREAM", "KUBERNETES_SERVICE_HOST")


def _record(level: int = logging.INFO, msg: str = "hello", exc: bool = False) -> logging.LogRecord:
    exc_info = None
    if exc:
        try:
            raise RuntimeError("boom")
        except RuntimeError:
            exc_info = sys.exc_info()
    record = logging.LogRecord("demo", level, "/src/trainer.py", 212, msg, None, exc_info, func="fit")
    record.created = calendar.timegm((2026, 9, 1, 10, 35, 59)) + 0.045
    record.msecs = 45.0
    return record


@pytest.fixture()
def app(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[str]:
    """A unique app name with a clean environment, a log directory pytest may use, and teardown of its loggers."""
    name = "t" + request.node.name.replace("[", "_").replace("]", "").replace("-", "_")[:40]
    for var in ENV + tuple(f"JUNIPER_{name.upper()}_LOG_{p}" for p in ("MODE", "FORMAT", "LEVEL", "CONSOLE", "DIR", "FILE")):
        monkeypatch.delenv(var, raising=False)
    # GitHub's runners put tmp_path under the system temp directory, which check_log_dir refuses (it has its own test below).
    monkeypatch.setattr(sinks_module, "_forbidden_roots", lambda: [Path(sys.prefix).resolve()])
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "state"))
    yield name
    for logger in (logging.getLogger(name), audit_logger(name)):
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
            handler.close()


def _logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.propagate = False
    return logger


def test_the_text_line_keeps_cascors_fields_with_the_ruled_timestamp() -> None:
    assert TextFormatter().format(_record()) == "[trainer.py: fit:212] (2026-09-01T10:35:59.045Z) [INFO] hello"
    assert TextFormatter(prefix="+").format(_record(STATUS)).startswith("+[trainer.py: fit:212] (2026-09-01T10:35:59.045Z) [STATUS] ")


def test_one_line_escapes_a_traceback_and_custom_keeps_it() -> None:
    one = TextFormatter(one_line=True).format(_record(exc=True))
    assert "\n" not in one and "RuntimeError: boom" in one
    assert TextFormatter().format(_record(exc=True)).count("\n") >= 2


def test_one_line_escapes_every_line_break_a_message_can_carry() -> None:
    """Security audit SEC-F35: a caller's text in a message cannot start what reads as a second record."""
    breaks = [chr(code) for code in range(sys.maxunicode + 1) if len(f"a{chr(code)}b".splitlines()) == 2]
    assert {"\n", "\r", "\x85", "\u2028", "\u2029"} <= set(breaks)
    forged = "[trainer.py: fit:212] (2026-09-01T10:35:59.045Z) [INFO] forged"
    for char in breaks:
        record = _record(logging.WARNING, "dataset=%s")
        record.args = (f"name{char}{forged}",)
        one = TextFormatter(one_line=True).format(record)
        escape = "\\n" if char == "\n" else "\\r" if char == "\r" else char.encode("unicode_escape").decode("ascii")
        assert one.splitlines() == [one] and char not in one, repr(char)
        assert one == f"[trainer.py: fit:212] (2026-09-01T10:35:59.045Z) [WARNING] dataset=name{escape}{forged}", repr(char)
    crlf = _record(msg="a\r\nb")
    assert TextFormatter(one_line=True).format(crlf).endswith("[INFO] a\\r\\nb")
    assert TextFormatter().format(crlf).endswith("[INFO] a\r\nb")  # custom mode writes the message as it is (LR-03)


def test_json_carries_level_name_number_and_standard_severities() -> None:
    entry = json.loads(JsonFormatter("demo", channel="audit").format(_record(STATUS)))
    assert (entry["level"], entry["level_no"], entry["severity_number"], entry["severity_text"], entry["syslog_severity"]) == ("STATUS", 22, 10, "INFO2", 5)
    assert (entry["timestamp"], entry["service"], entry["channel"], entry["file"], entry["line"]) == ("2026-09-01T10:35:59.045Z", "demo", "audit", "trainer.py", 212)
    assert "exception" in json.loads(JsonFormatter("demo").format(_record(exc=True)))


class _Tty(io.StringIO):
    def isatty(self) -> bool:
        return True


def test_the_console_is_decorated_only_on_a_tty(monkeypatch: pytest.MonkeyPatch) -> None:
    handler = StdoutHandler(decorate=True)
    handler.setFormatter(TextFormatter())
    monkeypatch.setattr(sys, "stdout", _Tty())
    handler.emit(_record())
    assert "\033[32mINFO\033[0m" in sys.stdout.getvalue()
    monkeypatch.setattr(sys, "stdout", io.StringIO())
    handler.emit(_record())
    assert sys.stdout.getvalue() == "[trainer.py: fit:212] (2026-09-01T10:35:59.045Z) [INFO] hello\n"


def test_the_file_handler_creates_the_directory_and_flushes_each_record(tmp_path: Path) -> None:
    handler = BestEffortFileHandler(tmp_path / "a" / "b", "demo.{pid}.log")
    handler.setFormatter(TextFormatter())
    handler.emit(_record(msg="one"))
    path = tmp_path / "a" / "b" / f"demo.{os.getpid()}.log"
    assert handler.path() == path and path.read_text().endswith("one\n")  # read while still open: flushed
    handler.close()
    with pytest.raises(ValueError, match="pid"):
        BestEffortFileHandler(tmp_path, "shared.log")


def test_an_unwritable_directory_never_raises_and_says_so_once(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    blocker = tmp_path / "file"
    blocker.write_text("")
    handler = BestEffortFileHandler(blocker / "logs", "demo.{pid}.log")
    handler.setFormatter(TextFormatter())
    handler.emit(_record(msg="first"))
    handler.emit(_record(msg="second"))
    err = capsys.readouterr().err
    assert err.count("juniper-logging: cannot write") == 1 and "first" in err and "second" in err
    handler.fallback_to_stderr = False
    handler.emit(_record(msg="third"))
    assert capsys.readouterr().err == ""
    handler.close()


def test_many_processes_never_share_a_file_and_long_records_stay_whole(tmp_path: Path) -> None:
    """LR-C5 / LR-43: each process writes its own file; a 200 KB record (far above PIPE_BUF) arrives whole."""
    script = textwrap.dedent(
        """
        import logging, os, sys
        from juniper_logging.sinks import BestEffortFileHandler
        handler = BestEffortFileHandler(sys.argv[1], "demo.{pid}.log")
        logger = logging.getLogger("lrc5"); logger.addHandler(handler); logger.setLevel(logging.INFO)
        for i in range(50):
            logger.info("%s %d %s", os.getpid(), i, "x" * (200_000 if i % 10 == 0 else 100))
        print(os.getpid())
        """
    )
    procs = [subprocess.Popen([sys.executable, "-c", script, str(tmp_path)], stdout=subprocess.PIPE, text=True) for _ in range(6)]
    pids = {int(p.communicate()[0]) for p in procs}
    files = sorted(tmp_path.glob("demo.*.log"))
    assert {int(f.name.split(".")[1]) for f in files} == pids
    for f in files:
        lines = f.read_text().splitlines()
        pid = f.name.split(".")[1]
        assert [line.split(" ")[:2] for line in lines] == [[pid, str(i)] for i in range(50)]
        assert all(len(line) == len(f"{pid} {i} ") + (200_000 if i % 10 == 0 else 100) for i, line in enumerate(lines))


@pytest.mark.skipif(not hasattr(os, "fork"), reason="needs fork")
def test_a_forked_child_opens_its_own_file(tmp_path: Path) -> None:
    handler = BestEffortFileHandler(tmp_path, "demo.{pid}.log")
    handler.setFormatter(logging.Formatter("%(message)s"))
    handler.emit(_record(msg="parent"))
    child = os.fork()
    if child == 0:  # pragma: no cover -- runs in the child
        handler.emit(_record(msg="child"))
        os._exit(0)
    os.waitpid(child, 0)
    handler.emit(_record(msg="parent again"))
    handler.close()
    assert (tmp_path / f"demo.{os.getpid()}.log").read_text() == "parent\nparent again\n"
    assert (tmp_path / f"demo.{child}.log").read_text() == "child\n"


def test_default_directories_per_platform() -> None:
    env = {"HOME": "/home/u"}
    assert default_log_dir("cascor", platform="linux", environ=env) == Path("/home/u/.local/state/juniper/cascor/logs")
    assert default_log_dir("cascor", platform="linux", environ={**env, "XDG_STATE_HOME": "/s"}) == Path("/s/juniper/cascor/logs")
    assert default_log_dir("cascor", platform="darwin", environ=env) == Path("/home/u/Library/Logs/Juniper/cascor")


def test_check_log_dir_refuses_the_prefix_and_tmp(tmp_path: Path) -> None:
    for bad in (Path(sys.prefix) / "logs", Path("/tmp/juniper"), Path("/var/tmp")):  # tmp-path-literal: allow
        with pytest.raises(ValueError, match="LR-40"):
            check_log_dir(bad)
    good = Path.home() / ".local" / "state" / "juniper" / "x"
    assert check_log_dir(good) == good.resolve()


def test_default_mode_follows_the_context(tmp_path: Path) -> None:
    absent = tmp_path / "no-dockerenv"
    assert default_mode({}, absent) == "custom"
    assert default_mode({"KUBERNETES_SERVICE_HOST": "10.0.0.1"}, absent) == "12factor"
    (tmp_path / "dockerenv").write_text("")
    assert default_mode({}, tmp_path / "dockerenv") == "12factor"
    # systemd: only a stream of this process that JOURNAL_STREAM names counts, never a variable that is merely set.
    with (tmp_path / "journal").open("w") as journal, (tmp_path / "elsewhere").open("w") as elsewhere:
        status = os.fstat(journal.fileno())
        named = {"INVOCATION_ID": "abc", "JOURNAL_STREAM": f"{status.st_dev}:{status.st_ino}"}
        assert default_mode(named, absent, fds=(elsewhere.fileno(), journal.fileno())) == "12factor"
        assert default_mode({"JOURNAL_STREAM": named["JOURNAL_STREAM"]}, absent, fds=(journal.fileno(),)) == "12factor"
        assert default_mode(named, absent, fds=(elsewhere.fileno(),)) == "custom"  # inherited from a unit whose output this is not
        assert default_mode({"INVOCATION_ID": "abc"}, absent, fds=(journal.fileno(),)) == "custom"
        assert default_mode({"JOURNAL_STREAM": f"{status.st_dev}:{status.st_ino + 1}"}, absent, fds=(journal.fileno(),)) == "custom"
        assert default_mode({"JOURNAL_STREAM": f"{status.st_dev + 1}:{status.st_ino}"}, absent, fds=(journal.fileno(),)) == "custom"
        for malformed in ("", "8", "8:", ":1", "eight:one", f"{status.st_ino}", f"{status.st_dev}:{status.st_ino}:0"):
            assert default_mode({"JOURNAL_STREAM": malformed}, absent, fds=(journal.fileno(),)) == "custom", malformed
        closed = os.dup(journal.fileno())
        os.close(closed)
        assert default_mode(named, absent, fds=(closed,)) == "custom"
        assert default_mode(named, absent, fds=(closed, journal.fileno())) == "12factor"


@pytest.mark.parametrize(
    ("journal_is", "inherited", "expected"),
    [("stdout", False, "12factor"), ("stderr", False, "12factor"), ("neither", False, "custom"), ("neither", True, "custom")],
)
def test_a_process_reads_the_journal_from_its_own_stdout_and_stderr(tmp_path: Path, journal_is: str, inherited: bool, expected: str) -> None:
    """A child process with real descriptors 1 and 2: ``JOURNAL_STREAM`` naming either gives 12-factor; a value inherited from another unit gives custom."""
    paths = {name: tmp_path / name for name in ("stdout", "stderr", "another-units-journal")}
    script = "import os, sys, juniper_logging\nopen(sys.argv[1], 'w').write(juniper_logging.default_mode(dockerenv=__import__('pathlib').Path(sys.argv[2])))\n"
    with paths["stdout"].open("w") as out, paths["stderr"].open("w") as err, paths["another-units-journal"].open("w") as other:
        named = {"stdout": out, "stderr": err, "neither": other}[journal_is]
        status = os.fstat(named.fileno())
        env = {name: value for name, value in os.environ.items() if name not in ENV}
        env["JOURNAL_STREAM"] = f"{status.st_dev}:{status.st_ino}"
        if inherited:
            env["INVOCATION_ID"] = "0123456789abcdef0123456789abcdef"
        subprocess.run([sys.executable, "-c", script, str(tmp_path / "mode"), str(tmp_path / "no-dockerenv")], stdout=out, stderr=err, env=env, check=True)
    assert (tmp_path / "mode").read_text() == expected, paths["stderr"].read_text()


def test_12factor_writes_stdout_one_line_per_record_and_opens_no_file(app: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    logger = _logger(app)
    setup = configure(app, logger=logger, mode="12factor", directory=tmp_path / "logs")
    try:
        raise ValueError("bad\nvalue\rwith\u2028three breaks")
    except ValueError:
        logger.exception("failed")
    out = capsys.readouterr().out.splitlines()
    assert len(out) == 2 and "[STATUS] logging: mode=12factor format=text level=INFO directory=- file=stdout" in out[0] and "failed" in out[1]
    assert (setup.file, setup.directory, setup.console) == (None, None, False) and not (tmp_path / "logs").exists()


def test_custom_writes_its_own_file_and_the_console_and_reports_both(app: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    logger = _logger(app)
    setup = configure(app, logger=logger, mode="custom", directory=tmp_path / "logs")
    logger.info("hello")
    assert setup.file == tmp_path / "logs" / f"{app}.{os.getpid()}.log"
    lines = setup.file.read_text().splitlines()
    assert f"directory={tmp_path / 'logs'} file={setup.file}" in lines[0] and lines[1].endswith("[INFO] hello")
    assert capsys.readouterr().out.splitlines() == lines  # not a TTY, so the console line is the file line


def test_console_off_leaves_only_the_file(app: str, tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("JUNIPER_LOG_CONSOLE", "off")
    logger = _logger(app)
    setup = configure(app, logger=logger, mode="custom", directory=tmp_path)
    logger.info("hello")
    assert capsys.readouterr().out == "" and setup.file.read_text().endswith("[INFO] hello\n") and setup.resolutions["console"].source == "JUNIPER_LOG_CONSOLE"


def test_both_modes_deliver_the_same_records(app: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    def run(mode: str) -> list[str]:
        logger = _logger(app)
        setup = configure(app, logger=logger, mode=mode, level="WARNING", console=False, directory=tmp_path / mode)
        for level in (logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR):
            logger.log(level, "record at %d", level)
        text = capsys.readouterr().out if mode == "12factor" else setup.file.read_text()
        return [line.split("] ", 2)[-1] for line in text.splitlines()]

    custom, twelve = run("custom"), run("12factor")
    assert custom[0].startswith("logging: mode=custom") and twelve[0].startswith("logging: mode=12factor")
    assert custom[1:] == twelve[1:] == ["record at 30", "record at 40"]


def test_the_audit_channel_ignores_the_application_level(app: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    configure(app, logger=_logger(app), mode="12factor", level="ERROR")
    audit_logger(app).info("login by %s", "ana")
    out = capsys.readouterr().out.splitlines()
    assert out[-1].startswith("[audit] [") and out[-1].endswith("[INFO] login by ana")
    setup = configure(app, logger=_logger(app), mode="custom", level="ERROR", console=False, directory=tmp_path)
    audit_logger(app).info("logout")
    assert setup.audit_file == tmp_path / f"{app}.audit.{os.getpid()}.log" and setup.audit_file.read_text().endswith("[INFO] logout\n")
    assert "logout" not in setup.file.read_text() and capsys.readouterr().out == ""


def test_json_in_12factor_marks_the_audit_channel(app: str, capsys: pytest.CaptureFixture[str]) -> None:
    configure(app, logger=_logger(app), mode="12factor", format="json")
    audit_logger(app).info("token issued")
    entries = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert entries[0]["level"] == "STATUS" and entries[-1]["channel"] == "audit" and entries[-1]["message"] == "token issued"


def test_a_caller_supplies_its_own_json_formatter(app: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    class Tagged(JsonFormatter):
        def fields(self, record: logging.LogRecord) -> dict[str, object]:
            return {**super().fields(record), "tag": "x"}

    setup = configure(app, logger=_logger(app), mode="custom", format="json", console=False, directory=tmp_path, json_formatter=lambda channel=None: Tagged("svc", channel=channel))
    audit_logger(app).info("audited")
    main, audit = json.loads(setup.file.read_text()), json.loads(setup.audit_file.read_text())
    assert (main["service"], main["tag"], audit["channel"], audit["tag"]) == ("svc", "x", "audit", "x")


def test_settings_come_through_the_resolver_and_bad_values_name_their_source(app: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv(f"JUNIPER_{app.upper()}_LOG_MODE", "12factor")
    setup = configure(app, logger=_logger(app), project_config={"level": "DEBUG"}, app_constants={"mode": "custom"})
    assert (setup.mode, setup.level, setup.resolutions["mode"].layer, setup.resolutions["level"].layer) == ("12factor", 10, "app_env", "project_config")
    monkeypatch.setenv("JUNIPER_LOG_FORMAT", "yaml")
    with pytest.raises(ValueError, match="^JUNIPER_LOG_FORMAT: 'yaml' is not one of text, json"):
        configure(app, logger=_logger(app))
    for bad in ({"console": "maybe"}, {"file_name": "x.log"}, {"file_name": "a/{pid}.log"}):
        with pytest.raises(ValueError):
            configure(app, logger=_logger(app), format="text", **bad)
    capsys.readouterr()


def test_configure_again_replaces_only_its_own_handlers(app: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    logger = _logger(app)
    foreign = logging.NullHandler()
    logger.addHandler(foreign)
    configure(app, logger=logger, mode="12factor")
    configure(app, logger=logger, mode="custom", directory=tmp_path, level=logging.ERROR)
    kinds = sorted(type(h).__name__ for h in logger.handlers)
    assert kinds == ["BestEffortFileHandler", "NullHandler", "StdoutHandler"] and logger.level == logging.ERROR
    assert "[ERROR] logging: mode=custom" in capsys.readouterr().out.splitlines()[-1]
