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
:mod:`juniper_logging.testing` holds the LR-33 precedence table. The sinks
arrive in PR 1.4.

See ``notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md``
in the juniper-ml repo (decision D1 and Phase 1) for the design.
"""

from juniper_logging._version import __version__
from juniper_logging.levels import AUDIT, CRITICAL, DEBUG, ERROR, FATAL, INFO, LEVELS, STATUS, TRACE, VERBOSE, WARNING, level_name, level_number
from juniper_logging.resolve import LAYERS, Resolution, env_names, resolve

__all__ = [
    "AUDIT",
    "CRITICAL",
    "DEBUG",
    "ERROR",
    "FATAL",
    "INFO",
    "LAYERS",
    "LEVELS",
    "Resolution",
    "STATUS",
    "TRACE",
    "VERBOSE",
    "WARNING",
    "__version__",
    "env_names",
    "level_name",
    "level_number",
    "resolve",
]
