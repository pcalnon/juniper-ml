# Juniper logging requirements

- **Project**: Juniper ecosystem (every repo that logs; the note lives in juniper-ml)
- **Author**: Paul Calnon
- **Date**: 2026-12-24; re-measured 2026-12-26
- **Version**: 0.3.1
- **Status**: Proposed; every conflict ruled. 64 requirements. The Overtoad ruled all 11 conflicts in §5 on 2026-12-24 (§5.1). This note moves no code. The implementation plan is [`JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`](JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md).
- **Measured at** (v0.3.1, 2026-12-26): juniper-cascor `2273ea7` (`origin/main`), juniper-canopy `41611c18`, juniper-data `0ac18b76`, juniper-recurrence `62fc62b1`, juniper-cascor-worker `38fad3e0`, juniper-deploy `1574ba4d`, juniper-ml `75b75e2c`, and the PyPI wheel juniper-cascor-model **0.1.1** (2026-12-25), which is what `JuniperCascor1` imports. The cascor and worker states were re-probed; for canopy, data, recurrence, observability, service-core and deploy, no logging code changed between the v0.3.0 SHAs and these (`git diff --stat`: lint config, CI, test runners, image pins and the two systemd env names only), so their v0.3.0 states carry over.
- **Measured at** (v0.3.0, 2026-12-24): juniper-cascor `2cd89ac`, juniper-canopy `27a53431`, juniper-data `7e0eed3`, juniper-recurrence `cd67807`, juniper-cascor-worker `82e5454`, juniper-deploy `44d3130`, juniper-ml `e9d94c9c9`, and the wheel `juniper_cascor_model-0.1.0-py3-none-any.whl` (2026-06-14).
- **Related**: [cascor#814](https://github.com/pcalnon/juniper-cascor/issues/814) (the package logger defect), [cascor#573](https://github.com/pcalnon/juniper-cascor/issues/573) (the redesign arc), [cascor#679](https://github.com/pcalnon/juniper-cascor/issues/679); [`JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md`](JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md) (below: ROADMAP), [`JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-CURRENT-STATE-RECONCILIATION.md`](JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-CURRENT-STATE-RECONCILIATION.md) (RECON), [`JUNIPER_2026-08-29_JUNIPER-CASCOR_LOGGING-REDESIGN-DESIGN.md`](JUNIPER_2026-08-29_JUNIPER-CASCOR_LOGGING-REDESIGN-DESIGN.md) (DESIGN), [`JUNIPER_2026-09-09_JUNIPER-CASCOR_LOGGING-PER-LOGGER-LEVELS-DESIGN.md`](JUNIPER_2026-09-09_JUNIPER-CASCOR_LOGGING-PER-LOGGER-LEVELS-DESIGN.md) (P4-DESIGN); the work order is `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-24_cascor-logging-requirements-and-model-copy-level-bug.md` (HANDOFF).
- **Evidence**: [`util/ad-hoc/2026-12-24_cascor_logger_three_copies_probe.py`](../util/ad-hoc/2026-12-24_cascor_logger_three_copies_probe.py), output archived as [`reports/2026-12-24_logging-requirements/cascor_logger_three_copies_probe.json`](../reports/2026-12-24_logging-requirements/cascor_logger_three_copies_probe.json) (v0.3.0) and [`reports/2026-12-26_logging-requirements-v0-3-1/cascor_logger_three_copies_probe.json`](../reports/2026-12-26_logging-requirements-v0-3-1/cascor_logger_three_copies_probe.json) (v0.3.1); cascor#679's repro, [`util/ad-hoc/2026-09-23_logconfig_custom_level_binding_repro.py`](../util/ad-hoc/2026-09-23_logconfig_custom_level_binding_repro.py), rerun at `2273ea7` into [`reports/2026-12-26_logging-requirements-v0-3-1/cascor_679_repro.txt`](../reports/2026-12-26_logging-requirements-v0-3-1/cascor_679_repro.txt).

**Since v0.3.0, cascor#814 is fixed and shipped.** cascor#820 made `src/`'s file write best-effort, Path C's included (ruling C7); cascor#821 re-extracted the logger as a pure copy, retired the drift allowlist, made an installed copy log under `$XDG_STATE_HOME/juniper/juniper-cascor/logs`, and runs the #814 cases against the built wheel in CI; juniper-cascor-model 0.1.1 (PyPI 2026-12-25) and juniper-cascor 0.16.0 (2026-12-26) carry them. juniper-cascor-worker#255 passes the worker's level to each candidate, and worker 0.7.0 (2026-12-26) floors model 0.1.1. Fourteen requirements and context LR-C3 moved (LR-15, LR-22, LR-23, LR-32, LR-33, LR-36, LR-40, LR-42, LR-60, LR-70 to LR-73, LR-86); per-object levels (LR-21), cascor#679 (LR-16) and everything outside cascor and the worker did not.

Juniper has no logging requirement that applies across the ecosystem: every repo logs its own way, and the one cascor logger shipped in three copies that disagreed. This note verifies the defect that exposed that (cascor#814), records where every repo and the cascor#573 arc stand, and condenses one numbered requirements list, the Overtoad's 2026-12-24 requirements included. Where a requirement conflicts with an earlier ruling, §5 names both sides and leaves the ruling to the Overtoad.

Each requirement carries a source, MUST or SHOULD, and a state: **met**, **partly met**, **not met**, or **conflicts** (with a ruling, see §5). "Overtoad 2026-12-24" marks the requirements in HANDOFF §3. A state is backed by a probe or a code read at the SHAs above, not by what an earlier document says. "Inferred" marks a state taken from code without running it.

---

## 1. cascor#814 holds, and is wider than filed

The probe builds a bare `CandidateUnit` at `CandidateUnit__log_level_name="WARNING"` and trains it for 5 epochs, against each copy, in its own subprocess. Each child prints the `__file__` it imported and sets `JUNIPER_CASCOR_LOG_DIR` under juniper-ml's `tmp/`; the 305 MB shared log in the conda env stayed at 304,735,740 bytes. Timings are unprofiled wall clock, median of three bursts of 100 lines.

| What was measured | PyPI wheel 0.1.0 (site-packages) | `juniper-cascor-model/` at `2cd89ac` | `src/` at `2cd89ac` | All three copies, 2026-12-26 (wheel 0.1.1, both trees at `2273ea7`) |
|---|---|---|---|---|
| INFO lines from a unit built at WARNING, 5 epochs | 24 | 24 | **0** | 0 |
| `Logger.set_level("ERROR")`, then `Logger.info` emits | yes | yes | **no** | no |
| `isEnabledFor(INFO)` after `set_level("ERROR")` | False | False | False | False |
| `JUNIPER_CASCOR_LOG_LEVEL=WARNING` set before import silences INFO | yes | yes | yes | yes |
| `is_valid_level("bogus")` | True | True | **False** | False |
| Unit A built at WARNING, then unit B at INFO: INFO lines from training A for 3 epochs | 15 | 15 | **15** | **15** (LR-21 still not met) |
| `train_detailed(display_frequency=10**9)` with constructor value 10, 30 epochs: progress lines | 3 | 3 | **3** | **3** (LR-65 still not met) |
| Log directory is read-only: `Logger.info` | prints to console, returns | prints to console, returns | **raises `PermissionError`** | prints to console, returns; one stderr notice |
| µs per passing line, stack depth 5 / 60 | 1,972 / 7,593 | 2,420 / 9,702 | 54 / 56 | 40 to 56 at both depths |
| µs per filtered line, stack depth 5 / 60 | 7.6 / 5.0 | 5.6 / 4.2 | 1.4 / 1.5 | 1.1 to 1.6 |
| Global numpy state reseeded; `PYTHONHASHSEED` set | yes; `9` | yes; `9` | yes; `9` | yes; `9` (cascor#817) |

The first three columns are the 2026-12-24 measurement that confirmed cascor#814; the last is the 2026-12-26 rerun. With no `JUNIPER_CASCOR_LOG_DIR`, the 0.1.1 wheel now resolves `~/.local/state/juniper/juniper-cascor/logs/juniper_cascor.log` (it was `<env>/lib/python3.14/logs/`).

What held from HANDOFF §1 on 2026-12-24, re-derived (cascor#820 and #821 have since fixed the level defect, the drift gate's blind spot, the stack-walk cost and the file inside the env; the worker follows its host's level since worker#255):

- **The level defect.** `set_level` writes only `_log_level` (package copy `logger.py:396-405`), which only `isEnabledFor` reads; the emit filter reads `_level_logger_config` / `_level_logger_name` (`:446`), set once in the class body (`:160-162`). So guards obey the level and plain `info()` calls do not. cascor#644 (P1.1, `bbdcbb6`) fixed this in `src/` only. The only commit to touch the package logger since #328 created it is #652 (P1.3), which added the eight level constants.
- **The drift gate cannot see it.** `juniper-cascor-model/tests/test_drift.py:31` puts `log_config/logger/logger.py` on `_INTENTIONAL_DIVERGENCE`, so the file is never compared, while `candidate_unit.py` is byte-gated and identical in both trees. The package's own CI (`ci-cascor-model.yml`) runs its tests against an editable install, and no package test asserts that `set_level` stops emission.
- **The cost is the stack walk.** The package copy still resolves the caller with `getattr(getouterframes(frame)[1], name)` (`logger.py:260`), five times a line; cost grows with stack depth (2.0 ms to 7.6 ms per line from depth 5 to 60 here). `src/` uses `f_back` (cascor#563) and stays flat at about 55 µs. The cambium session's 0.53 ms per line was a shallower stack; under pytest it measured 30 ms. A `python -c` harness inflates the 0.1.0 figure further (77 ms at depth 5) because `<string>` frames send `getouterframes` down its slow source-lookup path; the probe runs its child from a file for that reason.
- **The env variables work; only the runtime and per-object routes fail.** Set before import, `JUNIPER_CASCOR_LOG_LEVEL` silences INFO in all three copies, and `JUNIPER_CASCOR_LOG_DIR` moves the file.
- **The worker ships it.** juniper-cascor-worker imports `CandidateUnit` from the package on every task (`task_executor.py:44`; the worker adopted the package in #102 on 2026-06-14 and has released it since v0.5.0), hard-codes `CandidateUnit__log_level_name="INFO"` (`constants.py:75`), and its locks pin `juniper-cascor-model==0.1.0`; the published worker 0.6.1 requires `juniper-cascor-model>=0.1.0`. **ROADMAP §13.1 decision 4's ground that the package is "latent rather than live" because the worker "imports nothing from it" is wrong**, and was wrong when written on 2026-09-09. Not observed on a running worker.
- **The file lands in the conda env.** The wheel resolves its log directory from its own location, so the default is `<env>/lib/python3.14/logs/juniper_cascor.log` (`cascor_constants/constants.py:416-440`, identical in both trees).

What is wider than filed:

1. **No copy has a per-object level, `src/` included.** `self.logger = Logger` is the class and `set_level` is a classmethod, so `CandidateUnit__log_level_name` sets one process-wide threshold and the most recently built unit wins. In `src/` it works only for the last unit built. This is what LR-21 asks for, and what P4-DESIGN's A2-bind (ROADMAP decision 5) designs; it is not implemented anywhere.
2. **A verbatim re-extract of `src/`'s logger, as decision 4 rules, would break the worker on a read-only log directory.** The package copy's divergence is not all stale: it also swallows any `OSError` from the file write (CW-05 gap #3), while `src/` catches only `FileNotFoundError` (`logger.py:586-602`). The probe shows `src/` raising `PermissionError` out of `Logger.info`. The worker's systemd unit runs under `ProtectSystem=strict` and k8s pods under `readOnlyRootFilesystem: true`, where the default directory inside the env is read-only. See LR-42, LR-71 and conflict C7. **Resolved**: ruling C7 ported the best-effort write into `src/` first (cascor#820), then the re-extract (cascor#821).
3. **`train_detailed` ignores its `display_frequency` argument in all three copies**, `src/` included (`candidate_unit.py:583` re-initialises from `self.display_frequency`).
4. **The reseeding is in all three copies** and is not logging; §6 records it. Filed since as cascor#817.

### 1.1 What a fix for cascor#814 must keep

The juniper-cambium adapter (HANDOFF §1.1) works against all three copies today: the three class attributes exist and are assignable in each (probe: `adapter_attrs_present`), and setting them to WARNING silences INFO in each (the probe's filtered-line arm uses that route). LR-23 carries the contract. A fix that only re-extracts `src/` keeps it; a fix that removes `_level_logger_config`, `_level_logger_name` or `_log_level`, or ships as `juniper-cascor-model` 0.2.0, needs the juniper-cambium session told first.

---

## 2. Where Juniper logging stands

### 2.1 Every repo logs differently

| Repo | Mechanism | Where records go | Format | Levels beyond stdlib |
|---|---|---|---|---|
| juniper-cascor CLI | Custom `Logger` classmethods (Path A) plus stdlib via `LogConfig` and `conf/logging_config.yaml` (Path B) | stdout (`print`) and `<repo>/logs/juniper_cascor.log`, opened per record | `+[file: line] (YYYY-MM-DD HH:MM:SS) [LEVEL] message` | TRACE 1, VERBOSE 5, FATAL 60 (`constants.py:536-543`) |
| juniper-cascor service | Paths A and B, plus `configure_logging` with a `RotatingFileHandler` (Path C, `api/observability.py:78-121`) | stdout (A), **stderr** (C), and **three writers to one `juniper_cascor.log`**, of which only C rotates (RECON N-9) | Text, or JSON on stderr for propagating loggers only when `JUNIPER_CASCOR_LOG_FORMAT=json` | As above; `AUDIT` 25 (`api/workers/audit.py:26`) |
| juniper-cascor-model (wheel and package tree) | A byte-gated pure copy of `src/`'s Path A (cascor#821; 0.1.1) | stdout, and `$XDG_STATE_HOME/juniper/juniper-cascor/logs/juniper_cascor.log` for an installed copy (`~/.local/state/...` when unset); file write best-effort with one stderr notice | As cascor | As cascor |
| juniper-cascor-worker | stdlib `basicConfig`, plus the package's Path A for every candidate | stderr (own), stdout and the installed copy's `$XDG_STATE_HOME` file (candidates) | `%(asctime)s [%(levelname)s] %(name)s: %(message)s` | None of its own; `--log-level` takes 4 names (`VALID_LOG_LEVELS`) and reaches `CandidateUnit` since worker#255 (0.7.0); no log-level env variable |
| juniper-canopy | `CascorLogger` family (`src/logger/logger.py`), built at import (`main.py:119-121`), plus root `configure_logging`, plus `audit_log.py` | stdout and `logs/<name>.log` relative to the working directory (100 MB rotating, per process); stderr (root); audit to a NullHandler | Coloured console; text or JSON file | TRACE 1, VERBOSE 5, FATAL 60 |
| juniper-data | `configure_logging` | stderr | Text or JSON | Names TRACE to FATAL accepted in settings; none registered, so they fall back to INFO |
| juniper-recurrence | `configure_logging`, `basicConfig` fallback | stderr | Text or JSON | None |
| juniper-observability | `JuniperJsonFormatter`, `configure_logging` (one `StreamHandler`, stderr, no file) | stderr | JSON (`timestamp`, `level`, `logger`, `message`, `service`, `request_id`) or plain | None; an unknown name, TRACE and VERBOSE included, silently becomes INFO |
| juniper-service-core | Subprocess output to `$JUNIPER_SERVICE_LOG_DIR` or `$PWD/logs` | `subprocess_<name>.log`, append | Raw child output | `AUDIT` 25 (`workers/audit.py:27`, exported) |
| Client libraries, recurrence-model | `getLogger` only | The host's handlers | n/a | None; no `NullHandler` |
| juniper-deploy | Compose: Docker default driver, no rotation; one `juniper-cascor-logs` volume shared by `juniper-cascor` and `juniper-cascor-demo`. Helm: `readOnlyRootFilesystem: true`, a logs PVC for cascor only, `json` format in production values | Container stdout/stderr; `/app/logs` for cascor | Per service | n/a |
| juniper-harcot | `print()` | stdout, stderr | Text, JSON prints | None |

No repo defines STATUS (case-sensitive `git grep` across all eleven repos). Systemd units (`scripts/juniper-{cascor,canopy,data,cascor-worker}.service`) set no `StandardOutput=`, so stdout goes to the journal; they grant `ReadWritePaths` to each checkout's `logs/` under `ProtectSystem=strict` and `ProtectHome=read-only`. **The worker's unit does not name the candidates' log directory**: the installed model copy now defaults to `~/.local/state/juniper/juniper-cascor/logs`, which `ReadWritePaths` does not name, so wherever `ProtectHome=read-only` is enforced every candidate file record falls back to the console. On yamaguchi it is not: the user manager (systemd 259) does not apply `ProtectHome=read-only` to user units, and a record from a transient unit with the worker's sandbox lands in `~/.local/state/...` ([`util/ad-hoc/2026-12-26_worker_unit_candidate_log_probe.bash`](../util/ad-hoc/2026-12-26_worker_unit_candidate_log_probe.bash)). juniper-cascor-worker#260 points the unit at its granted `logs/`.

### 2.2 The cascor#573 arc stopped on 2026-09-23

Verified with `gh` and `git log` at cascor `2cd89ac`, and re-checked at `2273ea7`: between 2026-10-03 and cascor#820 (2026-12-25) no commit touched `src/log_config/`, `juniper-cascor-model/log_config/` or `conf/logging*`. cascor#820 and #821 are the only logging commits since; 0.16.0's worker-pool deletion (#824) touched no logging code.

| Phase or ruling | State | Evidence |
|---|---|---|
| P0.1 / P0.2, the logging share | Done 2026-09-22: 16.70 % attributable (re-derived 28 to 29 %), so P2 runs | ROADMAP decision 1 |
| P0.4, envelope and marker harness | Merged | cascor#680, `6276c459` |
| P0.3 volume census, P0.5 conftest stub, P0.7 keep #573 current | Not done; the session-wide `_log_at_level` stub is still at `src/tests/conftest.py:891` / `:948` | Code read |
| P1.1 to P1.5, level-system correctness | Merged in `src/` (#644, #648, #652, #653, #667, #670, #681); **only #652 touched the package logger** | `gh pr view` |
| "Phase 1 complete" (#573's only comment) | Overstated: cascor#679 is open and still reproduces at `2cd89ac` (VERBOSE/TRACE records through `LogConfig` are dropped and never reach the file) | Probe by this evaluation's cascor lane |
| P2 logger internals (P2.1 lazy frame and timestamp, P2.2 closures) | Not started | `logger.py` unchanged since #667 |
| P3 sinks, P4 per-logger levels, P5 JSON convergence, P7 export | Not started | Code read |
| P6.4 `%`-args, hot files only | Merged (#675); 236 sites outside the hot files need a new ruling | ROADMAP decision 6 |
| P6.1 delete `src/cascade_correlation/backups/` | Authorized, not done | ROADMAP decision 6 |
| Decision 4, converge the package logger | **Done** 2026-12-25 after its "latent" ground proved wrong (§1): best-effort write ported first (#820), pure re-extract and allowlist retired (#821), released as juniper-cascor-model 0.1.1 | cascor#814 (closed) |
| Decision 7, swallowed-pytest investigation | Ruled, not run | ROADMAP decision 7 |
| Round-2 reconciliation of ROADMAP and RECON | 0 % applied: ROADMAP `:179` still says "BUILT"; only spelling and rename sweeps touched those files after `7e952534` | `git log` |

### 2.3 The catalogue has 39 logging rows and no ecosystem requirement

`notes/requirements/` holds 39 rows that touch logging. None states an ecosystem-wide logging contract. Most are canopy code-review items (`JR-CAN-OBS-005`, `-006`, `-016` to `-019`, `JR-CAN-DEP-002`), hot-path cost filed four times (`JR-ML-OBS-020`, `JR-ML-SEC-072`, `JR-ML-PERF-019`, `JR-ML-SEC-035`), and the canopy audit logger (`JR-ML-OBS-033`, `JR-ML-SEC-081` to `-083`, `JR-ML-API-011`), which the interface proposals specify three incompatible ways: 90-day retention (R0-02, R1-03), 30-day (R2-02), or 30 dev / 90 prod (R3-02 D-28). Two catalogue defects matter here:

- `JR-ML-OBS-020` ("20+ log calls per `CandidateUnit.__init__` × pool_size") carries the wrong source row in its Detail field (the "Forward pass" row; the requirement is the "Candidate logging ⚠️ Concern" row) and is marked "designed" with no design behind it.
- `JR-ML-ARCH-231` (CFG-05, prefixed level variable primary) is still "proposed", though cascor implements it (`constants.py:641-668`).

The cascor docs are wrong where they describe the logger (unchanged at `2273ea7`): `docs/source/REFERENCE.md:606-613` gives TRACE 5 and VERBOSE 8, `docs/source/MANUAL.md:231` gives TRACE 5 and VERBOSE 7 (the code: 1 and 5), and both present the deprecated `CASCOR_LOG_LEVEL` as the variable; neither names `JUNIPER_CASCOR_LOG_LEVEL`, `JUNIPER_CASCOR_LOG_DIR` or the second logger copy.

---

## 3. Requirements

"Every Juniper logger" means every component that emits application records: the cascor `Logger` and its copies, canopy's logger family, and the services' `configure_logging` path. Library-only packages are covered by LR-85 and LR-86.

### 3.1 Two modes

| ID | Requirement | | Source | State |
|---|---|---|---|---|
| LR-01 | Every Juniper logger runs in one of two modes, **custom** or **12-factor**, chosen per process by configuration (LR-30) with no code change: `JUNIPER_<APP>_LOG_MODE`, project-wide `JUNIPER_LOG_MODE`, config files, constants. | MUST | Overtoad 2026-12-24 | not met: no repo has a mode switch |
| LR-02 | 12-factor mode writes every record, one line per record, to **stdout**, and opens no log file. | MUST | Overtoad 2026-12-24 | not met: cascor and canopy always write a file; observability's `configure_logging`, and so data, recurrence, canopy's root and cascor's Path C, write to stderr |
| LR-03 | 12-factor mode keeps custom mode's line structure (the same fields in the same order) and is plain, undecorated text: no ANSI colour, padding art or box drawing. | MUST | Overtoad 2026-12-24 | partly met: Path A's line is plain; canopy's console is coloured; formats differ across repos (§2.1) |
| LR-04 | In 12-factor mode the application chooses no path. Where a file is wanted, infrastructure redirects stdout: systemd `StandardOutput=append:/var/log/juniper/<service>.log` (system units with `LogsDirectory=`), a compose logging driver with rotation, the k8s container runtime. Those settings live in each repo's deployment artifacts and are tested. | MUST | Overtoad 2026-12-24 | not met: units inherit the journal; compose sets no `logging:`; Helm relies on runtime defaults |
| LR-05 | Custom mode writes to a local logging directory (LR-40) and to the console, and is well decorated. Decoration applies to the console only, and only on a TTY; the file record keeps its plain shape (LR-50; ruling C2). | MUST | Overtoad 2026-12-24 | partly met: cascor writes both, undecorated; canopy decorates its console |
| LR-06 | The process reports its resolved mode, level, log directory and file in its first record, so an operator can tell where its records go. | SHOULD | This evaluation (#814 went unseen because nothing says where records go) | not met |
| LR-07 | Both modes deliver the same records: a mode changes destination and decoration, never which records are emitted. | MUST | Overtoad 2026-12-24 (same structure) | not met: no modes |

### 3.2 One level table, STATUS included

| ID | Requirement | | Source | State |
|---|---|---|---|---|
| LR-10 | Every Juniper logger supports TRACE, VERBOSE, DEBUG, INFO, STATUS, WARNING, ERROR, CRITICAL and FATAL, in both modes. | MUST | Overtoad 2026-12-24 | not met: no STATUS anywhere; data and observability register none; the worker accepts four names |
| LR-11 | One numeric table, defined once in a shared package (juniper-observability is the natural owner) and imported by every logger: TRACE 1, VERBOSE 5, DEBUG 10, INFO 20, **STATUS 22** (ruling C6), WARNING 30, ERROR 40, CRITICAL 50, FATAL 60. | MUST | ROADMAP P1.2 (cascor#648, one table in cascor); `JR-CAN-OBS-017`; Overtoad 2026-12-24 | partly met: cascor has one table; canopy's numbers match; nothing shares it |
| LR-12 | STATUS sits between INFO and WARNING and **does not reuse 25**, which `AUDIT` already holds in juniper-service-core (`workers/audit.py:27`, in its public `__all__`) and in cascor (`api/workers/audit.py:26`). `logging.addLevelName` keeps one name per number, so a shared 25 would print audit records as STATUS or the reverse. STATUS is **22**, below AUDIT, so a STATUS threshold keeps audit records and an AUDIT threshold drops status chatter (ruling C6). | MUST | This evaluation (probe of all repos); Overtoad 2026-12-24 (C6) | not met: no repo defines STATUS |
| LR-13 | Every custom level is registered with `logging.addLevelName`, so stdlib handlers, thresholds and `getLevelName` work on it. FATAL renders as `FATAL` at 60 and is never confused with stdlib's `logging.FATAL`, an alias for CRITICAL (50). | MUST | Inventory (§2.1) | partly met: cascor and canopy register theirs; observability does not |
| LR-14 | JSON output carries the level name and number (`"level": "STATUS", "level_no": 22`), and a mapping for consumers that know only standard severities: TRACE and VERBOSE to OpenTelemetry TRACE and DEBUG2, STATUS to INFO2 and syslog NOTICE (5), FATAL to OpenTelemetry FATAL. | SHOULD | Overtoad 2026-12-24 ("how stdlib and JSON consumers see it") | not met: `JuniperJsonFormatter` emits the name only |
| LR-15 | An unknown level name fails loudly when configured; it is never accepted as valid or mapped to INFO. | MUST | RECON N-3a; ROADMAP P1.1(c) | partly met: all three cascor copies reject (probe, 2026-12-26); observability still maps it to INFO; the worker's `--log-level` rejects anything outside its four names |
| LR-16 | A record at VERBOSE or TRACE reaches every sink when the level allows it, through every API (`LogConfig`, bound loggers, classmethods). | MUST | cascor#679 | not met: reproduced at `2273ea7` (11 logging errors at TRACE, no record in the file) |

### 3.3 Object and class interfaces

| ID | Requirement | | Source | State |
|---|---|---|---|---|
| LR-20 | A class interface: class-level emit methods (`Logger.info(...)`) and a class setter and getter for each parameter (level, mode, directory, file name, format, console on/off). | MUST | Overtoad 2026-12-24 | partly met: cascor has class `set_level` / `get_level` only |
| LR-21 | An object interface: an object (a `CandidateUnit`, a service) can hold a logger whose parameters differ from the class default and from other objects, with an object setter and getter for each parameter. Building one object never changes another's level. "Object" means each instance, not each logger name: an object binds a child logger whose parameters default to its named parent's (ruling C4, within decision 5's A2-bind). | MUST | Overtoad 2026-12-24; ROADMAP decision 5 (A2-bind, per-logger instances, P4-DESIGN §11) | not met in all three copies: probe row "Unit A … 15" |
| LR-22 | Each logger has one configured-level state, read by both the guard (`isEnabledFor`) and the emit filter, and every setter writes it. | MUST | ROADMAP P1.1 (cascor#644) | met in all three cascor copies (probe, 2026-12-26; cascor#821); canopy's family not measured |
| LR-23 | Until a release that tells the juniper-cambium session first: `Logger._level_logger_config`, `_level_logger_name` and `_log_level` stay readable and assignable class attributes, assigning WARNING to them or calling `set_level("WARNING")` stops INFO, `CandidateUnit` keeps its eleven `CandidateUnit__*` keyword arguments, and the fix ships as a `juniper-cascor-model` 0.1.x release. | SHOULD | HANDOFF §1.1 | met: the attributes exist and filter in all three copies (probe, 2026-12-26), and the #814 fix shipped as 0.1.1 |

### 3.4 Configuration, with one order of precedence

| ID | Requirement | | Source | State |
|---|---|---|---|---|
| LR-30 | Every logging parameter can be set through: 12-factor environment variables; configuration files, project-wide and application-specific; constants, project-wide and application-specific; object parameters and class parameters whose defaults are those constants; object and class setters and getters. | MUST | Overtoad 2026-12-24 | partly met: cascor has env, constants, one config file, a class level setter; no repo has all six |
| LR-31 | One order of precedence, highest first: **(1)** the object's own setting (setter or explicit constructor argument; within one scope the later write wins); **(2)** the class setting (class setter or explicit class parameter); **(3)** the application env variable `JUNIPER_<APP>_LOG_<PARAM>`; **(4)** the project env variable `JUNIPER_LOG_<PARAM>`; **(5)** the application config file; **(6)** the project config file; **(7)** the application constant; **(8)** the project constant. Setters and object parameters override environment variables, and environment variables override configuration files in every repo (ruling C1). | MUST | Overtoad 2026-12-24 (C1); DESIGN D-3 (env over config over default) | partly met: `src/`'s level setter wins (probe); juniper-recurrence ranks its YAML file above env (`settings.py:137-151`) and must change |
| LR-32 | A parameter's default is its constant, but an omitted parameter resolves through levels 3 to 8 **when it is used**, not at import. No value read at import may outrank a later setter or argument. This makes #814's failure, a class setter losing to an import-time read, impossible by construction. | MUST | Overtoad 2026-12-24 ("this defect is a precedence failure") | partly met: the level setter wins in all three cascor copies (probe, 2026-12-26); the log directory and file are still fixed at import with no setter |
| LR-33 | The order is proven by one table-driven test per logger implementation, run against **every distributed form**: the source tree, the package tree and the built wheel. For each adjacent pair of levels in LR-31 it sets both to different values and asserts, through the real emit path (LR-80), that the higher one decides whether a record is emitted and where it goes. #814 is a named case: `JUNIPER_CASCOR_LOG_LEVEL=INFO` before import, then the class setter at ERROR, then `info()` must emit nothing. | MUST | Overtoad 2026-12-24 ("say how a test proves it"); this evaluation | partly met: the #814 case runs against the built wheel in CI (`juniper-cascor-model/tests/test_logger_level_814.py`, `ci-cascor-model.yml`, cascor#821); no table over LR-31's eight levels exists in any repo |
| LR-34 | Env variable names follow `JUNIPER_<APP>_LOG_<PARAM>`, with `JUNIPER_LOG_<PARAM>` as the project layer. Legacy names (`CASCOR_LOG_LEVEL`, `CANOPY_LOG_FORMAT`, `CASCOR_CONSOLE_LOG_LEVEL`, `CASCOR_FILE_LOG_LEVEL`) are read only through juniper-config-tools' `env_with_legacy_alias`, with a `DeprecationWarning`, and deployment files pass the prefixed names. | MUST | `JR-ML-ARCH-231` (CFG-05); inventory | partly met: cascor and canopy alias their level variables; compose passes the host variables `${CASCOR_LOG_LEVEL}`, `${RECURRENCE_LOG_LEVEL}` and `${CANOPY_LOG_FORMAT}`; canopy's two per-handler variables are never applied |
| LR-35 | One resolution per process: a service's settings object and its loggers read the same resolved value. | MUST | Inventory | not met: cascor's `Settings.log_level` reads `.env`, its constants read `os.environ` at import, and `configure_logging` turns VERBOSE and TRACE into INFO for the root logger while the cascor class runs at TRACE |
| LR-36 | A process's configured level reaches every logger it hosts, library loggers included. | MUST | `JR-DEP-DEP-001`; inventory | partly met: the worker's `--log-level` reaches `CandidateUnit` (worker#255, 0.7.0), falling back to INFO for a name cascor does not know; the worker has no log-level env variable and `--log-level` takes four names; cascor's service turns VERBOSE and TRACE into INFO for the root logger (LR-35) |
| LR-37 | A configuration file the code reads ships with the artifact that runs the code, or the code does not depend on it; logging config files nothing reads are removed or marked unused. | MUST | `JR-CAS-TOOL-006`; inventory | not met: cascor's image copies no `conf/` and the wheel ships no `logging_config.yaml` (both inferred, not run); canopy's YAML is in a shape its loader ignores; data's `conf/logging*` and cascor's `logging_config-CANOPY.yaml` are read by nothing |

### 3.5 Destinations, files and processes

| ID | Requirement | | Source | State |
|---|---|---|---|---|
| LR-40 | Custom mode's default log directory is set per context (§4). It is never inside `sys.prefix`, site-packages, a conda env, or an installed package's directory, and never under `/tmp` or `/var/tmp`. | MUST | Overtoad 2026-12-24 ("as now"); Juniper `tmp/` convention; probe | partly met: an installed cascor copy defaults to `$XDG_STATE_HOME/juniper/juniper-cascor/logs` (probe of the 0.1.1 wheel, 2026-12-26; cascor#821); canopy and service-core default to the working directory |
| LR-41 | A missing log directory is created on demand; no record is lost because it was missing. | MUST | Overtoad 2026-12-24; cascor#534 | met: cascor `src/` (create and retry), package tree, canopy, service-core |
| LR-42 | A sink failure (read-only filesystem, permission, full disk) never raises into the caller. The logger falls back to the console and says so once on stderr. | MUST | CW-05 gap #3 (the package copy); Overtoad 2026-12-24 ("read-only root filesystem"); probe | partly met: all three cascor copies and Path C fall back with one stderr notice (probe, 2026-12-26; cascor#820); canopy opens its file at import with no guard (inferred) |
| LR-43 | Many processes never share one log file: in custom mode each process writes its own file, with the PID in its name (ruling C5, replacing DESIGN decision 3's shared file). 12-factor mode needs no file (LR-02). | MUST | Overtoad 2026-12-24 (C5); DESIGN decision 3 (provisional, superseded); ROADMAP P3.4(c) | not met: cascor's processes append to one file |
| LR-44 | Each log file has exactly one rotation owner. | MUST | ROADMAP P3.3; RECON N-9 | not met: three writers share cascor's service file and one rotates; canopy rotates per process |
| LR-45 | Each record is flushed when written, so a crashed run leaves a complete log. | MUST | DESIGN decision 2 (2026-08-29) | met: Path A opens and closes per record; a persistent handle must keep it |
| LR-46 | The console sink can be turned off independently of the file sink: on by default, off in the harness profile, by policy (env and config), not by TTY detection. | SHOULD | ROADMAP decision 2 | not met |
| LR-47 | One process, or two processes sharing a checkout, never interleave or rotate away each other's evidence: every live run sets its own log directory. | MUST | ROADMAP §2.2 trap 1 | partly met: the juniper-ml launchers pass `JUNIPER_CASCOR_LOG_DIR`; a plain run in a checkout or the env does not |

### 3.6 Format and compatibility

| ID | Requirement | | Source | State |
|---|---|---|---|---|
| LR-50 | cascor's file record stays compatible with its consumers: the `+` sentinel, the timestamp (today `(YYYY-MM-DD HH:MM:SS)`; LR-53 sets its successor), anchored message text and the `juniper_cascor.log*` names, unless the same change updates every consumer. The envelope harness enforces it. | MUST | RECON N-4; DESIGN §6; cascor#680 | met in `src/` (harness on `main`) |
| LR-51 | Structured JSON is available as a second format through juniper-observability's `JuniperJsonFormatter`, never a repo-local formatter. Format (`text` or `json`) is a setting separate from mode (LR-01). 12-factor mode defaults to `text`; `json` is opt-in where an aggregator reads it, such as production k8s. Custom mode is the default on-host; 12-factor is the default under compose, k8s and systemd (ruling C3). | SHOULD | DESIGN decision 6; ROADMAP decision 3; Overtoad 2026-12-24 (C3) | partly met: services use it; cascor's Path A and canopy's own `JsonFormatter` do not; no repo separates format from mode |
| LR-52 | A record names its real call site, not the logger's own file. | MUST | `JR-CAN-OBS-019`; cascor#563 | partly met: all three cascor copies resolve the caller (the old two at high cost); canopy not met (catalogued) |
| LR-53 | Every timestamp, in every repo and both modes, is ISO 8601 in UTC with milliseconds, inside parentheses: `(2026-09-01T10:35:59.045Z)`. Cascor's file timestamp changes in the same PR that updates all six of its parsers, with a test that each parser reads the new shape (ruling C10). | SHOULD | `JR-CAN-OBS-018`; Overtoad 2026-12-24 (C10) | not met: cascor's Path A writes local whole seconds `(2026-09-01 05:35:59)` and Path B/C local milliseconds `(2026-09-01 05:35:56,045)`, neither with a zone |

### 3.7 Performance

| ID | Requirement | | Source | State |
|---|---|---|---|---|
| LR-60 | The cost of an emitted record does not grow with stack depth. | MUST | cascor#563; probe | met in all three cascor copies: 40 to 56 µs at depth 5 and 60 (probe, 2026-12-26) |
| LR-61 | A filtered record costs a few microseconds and does no formatting, frame walk or I/O. | MUST | cascor#598, #667; DESIGN D-1 | met in all three copies: 1.1 to 1.6 µs (probe, 2026-12-26) |
| LR-62 | Logging cost is measured as an unprofiled wall-clock A/B against the parent commit; a profiled share is not a cost. | MUST | ROADMAP decision 1 correction (cProfile inflates the discarded path 3.17×) | rule |
| LR-63 | Hot paths use hoisted guards and `%`-args. | SHOULD | ROADMAP decisions 6 and 10; cascor#670, #675 | partly met: two hot files; 236 sites outside them wait for a ruling |
| LR-64 | Per-iteration records in training loops sit at DEBUG or below; INFO is for per-run milestones. | SHOULD | `JR-ML-OBS-020`; HANDOFF §1 | not met: four INFO records per candidate epoch in all copies (`candidate_unit.py:606`, `:610`, `:612`, `:1034`) |
| LR-65 | A per-call cadence argument is honoured: `train_detailed(display_frequency=)` decides progress records for that call. | SHOULD | HANDOFF §1; probe | not met in all three copies |

### 3.8 One source, released

| ID | Requirement | | Source | State |
|---|---|---|---|---|
| LR-70 | Each logger implementation has one source. Copies are generated from it and byte-gated in both directions, with no allowlisted divergence; a module added on one side fails the gate until the other has it. | MUST | ROADMAP decision 4 (ruled 2026-09-09); ROADMAP §2.2 traps 2 and 5 | partly met: the allowlist is retired and the logger is byte-gated (cascor#821); the gate runs one way only, every package file against `src/`, so a module added to an extracted directory in `src/` alone passes (`test_drift.py:67-95`) |
| LR-71 | Behaviour that only a copy has, and that a deployment needs, moves into the source **in its own PR, before** the re-extract: the package's best-effort file write (LR-42) and its env-relative directory override. In `src/`, a failed file write falls back to the console, says so once on stderr, and training continues, in the service and the CLI alike. The decision-4 re-extract then stays a pure copy (ruling C7). | MUST | Probe (`src/` raises on a read-only directory); Overtoad 2026-12-24 (C7) | met: cascor#820 landed before the re-extract (#821) |
| LR-72 | A logging fix counts as delivered when the artifact consumers install carries it: a `juniper-cascor-model` release, and the worker's locks moved to it. | MUST | HANDOFF §4 ("a checkout is not a deployment"); PyPI probe | met for #814: juniper-cascor-model 0.1.1 (PyPI 2026-12-25); worker 0.7.0 floors `>=0.1.1` and both its locks pin 0.1.1; juniper-cascor 0.16.0 carries #820. The rule applies to every later phase |
| LR-73 | Logging tests run against the built wheel in CI, not only an editable install. | MUST | This evaluation | partly met: `ci-cascor-model.yml` runs `test_logger_level_814.py` against the built wheel (cascor#821); its other tests, and every other repo's logging tests, use the checkout or an editable install |

### 3.9 Verification

| ID | Requirement | | Source | State |
|---|---|---|---|---|
| LR-80 | Tests exercise the real emit path. No session-wide fixture stubs it; a test that wants silence redirects the sink. | MUST | RECON N-8; ROADMAP P0.5; `JR-ML-SEC-035` (P0) | not met: `src/tests/conftest.py:937-955` stubs `_log_at_level` for the whole session, for a `getouterframes` cost `src/` no longer has |
| LR-81 | Every probe or test of a logger prints the `__file__` it imported and sets the log directory under the repo's `tmp/`. | MUST | HANDOFF §4 (the `JuniperCascor1` import trap) | rule |
| LR-82 | Each context in §4 has the check its row names, in CI where the platform allows. | SHOULD | Overtoad 2026-12-24 ("how the requirement is checked") | not met |

### 3.10 Libraries, audit and documentation

| ID | Requirement | | Source | State |
|---|---|---|---|---|
| LR-85 | A library (client, model package) configures no handler and writes no file; it adds a `NullHandler` to its top-level logger. | SHOULD | Python logging guidance; inventory | partly met: clients configure nothing but add no `NullHandler`; juniper-cascor-model writes files through Path A |
| LR-86 | A library's records obey its host's configuration: a host that sets WARNING through any LR-30 route gets no INFO from the library. | MUST | #814 | partly met: the worker's `--log-level` reaches its candidates (worker#255); env and config routes do not exist for the worker; client libraries untested |
| LR-90 | Security audit records go to a dedicated channel the application level cannot filter out, in both modes (12-factor: stdout with an audit marker; custom: their own file), kept 30 days in development and 90 days in production (ruling C11, after R3-02 D-28). | MUST | `JR-ML-OBS-033`; R0-02 §4.6; R3-02 D-28; Overtoad 2026-12-24 (C11) | not met: canopy never calls `configure_audit_logger`, so `log_ws_*` events reach a `NullHandler` |
| LR-91 | One `AUDIT` level definition, shared. | SHOULD | Inventory | not met: defined twice (service-core, cascor) |
| LR-95 | Each repo documents, per mode and context, where its records go, its variables and the precedence; cascor's docs give the code's level numbers and variable names. | MUST | This evaluation (§2.3) | not met: cascor `REFERENCE.md:606-613`, `MANUAL.md:231` |

---

## 4. Contexts: where records go, what must not happen, how it is checked

Each row is a requirement (LR-C1 to LR-C8, all MUST, source Overtoad 2026-12-24) and is **not met** today unless the row says otherwise. "Custom directory" is the default for LR-40; LR-31 lets any level override it. Which mode is a context's default is part of conflict C3's ruling; the proposal is 12-factor in containers and custom elsewhere.

| ID | Context | 12-factor mode | Custom mode | Must not happen | Check |
|---|---|---|---|---|---|
| LR-C1 | Docker Compose container | stdout to the logging driver, `json-file` or `local` with `max-size` / `max-file` set (`JR-DEP-DEP-003`) | A named volume at `/app/logs`, one per service instance | Writing to the image layer; two services or replicas on one file (today `juniper-cascor` and `juniper-cascor-demo` mount the same `juniper-cascor-logs` volume); losing records when the volume is absent | A compose test that every service sets `logging:` options and a mode; a smoke run with `read_only: true` that reads records from `docker compose logs` |
| LR-C2 | k8s-managed container | stdout to the container runtime | Only with a writable volume (PVC or `emptyDir`) mounted at the log directory | Writing to a `readOnlyRootFilesystem` (canopy's import-time file handler would, inferred); one `ReadWriteOnce` PVC shared by replicas | A Helm template test: every Deployment runs 12-factor unless it mounts a logs volume; a kind smoke with `readOnlyRootFilesystem: true` |
| LR-C3 | On-host user-space application | stdout to the terminal or the caller's redirect | `$XDG_STATE_HOME/juniper/<app>/logs` (default `~/.local/state/juniper/<app>/logs`); a checkout run may keep `<repo>/logs` | Writing inside the conda env or site-packages (the 305 MB file, deleted 2026-12-25); under `/tmp`; two runs sharing a checkout's file (trap 1) | A wheel-install test asserting the resolved directory is outside `sys.prefix` and site-packages; LR-33 run against the wheel. **Partly met** for cascor: an installed copy resolves `$XDG_STATE_HOME` (cascor#821); no wheel test asserts it |
| LR-C4 | On-host systemd service | stdout to the journal, or `StandardOutput=append:/var/log/juniper/<service>.log` in a system unit with `LogsDirectory=juniper`; a user unit cannot write `/var/log` and keeps the journal or a `~/.local/state` path | A directory named in `ReadWritePaths=` (today each checkout's `logs/`) | Writing outside `ReadWritePaths` under `ProtectSystem=strict` and `ProtectHome=read-only`: the installed model copy's default, `~/.local/state/juniper/juniper-cascor/logs`, is outside the worker unit's `ReadWritePaths`, so where `ProtectHome=read-only` is enforced every candidate file record falls back to the console (yamaguchi's user manager does not enforce it; §2.1) | `systemd-analyze verify`, and a test that the directory each unit's environment resolves is in its `ReadWritePaths` |
| LR-C5 | On-host GPU (CUDA candidates, forkserver pool) | stdout, from every process | Per-process files or one writer (LR-43) | Torn or interleaved records from processes appending to one file; a handle opened before forkserver start and inherited (RECON N-2) | An N-process append test checking every record whole, at the longest record size seen in a candidate log |
| LR-C6 | External-host CPU (a remote worker) | stdout to that host's supervisor | That host's `$XDG_STATE_HOME/juniper/<app>/logs` | Assuming a filesystem shared with the server; writing into the worker's venv; a host-level setting failing to reach candidate loggers (LR-36) | The worker's tests on an installed wheel with only `$HOME` writable |
| LR-C7 | External-host GPU | As LR-C6 | As LR-C6 | As LR-C5 and LR-C6 | As LR-C5 and LR-C6 |
| LR-C8 | LAN external compute: Intel macOS, ARM CPUs in a Raspberry Pi cluster, neural-network accelerator boards | stdout; the default on boards with read-only or small storage | macOS: `~/Library/Logs/Juniper/<app>`; Raspberry Pi: as LR-C3 with size-capped rotation; boards: none unless a writable volume is configured | Assuming Linux paths, a colour TTY, `/var/log` access or torch at import; wearing an SD card with per-record DEBUG files; a missing directory or read-only root aborting the job | CI on `macos` and `linux/arm64` runners for the logger and the worker's import; a manual checklist for accelerator boards until hardware is in the lab |

---

## 5. Conflicts for the Overtoad to rule on

Each names both sides, as they stood before the rulings. §5.1 records the rulings.

| # | Requirement | Conflicts with | What the ruling decides |
|---|---|---|---|
| C1 | LR-31's order: setters and arguments above env, env above files, files above constants | (a) The Overtoad's 2026-12-24 list, read literally, names env first and setters last, which would let an env read outrank a setter: #814's failure. (b) juniper-recurrence's settings rank its YAML file above env (`settings.py:137-151`). (c) DESIGN D-3 orders env over config but has no setter or argument level | The order, and whether a config file may outrank env anywhere |
| C2 | LR-05: custom mode is "well decorated" | DESIGN D-2: colour on the console only, gated on a TTY, never in the file, because the file's consumers grep it; RECON N-4 / LR-50: the file record is a compatibility surface | Whether decoration applies to the file, or to the console only |
| C3 | LR-02 / LR-03: 12-factor output is plain text | DESIGN decision 6 and ROADMAP decision 3 (JSON through juniper-observability); `values-production.yaml` sets `json` for every service | Whether JSON is a 12-factor option, and each context's default mode |
| C4 | LR-21: a per-object interface | ROADMAP decision 5 rules A2-bind: per-logger instances from a factory, keyed by name. Compatible if each object binds its own logger; not if two objects with one name must differ | Whether "object" means per-instance or per-name |
| C5 | LR-43: no unsafe shared file | DESIGN decision 3 (2026-08-29, provisional): one shared file, a lazily opened per-process handle; its safety rests on `O_APPEND` and on records under `PIPE_BUF`, which cascor's tensor-bearing records can exceed and which is unverified | Keep decision 3 after an atomicity test, or move to per-PID files or one writer |
| C6 | LR-12: STATUS between INFO and WARNING | `AUDIT` = 25 is shipped public API in juniper-service-core (0.8.0 exports `AUDIT_LEVEL`) and duplicated in cascor | STATUS's number (proposed 22), and STATUS's place relative to AUDIT |
| C7 | LR-42 / LR-71: sink failures never raise | ROADMAP decision 4 rules a verbatim re-extract of `src/`'s logger, whose file write raises on a read-only directory (probe) | Backport the package's best-effort write into `src/` first, or in the same change |
| C8 | LR-02: 12-factor opens no file | ROADMAP decision 3 keeps cascor's `RotatingFileHandler` (Path C, `api/observability.py`) | Whether Path C's file handler is off in 12-factor mode |
| C9 | LR-46: the console can be turned off | DESIGN decision 4 (keep stdout, provisional) and the launchers that read stdout captures | None expected: decision 2 of the ROADMAP already scopes this; listed so the Overtoad can confirm |
| C10 | LR-53: time-zone-aware timestamps | LR-50: three of cascor's six timestamp parsers silently skip a line whose timestamp changes shape (RECON N-4) | Whether cascor's file timestamp changes, and with which consumer updates |
| C11 | LR-90: audit retention | 90 days (R0-02, R1-03, `JR-ML-OBS-033`), 30 days (R2-02, `JR-ML-SEC-081`), 30 dev / 90 prod (R3-02 D-28) | The retention |

### 5.1 Rulings, 2026-12-24

The Overtoad ruled these in thread T-01a2a678-3b17-7293-8d34-c1aeae2d3da5, accepting the recommendation for each except where the row says otherwise.

| # | Ruling | Requirements it settles |
|---|---|---|
| C1 | **Setters and object parameters override environment variables.** LR-31's order stands as written: object, class, application env, project env, application config file, project config file, application constant, project constant. Env outranks a config file in every repo, so juniper-recurrence's YAML-over-env order changes. | LR-31, LR-32 |
| C2 | Decoration applies to the console only, and only on a TTY. The file record keeps its plain shape. | LR-05, LR-50 |
| C3 | Mode (custom or 12-factor) and format (text or JSON) are separate settings. 12-factor defaults to text; JSON is opt-in where an aggregator reads it, such as production k8s. Custom mode is the default on-host; 12-factor is the default under compose, k8s and systemd. | LR-01, LR-03, LR-51 |
| C4 | "Object" means each instance: an object binds a child logger whose parameters default to its named parent's. This fits within ROADMAP decision 5 (A2-bind). | LR-21 |
| C5 | In custom mode each process writes its own file, with the PID in its name. This replaces DESIGN decision 3's shared file. | LR-43 |
| C6 | STATUS is 22, below AUDIT (25). | LR-12 |
| C7 | **Port first** (option A). A small cascor PR makes `src/`'s file write best-effort: on any write failure it falls back to the console, says so once on stderr, and **training continues**, in the service and the CLI alike. The decision-4 re-extract follows as a pure copy, then the 0.1.1 release. | LR-42, LR-71 |
| C8 | Cascor's rotating file handler (Path C) is off in 12-factor mode. | LR-02 |
| C9 | Confirmed: the console sink can be turned off in custom mode, and stays on by default. | LR-46 |
| C10 | **ISO 8601 UTC with milliseconds, in parentheses**: `(2026-09-01T10:35:59.045Z)`, in every repo and both modes. Cascor's file timestamp changes in the same PR that updates all six of its parsers, with a test that each parser reads the new shape. | LR-53, LR-50 |
| C11 | Audit records are kept 30 days in development and 90 days in production (R3-02 D-28). | LR-90 |

## 6. Findings outside logging

- **Every `CandidateUnit` reseeds the process.** `CandidateUnit.__init__` reseeds the global numpy, `random` and torch generators, sets `os.environ["PYTHONHASHSEED"]` and, on CUDA, two cudnn flags; the effective seed is `random_seed + candidate_index`, and 0 means 42 (`src/candidate_unit/candidate_unit.py:321-354`, `:418-425`). The probe confirms the reseed and `PYTHONHASHSEED=9` in all three copies, 0.1.1 included. Filed as cascor#817 (open); changing it changes results, so it stays outside the logging work.
- **Four systemd units set an invalid CPU quota.** `CPUQuota=400%%` (cascor, worker) and `CPUQuota=200%%` (canopy, data): systemd 259 logs `Invalid CPU quota '400%%', ignoring.` and runs the service with no limit, because `CPUQuota=` does not expand `%` specifiers. Fixed by juniper-cascor#829, juniper-cascor-worker#259, juniper-canopy#883 and juniper-data#582 (2026-12-26).
- **`JR-ML-OBS-020`'s Detail field holds the wrong source row** (§2.3).
- Resolved since v0.3.0: both systemd units that named removed conda envs now name `JuniperCanopy1` and `JuniperCascor1` (juniper-canopy#879, juniper-cascor-worker#254); canopy's `util/run_tests.bash` and `util/run_all_tests.bash` unset `GIT_DIR` (juniper-canopy#881, #882).

## 7. Next steps

[`JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`](JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md) orders the remaining work into phases, names the PRs, releases and checks, and maps every requirement to the PR that closes it. It waits for the Overtoad's approval before any code changes.

Both stray log files inside `JuniperCascor1` are gone: the 305 MB `lib/python3.14/logs/juniper_cascor.log` on 2026-12-25, and the 118 KB file written there afterwards by the 0.1.0 wheel on 2026-12-26 (with its empty `logs/` directory), both with the Overtoad's approval.
