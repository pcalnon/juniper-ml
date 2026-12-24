# juniper-service-core v0.8.1 Release Notes

**Release Date:** 2026-12-24
**Version:** 0.8.1
**Release Type:** PATCH

---

## Overview

`juniper-service-core` v0.8.1 is a patch with one fix and no new API: a remote worker that disconnects from the shared worker pool (`/ws/workers`) is logged at INFO as a disconnect, not at ERROR with a traceback. juniper-cascor serves its `/ws/v1/workers` from this pool by default since 0.15.0, so its logs carried one such ERROR for every worker that left.

---

## Release Summary

- **Release type:** PATCH
- **Primary focus:** bug fixes
- **Breaking changes:** NO
- **Package:** `juniper-service-core` v0.8.1

---

## What's New

### Fixed

- **A worker that disconnects is logged as a disconnect, not as an unexpected error** (juniper-ml#3072). The
  `/ws/workers` message loop and its attachment-frame loop read with Starlette's raw `receive()`, which returns the
  peer's `websocket.disconnect` message instead of raising; the loop then called `receive()` again, and Starlette's
  `RuntimeError` reached the session's `except Exception`. So every disconnect was logged at `ERROR` (`Unexpected error
  in worker stream for <id>`, with a traceback), and one that came mid-result, where an attachment frame was due, was
  first logged as `Expected binary frame for <name>, got text`. Both loops now read through `_receive`, which raises
  `WebSocketDisconnect` on that message, so the session logs INFO `Worker <id> disconnected`. The cleanup is unchanged:
  it already ran in `finally`, requeuing the worker's tasks and deregistering it. Found by the stage 4 soak of
  `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md`, which logged 42 such `ERROR`s per
  run. `tests/test_worker_disconnect_is_not_an_error.py` drives both cases through Starlette's `TestClient`, since the
  scripted sockets of the other stream tests raise `WebSocketDisconnect` themselves.

---

## Known Issues

- **juniper-cascor 0.15.0 still runs 0.8.0.** Its floor (`>=0.8.0,<0.9.0`) admits 0.8.1, so `pip install -U juniper-service-core` in its environment picks the fix up, but its image and its `requirements.lock` pin 0.8.0 until a cascor release moves the lock.
- **juniper-cascor's `own` pool keeps the bug.** With `JUNIPER_CASCOR_REMOTE_WORKERS_POOL=own`, cascor serves workers from its own copy of the stream, which this release does not touch; stage 5 of `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md` deletes that copy.
- **Most published consumers cap `<0.8.0`** (juniper-canopy 0.10.0, juniper-data 0.18.0, juniper-recurrence 0.9.x), so they stay on the 0.7.x line and are unaffected.

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-ml/blob/juniper-service-core-v0.8.1/juniper-service-core/CHANGELOG.md)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-service-core_v0.8.1.md`
