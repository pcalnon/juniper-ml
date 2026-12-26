# juniper-cascor v0.16.1 Release Notes

**Release Date:** 2026-12-26
**Version:** 0.16.1
**Release Type:** PATCH

---

## Overview

`juniper-cascor` v0.16.1 is a patch with one fix: the worker connection rate limiter admits a new source exactly `burst` times (cascor#827, fixed by #828). At `JUNIPER_CASCOR_WORKER_RATE_LIMIT_BURST_SIZE=1` it refused a new source's first connection. No dependency floor moves; `requires_dist` is expected to equal 0.16.0's. The tag also carries #829, which corrects the `CPUQuota` line of the systemd unit `scripts/juniper-cascor.service`.

---

## Release Summary

- **Release type:** PATCH
- **Primary focus:** bug fixes
- **Breaking changes:** NO
- **Package:** `juniper-cascor` v0.16.1

---

## What's New

### Fixed

- **The worker connection rate limiter admits a new source `burst` times, not one fewer** (cascor#827).
  `ConnectionRateLimiter.allow` read `now` before it built a new source's bucket, whose dataclass default stamped it
  with a later clock reading, so the first `consume(now)` saw a negative elapsed time and slightly fewer than `burst`
  tokens. At `JUNIPER_CASCOR_WORKER_RATE_LIMIT_BURST_SIZE=1` the first connection from every new source was refused
  (an immediate retry was admitted). The bucket is now stamped with the same `now`. The limiter is off by default.

---

## Known Issues

- **The limiter is off by default** (`JUNIPER_CASCOR_WORKER_RATE_LIMIT_ENABLED=false`, burst 3 when enabled), so only a deployment that enables it with burst 1 saw the bug; the fix changes nothing else.
- **juniper-service-core carries its own copy of the limiter**, fixed in juniper-service-core 0.8.2 (pcalnon/juniper-ml#3129). cascor builds its own copy, so this release does not depend on 0.8.2, and its floor stays `juniper-service-core>=0.8.1,<0.9.0`.

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-cascor/blob/v0.16.1/CHANGELOG.md)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-cascor_v0.16.1.md`
