# juniper-cascor-model v0.3.1 Release Notes

**Release Date:** 2026-12-30
**Version:** 0.3.1
**Release Type:** PATCH

---

## Overview

`juniper-cascor-model` v0.3.1 is a patch that lets juniper-logging 0.2.x install beside the package: the requirement is `juniper-logging>=0.1.1,<0.3.0`, where 0.3.0 capped `<0.2.0`. It is release 3 of the nine that follow phase 3 of juniper-ml's logging plan (`notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md` §3.1). The package also gains one constant that nothing in it reads. `CandidateUnit` trains as in 0.3.0.

---

## Release Summary

- **Release type:** PATCH
- **Primary focus:** new features, behavioural changes
- **Breaking changes:** NO
- **Package:** `juniper-cascor-model` v0.3.1, tag `juniper-cascor-model-v0.3.1` on pcalnon/juniper-cascor

---

## What's New

### Added

- **`cascor_constants` carries `_PROJECT_MODEL_CANDIDATE_RESULT_MAX_WEIGHT_MAGNITUDE` (20.0)**, the mirror of the
  bound juniper-cascor's two candidate result checks use from 0.17.1 (juniper-cascor#856; design note
  `notes/JUNIPER_2026-12-29_JUNIPER-CASCOR_CANDIDATE-WEIGHT-BOUND.md`). Nothing in this package reads it:
  `CandidateUnit` trains as in 0.3.0.

### Changed

- **`juniper-logging` is admitted up to `<0.3.0`** (was `<0.2.0`). juniper-logging 0.2.0 changes one thing: an unset
  mode is `12factor` under systemd only when `JOURNAL_STREAM` names the process's own stdout or stderr, so a process
  that merely inherited `INVOCATION_ID` (an IDE terminal, an agent session, a `nohup` launch) defaults to `custom`.
  No code here changes, and every route that names a mode still outranks the default. Under `<0.2.0`, pip could not
  install juniper-logging 0.2.0 beside this package.

---

## Upgrade Notes

- `pip install -U juniper-cascor-model` moves the package and nothing else: the floor is unchanged, so pip keeps the juniper-logging the environment holds. To move to the 0.2 line afterwards, `pip install -U juniper-logging`.
- With juniper-logging 0.2.x installed, an unset mode is `12factor` under systemd only when `JOURNAL_STREAM` names the process's own stdout or stderr. A process that merely inherited `INVOCATION_ID` (an IDE terminal, an agent session, a `nohup` launch) defaults to `custom` and writes its log file. A mode named by any route still outranks the default.

### Rollback Instructions

`pip install juniper-cascor-model==0.3.0` (which needs `juniper-logging<0.2.0`).

---

## Known Issues

- None known at time of release.

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-cascor/blob/juniper-cascor-model-v0.3.1/juniper-cascor-model/CHANGELOG.md)
- [GitHub Release](https://github.com/pcalnon/juniper-cascor/releases/tag/juniper-cascor-model-v0.3.1)
- [PyPI](https://pypi.org/project/juniper-cascor-model/0.3.1/)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-cascor-model_v0.3.1.md`
