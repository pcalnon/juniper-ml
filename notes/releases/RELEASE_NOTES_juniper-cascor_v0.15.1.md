# juniper-cascor v0.15.1 Release Notes

**Release Date:** 2026-12-24
**Version:** 0.15.1
**Release Type:** PATCH

---

## Overview

`juniper-cascor` v0.15.1 is a patch with no source change since 0.15.0. Its locks pin `juniper-service-core` 0.8.1, so the shared worker pool, which serves `/ws/v1/workers` by default since 0.15.0, logs a worker that disconnects at INFO (`Worker <id> disconnected`) instead of ERROR with a traceback. The image's lock moves only that pin, so the 0.15.1 image differs from 0.15.0's by this fix alone.

---

## Release Summary

- **Release type:** PATCH
- **Primary focus:** bug fixes
- **Breaking changes:** NO
- **Package:** `juniper-cascor` v0.15.1

---

## What's New

### Fixed

- **A remote worker that disconnects is logged as a disconnect, not as an unexpected error.** Both locks
  (`requirements.lock`, and `requirements-cpu.lock`, which the image installs) pin `juniper-service-core` 0.8.1, was
  0.8.0. Under 0.8.0 the shared worker pool, which serves `/ws/v1/workers` by default since 0.15.0, logged every
  worker disconnect at `ERROR` (`Unexpected error in worker stream for <id>`, with a traceback); 0.8.1 logs INFO
  `Worker <id> disconnected` (juniper-ml#3072, fixed by juniper-ml#3085). The requeue and deregister on disconnect
  are unchanged. The floor stays `>=0.8.0,<0.9.0`, and 0.8.1 declares the same dependencies as 0.8.0, so no other
  pin moves. The `own` pool (`JUNIPER_CASCOR_REMOTE_WORKERS_POOL=own`) keeps the same bug in its own copy, which
  stage 5 of juniper-ml's `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md` deletes.

### Changed

- **The image lock moves only `juniper-service-core`.** `requirements-cpu.lock`, which the image installs, differs from
  0.15.0's in that one pin. In `requirements.lock` the Dependabot updates merged since 0.15.0 (#807, #808, #811) also
  move `cuda-pathfinder` 1.10.1 -> 1.10.2.

---

## Known Issues

- **The `own` pool keeps the bug.** With `JUNIPER_CASCOR_REMOTE_WORKERS_POOL=own`, cascor serves workers from its own copy of the stream, which still logs each disconnect at ERROR; stage 5 of juniper-ml's `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md` deletes that copy.
- **A pip install can still resolve the juniper-service-core that has the bug.** 0.15.1 moved only the locks to 0.8.1, so the image carries the fix, but its floor stays `juniper-service-core>=0.8.0,<0.9.0` (its `requires_dist` equals 0.15.0's). `pip install juniper-cascor` into an environment that already holds 0.8.0, or `pip install -U juniper-cascor` over one, keeps 0.8.0 and its ERROR on every disconnect. Install `juniper-service-core>=0.8.1` alongside it. pcalnon/juniper-cascor#818 raises the floor to `>=0.8.1` for the next release.
- **`juniper-ml[servers]` reaches 0.15.1; `juniper-ml[all]` does not.** Measured on 2026-12-24 with a fresh `pip install --dry-run` on Python 3.14: since juniper-canopy 0.11.0, juniper-data 0.18.1 and juniper-recurrence 0.9.2 (all on PyPI 2026-12-24) admit service-core 0.8, `juniper-ml[servers]==0.11.7` resolves cascor 0.15.1 with service-core 0.8.1. `juniper-ml[all]==0.11.7` still resolves cascor 0.14.0, because 0.11.7's `[tools]` caps service-core `<0.8.0`. When 0.15.1 was cut, neither extra reached it. `pip install juniper-cascor[api]` alone resolves 0.15.1.

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-cascor/blob/v0.15.1/CHANGELOG.md)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-cascor_v0.15.1.md`
