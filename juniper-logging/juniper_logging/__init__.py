"""``juniper-logging`` -- the Juniper ecosystem's shared, stdlib-only logging foundation.

The one home for what every Juniper application's logging must agree on: the
level table, the resolver that decides each logging setting from the process
environment and the parsed config a caller passes in, and the sinks. It imports
only the standard library, so the CasCor worker and the accelerator boards can
depend on it without pulling in a web stack; juniper-observability depends on it
and re-exports it.

Importing the package registers the level table (:mod:`juniper_logging.levels`)
with ``logging.addLevelName``. The resolver and the sinks arrive in PRs 1.3 and 1.4.

See ``notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md``
in the juniper-ml repo (decision D1 and Phase 1) for the design.
"""

from juniper_logging._version import __version__
from juniper_logging.levels import AUDIT, CRITICAL, DEBUG, ERROR, FATAL, INFO, LEVELS, STATUS, TRACE, VERBOSE, WARNING, level_name, level_number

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
    "__version__",
    "level_name",
    "level_number",
]
