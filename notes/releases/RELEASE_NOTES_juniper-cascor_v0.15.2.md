# juniper-cascor v0.15.2 Release Notes

**Release Date:** 2026-12-25
**Version:** 0.15.2
**Release Type:** PATCH

---

## Overview

`juniper-cascor` v0.15.2 is a patch with no source change. It publishes the `juniper-service-core>=0.8.1,<0.9.0` floor, so a pip install can no longer resolve service-core 0.8.0, which logs every remote worker disconnect as an ERROR with a traceback (juniper-ml#3072). 0.15.1 carried the fix only in its image locks. Both locks also move `juniper-data` 0.18.0 -> 0.18.1.

---

## Release Summary

- **Release type:** PATCH
- **Primary focus:** bug fixes
- **Breaking changes:** NO
- **Package:** `juniper-cascor` v0.15.2

---

## What's New

### Fixed

- **`pip install juniper-cascor` can no longer resolve the juniper-service-core that logs worker disconnects as
  errors.** The floor moves to `juniper-service-core>=0.8.1,<0.9.0`, was `>=0.8.0`. 0.15.1 moved only the locks to
  0.8.1, so the image carried the fix (juniper-ml#3072) while a pip install, or `pip install -U` over an environment
  that held 0.8.0, kept 0.8.0 and its `Unexpected error in worker stream` ERROR on every disconnect. 0.8.1 declares the
  same dependencies as 0.8.0.

### Changed

- **Both locks pin `juniper-data` 0.18.1, was 0.18.0.** The lockfile workflow re-resolved them when the floor above
  changed, and juniper-data 0.18.1 reached PyPI on 2026-12-24; it is the only pin that moves.

---

## Known Issues

- **The `own` pool keeps the bug.** With `JUNIPER_CASCOR_REMOTE_WORKERS_POOL=own`, cascor serves workers from its own copy of the stream, which still logs each disconnect at ERROR; stage 5 of juniper-ml's `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md` deletes that copy.
- **`juniper-ml[all]` does not reach 0.15.x.** `juniper-ml[all]==0.11.7` still resolves cascor 0.14.0, because 0.11.7's `[tools]` caps service-core `<0.8.0`; juniper-ml's `main` caps `<0.9.0`, so a juniper-ml release moves it. `juniper-ml[servers]==0.11.7` does reach 0.15.x (it resolved 0.15.1 with service-core 0.8.1 on 2026-12-24), and `pip install juniper-cascor[api]` alone resolves the latest.

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-cascor/blob/v0.15.2/CHANGELOG.md)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-cascor_v0.15.2.md`
