# juniper-cascor-model v0.3.0 Release Notes

**Release Date:** 2026-12-27
**Version:** 0.3.0
**Release Type:** MINOR

---

## Overview

`juniper-cascor-model` v0.3.0 moves the candidate-training package's logger onto juniper-logging, phase 2 of the Juniper logging plan (juniper-ml `notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`). Each `CandidateUnit` now logs at its own level, every setting follows one eight-layer precedence that a test checks against the built wheel, a worker under systemd writes stdout instead of a shared file, and an INFO run no longer writes four records per candidate per epoch. Training results do not change: weights, correlations and the training paths are untouched.

> **Status:** BETA – the import names, `CandidateUnit`'s constructor and `train_detailed`'s return are unchanged. `train` and `train_detailed` take `display_frequency=None`; the log output changes shape (below).

---

## Release Summary

- **Release type:** MINOR
- **Primary focus:** logging (juniper-logging adoption, per-unit levels, modes, timestamps, precedence)
- **Breaking changes:** none in the API. Log output changes: ISO 8601 UTC timestamps, one file per process, four per-epoch records at DEBUG
- **Package:** `juniper-cascor-model` v0.3.0, tag `juniper-cascor-model-v0.3.0` on pcalnon/juniper-cascor
- **New dependency:** `juniper-logging>=0.1.1,<0.2.0` (stdlib-only, plus juniper-config-tools)

### Why 0.3.0, not the plan's 0.2.0

The logging plan's §3 names this release 0.2.0. PyPI already serves 0.2.0 (2026-12-27, candidate weight selection, from another work arc), so phase 2 ships as the next minor. juniper-cascor-worker's phase 2 release becomes 0.9.0 for the same reason.

---

## What's New

### Added

- **`Logger.bind(name, level=...)` and `BoundLogger`** (juniper-cascor#847; LR-21, LR-86). A bound logger reads its own level and falls back to the class for every other setting. Each `CandidateUnit` binds one.
- **STATUS (22)** joins the level table, with `Logger.status()` and `Logger.STATUS` (juniper-cascor#846; LR-10). The table is juniper-logging's: TRACE 1, VERBOSE 5, DEBUG 10, INFO 20, STATUS 22, AUDIT 25, WARNING 30, ERROR 40, CRITICAL 50, FATAL 60.
- **Class setters and getters** for the directory, file, mode, format and console, beside `set_level` (juniper-cascor#846; LR-20).
- **Two logging modes** (juniper-cascor#848; LR-02, LR-07, LR-37). `JUNIPER_CASCOR_LOG_MODE` chooses: `12factor`, the default under systemd, Kubernetes or a container, writes stdout only and opens no file; `custom`, the default elsewhere, writes the console and `juniper_cascor.<pid>.log`.

### Changed

- **A unit's level is its own** (juniper-cascor#847). Building a unit no longer calls `Logger.set_level`, so it no longer moves the class level or another unit's: a unit built at WARNING after one at INFO prints no INFO (15 lines in 5 epochs under 0.2.0). `CandidateUnit__log_level_name=None`, the new default, follows the class level.
- **Settings resolve when used, through LR-31's eight layers** (juniper-cascor#846, #851; LR-31 to LR-33). Object setter, class setter, `JUNIPER_CASCOR_LOG_<PARAM>` (and the deprecated `CASCOR_LOG_LEVEL`), `JUNIPER_LOG_<PARAM>`, the logging YAML, a project config mapping, cascor's constants, juniper-logging's defaults. A variable set after import applies; a setter outranks it. `tests/test_logging_precedence.py` runs juniper-logging's table against the package and, in CI, the installed wheel.
- **One file per process, one rotation owner** (juniper-cascor#848; LR-43, LR-44). `juniper_cascor.<pid>.log`, rotated at 10 MB with 5 backups, replaces one `juniper_cascor.log` that every process appended to. An installed copy writes under `$XDG_STATE_HOME/juniper/juniper-cascor/logs/`.
- **`JUNIPER_CASCOR_LOG_LEVEL` outranks the logging YAML**, which now ships inside the package (juniper-cascor#848).
- **ISO 8601 UTC timestamps with milliseconds** (juniper-cascor#849; LR-50, LR-53): `(2026-09-22 03:27:56)` local becomes `(2026-09-22T03:27:56.045Z)`. juniper-ml's log readers accept both since juniper-ml#3176.
- **A candidate's four per-epoch records are DEBUG** (juniper-cascor#850; LR-64): `Forward pass`, `Calculating correlation`, `Correlation result`, `Final correlation effectiveness`. At INFO a pool of 16 candidates over 400 epochs wrote about 25,600 of them. The progress record (`Epoch N - Norm Output`) stays INFO.
- **A training call's `display_frequency` decides its progress records** (juniper-cascor#850; LR-65). `train_detailed` used the unit's value whatever the call passed. `None`, the new default, uses the unit's.
- `Logger.set_level(<number>)` sets that level (it fell back to the default), and an unknown value in a logging variable prints one stderr line instead of passing silently.

### Kept (LR-23)

`Logger._log_level`, `_logging_file`, `_logging_file_path` and `_logging_file_name` still read and assign; assigning pins the class setting and `del` clears it. `_level_logger_config` and `_level_logger_name` stay readable, assignable and inert, as since 0.1.1.

---

## Consumers told before release (LR-23)

juniper-cambium imports this package, so its session was told before the release. The message, sent 2026-12-27 22:21Z to thread T-01a2b1b3-1083-77c1-a70e-f2d7cdd875ff (the juniper-cambium session) from the logging phase 2 thread, verbatim:

> LR-23 notice from the logging phase 2 thread (https://ampcode.com/threads/T-01a2b96f-d4c1-71d5-acd6-f81e231b35ae): juniper-cascor-model's next release changes the logger that juniper-cambium's adapter touches. No reply is needed unless something below breaks you.
>
> **Version.** PyPI already holds 0.2.0 (best-epoch selection, from T-01a2b2d2), so phase 2 ships as **juniper-cascor-model 0.3.0**. Cambium pins `juniper-cascor-model>=0.1.0,<0.2.0` (juniper-cambium-model/pyproject.toml), so neither release reaches you until you raise that cap.
>
> **What changes for `juniper_cambium_model/cascor_candidates.py` `contained_cascor_state`:**
> 1. `Logger._log_level`, `_logging_file`, `_logging_file_path` and `_logging_file_name` become class properties (cascor#846, merged). Reading gives the level resolved now (juniper-logging: env `JUNIPER_CASCOR_LOG_LEVEL` / legacy `CASCOR_LOG_LEVEL`, then defaults). Assigning pins an explicit class level, and `del` clears the pin. So your restore `Logger._log_level = saved` still works, but afterwards the class keeps that level pinned and no longer follows a later env change. To restore exactly, use `Logger._log_level = saved` only if it was pinned before; otherwise `del Logger._log_level`. Or call `Logger.refresh_settings()`.
> 2. `_level_logger_config` and `_level_logger_name` stay readable and assignable and still do nothing, as since 0.1.1.
> 3. Each CandidateUnit gets its own logger through `Logger.bind("candidate_unit", level)` (cascor#847). The level passed to its constructor (`CandidateUnit__log_level_name`, your `quiet_level`) applies to that unit only, and **a unit no longer sets the class level**. When the level is left as None, the unit inherits the class level. Your raise of the two inert attributes is now redundant; the constructor kwarg alone quiets the pool.
> 4. New dependency `juniper-logging>=0.1.1,<0.2.0` (stdlib-only plus juniper-config-tools). A new level STATUS (22) sits between INFO and AUDIT.
> 5. Log files: custom mode writes one file per process, `juniper_cascor.<pid>.log`, rotating as `.log.N`. 12-factor mode (the default under systemd, or when `INVOCATION_ID` / `JOURNAL_STREAM` is set) writes stdout only, with no file. `JUNIPER_CASCOR_LOG_MODE` overrides it.
> 6. Timestamps change from `(YYYY-MM-DD HH:MM:SS)` to ISO UTC `(YYYY-MM-DDTHH:MM:SS.mmmZ)`.
> 7. Per-epoch candidate records (Forward pass, Calculating correlation, Correlation result, Final correlation effectiveness) move from INFO to DEBUG, and `train_detailed(display_frequency=)` decides that call's progress records.
>
> Results do not change: weights, correlations and the training paths are untouched. I'm recording this notice in the 0.3.0 release notes.

The session did not reply (none was asked for). It confirmed the `<0.2.0` cap and changed nothing in juniper-cambium: "It belongs with whichever change raises the cap."

---

## Upgrade Notes

`pip install -U juniper-cascor-model` moves an environment to 0.3.0 and installs juniper-logging. juniper-cascor-worker 0.7.0 and 0.8.0 accept it (`>=0.1.1`, uncapped) and train as before: they pass each unit its level and the same `display_frequency` to the constructor and the call.

- A log parser that matches the old `(YYYY-MM-DD HH:MM:SS)` stamp, the file name `juniper_cascor.log`, or the four per-epoch records at INFO needs updating.
- Under systemd, Kubernetes or a container no file is written unless `JUNIPER_CASCOR_LOG_MODE=custom` is set.
- A caller that restores `Logger._log_level` after changing it pins the class level; `del Logger._log_level` or `Logger.refresh_settings()` restores it exactly.

### Rollback Instructions

`pip install juniper-cascor-model==0.2.0`. Nothing in 0.3.0's API is required by a released worker.

---

## Known Issues

- None known.

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-cascor/blob/juniper-cascor-model-v0.3.0/juniper-cascor-model/CHANGELOG.md)
- [GitHub Release](https://github.com/pcalnon/juniper-cascor/releases/tag/juniper-cascor-model-v0.3.0)
- [PyPI](https://pypi.org/project/juniper-cascor-model/0.3.0/)
- Pull requests: juniper-cascor#846 to #851; juniper-ml#3176
- Plan: juniper-ml `notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md` §2 (phase 2) and §3
- Archive target: `notes/releases/RELEASE_NOTES_juniper-cascor-model_v0.3.0.md`
