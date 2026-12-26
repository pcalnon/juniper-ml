"""``juniper-logging`` -- the Juniper ecosystem's shared, stdlib-only logging foundation.

The one home for what every Juniper application's logging must agree on: the
level table, the resolver that decides each logging setting from the process
environment and the parsed config a caller passes in, and the sinks. It imports
only the standard library, so the CasCor worker and the accelerator boards can
depend on it without pulling in a web stack; juniper-observability depends on it
and re-exports it.

This release is the scaffold (PR 1.1): it exports ``__version__`` and nothing
else. The level table, the resolver and the sinks arrive in PRs 1.2 to 1.4.

See ``notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md``
in the juniper-ml repo (decision D1 and Phase 1) for the design.
"""

from juniper_logging._version import __version__

__all__ = [
    "__version__",
]
