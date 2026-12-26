# juniper-cascor v0.16.0 Release Notes

**Release Date:** 2026-12-26
**Version:** 0.16.0
**Release Type:** MINOR

---

## Overview

`juniper-cascor` v0.16.0 completes the worker-pool migration: cascor's own worker pool is deleted, so `/ws/v1/workers` is served only by juniper-service-core's shared pool, which 0.15.0 to 0.15.2 already used by default. The wire is unchanged, so every juniper-cascor-worker that works against 0.15.x works against 0.16.0. It is a minor because rolling back to the `own` pool now takes a release instead of a setting. It also carries cascor#814's logging fixes: a log directory cascor cannot write no longer stops training or the service, and an installed copy no longer writes its log inside the environment. No dependency floor moves.

---

## Release Summary

- **Release type:** MINOR
- **Primary focus:** removals, bug fixes
- **Breaking changes:** YES
- **Package:** `juniper-cascor` v0.16.0

---

## What's New

### Removed

- **cascor's own worker pool is deleted; `/ws/v1/workers` is served only by juniper-service-core's** (stage 5 of
  juniper-ml's `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md`; the Overtoad asked
  for it on 2026-12-25). `src/api/workers/coordinator.py`, `src/api/workers/registry.py` and
  `src/api/websocket/worker_stream.py` are gone, and with them the `own` pool that 0.15.x kept as a configuration
  rollback, which also still logged every worker disconnect as an ERROR. Rolling back now takes a release.
  - **`JUNIPER_CASCOR_REMOTE_WORKERS_POOL=own` now fails startup** with a settings validation error. The field accepts
    only `shared`; it stays so that a leftover `own` is not dropped silently by `extra="ignore"` as a rollback that no
    longer happens.
  - The wire and the cascade's calls do not change: 0.15.0 to 0.15.2 already served the shared pool by default, and
    every juniper-cascor-worker that works against them works against this release.
  - `TaskResult` moves to `api.workers.shared_pool`. cascor's own `AnomalyDetector` (`api.workers.security`) goes:
    only the `own` pool built it, and the shared pool uses juniper-service-core's.
  - Tests: the five suites that pinned the deleted pool's internals (`test_worker_coordinator.py`,
    `test_worker_registry.py`, `test_worker_stream.py`, `test_coordinator_health_monitor_race.py`,
    `test_worker_refused_result_release.py`) are deleted; juniper-service-core's own suite pins its pool.
    `test_worker_pool_switch.py` becomes `test_worker_pool.py` with only the shared assertions, a literal check of the
    `task_assign` envelope and frames, and a check that `own` is refused. `test_worker_security_integration.py` drives
    the rate limiter, audit logger and worker metrics through the shared stream with `create_app`. The metrics suites
    use juniper-service-core's registry and coordinator.

### Fixed

- **A log directory cascor cannot write no longer stops training or the service** (cascor#814, juniper-ml's
  logging requirements LR-42 / LR-71, the Overtoad's ruling C7 of 2026-12-24). On any file-write failure (read-only
  filesystem, permission, full disk) the record still reaches the console, one notice per process on stderr says
  `juniper-cascor: cannot write log file …; logging to the console only`, and the run continues. Before, only a
  missing directory was handled: `Logger.info` raised `PermissionError`, building a network raised
  `ValueError: Unable to configure handler 'handler_file'` from `Logger.__init__`'s `dictConfig`, and the service's
  `configure_logging` raised from its `RotatingFileHandler`. A missing directory is still created on demand. This is
  the behaviour `juniper-cascor-model`'s logger copy already had (silently), moved into `src/` so the next
  re-extract can be a pure copy.
- **An installed copy of the engine no longer writes its log inside the environment** (cascor#814, LR-40). When
  `cascor_constants` is imported from site-packages or from inside `sys.prefix` (a pip install, or the
  `juniper-cascor-model` wheel the worker imports), the default log directory is
  `$XDG_STATE_HOME/juniper/juniper-cascor/logs` (`~/.local/state/...` when unset), was `<env>/lib/python3.x/logs`.
  A checkout and the image, which runs from `/app/src`, keep `<repo>/logs`; `JUNIPER_CASCOR_LOG_DIR` still
  overrides all of them. `juniper-cascor-model`'s logger is re-extracted from `src/` as a pure copy and its drift
  allowlist retired, so `src/`'s level fixes (cascor#644, #563) reach the package.

---

## Known Issues

- **A leftover `JUNIPER_CASCOR_REMOTE_WORKERS_POOL=own` now stops the service at startup** with a settings validation error (`remote_workers_pool` accepts only `shared`). Remove the variable or set it to `shared` before upgrading. This is deliberate: silently ignoring it would hide a rollback that no longer happens.
- **The worker connection rate limiter refuses a new source's first connection when `JUNIPER_CASCOR_WORKER_RATE_LIMIT_BURST_SIZE=1`** (pcalnon/juniper-cascor#827; juniper-service-core's copy is pcalnon/juniper-ml#3125). An immediate retry is admitted. The limiter is off by default and the default burst is 3, which is not affected in practice. This predates 0.16.0; the fix follows in a later release.

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-cascor/blob/v0.16.0/CHANGELOG.md)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-cascor_v0.16.0.md`
