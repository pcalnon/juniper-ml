"""Set up a process's logging from resolved settings: the two modes, the audit channel, the first record.

:func:`configure` resolves seven parameters through LR-31's layers
(:func:`juniper_logging.resolve.resolve`), when it is called:

=========  ==========================  ==========================================
param      values                      project default
=========  ==========================  ==========================================
mode       ``custom``, ``12factor``    :func:`default_mode` (ruling C3)
format     ``text``, ``json``          ``text``
level      a table name or number      ``INFO``
console    a boolean word              ``true`` (custom mode only)
dir        a directory                 :func:`~juniper_logging.sinks.default_log_dir`
file       a name containing ``{pid}`` ``<app>.{pid}.log``
=========  ==========================  ==========================================

**12-factor** (LR-02) writes every record, one line each, to stdout and opens no
file. **Custom** (LR-05) writes the process's own file in the directory and,
unless ``console`` is off (LR-46), the console, colouring the level only on a
TTY. Both modes deliver the same records (LR-07): the level is set on the logger,
never on a sink. An unknown value raises ``ValueError`` naming its source.

The audit channel (LR-90) is the logger ``juniper.audit.<app>``: it does not
propagate, and its threshold is TRACE, so the application level cannot filter it.
In 12-factor mode it writes to stdout with an ``[audit]`` marker (``"channel":
"audit"`` in JSON); in custom mode, to its own per-process file.

The first record after setup names the mode, format, level, directory and file
(LR-06). It is logged at STATUS, or at the configured level when that is higher,
so it is never filtered out.
"""

from __future__ import annotations

import logging
import os
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from juniper_logging.formatters import JsonFormatter, TextFormatter
from juniper_logging.levels import STATUS, TRACE, level_name, level_number
from juniper_logging.resolve import Resolution, resolve
from juniper_logging.sinks import BestEffortFileHandler, StdoutHandler, check_log_dir, default_log_dir

MODES = ("custom", "12factor")
FORMATS = ("text", "json")
PARAMS = ("mode", "format", "level", "console", "dir", "file")
_TRUE, _FALSE = ("1", "true", "yes", "on"), ("0", "false", "no", "off")
_OWNER = "_juniper_logging_app"


def _journal_connected(environ: Mapping[str, str], fds: Iterable[int]) -> bool:
    """Whether one of ``fds`` is the stream ``JOURNAL_STREAM`` names (``<device>:<inode>``, decimal).

    systemd sets the variable on a unit whose stdout or stderr it connected to
    the journal, and every descendant inherits it, a terminal or an agent
    session started from a unit included. systemd.exec(5) therefore has a
    process compare the numbers with its own descriptors; the variable being set
    proves nothing.
    """
    device, _, inode = environ.get("JOURNAL_STREAM", "").partition(":")
    try:
        journal = (int(device), int(inode))
    except ValueError:
        return False
    for fd in fds:
        try:
            status = os.fstat(fd)
        except OSError:  # a closed or invalid descriptor is not the journal
            continue
        if (status.st_dev, status.st_ino) == journal:
            return True
    return False


def default_mode(environ: Mapping[str, str] | None = None, dockerenv: Path = Path("/.dockerenv"), *, fds: Iterable[int] = (1, 2)) -> str:
    """``12factor`` under Kubernetes, in a container, or when systemd connected stdout or stderr to the journal; ``custom`` elsewhere (ruling C3).

    "Under systemd" is read from the process's own streams (``fds``, stdout and
    stderr by default), not from ``INVOCATION_ID`` or a merely set
    ``JOURNAL_STREAM``: both are inherited by everything a unit starts, so a
    shell in an IDE's terminal carries them too. A unit whose output systemd
    sends elsewhere (``StandardOutput=append:<file>``, a socket) gets ``custom``
    unless it sets ``JUNIPER_<APP>_LOG_MODE``.
    """
    environ = os.environ if environ is None else environ
    if environ.get("KUBERNETES_SERVICE_HOST") or dockerenv.exists() or _journal_connected(environ, fds):
        return "12factor"
    return "custom"


def _choice(allowed: tuple[str, ...]) -> Any:
    def parse(value: Any) -> str:
        text = str(value).strip().lower()
        if text not in allowed:
            raise ValueError(f"{value!r} is not one of {', '.join(allowed)}")
        return text

    return parse


def _boolean(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in _TRUE or text in _FALSE:
        return text in _TRUE
    raise ValueError(f"{value!r} is not a boolean ({', '.join(_TRUE + _FALSE)})")


def _file_name(value: Any) -> str:
    text = str(value)
    if "{pid}" not in text or "/" in text or os.sep in text:
        raise ValueError(f"{value!r} must be a bare file name containing '{{pid}}'")
    return text


_PARSERS = {"mode": _choice(MODES), "format": _choice(FORMATS), "level": level_number, "console": _boolean, "dir": lambda v: check_log_dir(Path(v)), "file": _file_name}


@dataclass(frozen=True)
class LoggingSetup:
    """What :func:`configure` decided, and from where (``resolutions`` maps each parameter to its :class:`Resolution`)."""

    mode: str
    format: str
    level: int
    console: bool
    directory: Path | None
    file: Path | None
    audit_file: Path | None
    resolutions: Mapping[str, Resolution] = field(repr=False)


def audit_logger(app: str) -> logging.Logger:
    """The application's audit channel logger, ``juniper.audit.<app>``."""
    return logging.getLogger(f"juniper.audit.{app}")


def _install(logger: logging.Logger, app: str, handlers: list[logging.Handler]) -> None:
    for handler in [h for h in logger.handlers if getattr(h, _OWNER, None) == app]:
        logger.removeHandler(handler)
        handler.close()
    for handler in handlers:
        setattr(handler, _OWNER, app)
        logger.addHandler(handler)


def configure(
    app: str,
    *,
    logger: logging.Logger | None = None,
    mode: str | None = None,
    format: str | None = None,  # noqa: A002 -- the parameter's name everywhere else
    level: str | int | None = None,
    console: bool | str | None = None,
    directory: str | Path | None = None,
    file_name: str | None = None,
    class_settings: Mapping[str, Any] | None = None,
    app_config: Mapping[str, Any] | None = None,
    project_config: Mapping[str, Any] | None = None,
    app_constants: Mapping[str, Any] | None = None,
    legacy_env: Mapping[str, tuple[str, ...]] | None = None,
    prefix: str = "",
    json_formatter: Callable[..., logging.Formatter] | None = None,
) -> LoggingSetup:
    """Resolve the settings and install the sinks on ``logger`` (the root logger by default) and the audit channel.

    Keyword arguments are the object layer, ``class_settings`` the class layer,
    and ``app_constants`` the application constants, each keyed by parameter
    (``dir``, ``file``, ...). ``legacy_env`` maps a parameter to older variable
    names. ``prefix`` starts every text line (cascor's ``+``). ``json_formatter``
    builds the JSON formatter, called as ``json_formatter(channel=...)``; the
    default is ``JsonFormatter(app, channel=...)``. Calling it again
    replaces the sinks it installed for ``app`` and leaves every other handler.
    """
    explicit = {"mode": mode, "format": format, "level": level, "console": console, "dir": directory, "file": file_name}
    project = {"mode": default_mode(), "format": "text", "level": "INFO", "console": "true", "dir": default_log_dir(app), "file": f"{app}.{{pid}}.log"}
    resolutions = {
        param: resolve(
            param,
            app=app,
            object_value=explicit[param],
            class_value=(class_settings or {}).get(param),
            app_config=app_config,
            project_config=project_config,
            app_constant=(app_constants or {}).get(param),
            project_constant=project[param],
            legacy_env=(legacy_env or {}).get(param, ()),
            parse=_PARSERS[param],
        )
        for param in PARAMS
    }
    chosen = {param: resolutions[param].value for param in PARAMS}
    twelve = chosen["mode"] == "12factor"

    make_json = json_formatter or (lambda channel=None: JsonFormatter(app, channel=channel))

    def formatter(channel: str | None = None) -> logging.Formatter:
        if chosen["format"] == "json":
            return make_json(channel=channel)
        return TextFormatter(prefix=prefix + (f"[{channel}] " if channel else ""), one_line=twelve)

    handlers: list[logging.Handler] = []
    audit_handlers: list[logging.Handler] = []
    file_handler = audit_file = None
    if twelve:
        handlers.append(StdoutHandler())
        audit_handlers.append(StdoutHandler())
        audit_handlers[0].setFormatter(formatter("audit"))
    else:
        file_handler = BestEffortFileHandler(chosen["dir"], chosen["file"], fallback_to_stderr=not chosen["console"])
        handlers.append(file_handler)
        if chosen["console"]:
            handlers.append(StdoutHandler(decorate=True))
        audit_file = BestEffortFileHandler(chosen["dir"], chosen["file"].replace("{pid}", "audit.{pid}"))
        audit_file.setFormatter(TextFormatter(prefix=prefix) if chosen["format"] == "text" else make_json(channel="audit"))
        audit_handlers.append(audit_file)
    for handler in handlers:
        handler.setFormatter(formatter())

    target = logging.getLogger() if logger is None else logger
    target.setLevel(chosen["level"])
    _install(target, app, handlers)
    audit = audit_logger(app)
    audit.setLevel(TRACE)
    audit.propagate = False
    _install(audit, app, audit_handlers)

    setup = LoggingSetup(
        mode=chosen["mode"],
        format=chosen["format"],
        level=chosen["level"],
        console=chosen["console"] and not twelve,
        directory=None if twelve else chosen["dir"],
        file=None if file_handler is None else file_handler.path(),
        audit_file=None if audit_file is None else audit_file.path(),
        resolutions=resolutions,
    )
    target.log(max(STATUS, setup.level), "logging: mode=%s format=%s level=%s directory=%s file=%s", setup.mode, setup.format, level_name(setup.level), setup.directory or "-", setup.file or "stdout")
    return setup
