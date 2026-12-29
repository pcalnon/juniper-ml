# juniper-cascor v0.17.0 Release Notes

**Release Date:** 2026-12-29
**Version:** 0.17.0
**Release Type:** MINOR

---

## Overview

`juniper-cascor` v0.17.0 adopts juniper-logging, phase 2 of the Juniper logging plan (juniper-ml `notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`), and carries the candidate-training changes merged since 0.16.1. A service under systemd, Kubernetes or a container now writes stdout only; elsewhere each process writes its own log file. Every record carries an ISO 8601 UTC timestamp, each candidate logs at its own level, and `JUNIPER_CASCOR_LOG_LEVEL` outranks the logging YAML. **A default run's results change**: a trained candidate now keeps the weights of its best epoch (`candidate_weight_selection`, default `"best"`; set `"last"` for the old results). Remote workers now get the network's candidate patience and convergence threshold, and a remote winner no longer ends growth.

---

## Release Summary

- **Release type:** MINOR
- **Primary focus:** logging (phase 2), candidate weight selection, remote-worker fixes
- **Breaking changes:** YES, in default results (`candidate_weight_selection`) and in log output (timestamp, file name, levels). No API removal
- **Package:** `juniper-cascor` v0.17.0, tag `v0.17.0`
- **New dependency:** `juniper-logging>=0.1.1,<0.2.0` (stdlib-only)

---

## What's New

### Added

- **`candidate_weight_selection`** (juniper-cascor#836, #837; design note `notes/JUNIPER_2026-12-24_JUNIPER-CASCOR_CANDIDATE-OBJECTIVE-AND-OPTIMIZER-METAPARAMETERS-DESIGN.md` §11). `"best"`, the default, returns the weights of the epoch at which a candidate's absolute correlation was highest; `"last"` returns the old weights, bit for bit. Settable on `POST /v1/network`, at start, at runtime (`PATCH /v1/training/params`, WebSocket `set_params`), in snapshots and in an experiment file's `training.params`.
- **Two logging modes** (juniper-cascor#848; LR-02, LR-07, LR-37). `JUNIPER_CASCOR_LOG_MODE`: `12factor`, the default under systemd, Kubernetes or a container, writes stdout only; `custom`, the default elsewhere, writes the console and `juniper_cascor.<pid>.log`.
- **STATUS (22)**, class setters and getters for every logging setting, and `Logger.bind` for per-object loggers (juniper-cascor#846, #847).

### Changed

- **A default run is no longer bit-identical to 0.16.x** wherever a candidate's correlation fell before training stopped (`candidate_weight_selection`). A `"best"` pool trains locally, with a warning, while any connected worker predates the setting (juniper-cascor-worker 0.7.0 or earlier, or a worker on juniper-cascor-model 0.1.x).
- **Logging settings resolve when used, through LR-31's eight layers** (juniper-cascor#846, #851): setter, `JUNIPER_CASCOR_LOG_<PARAM>` (and the deprecated `CASCOR_LOG_LEVEL`), `JUNIPER_LOG_<PARAM>`, the logging YAML, a project config mapping, cascor's constants, juniper-logging's defaults. A test runs juniper-logging's table against `src/`, the package and the built wheel.
- **One log file per process, one rotation owner** (juniper-cascor#848; LR-43, LR-44): `juniper_cascor.<pid>.log`, 10 MB by 5 files, replaces the shared `juniper_cascor.log`. The service's console moves to stdout.
- **`JUNIPER_CASCOR_LOG_LEVEL` outranks the logging YAML**, which moves to `src/log_config/logging_config.yaml` and ships in the wheel and the image (juniper-cascor#848).
- **ISO 8601 UTC timestamps with milliseconds** on every text path, the service included (juniper-cascor#849; LR-50, LR-53). juniper-ml's log readers accept both shapes since juniper-ml#3176.
- **Each `CandidateUnit` logs at its own level** and no longer moves the class level (juniper-cascor#847; LR-21).
- **A candidate's four per-epoch records are DEBUG**, and a training call's `display_frequency` decides its progress records (juniper-cascor#850; LR-64, LR-65).

### Fixed

- **A network trained with remote workers no longer stops growing when a remote candidate wins a pool** (juniper-cascor#842). The rebuilt unit carried a correlation of 0.0.
- **Remote workers train with the network's candidate patience and convergence threshold** (juniper-cascor#844, juniper-cascor-worker#263). A pool off the defaults goes remote only when every worker lists both in `candidate_controls`.
- **The sequential fallback of a failed parallel pool trains with the pool's candidate settings.**
- **A `LogConfig` logger's `.verbose()`, `.trace()` and `.fatal()` reach its handlers** (juniper-cascor#833, cascor#679).

---

## Upgrade Notes

- `pip install -U juniper-cascor` installs juniper-logging. No other floor moves.
- **To keep 0.16.x's results**, set `candidate_weight_selection: "last"`.
- Under systemd, Kubernetes or a container no log file is written unless `JUNIPER_CASCOR_LOG_MODE=custom`; read the journal or the container's stdout instead.
- Log parsers matching `(YYYY-MM-DD HH:MM:SS)`, `juniper_cascor.log`, or the four per-epoch candidate records at INFO need updating.
- juniper-cascor-worker 0.8.0 or later applies `"best"` remotely; older workers take `"last"` pools only.

### Rollback Instructions

Pin `juniper-cascor==0.16.1` (image `0.16.1`), which trains with its last weights.

---

## Known Issues

- None known.

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-cascor/blob/v0.17.0/CHANGELOG.md)
- [GitHub Release](https://github.com/pcalnon/juniper-cascor/releases/tag/v0.17.0)
- [PyPI](https://pypi.org/project/juniper-cascor/0.17.0/)
- Pull requests: juniper-cascor#831 to #851; juniper-ml#3176
- Archive target: `notes/releases/RELEASE_NOTES_juniper-cascor_v0.17.0.md`
