"""``juniper-logging`` -- the Juniper ecosystem's shared, stdlib-only logging foundation.

The one home for what every Juniper application's logging must agree on: the
level table, the resolver that decides each logging setting from the process
environment and the parsed config a caller passes in, and the sinks. It imports
only the standard library and the stdlib-only juniper-config-tools, so the CasCor worker and the accelerator boards can
depend on it without pulling in a web stack; juniper-observability depends on it
and re-exports it.

Importing the package registers the level table (:mod:`juniper_logging.levels`)
with ``logging.addLevelName``. :mod:`juniper_logging.resolve` decides each
setting through LR-31's eight layers when it is used, and
:mod:`juniper_logging.testing` holds the LR-33 precedence table.
:func:`juniper_logging.configure.configure` installs the sinks for either mode
(:mod:`juniper_logging.sinks`, :mod:`juniper_logging.formatters`).

See ``notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md``
in the juniper-ml repo (decision D1 and Phase 1) for the design.
"""

from juniper_logging._version import __version__
from juniper_logging.configure import LoggingSetup, audit_logger, configure, default_mode
from juniper_logging.formatters import JsonFormatter, TextFormatter, utc_timestamp
from juniper_logging.levels import AUDIT, CRITICAL, DEBUG, ERROR, FATAL, INFO, LEVELS, STATUS, TRACE, VERBOSE, WARNING, level_name, level_number
from juniper_logging.resolve import LAYERS, Resolution, env_names, resolve
from juniper_logging.sinks import BestEffortFileHandler, StdoutHandler, check_log_dir, default_log_dir

__all__ = [
    "AUDIT",
    "BestEffortFileHandler",
    "CRITICAL",
    "DEBUG",
    "ERROR",
    "FATAL",
    "INFO",
    "JsonFormatter",
    "LAYERS",
    "LEVELS",
    "LoggingSetup",
    "Resolution",
    "STATUS",
    "StdoutHandler",
    "TRACE",
    "TextFormatter",
    "VERBOSE",
    "WARNING",
    "__version__",
    "audit_logger",
    "check_log_dir",
    "configure",
    "default_log_dir",
    "default_mode",
    "env_names",
    "level_name",
    "level_number",
    "resolve",
    "utc_timestamp",
]
