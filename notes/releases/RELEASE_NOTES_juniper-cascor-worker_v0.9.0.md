# juniper-cascor-worker v0.9.0 Release Notes

**Release Date:** 2026-12-29
**Version:** 0.9.0
**Release Type:** MINOR

---

## Overview

`juniper-cascor-worker` v0.9.0 is the worker release in phase 2 of juniper-ml's logging plan (`notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`). It floors juniper-cascor-model 0.3.0, whose candidate logs through juniper-logging. Each remote candidate now logs at the level the worker passes it, without moving the level of any other unit, and its records carry ISO 8601 UTC timestamps. The worker's own code and wire protocol are unchanged.

> **Status:** BETA – the wire protocol is unchanged from 0.8.0.

---

## Release Summary

- **Release type:** MINOR (a dependency floor moves)
- **Primary focus:** logging, through juniper-cascor-model 0.3.0
- **Breaking changes:** NO in the API; log output changes (timestamps, levels, file name)
- **Package:** `juniper-cascor-worker` v0.9.0, tag `v0.9.0` on pcalnon/juniper-cascor-worker
- **New transitive dependency:** `juniper-logging` 0.1.1 (stdlib-only)

---

## What's New

### Changed

- **The worker floors `juniper-cascor-model>=0.3.0`**, was `>=0.1.1`, and both locks pin 0.3.0, was 0.2.0 (juniper-cascor-worker#266). Under 0.3.0:
  - each `CandidateUnit` binds its own logger, so the `CandidateUnit__log_level_name` the worker passes is the level that unit logs at, and it no longer sets the class level. A unit built at WARNING after one at INFO prints no INFO record (15 in 5 epochs under 0.2.0);
  - a candidate's four per-epoch records (`Forward pass`, `Calculating correlation`, `Correlation result`, `Final correlation effectiveness`) are DEBUG;
  - every text record carries an ISO 8601 UTC timestamp with milliseconds;
  - the log file is `juniper_cascor.<pid>.log` under `$XDG_STATE_HOME/juniper/juniper-cascor/logs/`, and under systemd, Kubernetes or a container no file is written: records go to stdout (`JUNIPER_CASCOR_LOG_MODE=custom` restores the file).
- **Both locks pin juniper-logging 0.1.1**, the model's new dependency. No other pin moves.
- The floor also means every installed worker applies `"best"` as well as `"last"`; 0.8.0 on juniper-cascor-model 0.1.1 applied `"last"` only.

---

## Upgrade Notes

`pip install -U juniper-cascor-worker` moves juniper-cascor-model to 0.3.0 and installs juniper-logging. Log parsers that match the old `(YYYY-MM-DD HH:MM:SS)` timestamp, the shared `juniper_cascor.log`, or the four per-epoch records at INFO need updating; juniper-ml's readers accept both timestamp shapes since juniper-ml#3176.

### Rollback Instructions

`pip install juniper-cascor-worker==0.8.0 juniper-cascor-model==0.2.0`.

---

## Known Issues

- None known.

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-cascor-worker/blob/v0.9.0/CHANGELOG.md)
- [GitHub Release](https://github.com/pcalnon/juniper-cascor-worker/releases/tag/v0.9.0)
- [PyPI](https://pypi.org/project/juniper-cascor-worker/0.9.0/)
- juniper-cascor-model 0.3.0 notes: `notes/releases/RELEASE_NOTES_juniper-cascor-model_v0.3.0.md`
