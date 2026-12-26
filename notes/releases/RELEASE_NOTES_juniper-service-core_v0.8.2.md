# juniper-service-core v0.8.2 Release Notes

**Release Date:** 2026-12-26
**Version:** 0.8.2
**Release Type:** PATCH

---

## Overview

`juniper-service-core` v0.8.2 is a patch with one fix: the worker connection limiter, `ConnectionRateLimiter`, admits a new source exactly `burst` times. At `burst_size=1` it refused a new source's first connection. No API, behaviour at other burst sizes, or dependency changes; `requires_dist` is unchanged from 0.8.1.

---

## Release Summary

- **Release type:** PATCH
- **Primary focus:** bug fixes
- **Breaking changes:** NO
- **Package:** `juniper-service-core` v0.8.2

---

## What's New

### Fixed

- **`ConnectionRateLimiter` admits a new source `burst` times, not one fewer** (juniper-ml#3125). `allow` read `now`
  before it built a new source's `_TokenBucket`, whose dataclass default stamped `last_refill` with a later clock
  reading, so the first `consume(now)` saw a negative elapsed time and slightly fewer than `burst` tokens. At
  `burst_size=1` the first connection from every new source was refused (an immediate retry was admitted). The bucket
  is now stamped with the same `now`. juniper-cascor's own copy had the same bug (pcalnon/juniper-cascor#827).

---

## Known Issues

- **No published Juniper service constructs this class today.** juniper-cascor, the only service that rate-limits worker connections, builds its own copy (`api.workers.security.ConnectionRateLimiter`), fixed separately in juniper-cascor 0.16.1 (pcalnon/juniper-cascor#828). This release matters to code that builds `juniper_service_core.ConnectionRateLimiter` directly.
- **No consumer floors 0.8.2.** juniper-cascor 0.16.x floors `juniper-service-core>=0.8.1,<0.9.0`, so `pip install -U juniper-cascor` keeps an environment's 0.8.1; `pip install -U juniper-service-core` moves it.

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-ml/blob/juniper-service-core-v0.8.2/juniper-service-core/CHANGELOG.md)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-service-core_v0.8.2.md`
