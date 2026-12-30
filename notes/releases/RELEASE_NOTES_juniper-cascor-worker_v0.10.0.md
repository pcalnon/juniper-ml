# juniper-cascor-worker v0.10.0 Release Notes

**Release Date:** 2026-12-30
**Version:** 0.10.0
**Release Type:** MINOR

---

## Overview

`juniper-cascor-worker` v0.10.0 is PR 3.4 of juniper-ml's logging plan (`notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`), release 5 of the nine in its §3.1. The CLI sets logging up through juniper-logging instead of `logging.basicConfig`: `--log-level` takes the whole level table, `JUNIPER_CASCOR_WORKER_LOG_<PARAM>` and `JUNIPER_LOG_<PARAM>` set every logging parameter, and records go to stdout in juniper-logging's line. The wire protocol is unchanged.

---

## Release Summary

- **Release type:** MINOR
- **Primary focus:** behavioural changes, removals
- **Breaking changes:** YES for anything that reads the worker's output (stdout, not stderr; a different line). NO in the wire protocol
- **Package:** `juniper-cascor-worker` v0.10.0, tag `v0.10.0` on pcalnon/juniper-cascor-worker

---

## What's New

### Changed

- **The CLI sets logging up through juniper-logging** (PR 3.4 of juniper-ml's logging plan,
  `notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`; LR-10, LR-15, LR-36, LR-86 of
  `notes/JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md`). It replaces `logging.basicConfig`.
  - **`--log-level` takes the whole level table**, in any case: `TRACE`, `VERBOSE`, `DEBUG`, `INFO`, `STATUS`,
    `AUDIT`, `WARNING`, `ERROR`, `CRITICAL`, `FATAL`. It took four names. Any other value is still an error.
  - **`JUNIPER_CASCOR_WORKER_LOG_LEVEL` and `JUNIPER_LOG_LEVEL` set the level** when the flag is absent; the flag
    outranks both. The worker had no level variable. An unknown value in either stops the worker at startup with exit
    code 2 and names the variable.
  - **Mode, format, console, directory and file resolve the same way**, from `JUNIPER_CASCOR_WORKER_LOG_<PARAM>` and
    `JUNIPER_LOG_<PARAM>`. In 12-factor mode (the default under Kubernetes, in a container, or in a unit whose output
    goes to the journal) every record goes to stdout, one line each, and no file is opened. In custom mode (the
    default elsewhere) the worker also writes `cascor-worker.<pid>.log` under
    `$XDG_STATE_HOME/juniper/cascor-worker/logs`.
  - **BREAKING for anything that reads the worker's output**: records go to **stdout**, where `basicConfig` wrote
    stderr, and the line is juniper-logging's,
    `[file: function:line] (2026-12-30T03:59:59.045Z) [LEVEL] message`, where it was
    `2026-12-30 03:59:59,045 [LEVEL] logger.name: message`. The first record names the mode, format, level, directory
    and file. On a host outside a container or a journal-connected unit the worker now writes a log file.
- **A candidate's level follows every route that sets the worker's level**, a variable as well as `--log-level`, and
  `STATUS` reaches it by name. A level its logger has no name for (`AUDIT`, or a number between two table levels)
  becomes the next level above it, where it became `INFO`: a worker at `AUDIT` no longer gets its candidates' `INFO`
  records.
- **New direct dependency: `juniper-logging>=0.1.1,<0.3.0`** (stdlib-only; already installed through
  juniper-cascor-model).
- **Both locks were regenerated** by the lockfile-update workflow, which runs when `pyproject.toml` changes. They pin
  juniper-logging 0.1.2 and juniper-config-tools 0.1.2 (both were 0.1.1; each is a packaging patch with unchanged
  code), numpy 2.6.0 (was 2.5.5), PyYAML 6.0.5 (was 6.0.4), annotated-types 0.9.0 (was 0.8.0) and filelock 4.7.0 (was
  4.3.2). `requirements.lock` also moves three CUDA pins (cuda-bindings 13.5.1, cuda-pathfinder 1.10.2,
  nvidia-nvjitlink 13.5.79). torch stays at the Dockerfile's `ARG TORCH_VERSION`.

### Removed

- `constants.VALID_LOG_LEVELS`, `constants.LOG_FORMAT` and `constants.CANDIDATE_UNIT_LOG_LEVEL`: the level table and
  the line format are juniper-logging's, and the candidate fallback is the rule above.

---

## Upgrade Notes

- A reader of the worker's output must read **stdout** and the line `[file: function:line] (2026-12-30T03:59:59.045Z) [LEVEL] message`. It was stderr and `2026-12-30 03:59:59,045 [LEVEL] logger.name: message`.
- Outside a container, Kubernetes or a journal-connected unit the worker now also writes `cascor-worker.<pid>.log` under `$XDG_STATE_HOME/juniper/cascor-worker/logs`. `JUNIPER_CASCOR_WORKER_LOG_MODE=12factor` keeps it to stdout.
- Code that imported `constants.VALID_LOG_LEVELS`, `constants.LOG_FORMAT` or `constants.CANDIDATE_UNIT_LOG_LEVEL` must use juniper-logging's table.

### Rollback Instructions

`pip install juniper-cascor-worker==0.9.0`, or pin the `0.9.0` image.

---

## Known Issues

- `pip install -U juniper-cascor-worker` keeps juniper-cascor-model 0.3.0 where it is installed (the floor is `>=0.3.0`), and 0.3.0 caps `juniper-logging<0.2.0`. juniper-logging 0.2.x installs beside the worker only with juniper-cascor-model 0.3.1.
- On 2026-12-30 PyPI serves juniper-cascor-model 0.3.0; 0.3.1 (Release `juniper-cascor-model-v0.3.1`, cut 2026-12-30) waits at its `pypi` gate.
- The image runs juniper-logging 0.1.2 and juniper-cascor-model 0.3.0 (both locks pin them).

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-cascor-worker/blob/v0.10.0/CHANGELOG.md)
- [GitHub Release](https://github.com/pcalnon/juniper-cascor-worker/releases/tag/v0.10.0)
- [PyPI](https://pypi.org/project/juniper-cascor-worker/0.10.0/)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-cascor-worker_v0.10.0.md`
