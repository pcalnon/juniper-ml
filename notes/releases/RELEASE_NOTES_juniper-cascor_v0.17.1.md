# juniper-cascor v0.17.1 Release Notes

**Release Date:** 2026-12-30
**Version:** 0.17.1
**Release Type:** PATCH

---

## Overview

`juniper-cascor` v0.17.1 is a patch, release 4 of the nine that follow phase 3 of juniper-ml's logging plan (`notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md` §3.1). It lets juniper-logging 0.2.x install beside the service (`juniper-logging>=0.1.1,<0.3.0`, where 0.17.0 capped `<0.2.0`), and it carries the one other change merged since 0.17.0: a trained candidate whose largest weight or bias exceeds 20 is refused by the local and the remote result check alike (juniper-cascor#856).

---

## Release Summary

- **Release type:** PATCH
- **Primary focus:** behavioural changes
- **Breaking changes:** NO in the API. A candidate with a weight or bias above 20 is now refused; 0.17.0 accepted up to 100 remotely and 1000 locally
- **Package:** `juniper-cascor` v0.17.1, tag `v0.17.1` on pcalnon/juniper-cascor

---

## What's New

### Changed

- **`juniper-logging` is admitted up to `<0.3.0`** (was `<0.2.0`), here and in juniper-cascor-model. juniper-logging
  0.2.0 changes one thing: an unset mode is `12factor` under systemd only when `JOURNAL_STREAM` names the process's
  own stdout or stderr, so a process that merely inherited `INVOCATION_ID` (an IDE terminal, an agent session, a
  `nohup` launch) defaults to `custom` and writes its log file. No code here changes, and every route that names a
  mode still outranks the default. Under `<0.2.0`, pip could not install juniper-logging 0.2.0 beside juniper-cascor.
  Both locks were regenerated before 0.2.0 was published, so the image still runs the 0.1 line: `juniper-logging`
  0.1.1 -> 0.1.2 and `juniper-config-tools` 0.1.1 -> 0.1.2 (packaging patches, the same wheel code), `anyio`
  4.16.0 -> 4.17.0 and `fastapi` 0.170.1 -> 0.170.4.
- **A trained candidate whose largest weight or bias exceeds 20 is refused, by the local and the remote result check
  alike.** One constant, `_PROJECT_MODEL_CANDIDATE_RESULT_MAX_WEIGHT_MAGNITUDE` (also in juniper-cascor-model's
  copy), replaces the remote check's 100 and the local check's 1000. The remote check now covers the bias, as the
  local one did, and the local warning fires above 10, half the bound. No ordinary run measured comes near it: the
  largest weight across the golden and unit suites, the service at the REST defaults (local and with a remote worker)
  and the direct CLI spiral run was 2.4. A refused candidate still stalls its round (300 s locally; remotely the
  worker drops out of the pool), as before. Design note `notes/JUNIPER_2026-12-29_JUNIPER-CASCOR_CANDIDATE-WEIGHT-BOUND.md`.

---

## Upgrade Notes

- `pip install -U juniper-cascor` keeps the juniper-logging the environment holds (the floor is unchanged). To move to the 0.2 line afterwards, `pip install -U juniper-logging juniper-observability`: juniper-cascor requires `juniper-observability>=0.4.4`, and 0.5.0 caps `juniper-logging<0.2.0`, so the environment needs juniper-observability 0.5.1 (or one below 0.5.0, which does not depend on juniper-logging).
- The image runs juniper-logging 0.1.2 (both locks pin it), so its default mode is unchanged.
- No measured run comes near the new weight bound: the largest weight across the golden and unit suites, the service at the REST defaults and the direct CLI spiral run was 2.4 (design note `notes/JUNIPER_2026-12-29_JUNIPER-CASCOR_CANDIDATE-WEIGHT-BOUND.md` in juniper-cascor).

### Rollback Instructions

`pip install juniper-cascor==0.17.0`, or pin the `0.17.0` image.

---

## Known Issues

- On 2026-12-30 PyPI serves juniper-observability 0.5.0; 0.5.1 (Release `juniper-observability-v0.5.1`, cut 2026-12-30) waits at its `pypi` gate.
- A refused candidate still stalls its round (300 s locally; remotely the worker drops out of the pool), as in 0.17.0.
- The fix for security audit finding SEC-F35 (juniper-cascor#863: `GET /v1/health/live` returned an exception's text in its 503 body) merged after this release's commit and is not in 0.17.1.

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-cascor/blob/v0.17.1/CHANGELOG.md)
- [GitHub Release](https://github.com/pcalnon/juniper-cascor/releases/tag/v0.17.1)
- [PyPI](https://pypi.org/project/juniper-cascor/0.17.1/)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-cascor_v0.17.1.md`
