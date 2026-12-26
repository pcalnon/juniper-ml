"""Logging for Juniper services, on juniper-logging's shared foundation.

Provides:

- ``JuniperJsonFormatter`` -- juniper-logging's ``JsonFormatter`` plus
  ``request_id``: one JSON object per record with stable keys (``timestamp``,
  ``level``, ``level_no``, the OpenTelemetry and syslog severities, ``logger``,
  ``message``, ``service``, the call site, ``request_id``, and optional
  ``exception``).
- ``configure_logging`` -- sets up the root logger through
  ``juniper_logging.configure``: the mode (custom or 12-factor), format, level,
  console, directory and file each resolve through LR-31's layers, and an
  unknown level or format raises ``ValueError``.

The ``request_id`` field is sourced from the ``request_id_var``
ContextVar populated by ``RequestIdMiddleware`` so async handlers can
emit log lines that correlate to the originating HTTP request without
threading the ID through every call.
"""

import functools
import logging
from typing import Any

from juniper_logging import JsonFormatter, LoggingSetup
from juniper_logging import configure as configure_juniper_logging

from juniper_observability.middleware.request_id import request_id_var

# The plain-text format ``configure_logging`` used until 0.5.0. It now writes
# juniper-logging's text line instead; the name stays for callers that import it.
DEFAULT_LOG_FORMAT_PLAIN = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"

# Sentinel value identifying the JSON formatter mode.
LOG_FORMAT_JSON = "json"


class JuniperJsonFormatter(JsonFormatter):
    """juniper-logging's JSON formatter with ``request_id`` propagation.

    Always emits the same set of top-level keys so log shippers can
    parse every Juniper service's logs without per-service rules.
    """

    def __init__(self, service: str = "juniper-service", *, channel: str | None = None) -> None:
        super().__init__(service, channel=channel)

    def fields(self, record: logging.LogRecord) -> dict[str, Any]:
        entry = super().fields(record)
        entry["request_id"] = request_id_var.get("")
        return entry


def configure_logging(log_level: str | None, log_format: str | None, service_name: str = "juniper-service", *, mode: str | None = None) -> LoggingSetup:
    """Configure the root logger through ``juniper_logging.configure`` and return what it decided.

    Args:
        log_level: A level name from juniper-logging's table (any case) or
            ``None`` to resolve it from the environment, config and defaults.
            An unknown name raises ``ValueError``; until 0.5.0 it meant INFO.
        log_format: ``"text"``, ``"json"`` (via :class:`JuniperJsonFormatter`)
            or ``None``. Anything else raises ``ValueError``.
        service_name: Service identity included in JSON log entries. Without a
            leading ``juniper-`` it is also the app in the environment variable
            names: ``juniper-data`` reads ``JUNIPER_DATA_LOG_MODE`` and the rest.
        mode: ``"custom"``, ``"12factor"`` or ``None`` to resolve it; the
            default is 12-factor under k8s, systemd or a container and custom
            elsewhere. 12-factor writes stdout and no file; custom writes the
            process's own file under the default directory and the console.

    Every handler on the root logger is replaced, as before 0.5.0.
    """
    app = service_name.removeprefix("juniper-") or service_name
    root = logging.getLogger()
    for handler in root.handlers[:]:
        root.removeHandler(handler)
    return configure_juniper_logging(
        app,
        logger=root,
        level=log_level or None,
        format=log_format.strip().lower() if log_format else None,
        mode=mode,
        json_formatter=functools.partial(JuniperJsonFormatter, service_name),
    )
