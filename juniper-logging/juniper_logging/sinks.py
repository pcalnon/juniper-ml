"""Where records go: stdout, the console, and a best-effort per-process file (LR-02, LR-05, LR-40 to LR-46, LR-C5).

- :class:`StdoutHandler` writes to whatever ``sys.stdout`` is when a record is
  emitted, flushing each record. With ``decorate=True`` it colours the level
  name, but only while that stream is a TTY (LR-05, ruling C2).
- :class:`BestEffortFileHandler` writes one file per process, the PID in its
  name (LR-43, ruling C5). It opens the file at the first record, not at
  construction, and opens a new one in a forked child, so no handle is shared
  across processes (LR-C5). It creates a missing directory (LR-41), flushes each
  record (LR-45), and never raises into the caller: when the file cannot be
  written it says so once on stderr and, unless told the console already has the
  record, writes the record there instead (LR-42).
- :func:`default_log_dir` is the custom-mode directory per context (LR-40,
  LR-C3, LR-C8), and :func:`check_log_dir` refuses one inside the interpreter's
  prefix, a site-packages directory, or a system temp directory.
"""

from __future__ import annotations

import contextlib
import logging
import os
import site
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import TextIO

from juniper_logging.formatters import TextFormatter


class StdoutHandler(logging.StreamHandler):
    """A handler on the current ``sys.stdout``, so a redirect or a test's capture made after setup still applies."""

    def __init__(self, *, decorate: bool = False) -> None:
        super().__init__()
        self.decorate = decorate

    @property  # type: ignore[override]
    def stream(self) -> TextIO:
        return sys.stdout

    @stream.setter
    def stream(self, value: TextIO) -> None:
        pass  # StreamHandler.__init__ assigns sys.stderr; the property always reads the current sys.stdout.

    def format(self, record: logging.LogRecord) -> str:
        formatter = self.formatter
        if self.decorate and isinstance(formatter, TextFormatter):
            isatty = getattr(self.stream, "isatty", None)
            if isatty is not None and isatty():
                return formatter.format_line(record, decorate=True)
        return super().format(record)


class BestEffortFileHandler(logging.Handler):
    """Append each record to ``directory / file_name``, with ``{pid}`` in ``file_name`` filled per process."""

    def __init__(self, directory: Path, file_name: str, *, fallback_to_stderr: bool = True) -> None:
        super().__init__()
        if "{pid}" not in file_name:
            raise ValueError(f"log file name {file_name!r} must contain '{{pid}}': each process writes its own file (LR-43)")
        self.directory = Path(directory)
        self.file_name = file_name
        self.fallback_to_stderr = fallback_to_stderr
        self._stream: TextIO | None = None
        self._pid: int | None = None
        self._failed_pid: int | None = None

    def path(self, pid: int | None = None) -> Path:
        """The file this process (or ``pid``) writes."""
        return self.directory / self.file_name.format(pid=os.getpid() if pid is None else pid)

    def _write(self, line: str) -> None:
        pid = os.getpid()
        if self._stream is None or self._pid != pid:
            self._stream = None  # a handle inherited from the parent is the parent's; this process opens its own
            path = self.path(pid)
            path.parent.mkdir(parents=True, exist_ok=True)
            self._stream = open(path, "a", encoding="utf-8")  # noqa: SIM115 -- kept open for the process's records
            self._pid = pid
        self._stream.write(line + "\n")
        self._stream.flush()

    def emit(self, record: logging.LogRecord) -> None:
        try:
            line = self.format(record)
        except Exception:
            self.handleError(record)
            return
        pid = os.getpid()
        if self._failed_pid != pid:
            try:
                self._write(line)
                return
            except OSError as exc:
                self._failed_pid = pid
                self._close_stream()
                sys.stderr.write(f"juniper-logging: cannot write {self.path(pid)}: {exc}; its records go to the console instead\n")
        if self.fallback_to_stderr:
            sys.stderr.write(line + "\n")
            sys.stderr.flush()

    def _close_stream(self) -> None:
        stream, self._stream = self._stream, None
        if stream is not None and self._pid == os.getpid():
            # Closing a file whose disk has failed can raise again; the handler already reported the failure once
            # and must never raise into the caller (LR-42), so a failed close is dropped.
            with contextlib.suppress(OSError):
                stream.close()

    def close(self) -> None:
        self.acquire()
        try:
            self._close_stream()
        finally:
            self.release()
        super().close()


def default_log_dir(app: str, *, platform: str | None = None, environ: Mapping[str, str] | None = None) -> Path:
    """Custom mode's default directory: ``~/Library/Logs/Juniper/<app>`` on macOS, else ``$XDG_STATE_HOME/juniper/<app>/logs``."""
    platform = sys.platform if platform is None else platform
    environ = os.environ if environ is None else environ
    home = Path(environ.get("HOME") or Path.home())
    if platform == "darwin":
        return home / "Library" / "Logs" / "Juniper" / app
    state = environ.get("XDG_STATE_HOME") or str(home / ".local" / "state")
    return Path(state) / "juniper" / app / "logs"


def _forbidden_roots() -> list[Path]:
    roots = {sys.prefix, sys.base_prefix, sys.exec_prefix, "/tmp", "/var/tmp"}  # the refused roots, never written to  # tmp-path-literal: allow
    roots.update(getattr(site, "getsitepackages", list)())
    roots.add(site.getusersitepackages())
    return sorted({Path(root).resolve() for root in roots if root})


def check_log_dir(directory: Path) -> Path:
    """``directory`` resolved, or ``ValueError`` when it lies inside the interpreter's prefix, site-packages, or a system temp directory (LR-40)."""
    resolved = Path(directory).expanduser().resolve()
    for root in _forbidden_roots():
        if resolved.is_relative_to(root):
            raise ValueError(f"log directory {directory} is inside {root}; logs never go inside the interpreter's prefix, site-packages, /tmp or /var/tmp (LR-40)")  # tmp-path-literal: allow
    return resolved
