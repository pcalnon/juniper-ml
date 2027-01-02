# Juniper logging implementation plan

- **Project**: Juniper ecosystem (the note lives in juniper-ml)
- **Author**: Paul Calnon
- **Date**: 2026-12-26
- **Version**: 0.1.8
- **Status**: **Approved** by the Overtoad on 2026-12-26, with D1 to D5 as recommended and one addition to D3 (§1.1). Phases 0 to 3 are merged (state on 2026-12-30: §2.1). The Overtoad requested phase 3's nine releases on 2026-12-30: all nine are on PyPI since 2026-12-31 (§3.1). Phase 4's PRs are merged, and one of its checks is open: the LAN hosts themselves (LR-C8) (§2.2).
- **Requirements**: [`JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md`](JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md) v0.3.1 (below: REQ), re-measured 2026-12-26 at juniper-cascor `2273ea7` and juniper-cascor-model 0.1.1.
- **Work order**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-26_juniper-logging-implementation-from-requirements-v0-3-0.md` (below: HANDOFF).
- **Related**: [`JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md`](JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md) (ROADMAP), [`JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-CURRENT-STATE-RECONCILIATION.md`](JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-CURRENT-STATE-RECONCILIATION.md) (RECON), [`JUNIPER_2026-09-09_JUNIPER-CASCOR_LOGGING-PER-LOGGER-LEVELS-DESIGN.md`](JUNIPER_2026-09-09_JUNIPER-CASCOR_LOGGING-PER-LOGGER-LEVELS-DESIGN.md) (P4-DESIGN).

The plan delivers REQ's 64 requirements in five phases: small cascor fixes that need nothing shared (phase 0), a stdlib-only shared logging package (phase 1), cascor's adoption (phase 2), every other repo (phase 3), and the deployment files with each context's check (phase 4). About 30 PRs across nine repos and roughly a dozen releases; each release waits for the Overtoad.

cascor#814 is fixed and shipped (REQ, header), so nothing here is an emergency, and the order follows dependencies: the shared level table and precedence resolver come before any repo adopts them, and LR-80's real emit path comes before any test that relies on it. §1 lists the five decisions the plan needs, §2 the phases and PRs, §3 the releases, §4 every requirement against the PR that closes it and the check that proves it, and §5 what stays out.

---

## 1. Decisions needed before code

| # | Decision | Recommendation | Why |
|---|---|---|---|
| D1 | **Where the shared foundation lives** (HANDOFF §3 proposed juniper-observability) | A new stdlib-only package, **juniper-logging**, as juniper-ml's seventh in-repo sibling. juniper-observability depends on it and re-exports it. | juniper-cascor-model must import the level table and resolver, and the worker and the accelerator boards (LR-C8) import juniper-cascor-model. juniper-observability requires `pydantic` and `starlette`, and its `__init__` imports pydantic models, so depending on it would pull a web stack into every worker. juniper-config-tools is stdlib-only too, but holds env-alias helpers, not logging. A new package needs a PyPI and TestPyPI trusted publisher, which only the Overtoad can register. The alternative is juniper-observability with a lazy `__init__`, which still installs pydantic and starlette. |
| D2 | **C10's "same PR" cannot hold literally**: cascor's file timestamp lives in juniper-cascor, and the six parsers that read it live in juniper-ml's `util/ad-hoc/` (strict: `2026-08-16_h2h_collect.py:55`, `2026-08-16_h2h_phase_split.py:47`, `2026-08-20_determinism_nrun.py:109`; tolerant of milliseconds only: `2026-08-25_cascor_stop_during_training_repro.bash:291`, `2026-08-26_t6_stop_evidence_scan.py:43`, `2026-08-25_g4_overhead_decomposition.py:53`), plus cascor's own `src/tests/helpers/log_envelope.py:40` | Two PRs in a fixed order: a juniper-ml PR that makes all six parsers read both shapes, with a test per parser, merges first; then the cascor PR changes the shape and the envelope harness together. | No moment exists at which a parser on `main` skips a line written by cascor's `main`. The literal reading would need one PR across two repositories. |
| D3 | **How far juniper-recurrence's order flips** (C1). Its settings rank the experiment YAML above env for every `service:` field (`juniper_recurrence/settings.py:141-151`), not just logging | Flip it for the logging fields only, in a minor release. | LR-31 governs logging parameters. A whole-settings flip changes how juniper-harcot's experiment YAMLs override env for host, ports and keys, which no requirement asks for. If C1 means every setting, the same PR flips all of them; say which. |
| D4 | **LR-64 and LR-65** (four INFO records per candidate epoch; `train_detailed(display_frequency=)` ignored). Both change what a run's log holds, and juniper-ml scripts anchor on message text at INFO (RECON N-4) | Do them in phase 2 (PR 2.6), with a census of the anchors they would drop. | They are SHOULD and change evidence other sessions read. HANDOFF §5 left them to you. |
| D5 | **Which LAN hosts exist for LR-C8** (Intel macOS, Raspberry Pi cluster, accelerator boards) | GitHub's `macos` and `ubuntu-24.04-arm` runners for juniper-logging and the worker's import; a manual checklist for each physical host you name. | The runners need no hardware. The checklist needs to know which hosts are in the lab. |

### 1.1 Rulings, 2026-12-26

The Overtoad approved the plan and accepted every recommendation in §1. D3 gained an addition: besides PR 3.3's flip of the logging fields, **a separate work arc flips juniper-recurrence's order for every setting**, so environment variables outrank the experiment YAML throughout. Its work order is `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-26_juniper-recurrence-env-over-yaml-precedence.md`, run in its own thread on the local runner. **It merged as juniper-recurrence#282** (2026-12-26): settings resolve init, then env (and `_FILE` secrets), then the YAML's `service:` block, then defaults, and the YAML cannot shadow a secret the environment sets. Its census (`notes/JUNIPER_2026-12-26_JUNIPER-RECURRENCE_ENV-OVER-YAML-PRECEDENCE-CENSUS.md`) found no tracked config or recorded launch whose effective settings change, juniper-harcot's included. It ships in juniper-recurrence 0.10.0, which waits for the Overtoad.

### 1.2 Ruling, 2026-12-30: "under systemd" means the journal holds the process's own output

REQ's ruling C3 makes 12-factor the default under compose, Kubernetes and systemd, and custom the default on-host. juniper-logging 0.1.x read "under systemd" from `INVOCATION_ID` or `JOURNAL_STREAM` being set. Both are inherited by everything a unit starts, so the test also matched on-host work. Measured on yamaguchi on 2026-12-29 (the first four rows) and 2026-12-30 (the units). The last column is the wheel built from this ruling's PR, run with both variables unset, from the Amp session and in each unit; the two IDE rows are the Amp session's case, variables inherited and naming neither stream:

| Where a process starts | `INVOCATION_ID` | `JOURNAL_STREAM` names its stdout or stderr | 0.1.x default | Default from 0.2.0 |
|---|---|---|---|---|
| GNOME Terminal shell (21 open) | unset | unset | `custom` | `custom` |
| Flatpak IDE integrated terminal (13 open) | set | no (inherited) | `12factor` | `custom` |
| Cursor integrated terminal (2 open) | set | no (inherited) | `12factor` | `custom` |
| Amp agent session, and its `nohup … > file` launches | set | no (inherited) | `12factor` | `custom` |
| systemd user service, output to the journal | set | yes | `12factor` | `12factor` |
| systemd user service, stdout to a file, stderr to the journal (or the reverse) | set | yes | `12factor` | `12factor` |
| systemd user service, `StandardOutput=append:<file>` for both streams | set | unset | `12factor` | `custom` |

So a cascor run from an IDE terminal or an agent session wrote no log file under 0.1.x, and the `JUNIPER_CASCOR_LOG_DIR` its launcher set was ignored (work order `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-29_juniper-logging-phase-3-services-and-libraries.md` §4).

**The Overtoad's ruling (2026-12-30)**, of three choices (keep the test and make launchers set the mode; drop both systemd variables; compare the streams): `default_mode()` returns `12factor` for systemd only when `JOURNAL_STREAM` names the process's own stdout or stderr, the test systemd.exec(5) documents. `INVOCATION_ID` no longer counts. Kubernetes and `/.dockerenv` are unchanged. **The version follows §6 of `JUNIPER_2026-07-11_JUNIPER-ECOSYSTEM_PYPI-RELEASE-TRAIN-WORKFLOW-PLAN.md`**: before 1.0 a breaking change or a feature is a minor, so this is juniper-logging **0.2.0**, not a 0.1.x patch.

What follows from it:

- **PR 4.3's system-unit variant** (`StandardOutput=append:/var/log/juniper/<service>.log`) sets `JUNIPER_<APP>_LOG_MODE=12factor` in the unit: its output is not the journal, so the default there is now `custom`.
- **Every published consumer caps `juniper-logging<0.2.0`** (PyPI, 2026-12-30: juniper-observability 0.5.0, juniper-service-core 0.9.0, juniper-cascor-model 0.3.0, juniper-cascor 0.17.0). 0.2.0 reaches an environment only after each releases with a wider cap (§3).
- The probe is `util/ad-hoc/2026-12-30_logging_default_mode_context_probe.py`.

---

## 2. Phases and PRs

Every PR is signed (committed on yamaguchi, or landed through `util/open_signed_pr.py`), merges only on green CI, and names the requirement IDs it closes in its `## Requirements` section (`Closes LR-…`; these are REQ's IDs, not catalogue `JR-` IDs). Work in juniper-cascor's four byte-gated trees runs one PR at a time (ROADMAP §2.2 trap 2): change `src/`, then re-extract into `juniper-cascor-model/` in the same PR. Every probe prints the `__file__` it imported and logs under the repo's `tmp/` (LR-81).

### Phase 0: cascor fixes that need nothing shared

Independent of each other and of phase 1, so they can start the day the plan is approved. No release of their own: they ship with phase 2's releases (§3).

| PR | Repo | Change | Closes |
|---|---|---|---|
| 0.1 | juniper-cascor | Fix cascor#679: `LogConfig` copies the custom-level methods without binding the `juniper` logger as the message, and the records reach the YAML handlers. Re-extract `log_config/`. | LR-16 |
| 0.2 | juniper-cascor | Delete the session-wide `_log_at_level` stub (`src/tests/conftest.py:937-955`); tests that want silence redirect the sink. Report the suite's wall clock before and after (LR-62). | LR-80 |
| 0.3 | juniper-cascor | The drift gate runs both ways: a `.py` file in an extracted directory of `src/` with no package counterpart fails (`juniper-cascor-model/tests/test_drift.py`). | LR-70 |
| 0.4 | juniper-cascor | Docs give the code's level numbers and variable names and name the package copy (`docs/source/REFERENCE.md:606-613`, `docs/source/MANUAL.md:231`). | LR-95 (cascor, levels and variables) |
| 0.5 | juniper-cascor-worker | The unit sets `JUNIPER_CASCOR_LOG_DIR` to the checkout's `logs/`, which its `ReadWritePaths` already grants; the 0.1.1 default under `~/.local/state` is outside it (REQ §2.1). | LR-C4 (worker, interim) |

### Phase 1: the shared foundation, juniper-logging (D1)

Lives at `juniper-ml/juniper-logging/`, stdlib-only (`dependencies = ["juniper-config-tools>=0.1.0,<0.2.0"]`, itself stdlib-only, for LR-34's aliases). It reads no config files itself: callers pass the parsed mappings, so it needs neither PyYAML nor pydantic.

| PR | Repo | Change | Closes |
|---|---|---|---|
| 1.1 | juniper-ml | Scaffold the package: `pyproject.toml`, CI workflow and a lane in `util/run_tests.py`, `publish-logging.yml` on `release: published`, release-train registration, tests run against the built wheel (LR-73). Needs the Overtoad to register the trusted publishers. | LR-73 (juniper-logging) |
| 1.2 | juniper-ml | `juniper_logging.levels`: the one table (TRACE 1, VERBOSE 5, DEBUG 10, INFO 20, STATUS 22, AUDIT 25, WARNING 30, ERROR 40, CRITICAL 50, FATAL 60), registered with `addLevelName` on import, FATAL kept distinct from `logging.FATAL`; `level_number(name)` raises on an unknown name; the OpenTelemetry and syslog mapping. | LR-10 to LR-13, LR-15, LR-91 |
| 1.3 | juniper-ml | `juniper_logging.resolve`: LR-31's eight layers, resolved when a value is read; `JUNIPER_<APP>_LOG_<PARAM>` and `JUNIPER_LOG_<PARAM>` names; legacy names through `env_with_legacy_alias`. Ships `juniper_logging.testing.precedence_cases`, the table every implementation runs for LR-33. | LR-30, LR-31, LR-32, LR-34 (names), LR-33 (the kit) |
| 1.4 | juniper-ml | Sinks and format: `mode` (`custom`, `12factor`) and `format` (`text`, `json`) as separate settings; a 12-factor stdout handler; TTY-gated console decoration; the `(2026-09-01T10:35:59.045Z)` timestamp; a JSON formatter with `level` and `level_no`; a best-effort file handler that falls back to the console with one stderr notice; per-PID file names; flush per record; console on/off; default directories per context (`$XDG_STATE_HOME`, `~/Library/Logs` on macOS, never under `sys.prefix` or `/tmp`); a first record naming mode, level, directory and file; an audit channel with a marker in 12-factor and its own file in custom mode. | LR-01 to LR-03, LR-05 to LR-07, LR-14, LR-40, LR-42, LR-43, LR-45 to LR-47, LR-51, LR-53, LR-90 (channel); LR-C5's append test |
| 1.5 | juniper-ml | juniper-observability depends on juniper-logging: `configure_logging` takes mode and format through the resolver, writes stdout in 12-factor, rejects unknown names instead of mapping them to INFO, and `JuniperJsonFormatter` gains `level_no`. juniper-service-core's `AUDIT_LEVEL` re-exports juniper-logging's (same value, same public name). | LR-13, LR-15 and LR-51 for observability; LR-91 |

### Phase 2: juniper-cascor adopts it

Serialized in the byte-gated trees; each PR re-extracts. The three class attributes and `set_level` keep working throughout (LR-23), and the juniper-cambium session is told before juniper-cascor-model 0.2.0 ships (§3).

| PR | Change | Closes |
|---|---|---|
| 2.1 | The cascor `Logger` takes its table from juniper-logging (STATUS included) and resolves level, directory, file, mode, format and console when used, not at import; class setters and getters for each. | LR-10, LR-20, LR-32 (cascor), LR-23 kept |
| 2.2 | Per-instance loggers (C4, ROADMAP decision 5): each `CandidateUnit` binds a child logger whose level defaults to its parent's. The probe row "unit A at WARNING after unit B at INFO" goes from 15 INFO lines to 0. | LR-21, LR-86 (cascor) |
| 2.3 | Modes. 12-factor: stdout only, no file, Path C's rotating handler off (C8). Custom: Paths A, B and C write one per-PID file through one handler, the only rotation owner. The service's settings and its loggers share one resolution, and VERBOSE and TRACE stop collapsing to INFO at the root. Logging config files the code reads ship with the wheel and the image; the unread ones go. `conf/logging_config.yaml`'s `juniper` logger and handler levels stop outranking `JUNIPER_CASCOR_LOG_LEVEL` (LR-31: today the YAML wins, which is why a VERBOSE record misses the file at `JUNIPER_CASCOR_LOG_LEVEL=TRACE` after PR 0.1). | LR-02, LR-07, LR-31 (cascor), LR-35, LR-36 (service), LR-37, LR-43, LR-44 (cascor) |
| 2.4 | juniper-ml (D2, merges first): rerun the marker census (`util/ad-hoc/2026-09-22_p04_log_marker_census.py`) for timestamp readers, since three more scripts match the old shape (`2026-09-22_p04_log_shape_survey.py:47`, `2026-09-22_p04_reference_capture_excerpt.py:65`, `2026-11-26_flood4_s16_r49-val-claims_census_report.py:35`); then every reader it finds, the six included, reads both `(YYYY-MM-DD HH:MM:SS)` and `(YYYY-MM-DDTHH:MM:SS.mmmZ)`, one test per parser. | LR-50 (consumers) |
| 2.5 | juniper-cascor (after 2.4): Paths A, B and C write the ISO 8601 UTC timestamp; the envelope harness (`log_envelope.py`) asserts the new shape. | LR-50, LR-53 (cascor) |
| 2.6 | (D4) Per-epoch candidate records drop to DEBUG; `train_detailed(display_frequency=)` decides that call's progress records. | LR-64, LR-65 |
| 2.7 | LR-33's table over all eight layers, run against `src/`, the package tree and the built wheel in CI; the wheel test asserts the resolved directory is outside `sys.prefix`. Docs per mode and context. | LR-33 (cascor), LR-73, LR-95 (cascor), LR-C3 |

### Phase 3: the other services and libraries

Independent of each other once phase 1 ships; each repo's PR runs LR-33's kit against its built wheel.

| PR | Repo | Change | Closes |
|---|---|---|---|
| 3.1 | juniper-canopy | The `CascorLogger` family moves onto juniper-logging: one table, modes, the shared timestamp and JSON formatter (its own `JsonFormatter` goes), the real call site, no file opened at import, per-PID files with one rotation owner, the two per-handler variables applied or removed, its YAML in a shape the loader reads or deleted, and `configure_audit_logger` wired so `log_ws_*` events land. | LR-01 to LR-03, LR-05, LR-20, LR-22, LR-34, LR-37, LR-40, LR-42, LR-44, LR-51, LR-52, LR-90 (canopy) |
| 3.2 | juniper-data | Logging through observability 0.5's `configure_logging` (modes, levels registered); the unread `conf/logging*` removed. | LR-01, LR-02, LR-10, LR-37 (data) |
| 3.3 | juniper-recurrence | Logging through observability 0.5 and juniper-logging. Env already outranks the YAML for every setting (juniper-recurrence#282, §1.1). | LR-01, LR-02, LR-10 (recurrence); LR-31 met by #282 |
| 3.4 | juniper-cascor-worker | `JUNIPER_CASCOR_WORKER_LOG_LEVEL` and `--log-level` accept the full table; mode and directory through the resolver; candidates follow every route, not only `--log-level`. | LR-10, LR-15, LR-36, LR-86 (worker) |
| 3.5 | juniper-data-client, juniper-cascor-client, juniper-recurrence-client, juniper-recurrence-model, juniper-cascor-model | A `NullHandler` on each top-level logger; no handlers configured. The cascor-model change rides PR 2.1's re-extract. | LR-85 |
| 3.6 | juniper-ml | juniper-service-core's subprocess logs default to the context directory, not `$PWD/logs`. | LR-40 (service-core) |

### 2.1 State on 2026-12-30: phase 3 is merged

| PR | Landed as | What it left |
|---|---|---|
| 3.1 | juniper-canopy#891 | One `juniper_canopy.<pid>.log` under the state directory replaces `logs/system.log`, `training.log` and `ui.log`; canopy does not rotate it. `CASCOR_CONSOLE_LOG_LEVEL` and `CASCOR_FILE_LOG_LEVEL` are removed, not mapped. The audit file keeps `logs/audit.log` in custom mode and goes to stdout in 12-factor mode. The image sets no `JUNIPER_CANOPY_LOG_LEVEL`. `PerformanceLogger` now calls `CascorLogger.__init__` (CodeQL alert 205) |
| 3.2 | juniper-data#588 | `Settings.log_level` and `log_format` default to `None`; `--log-level` takes the whole table; the image sets no `JUNIPER_DATA_LOG_LEVEL`; three unread `conf/logging_config*.yaml` removed |
| 3.3 | juniper-recurrence#289 | `init_logging` on juniper-logging with or without juniper-observability; a `JUNIPER_LOG_*` settings source above the YAML |
| 3.4 | juniper-cascor-worker#268 | The CLI sets logging up through juniper-logging; `--log-level` takes the whole table |
| 3.5 | the five client and model libraries | A `NullHandler` on each top-level logger |
| 3.6 | juniper-ml#3200 | juniper-service-core's subprocess logs default to the context directory |

Each of 3.1 to 3.4 runs LR-33's kit (`juniper_logging.testing.precedence_cases`) against its built wheel in CI.

- **The cap follow-ups of §1.2 are merged, and their releases are cut (§3.1)**: juniper-ml#3210 (juniper-observability and juniper-service-core) and juniper-cascor#860 (juniper-cascor and juniper-cascor-model) cap `juniper-logging<0.3.0`. Every phase 3 service floors `juniper-logging>=0.1.1,<0.3.0`, so each installs beside 0.1.2 today and beside 0.2.0 once the capped packages release.
- **The one juniper-ml reader of canopy's old files is fixed**: `util/ad-hoc/e2e_f039_rebuild_instrument.py report` requires `--log` (juniper-ml#3215); it defaulted to `juniper-canopy/logs/system.log`. The five E2E drivers that search canopy's captured stdout need no change: PR 3.1 kept their needle records' levels.
- **Decisions the PRs made without a ruling** are listed in each PR's body; juniper-canopy#891 has seven. Say if any should change.

### Phase 4: deployment files and each context's check

| PR | Repo | Change | Closes |
|---|---|---|---|
| 4.1 | juniper-deploy | Compose: every service sets `logging:` (`local` driver, `max-size`, `max-file`) and `JUNIPER_<APP>_LOG_MODE=12factor`; one logs volume per service instance (split `juniper-cascor-logs` between `juniper-cascor` and `juniper-cascor-demo`); prefixed variable names; a compose test, and a `read_only: true` smoke that reads records from `docker compose logs`. | LR-04, LR-34 (deploy), LR-C1 |
| 4.2 | juniper-deploy | Helm: 12-factor by default unless a Deployment mounts a logs volume, `json` in production values, no `ReadWriteOnce` PVC shared by replicas; a template test and a kind smoke with `readOnlyRootFilesystem: true`; audit retention 30 days in development values, 90 in production. | LR-04, LR-90 (retention), LR-C2 |
| 4.3 | juniper-cascor, juniper-canopy, juniper-data, juniper-cascor-worker | User units run 12-factor into the journal; a system-unit variant with `StandardOutput=append:/var/log/juniper/<service>.log` and `LogsDirectory=juniper`; CI runs `systemd-analyze verify` and checks that each unit's resolved directory is in its `ReadWritePaths`. | LR-04, LR-C4 |
| 4.4 | juniper-cascor-worker | Its tests run on an installed wheel with only `$HOME` writable, at CPU and, where a runner has one, GPU. | LR-C6, LR-C7 |
| 4.5 | juniper-ml, juniper-cascor-worker | `macos` and `ubuntu-24.04-arm` CI lanes for juniper-logging and the worker's import (D5); a checklist per physical host. | LR-C8, LR-82 |

### 2.2 State of phase 4 on 2027-01-02

| PR | Landed as | What it left |
|---|---|---|
| 4.1 | juniper-deploy#315 | `scripts/test_container_logs.sh` starts the five services on a read-only root and reads their records from `docker compose logs`, in CI too |
| 4.2 | juniper-deploy#316 | A Deployment is `12factor` unless it mounts a logs volume; `custom` without a volume, or replicas sharing one, fails the render. cascor's logs PVC is off by default, so `helm upgrade` deletes the claim. The chart cannot enforce audit retention in 12-factor mode: the cluster's log store does |
| 4.3 | juniper-data#594, juniper-cascor#866, juniper-canopy#894, juniper-cascor-worker#270 | **`LogsDirectory` does not create the directory in time**: systemd 259 opens the `append:` file first, and the start fails with status 209/STDOUT. Each unit's install steps create `/var/log/juniper` first. **All four system units ran under a system manager on 2027-01-02**: systemd 259 as PID 1 in a container on yamaguchi, with each repo's `main`. Each logged to `/var/log/juniper/<service>.log` and nothing to the journal, and in `custom` mode wrote only to its checkout's `logs/`. Three did not start from a new clone as their headers described: juniper-data and juniper-canopy lacked a directory their `ReadWritePaths` names (juniper-data#596, juniper-canopy#904), and the worker's header did not say it needs a server URL (juniper-cascor-worker#272) |
| 4.4 | juniper-cascor-worker#271 | `util/test_installed_wheel.bash`, on x86-64 and arm64. **LR-C7 was checked on 2027-01-02** with the script's new `--gpu` (juniper-cascor-worker#272), on yamaguchi's RTX 2080 with torch 2.15.0: 419 passed, 7 skipped. No runner has a GPU, so it is run by hand. The same PR has four candidate processes write to one stdout and requires whole records (LR-C5's hazard) |
| 4.5 | juniper-cascor-worker#271 and this note's PR | `ci-logging.yml`'s `lan-platforms` job, on Intel macOS (`macos-26-intel`; `macos-latest` is Apple silicon) and arm64 Linux. The hosts are in [`JUNIPER_2026-12-30_JUNIPER-ECOSYSTEM_LOGGING-LAN-HOST-CHECKLIST.md`](JUNIPER_2026-12-30_JUNIPER-ECOSYSTEM_LOGGING-LAN-HOST-CHECKLIST.md), and none has been checked. The worker does not install on turing natively: it needs torch 2.10 or newer, which has no Intel macOS wheel |

- **Faults in the chart that predate this plan.** juniper-deploy#318 fixes two: the worker's default probe ran `kill`, which its image lacks, and the Redis tag the chart named is gone from Docker Hub. juniper-deploy#320 (chart 3.0.0, 2026-12-31) fixes the other two: cascor and canopy refused to start without a bind attestation the chart did not make (SEC-F22), and the chart pointed canopy at a juniper-data key file that it did not mount. The dashboard is now private in a cluster, and the chart attests that itself.

---

## 3. Releases

Each goes through the release train (`release-train.yml`, `mode=propose`, then `mode=ceremony`) and waits for the Overtoad at its `pypi` gate. A fix counts as delivered when the installed artifact carries it (LR-72).

| After | Package | Version | Why that version |
|---|---|---|---|
| Phase 1 | juniper-logging | 0.1.1 | New package. 0.1.0 reached TestPyPI only: its publish check imported the package without its dependency |
| Phase 1 | juniper-observability | 0.5.0 | An unknown level name now raises; 12-factor writes stdout. canopy caps `<0.5.0` and must release to admit it |
| Phase 1 | juniper-service-core | 0.9.0 | New dependency on juniper-logging (`>=0.1.1`) for `AUDIT_LEVEL`; consumers cap `<0.9.0`. It does not depend on juniper-observability, which it never imports |
| Phase 2 | juniper-cascor-model | 0.2.0 | New dependency on juniper-logging and per-instance loggers. Ships only after the juniper-cambium session is told (LR-23) |
| Phase 2 | juniper-cascor | 0.17.0 | Modes, per-PID files, new timestamp. Carries phase 0 |
| Phase 2 | juniper-cascor-worker | 0.8.0 | Floors model 0.2.0; carries 3.4 if ready |
| §1.2's ruling | juniper-logging | 0.2.0 | `default_mode()` changes for existing contexts and gains a parameter: a minor before 1.0. First, because the capped packages below widen to admit it |
| §1.2's ruling | juniper-observability, juniper-service-core, juniper-cascor-model, juniper-cascor | next release each | Each caps `juniper-logging<0.2.0`; without a wider cap, pip cannot put 0.2.0 beside them |
| Phase 3 | juniper-canopy, juniper-data, juniper-recurrence | next minor each | Modes and new floors; recurrence's order change (D3) |
| Phase 3 | the four client and model libraries | next patch each | `NullHandler` only; may wait for each package's next release |
| Phase 3 | juniper-ml | next minor | Extras admit the new floors |

### 3.1 State on 2026-12-30

- **Released through phase 2** (PyPI): juniper-logging 0.1.2, juniper-observability 0.5.0, juniper-service-core 0.9.0, juniper-cascor-model 0.3.0, juniper-cascor 0.17.0, juniper-cascor-worker 0.9.0. The version numbers ran ahead of the table above for cascor-model and the worker, which had released in between.
- **juniper-logging 0.2.0 is on PyPI** since 2026-12-30 09:40Z: Release `juniper-logging-v0.2.0` at `0a7713365` (proposal juniper-ml#3212, publish run 52677255459, notes `notes/releases/RELEASE_NOTES_juniper-logging_v0.2.0.md`).
- **The Overtoad requested the nine releases below on 2026-12-30 (09:37Z).** Eight Releases were cut that day, in this order. For each, TestPyPI is published and its install verified, and the publish run waits at the `pypi` gate, which the Overtoad approves. PyPI still serves the left-hand version of each.

| # | Package | PyPI | Release | Tag, repo and commit | Bump PR | Publish run | Carries |
|---|---|---|---|---|---|---|---|
| 1 | juniper-observability | 0.5.0 | 0.5.1 | `juniper-observability-v0.5.1`, juniper-ml `09f40733` | juniper-ml#3217 | 52732147526 | The `juniper-logging<0.3.0` cap (juniper-ml#3210) |
| 2 | juniper-service-core | 0.9.0 | 0.9.1 | `juniper-service-core-v0.9.1`, juniper-ml `0da5dfd7` | juniper-ml#3218 | 52732472990 | The same cap, and 3.6 |
| 3 | juniper-cascor-model | 0.3.0 | 0.3.1 | `juniper-cascor-model-v0.3.1`, juniper-cascor `7d8b1e12` | juniper-cascor#861 | 52732979416 | The cap (juniper-cascor#860) |
| 4 | juniper-cascor | 0.17.0 | 0.17.1 | `v0.17.1`, juniper-cascor `3d1598e5` | juniper-cascor#862 | 52733027417 | The cap, and the candidate weight bound of 20 (juniper-cascor#856) |
| 5 | juniper-cascor-worker | 0.9.0 | 0.10.0 | `v0.10.0`, juniper-cascor-worker `f5ca2cd0` | juniper-cascor-worker#269 | 52733031159 | 3.4: a new dependency and a wider `--log-level` |
| 6 | juniper-data | 0.18.1 | 0.19.0 | `v0.19.0`, juniper-data `5f943657` | juniper-data#590 | 52733085799 | 3.2: breaking defaults |
| 7 | juniper-recurrence | 0.10.0 | 0.11.0 | `juniper-recurrence-v0.11.0`, juniper-recurrence `8bed5925` | juniper-recurrence#290 | 52733088960 | 3.3, and two changes outside this plan: `serve` binds `127.0.0.1` by default (juniper-recurrence#288, breaking) and the `certifi` and `urllib3` lock pins (juniper-recurrence#287) |
| 8 | juniper-canopy | 0.11.0 | 0.12.0 | `v0.12.0`, juniper-canopy `71059480` | juniper-canopy#892 | 52733094874 | 3.1: breaking; it also admits juniper-observability 0.5.x, which 0.11.0 caps out, and carries "Candidate Weights Kept" (juniper-canopy#884) |

- **Patch, not minor, for releases 1 and 2.** The release train's detector proposed minors. canopy, data and recurrence cap `juniper-observability<0.6.0`, and data and juniper-ml's `[tools]` cap `juniper-service-core<0.10.0`, so a minor of either would have been capped out by the releases that need it. Each proposal's body records the override.
- **Images**: releases 4 to 8 each published their GHCR image from the Release (`publish-image.yml`); no `pypi` gate holds an image. Every image's lock still pins juniper-logging 0.1.2, so no image's default mode changes yet.
- **Not in releases 4 and 6**: the fix for security audit finding SEC-F35 (`GET /v1/health/live` returned an exception's text; juniper-cascor#863, juniper-data#591) merged after each release's commit and waits for each repo's next release.
- **Release 9, juniper-ml 0.13.0, is published**: Release `v0.13.0` at juniper-ml `df216abf` (2026-12-31 00:39Z; bump juniper-ml#3230, publish run 52872212336), on PyPI since 2026-12-31 02:50Z. Its `[recurrence]` extra admits juniper-recurrence 0.11.0 (`<0.12.0`). Its notes are archived by juniper-ml#3241.
- **Notes**: releases 1 and 2 were archived by the release train's ceremony (juniper-ml#3219, juniper-ml#3220). Releases 3 to 8 are `notes/releases/RELEASE_NOTES_juniper-cascor-model_v0.3.1.md`, `RELEASE_NOTES_juniper-cascor_v0.17.1.md`, `RELEASE_NOTES_juniper-cascor-worker_v0.10.0.md`, `RELEASE_NOTES_juniper-data_v0.19.0.md`, `RELEASE_NOTES_juniper-recurrence_v0.11.0.md` and `RELEASE_NOTES_juniper-canopy_v0.12.0.md`, rendered by `util/ad-hoc/2026-12-30_render_logging_phase3_release_notes.py`.

**Later on 2026-12-30:** releases 1 to 8 are on PyPI. The Overtoad asked for the SEC-F35 fixes that releases 4 and 6 lack, and two security patches followed. Both are on PyPI since 2026-12-31 (juniper-cascor 02:51Z, juniper-data 02:52Z), and all three packages' PyPI files carry TestPyPI's sha256:

| Package | Release | Commit | Publish run | Carries |
|---|---|---|---|---|
| juniper-cascor | 0.17.2 | `0a164ac6` | 52859848546 | juniper-cascor#863, juniper-cascor#864 |
| juniper-data | 0.19.1 | `6063b435` | 52860061649 | juniper-data#591, and a `juniper-logging>=0.2.1` floor (juniper-data#592) |

juniper-deploy pins both images since juniper-deploy#317; it pinned releases 4 to 8 in juniper-deploy#314. Their notes are `notes/releases/RELEASE_NOTES_juniper-cascor_v0.17.2.md` and `notes/releases/RELEASE_NOTES_juniper-data_v0.19.1.md`.

The client and model libraries' `NullHandler` (3.5) rides each package's next release. juniper-cascor-model 0.3.1 carries it. On 2027-01-02 it is on `main` and unreleased in four: juniper-data-client (PyPI 0.6.0), juniper-cascor-client (0.8.0), juniper-recurrence-client (0.4.0) and juniper-recurrence-model (0.8.1).

---

## 4. Every requirement, its PR and its check

"Met" rows keep their state; the check stays in CI so a later phase cannot undo it.

| Requirement | PR | Check that proves it |
|---|---|---|
| LR-01 mode switch | 1.4; 2.3, 3.1 to 3.4 | LR-33's kit sets `JUNIPER_<APP>_LOG_MODE` and `JUNIPER_LOG_MODE` and asserts the sinks each repo opens |
| LR-02 12-factor is stdout, no file | 1.4, 2.3, 3.1 to 3.4 | A run in 12-factor with an unwritable cwd: every record on stdout, nothing on stderr, no file created |
| LR-03 same fields, undecorated | 1.4, 3.1 | Golden-line test: a custom file record and a 12-factor line carry the same fields in the same order, with no ANSI bytes |
| LR-04 infrastructure redirects | 4.1 to 4.3 | Compose test, Helm template test, `systemd-analyze verify` |
| LR-05 decoration on a TTY console only | 1.4, 3.1 | Console under a pty decorated; piped console and file plain |
| LR-06 first record names destinations | 1.4 | Test reads the first record of a fresh process |
| LR-07 same records in both modes | 1.4 | The same emit sequence in both modes yields the same messages |
| LR-10 nine levels everywhere | 1.2; 2.1, 3.1 to 3.4 | Each repo emits at each of the nine names in both modes |
| LR-11 one table | 1.2 | `rg` gate: no level number defined outside juniper-logging |
| LR-12 STATUS 22, below AUDIT | 1.2 | Unit test: a STATUS threshold keeps AUDIT, an AUDIT threshold drops STATUS |
| LR-13 `addLevelName`, FATAL 60 | 1.2, 1.5 | `logging.getLevelName(60) == "FATAL"` after import |
| LR-14 JSON `level` and `level_no` | 1.4 | JSON formatter test, mapping table test |
| LR-15 unknown names fail | 1.2, 1.5, 3.4 | Each configuration route given `bogus` raises |
| LR-16 cascor#679 | 0.1 | The 2026-09-23 repro reports 0 errors and the record in the file sink at TRACE |
| LR-20 class interface | 2.1, 3.1 | Setter and getter per parameter, round-trip test |
| LR-21 per-instance level | 2.2 | REQ §1's probe row "unit A … after unit B" reads 0 |
| LR-22 one level state | met (cascor); 3.1 | REQ §1's probe rows; canopy gets the same test |
| LR-23 juniper-cambium contract | kept through 2.1 to 2.7 | REQ's probe `adapter_attrs_present` and its filtered-line arm in CI |
| LR-30 every route | 1.3; adoption PRs | LR-33's kit covers each route |
| LR-31 the order | 1.3, 3.3 | LR-33's kit: each adjacent pair, higher wins |
| LR-32 resolved when used | 1.3, 2.1 | The kit's import-then-setter case (#814's named case) |
| LR-33 the table, every form | 1.3 (kit), 2.7, each adoption | Run against source, package tree and built wheel in CI |
| LR-34 names and aliases | 1.3, 3.1, 4.1 | Legacy name emits `DeprecationWarning`; compose test greps for unprefixed names |
| LR-35 one resolution per process | 2.3 | Service test: `Settings.log_level` and the cascor class report the same level, VERBOSE included |
| LR-36 host level reaches libraries | 2.3, 3.4 | Worker at WARNING through each route: no candidate INFO |
| LR-37 config files ship or go | 2.3, 3.1, 3.2 | Wheel and image contain each file the code reads; `rg` finds no unread logging config |
| LR-40 never inside the env or `/tmp` | 1.4, 2.7, 3.1, 3.6 | Wheel test asserts the directory is outside `sys.prefix`; G-TMP |
| LR-41 missing directory created | met; kept by 1.4 | Existing tests |
| LR-42 sink failure never raises | 1.4, 3.1 | Read-only directory: record on console, one stderr notice, caller continues |
| LR-43 one file per process | 1.4, 2.3 | Two processes, two files, PID in each name |
| LR-44 one rotation owner | 2.3, 3.1 | Each log file has one handler that rotates |
| LR-45 flush per record | 1.4 | Kill -9 after emit; the record is in the file |
| LR-46 console off by policy | 1.4 | `JUNIPER_<APP>_LOG_CONSOLE=false`: no console output |
| LR-47 runs never share evidence | 1.4 | Follows from per-PID files; tested with LR-43 |
| LR-50 cascor's record stays compatible | 2.4, 2.5 | Envelope harness (cascor#680); one test per parser |
| LR-51 JSON as a separate setting | 1.4, 1.5, 3.1 | `format=json` in both modes; no repo-local JSON formatter (`rg`) |
| LR-52 real call site | 3.1 | canopy record names the caller's file and line |
| LR-53 ISO 8601 UTC timestamp | 1.4, 2.5 | Formatter test; envelope harness |
| LR-60, LR-61 cost | met; kept | REQ's probe timings, unprofiled A/B against the parent commit in each phase-2 PR (LR-62) |
| LR-62 how cost is measured | rule | Applied in 0.2 and phase 2 |
| LR-63 `%`-args outside hot files | not planned | Needs a ruling (§5) |
| LR-64, LR-65 | 2.6 (D4) | Candidate at INFO emits no per-epoch records; `display_frequency=` decides progress lines |
| LR-70 one source, gated both ways | 0.3 | Drift test fails on a `src/`-only module |
| LR-71 behaviour moves to the source first | met | cascor#820 before #821 |
| LR-72 delivered when installed | rule; §3 | Each release's verification installs the published wheel |
| LR-73 tests against the wheel | 1.1, 2.7 | CI jobs install `dist/*.whl` |
| LR-80 real emit path in tests | 0.2 | No session-wide stub; `rg` gate on `_log_at_level =` in conftest |
| LR-81 probes print `__file__`, log under `tmp/` | rule | Every probe in this arc |
| LR-82 each context's check | phase 4 | The LR-C rows below |
| LR-85 `NullHandler` in libraries | 3.5 | Import test: top-level logger has one `NullHandler`, no other handler |
| LR-86 libraries obey the host | 2.2, 3.4 | As LR-36 |
| LR-90 audit channel and retention | 1.4, 3.1, 4.2 | canopy test: a `log_ws_*` event reaches the audit sink at a WARNING application level; Helm values test for retention |
| LR-91 one AUDIT definition | 1.2, 1.5 | `rg` gate: `AUDIT_LEVEL = 25` only in juniper-logging |
| LR-95 docs | 0.4, 2.7, each repo's PR | Doc check names the code's numbers and variables |
| LR-C1 compose | 4.1 | Compose test and `read_only` smoke |
| LR-C2 k8s | 4.2 | Template test and kind smoke |
| LR-C3 on-host user space | 1.4, 2.7 | Wheel test: directory outside `sys.prefix` and site-packages |
| LR-C4 systemd | 0.5, 4.3 | `systemd-analyze verify`; `ReadWritePaths` covers the resolved directory |
| LR-C5 on-host GPU, many processes | 1.4 | N-process append test at the longest candidate record seen |
| LR-C6, LR-C7 external hosts | 4.4 | Installed-wheel tests with only `$HOME` writable |
| LR-C8 LAN compute | 4.5 (D5) | `macos` and arm64 CI lanes; per-host checklist |

---

## 5. Out of this plan

- **LR-63's 236 `%`-args sites outside the hot files** need a ruling under ROADMAP decision 6 before anyone changes them.
- **cascor#817** (each `CandidateUnit` reseeds the process) changes results; it stays its own issue.
- **juniper-harcot's `print()` output** is CLI output, not application records under REQ §3's scope; say if it should adopt juniper-logging.
- **The catalogue defects** in REQ §2.3 (`JR-ML-OBS-020`'s source row, `JR-ML-ARCH-231` still "proposed") are a catalogue edit, not logging code; one juniper-ml PR can fix them whenever you want.
- **ROADMAP P3 to P7's remaining items** (lazy frame and timestamp, ELK export) are not requirements in REQ; phase 2 does not block them.

## 6. Next step

A person runs the LAN host checklist (§2.2). The `NullHandler` of 3.5 still waits for the next release of four libraries (§3.1).
