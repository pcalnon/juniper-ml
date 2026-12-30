# juniper-recurrence v0.11.0 Release Notes

**Release Date:** 2026-12-30
**Version:** 0.11.0
**Release Type:** MINOR

---

## Overview

`juniper-recurrence` v0.11.0 (the application) is PR 3.3 of juniper-ml's logging plan (`notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`), release 7 of the nine in its §3.1. The service logs through juniper-logging with or without the `[observability]` extra. It also carries two changes that are not part of the logging plan: `juniper-recurrence serve` binds `127.0.0.1` by default (SEC-F28, juniper-recurrence#288), and the image lock pins a fixed `certifi` and `urllib3` (SEC-F24, juniper-recurrence#287). `juniper-recurrence-model` and `juniper-recurrence-client` are not released with it.

---

## Release Summary

- **Release type:** MINOR
- **Primary focus:** behavioural changes, security hardening
- **Breaking changes:** YES: `serve` binds `127.0.0.1` by default (was `0.0.0.0`), records go to stdout in a different line, `Settings.log_level` and `log_format` default to `None`, and an unknown level or format stops startup. NO in the REST API
- **Package:** `juniper-recurrence` v0.11.0, tag `juniper-recurrence-v0.11.0` on pcalnon/juniper-recurrence

---

## What's New

### Changed

- **Logging runs on juniper-logging** (PR 3.3 of juniper-ml's logging plan,
  `notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`; LR-01, LR-02, LR-10).
  - **Two modes**, chosen by `JUNIPER_RECURRENCE_LOG_MODE` or `JUNIPER_LOG_MODE`. `12factor` writes every record as
    one line to **stdout** and opens no file. `custom` writes the process's own file, `recurrence.<pid>.log`, under
    `JUNIPER_RECURRENCE_LOG_DIR` (default `$XDG_STATE_HOME/juniper/recurrence/logs`), and the console. Unset, the mode
    is `12factor` in a container, under Kubernetes or under systemd, and `custom` elsewhere.
  - **BREAKING for a log reader**: records went to stderr in the line `<asctime> [<LEVEL>] <logger>: <message>`. They
    now go to stdout (and, in custom mode, a file) in juniper-logging's line, with an ISO 8601 UTC timestamp in
    milliseconds. A `serve` outside a container now also writes a log file.
  - **The whole level table**: TRACE, VERBOSE, DEBUG, INFO, STATUS, AUDIT, WARNING, ERROR, CRITICAL and FATAL, in any
    case. **An unknown level or format stops startup** (`Settings` refuses it); it was read as INFO or text.
  - **`JUNIPER_LOG_LEVEL` and `JUNIPER_LOG_FORMAT` now reach the service**, below `JUNIPER_RECURRENCE_LOG_LEVEL` /
    `_LOG_FORMAT` and above the YAML's `service:` block. `Settings.log_level` and `log_format` default to `None`
    (were `"INFO"` and `"text"`); unset, juniper-logging's defaults apply, which are INFO and text.
  - **Without the `[observability]` extra** logging is the same, on juniper-logging directly; only `request_id` is
    missing from a JSON record. It was a bare `logging.basicConfig`.
  - `logging_config.init_logging` returns juniper-logging's `LoggingSetup` (it returned `None`).
  - Requirements: `juniper-logging>=0.1.1,<0.3.0` (new, direct), and the `[observability]` extra is
    `juniper-observability[prometheus]>=0.5.0,<0.6.0` (was `>=0.4.2,<0.5.0`).
  - **The image's lock**: `juniper-observability` 0.4.2 -> 0.5.0, and two new pins, `juniper-logging` 0.1.2 and
    `juniper-config-tools` 0.1.2 (33 pins, was 31). Nothing else moves.
  - `tests/test_logging_precedence.py` runs juniper-logging's precedence table through the app's real lifespan for
    the five layers that have a route into this service, and CI's build job runs it against the built wheel
    (LR-33, LR-73).
- **BREAKING: `juniper-recurrence serve` binds `127.0.0.1` by default** (was `0.0.0.0`). Outside a container the
  service listened on every interface, with authentication off unless `JUNIPER_RECURRENCE_REQUIRE_AUTH` was set.
  The default now matches juniper-cascor, juniper-canopy and juniper-data. **The container image is unchanged**: its
  Dockerfile sets `JUNIPER_RECURRENCE_HOST=0.0.0.0`, and juniper-deploy's compose file sets the same variable. To
  listen on every interface from a host install, set `JUNIPER_RECURRENCE_HOST=0.0.0.0` or pass `--host 0.0.0.0`.

### Security

- **The image lock pins `certifi` 2026.11.20 and `urllib3` 2.8.1** (were 2026.7.22 and 2.7.0). The old pins carried
  GHSA-6q48-6c7w-9gw2 (certifi: root CAs whose intermediate CA keys were compromised) and three urllib3 advisories
  fixed in 2.8.0 (GHSA-8988-9cw3-xx77, GHSA-vxq7-64xx-v4gw, GHSA-gh4c-6fx4-qh6g). No other pin moves. The next image
  carries the fix; an environment installed from PyPI resolves its own versions and is not affected by this lock.
- The weekly security scan now audits `requirements.lock` as pinned (`pip-audit (image lock)`), so a vulnerable pin
  is reported even when a fresh resolution of the same dependencies is clean.

---

## Upgrade Notes

- **A host install that other machines reach must set `JUNIPER_RECURRENCE_HOST=0.0.0.0` or pass `--host 0.0.0.0`.** The image is unchanged: its Dockerfile sets the variable, as does juniper-deploy's compose file.
- A reader of the service's log must read **stdout** and juniper-logging's line; records went to stderr as `<asctime> [<LEVEL>] <logger>: <message>`.
- Check every `JUNIPER_RECURRENCE_LOG_LEVEL` and `_LOG_FORMAT` value, and the YAML's `service:` block, against the table (TRACE, VERBOSE, DEBUG, INFO, STATUS, AUDIT, WARNING, ERROR, CRITICAL, FATAL; `text` or `json`). A value outside it was read as INFO or text and now stops startup.
- `logging_config.init_logging` returns juniper-logging's `LoggingSetup`; it returned `None`.
- The `[observability]` extra now requires `juniper-observability[prometheus]>=0.5.0,<0.6.0` (was `>=0.4.2,<0.5.0`).

### Rollback Instructions

`pip install juniper-recurrence==0.10.0`, or pin the `0.10.0` image.

---

## Known Issues

- **`juniper-ml[recurrence]` does not resolve 0.11.0 yet.** juniper-ml 0.12.1 caps `juniper-recurrence<0.11.0`; juniper-ml 0.13.0 widens it.
- juniper-observability 0.5.0 caps `juniper-logging<0.2.0`, so with the `[observability]` extra juniper-logging 0.2.x installs beside the service only with juniper-observability 0.5.1.
- On 2026-12-30 PyPI serves juniper-observability 0.5.0; 0.5.1 (Release `juniper-observability-v0.5.1`, cut 2026-12-30) waits at its `pypi` gate.
- The image runs juniper-logging 0.1.2, juniper-observability 0.5.0, juniper-service-core 0.7.2 and juniper-recurrence-model 0.8.0 (`juniper-recurrence/requirements.lock`).

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-recurrence/blob/juniper-recurrence-v0.11.0/juniper-recurrence/CHANGELOG.md)
- [GitHub Release](https://github.com/pcalnon/juniper-recurrence/releases/tag/juniper-recurrence-v0.11.0)
- [PyPI](https://pypi.org/project/juniper-recurrence/0.11.0/)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-recurrence_v0.11.0.md`
