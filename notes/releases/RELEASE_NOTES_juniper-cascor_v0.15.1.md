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
- **No published juniper-ml extra reaches 0.15.x yet.** As with 0.15.0, the `juniper-service-core>=0.8.0,<0.9.0` floor cannot share an environment with juniper-canopy 0.10.0, juniper-data 0.18.0 or juniper-recurrence 0.9.1, which cap `<0.8.0`, so `juniper-ml[servers]` and `[all]` still resolve cascor 0.14.0. `pip install juniper-cascor[api]` alone resolves 0.15.1.

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-cascor/blob/v0.15.1/CHANGELOG.md)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-cascor_v0.15.1.md`
