# juniper-canopy v0.12.0 Release Notes

**Release Date:** 2026-12-30
**Version:** 0.12.0
**Release Type:** MINOR

---

## Overview

`juniper-canopy` v0.12.0 is PR 3.1 of juniper-ml's logging plan (`notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`), release 8 of the nine in its §3.1, and the last service to move: canopy's logging runs on juniper-logging. It also carries the Candidate Nodes card's "Candidate Weights Kept" setting, cascor's `candidate_weight_selection` (juniper-canopy#884), and it admits juniper-observability 0.5.x, which 0.11.0 capped out.

---

## Release Summary

- **Release type:** MINOR
- **Primary focus:** new features, behavioural changes, removals, bug fixes
- **Breaking changes:** YES, in logging: one `juniper_canopy.<pid>.log` replaces `logs/system.log`, `logs/training.log` and `logs/ui.log`; the image writes no log file; the per-handler levels are gone; an unknown level name is an error. NO in the REST or WebSocket API
- **Package:** `juniper-canopy` v0.12.0, tag `v0.12.0` on pcalnon/juniper-canopy

---

## What's New

### Added

- **The Candidate Nodes card gains "Candidate Weights Kept"** (`cn_weight_selection`, cascor's `candidate_weight_selection`): **Best epoch** keeps each trained candidate's weights from the epoch of its highest correlation, **Last epoch** keeps the weights it ended with. Shown in the Parameters tab, settable through `POST /api/set_params`, and reported by `/api/state`. Design: `notes/JUNIPER_2026-12-24_JUNIPER-CANOPY_CANDIDATE-OBJECTIVE-AND-OPTIMIZER-METAPARAMETERS-DESIGN.md` §10.
  - The default is **Best epoch**, matching juniper-cascor's new default (juniper-cascor#836, a behavior change there). In service mode the dropdown shows cascor's value; against a cascor older than #836, which has no such key and always keeps the last weights, it shows Last epoch, and an apply drops the key and reports it in `skipped`, since cascor's request models refuse unknown keys.
  - It is a cold parameter: a change applies from the next candidate-training phase.

### Changed

- **Demo mode honors the setting**, with default Best epoch, its behavior until now. It now measures each candidate's correlation before the step's update, so the correlation it reports is that of the weights it keeps; it used to pair it with the weights after the update.
- **BREAKING: logging runs on juniper-logging** (PR 3.1 of juniper-ml's `notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`). `src/logger/logger.py`'s `CascorLogger` family is now a thin layer over `logging.getLogger(...)`: it owns no handler and opens no file at import. One call, `CascorLogger.configure()`, sets the root logger up through `juniper_logging.configure("canopy", ...)`.
  - **Where records go.** In custom mode (the default from a terminal) each process writes one file, `juniper_canopy.<pid>.log`, under `$XDG_STATE_HOME/juniper/juniper-canopy/logs` (`~/Library/Logs/Juniper/juniper-canopy` on macOS), and the console. It replaces `logs/system.log`, `logs/training.log` and `logs/ui.log` under the working directory. In 12-factor mode (the default under Kubernetes, in a container, and in a systemd unit whose output goes to the journal) records go to stdout and no file is written. The image therefore writes no log file unless `JUNIPER_CANOPY_LOG_MODE=custom`.
  - **Record shape.** Text records are `[file: function:line] (2026-12-30T04:52:47.381Z) [LEVEL] message`, with ISO 8601 UTC timestamps, where the file shape was `asctime | name | level | function:line | message` and the console's was colored by colorama. A text record no longer names its logger (`system`, `training`, `ui`); a JSON record (`JUNIPER_CANOPY_LOG_FORMAT=json`) does, in `logger`, and keeps `context_data`.
  - **Precedence.** A setting resolves through juniper-logging's layers: the class setters (`CascorLogger.set_level`, `set_mode`, `set_format`, `set_console`, `set_dir`, `set_file`), `JUNIPER_CANOPY_LOG_<PARAM>`, `JUNIPER_LOG_<PARAM>`, the `logging` section of `conf/app_config.yaml`, then the constants. `Settings.log_level` and `Settings.log_format` default to `None`, so an unset value no longer outranks the layers below it; a `.env` value still arrives as the application variable. The deprecated `CASCOR_LOG_LEVEL` and `CANOPY_LOG_FORMAT` are still read.
  - **One level per process.** `conf/app_config.yaml`'s `logging` section is six flat keys (`level`, `mode`, `format`, `console`, `dir`, `file`). The per-handler levels (`console.level`, `file.level`, and the `CASCOR_CONSOLE_LOG_LEVEL` / `CASCOR_FILE_LOG_LEVEL` variables) are gone: a sink has no level of its own.
  - **An unknown level name is an error**, where it fell back to `INFO`.
  - **No rotation of the application log.** The files were rotated at 100 MB per process; a per-process file is not rotated by canopy, and a restart starts a new one.
  - **The log directory is never cleared.** A file standing where the log directory should be used to be unlinked; now the file sink reports once on stderr and the records go to the console.
  - **The audit log follows the mode.** In custom mode it stays its own file (`JUNIPER_CANOPY_AUDIT_LOG_PATH`, default `logs/audit.log`, daily rotation), opened at the first event. In 12-factor mode audit events go to stdout, marked `[audit]` in text and `"channel": "audit"` in JSON.
  - The image no longer sets `JUNIPER_CANOPY_LOG_LEVEL=INFO`, which outranked `JUNIPER_LOG_LEVEL` and `conf/app_config.yaml`; unset, the level resolves to `INFO`.
  - Dependencies: `juniper-logging>=0.1.1,<0.3.0` is new; `juniper-observability` moves to `>=0.5.0,<0.6.0` (was `<0.5.0`); `colorama` is dropped.
  - `requirements.lock` (62 pins, regenerated by the lockfile workflow with `--upgrade`): `juniper-observability` 0.4.4 -> 0.5.0, new pins `juniper-logging` 0.1.2 and `juniper-config-tools` 0.1.2 (juniper-logging's one dependency), `colorama` 0.4.6 removed. The upgrade also moved `juniper-service-core` 0.8.1 -> 0.8.2, `fastapi` 0.168.4 -> 0.170.4, `numpy` 2.5.5 -> 2.6.0, `anyio` 4.16.0 -> 4.17.0, `annotated-types` 0.8.0 -> 0.9.0 and `python-dotenv` 1.2.4 -> 1.2.5. The image stays on juniper-logging 0.1.2 until juniper-observability's next release: its 0.5.0 caps `juniper-logging<0.2.0`.
  - `src/tests/unit/test_logging_precedence.py` runs juniper-logging's precedence table (`juniper_logging.testing.precedence_cases`) against canopy, and CI's build job runs it again against the built wheel.
  - Docs that named `logs/system.log` now name the per-process file: `AGENTS.md`, `docs/QUICK_START.md`, `docs/USER_MANUAL.md`, `docs/ENVIRONMENT_SETUP.md`, `docs/DEVELOPER_CHEATSHEET.md`, `docs/AGENTS_REFERENCE.md`, `docs/ci_cd/CICD_REFERENCE.md`, `docs/deployment/KUBERNETES_DEPLOYMENT_PLAN.md`, `docs/demo/DEMO_MODE_MANUAL.md`, `docs/demo/DEMO_MODE_ENVIRONMENT_SETUP.md`, `docs/cascor/CASCOR_BACKEND_MANUAL.md`, `docs/cascor/CASCOR_BACKEND_QUICK_START.md`, `docs/redis/REDIS_INTEGRATION_QUICK_START.md` and `docs/cassandra/CASSANDRA_INTEGRATION_QUICK_START.md`.

### Removed

- `conf/logging_config.yaml`, which nothing read after the move above, with its entries in the Dockerfile, in `publish-image.yml`'s `paths` filter and in four `conf/get_*.conf` files and `util/script_template.bash`.
- `ColoredFormatter`, and the `colorama` dependency.

### Fixed

- **`PerformanceLogger` initializes the `CascorLogger` it is.** It subclasses `CascorLogger` but never called its `__init__`, so an instance had no `name` or `logger` and every inherited method (`info`, `warning`, ...) raised `AttributeError`; only `time_operation` and `log_memory_usage`, which go through `base_logger`, worked. It now initializes itself on its base logger's name (CodeQL alert 205, open since 2026-04-30).

---

## Upgrade Notes

- A reader of `logs/system.log`, `logs/training.log` or `logs/ui.log` must read `juniper_canopy.<pid>.log` under `$XDG_STATE_HOME/juniper/juniper-canopy/logs` (custom mode), or stdout (12-factor mode: the image, Kubernetes, a journal-connected unit). A text record no longer names its category; a JSON record does, in `logger`.
- Remove `CASCOR_CONSOLE_LOG_LEVEL`, `CASCOR_FILE_LOG_LEVEL` and the `console.level` / `file.level` keys of `conf/app_config.yaml`: a process has one level. The `logging` section is six flat keys (`level`, `mode`, `format`, `console`, `dir`, `file`).
- Check every level value against the table; an unknown name was read as INFO and is now an error.
- Canopy no longer rotates its application log: each process writes one file, and a restart starts a new one. Prune the log directory by other means.
- The audit log stays `logs/audit.log` in custom mode and goes to stdout, marked `[audit]`, in 12-factor mode.
- A deployment that relied on the image's `JUNIPER_CANOPY_LOG_LEVEL=INFO` outranking `JUNIPER_LOG_LEVEL` must set `JUNIPER_CANOPY_LOG_LEVEL` itself.

### Rollback Instructions

`pip install juniper-canopy==0.11.0` (which needs `juniper-observability<0.5.0`), or pin the `0.11.0` image.

---

## Known Issues

- juniper-observability 0.5.0 caps `juniper-logging<0.2.0`, so juniper-logging 0.2.x installs beside canopy only with juniper-observability 0.5.1. The image runs juniper-logging 0.1.2 and juniper-observability 0.5.0 (`requirements.lock`).
- On 2026-12-30 PyPI serves juniper-observability 0.5.0; 0.5.1 (Release `juniper-observability-v0.5.1`, cut 2026-12-30) waits at its `pypi` gate.
- juniper-ml's five end-to-end drivers were not rerun against 0.12.0. Their needles were checked against the new record levels by inspection only.
- Against a juniper-cascor older than juniper-cascor#836, "Candidate Weights Kept" shows Last epoch, and an apply drops the key and reports it in `skipped`.

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-canopy/blob/v0.12.0/CHANGELOG.md)
- [GitHub Release](https://github.com/pcalnon/juniper-canopy/releases/tag/v0.12.0)
- [PyPI](https://pypi.org/project/juniper-canopy/0.12.0/)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-canopy_v0.12.0.md`
