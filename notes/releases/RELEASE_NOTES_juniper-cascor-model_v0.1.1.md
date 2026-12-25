# juniper-cascor-model v0.1.1 Release Notes

**Release Date:** 2026-12-25
**Version:** 0.1.1
**Release Type:** PATCH

---

## Overview

`juniper-cascor-model` v0.1.1 makes the level a host sets decide what the candidate core logs. In 0.1.0 a `CandidateUnit` built at `WARNING` printed four INFO lines per epoch, and `Logger.set_level` changed nothing that was printed, because the package's logger was never compared with `juniper-cascor/src` and missed every fix made there (juniper-cascor#814). The logger is now a pure copy of `src/`'s, an installed copy logs outside the environment, and a log file it cannot write is reported once instead of dropped silently.

> **Status:** BETA – the import names, `CandidateUnit`'s keyword arguments and `train_detailed`'s signature and return are unchanged.

---

## Release Summary

- **Release type:** PATCH
- **Primary focus:** bug fixes (logging)
- **Breaking changes:** NO
- **Package:** `juniper-cascor-model` v0.1.1, tag `juniper-cascor-model-v0.1.1` on pcalnon/juniper-cascor

---

## What's New

### Fixed

- **The level a host sets now decides what is printed.** `Logger.set_level(...)`, a `CandidateUnit` built with
  `CandidateUnit__log_level_name`, and assigning a level to `Logger._log_level` now stop records below it. In 0.1.0
  only `JUNIPER_CASCOR_LOG_LEVEL` set before import did: the emit filter read `_level_logger_config` /
  `_level_logger_name`, which `set_level` never wrote, so a unit built at `WARNING` printed 24 INFO lines in 5
  epochs. juniper-cascor fixed this in `src/` in September (juniper-cascor#644); the package's logger was on the drift
  test's allowlist, so the fix never reached it.
- **Each printed record costs about 55 µs at any stack depth**, was 2 to 10 ms and growing with depth: the caller is
  resolved from `f_back` (juniper-cascor#563) instead of `inspect.getouterframes`, which built a record of every frame
  five times per line.
- **`Logger.is_valid_level` rejects unknown levels**; it accepted any value.
- **An installed copy no longer writes its log inside the environment.** The default directory was resolved from the
  install location, so in a conda env the file was `<env>/lib/python3.x/logs/juniper_cascor.log` (305 MB on one
  host). It is now `$XDG_STATE_HOME/juniper/juniper-cascor/logs/` (`~/.local/state/juniper/juniper-cascor/logs/` when
  `XDG_STATE_HOME` is unset). `JUNIPER_CASCOR_LOG_DIR` still overrides it.
- **A log file that cannot be written is reported.** On a read-only filesystem, a permission error or a full disk,
  records still reach the console and training continues, as in 0.1.0, and one notice per process on stderr now says
  `juniper-cascor: cannot write log file <path> (<error>); logging to the console only`. 0.1.0 dropped the file
  silently.

### Changed

- **The package's logger is a pure copy of `juniper-cascor/src`'s**, and the drift test compares it:
  `_INTENTIONAL_DIVERGENCE` and its test are retired, so every shipped module is byte-gated against `src/`
  (juniper-cascor PRs #820 and #821).
- **CI tests the built wheel.** Besides the editable install, the build job installs the wheel it built and runs the
  #814 cases against it, failing unless they import from site-packages.

---

## Upgrade Notes

`pip install -U juniper-cascor-model` moves an environment to 0.1.1; nothing else moves. The package keeps the contract a downstream adapter relies on: `Logger`'s `_level_logger_config`, `_level_logger_name` and `_log_level` stay readable and assignable class attributes, setting them to `WARNING` (or `set_level("WARNING")`) stops INFO, `CandidateUnit`'s eleven `CandidateUnit__*` keyword arguments and `train_detailed(x=, epochs=, residual_error=, learning_rate=, display_frequency=)` are unchanged, and the same `(random_seed, candidate_index)` gives the same weights.

A host that read the log file at `<env>/lib/python3.x/logs/` finds new records under `$XDG_STATE_HOME/juniper/juniper-cascor/logs/`, or sets `JUNIPER_CASCOR_LOG_DIR`. The old file is not moved or deleted.

### Rollback Instructions

`pip install juniper-cascor-model==0.1.0`.

---

## Known Issues

- **The level is still class-wide.** `self.logger` is the `Logger` class, so `CandidateUnit__log_level_name` sets one threshold for the process and the most recently built unit's level applies to every unit (LR-21; ruling C4 makes it per instance, not yet implemented).
- **Four INFO records per candidate epoch remain** (`candidate_unit.py`, LR-64). At the default INFO level a candidate still prints them; a host that sets `WARNING` now silences them.
- **`train_detailed(display_frequency=)` is ignored**: progress records follow the constructor's value (LR-65).
- **`CandidateUnit.__init__` reseeds the global numpy, `random` and torch generators** and sets `PYTHONHASHSEED`, unchanged from 0.1.0 (juniper-cascor#817).
- **juniper-cascor-worker's locks pin 0.1.0** until they are moved; its `>=0.1.0` floor admits 0.1.1, so a fresh `pip install juniper-cascor-worker` resolves it.

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-cascor/blob/juniper-cascor-model-v0.1.1/juniper-cascor-model/CHANGELOG.md)
- [GitHub Release](https://github.com/pcalnon/juniper-cascor/releases/tag/juniper-cascor-model-v0.1.1)
- [PyPI](https://pypi.org/project/juniper-cascor-model/0.1.1/)
- Issue: [juniper-cascor#814](https://github.com/pcalnon/juniper-cascor/issues/814)
- Requirements: `notes/JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md` (LR-33, LR-40, LR-42, LR-70 to LR-73)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-cascor-model_v0.1.1.md`
