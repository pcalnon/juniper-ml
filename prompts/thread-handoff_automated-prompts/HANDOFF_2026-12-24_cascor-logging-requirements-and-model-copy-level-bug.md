# HANDOFF 2026-12-24 — cascor logging: the juniper-cascor-model level bug, and one requirements list for Juniper logging

- **Written by**: thread T-01a2a678-3b17-7293-8d34-c1aeae2d3da5 ("CasCor logging handoff"), together with thread T-01a2a577-b1dc-7675-9798-bbe911aa7014 ("LMU/CasCor hybrid network", juniper-cambium), which found the defect.
- **Runs alongside**: the juniper-cambium session. It is still running. Do not edit juniper-cambium, and do not touch its branch or worktree.
- **Live probe**: 2026-12-24, about 05:15–05:40 UTC. Ran `git fetch` on juniper-cascor, which showed `origin/main` = `2cd89ac`. Ran `gh issue view 573`, `pip show` in `JuniperCascor1`, a PyPI JSON query, and `diff` between site-packages and the checkout.

## Goal statement (paste as the new thread's first prompt)

Read `juniper-ml/prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-24_cascor-logging-requirements-and-model-copy-level-bug.md` in full first. You have three jobs, in this order:

1. **Evaluate the logging defect the juniper-cambium session found** (§1 below). Re-derive each claim yourself against cascor `origin/main` and against the published `juniper-cascor-model` wheel, and say which claims hold. Two points need particular care: the bug is fixed in one copy of the logger and not the other, and the only published wheel predates every fix.
2. **Evaluate all Juniper logging work done to date** (§2): the code each repo ships, the designs, the roadmap and its owner rulings, the merged PRs, the open issues, and the requirements already catalogued. Report where each one stands, and back each status with a probe, not with what a document says.
3. **Condense one requirements list for Juniper logging** from both evaluations, plus the owner's requirements in §3, which must all appear. Write it as a new juniper-ml note, `notes/JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md`, following the notes naming convention in `juniper-ml/AGENTS.md`. Number every requirement, and give each one its source (a document and section, a PR or issue, a probe, or "owner, 2026-12-24"), whether it is MUST or SHOULD, and its current state (met / partly met / not met / conflicts with a ruling). Where a requirement conflicts with an existing owner ruling or design decision, name both and leave the conflict for the owner to rule on. Do not resolve it yourself.

**Owner approvals for this work arc (granted 2026-12-24):**
- **Merging is approved.** You may open and merge this arc's PRs: the requirements note, corrections to the logging documents, and evaluation evidence and scripts. This approval does not expire at a session boundary for this arc.
- **The divergence is filed** as [cascor#814](https://github.com/pcalnon/juniper-cascor/issues/814). Comment there with your verified findings, and on cascor#573 where its status changes.
- Every commit must be signed: commit on a signed host, or use `util/open_signed_pr.py`.
- **Merge only after the PR's required checks pass**, and never push to `main` directly.

**Still needs the owner:** publishing any package release (including a `juniper-cascor-model` 0.1.x), changing code in juniper-cascor or any other repo beyond this arc's documents and scripts, filing the separate reseeding issue, and deleting or truncating the 305 MB log file in the shared conda env. Ask before any of these.

## 1. The defect, as found by the juniper-cambium session

**The headline: three copies of the logger, and they disagree.** The juniper-cambium session re-checked this on 2026-12-24 by building a bare `CandidateUnit` with `CandidateUnit__log_level_name="WARNING"` and training it for 5 epochs:

| Copy | What it is | INFO lines printed |
|---|---|---|
| PyPI wheel `juniper-cascor-model` 0.1.0 | Uploaded 2026-06-14, tag `juniper-cascor-model-v0.1.0`, the only release. pip-installed in `JuniperCascor1` site-packages | 24 |
| `juniper-cascor/juniper-cascor-model/` on `main` (`2cd89ac` = `origin/main`) | Still version 0.1.0 in its `pyproject.toml`, with unreleased changes | 24 |
| `juniper-cascor/src/` on `main` | The canonical copy | 0 |

The cascor#573 steps (P1.1 onward, plus #563's frame fix) landed in `src/` only. The likely fix is owner decision 4, which is ruled and not implemented: re-extract the package logger from `src/`, retire `_INTENTIONAL_DIVERGENCE` (`juniper-cascor-model/tests/test_drift.py:31`), and cut a juniper-cascor-model release. **Publishing that release needs the owner's explicit approval.** Verify this framing rather than adopting it.

**Import trap.** In `JuniperCascor1`, `import candidate_unit` loads the **wheel**, even though an editable `juniper_cascor` 0.11.0 in the same environment maps `candidate_unit` to `juniper-cascor/src/`. A fix in the checkout is therefore not what a plain import picks up. Use `PYTHONPATH=<cascor>/src` or `PYTHONPATH=<cascor>/juniper-cascor-model`, and print `candidate_unit.__file__` in every probe.

**Context.** While building an adapter around cascor's `CandidateUnit` (juniper-cambium worktree `worktrees/juniper-cambium--feature--candidate-adapter-and-latch-reach--20261223-2224--963390ed`, commits `40e7071`, `27d53e7`, `bd896c3` and `eb5bc04`, local only), that session found that a unit's log level has no effect.

**Symptom.** `CandidateUnit(..., CandidateUnit__log_level_name='ERROR')` trained for 300 epochs still printed INFO lines every epoch, for example:
`+[candidate_unit.py: 587] (2026-12-23 22:25:05) [INFO] CandidateUnit: train: Forward pass: UUID: …, epoch: 293`.
**Four INFO lines an epoch** (the session's commits said three; its correction is `0d9baaf`). One 300-epoch training on the wheel printed 1,204 lines:
- 300 each from `candidate_unit.py` 587, 591 and 593;
- 301 from 966 (`_calculate_correlation`, once per output per epoch plus once after the loop);
- one each from 189, 561 and 670.

On `main` the four per-epoch sites are 606, 610, 612 and 1034. The same run also printed 30 lines from 695 (`_display_training_progress`, every 10 epochs), even though `train_detailed` was given `display_frequency=10**9`. The display uses the constructor's value, not the argument. That is a second, smaller defect.

**Cost.** The cost comes from walking the stack. Neither the print nor the file write is what makes it slow.
- The adapter's tests took 96 s with the logger left alone and 3 s with it silenced, measured (commit `40e7071`).
- The unsilenced pytest run wrote 3,122 lines, about **30 ms per line under pytest**.
- A flat benchmark (2,000 lines, stdout to memory, file in a temp dir) gives **0.53 ms per passing line and 4 µs per filtered one**. `Logger.set_level("ERROR")` changed nothing (634 µs per line).
- `_frame_info` (wheel `logger.py` 230–235; `main` package copy 260) calls `inspect.getouterframes(frame)[1]` five times per line, which builds a `FrameInfo` for every frame on the stack: **89 % of the profile**. The cost therefore grows with stack depth. `src/` stopped this in cascor#563 ("resolve the caller from f_back"), and the package copy never got that change.
- The earlier "15 ms per line, from reopening the file" was an inference, and it was wrong.
- `logging.disable` has no effect, because nothing goes through stdlib handlers.

**Mechanism** (wheel line numbers; `main`'s package copy in brackets):
- `_level_logger_config` (a number, 20) and `_level_logger_name` (a name, "INFO") are set once in the class body, at 160–162 [160–162], from `JUNIPER_CASCOR_LOG_LEVEL` / `CASCOR_LOG_LEVEL` (`cascor_constants/constants.py` 580–624). The filter uses `_level_logger_config` while `Logger.is_configured()` is false, which it was in every run.
- `_filter_by_level` / `_log_at_level` are at 401–439 [426; 443–460]. Each passing line is `print`ed at 428 [453], then the file is reopened and appended to at 434–435 [460].
- `set_level` (371–381 [396]) writes only `_log_level`, which only `isEnabledFor` (900–918 [925]) reads. So `isEnabledFor` guards respect the level, and plain `info()` calls do not.
- **The environment variables do work in 0.1.0 when set before import.** With `JUNIPER_CASCOR_LOG_LEVEL=WARNING` the attributes become 30 / WARNING and INFO stops. `JUNIPER_CASCOR_LOG_DIR` moves the file (`constants.py:422`). Only the runtime and per-object routes are broken.
- `Logger.is_valid_level` (279 [304]) tests `level == level`, so it accepts anything. It is fixed in `src/` (370).
- The log file sits inside the conda env because the wheel resolves its log directory relative to its own location: `/opt/miniforge3/envs/JuniperCascor1/lib/python3.14/logs/juniper_cascor.log`, 304.7 MB and 2.29 M lines, created 2026-09-26. 1.16 M of those lines are dated 2026-12-22 and come from another session; the juniper-cambium session added about 11,800 lines (2 MB) on 2026-12-23. **Never run cascor unsilenced in `JuniperCascor1` without `JUNIPER_CASCOR_LOG_DIR`**, and do not delete or truncate that file without the owner.

**Provenance of the fix.** cascor#644 (`bbdcbb6`, P1.1, 2026-09-11) changed only `src/log_config/logger/logger.py` and a new test, `test_logger_level_state_reconciliation.py`. The only commit to touch the package copy since it was created (#328) is #652 (P1.3), which added the level constants the byte-identical `candidate_unit.py` needs. `candidate_unit.py` is byte-gated, while the logger, on `_INTENTIONAL_DIVERGENCE`, is not compared at all. The distributed worker (`juniper-cascor-worker`) imports this package, so the same flood plausibly hits workers. Check this against `notes/JUNIPER_2026-08-23_JUNIPER-CASCOR_CANDIDATE-WORKER-LOGGING-PATHOLOGY-FIX-DESIGN.md` and JR-ML-OBS-020 ("20+ log calls per `CandidateUnit.__init__` × pool_size").

**Not logging; keep it out of this work.** `CandidateUnit.__init__` reseeds the global numpy, `random` and torch generators, sets `os.environ["PYTHONHASHSEED"]`, and on CUDA sets two cudnn flags (wheel: `_initialize_randomness` 302–334, `_seed_hash` 399–406; `main`: 336–340 and 425). It is unchanged on `main` in both trees. Changing it changes candidate initialisation, and so changes results. The effective seed is `random_seed + candidate_index`, and a seed of 0 means "use the default 42". Record it as a separate finding.

**Status: the logger divergence is filed as [cascor#814](https://github.com/pcalnon/juniper-cascor/issues/814) (2026-12-24, owner-approved).** The reseeding finding is not filed. The juniper-cambium records are local only (that repo has no remote), so a GitHub issue cannot link to them:
- `juniper-cambium/notes/JUNIPER_2026-12-23_JUNIPER-CAMBIUM_SUB-PROJECT-PLAN-AND-STATUS.md` (its status log, and P3 in §5.1);
- that repo's `AGENTS.md`, on branch `feature/candidate-adapter-and-latch-reach` (corrected in `0d9baaf`).

Its evidence scripts are in that worktree under `tmp/cascor-log-bench/` (`bench.py`, `env_check.py`, `bare_unit.py`). They redirect the log file. Read them; do not modify them.

### 1.1 What a fix must keep: the juniper-cambium adapter contract

`contained_cascor_state(quiet_level)` in `juniper-cambium-model/juniper_cambium_model/cascor_candidates.py` contains both effects: the logging and the reseeding, including the cudnn flags. Its 20 tests pass today against all three copies, so converging the package logger onto `src/` as it stands breaks nothing. For that to stay true:
- `log_config.logger.logger.Logger` keeps three class attributes that can be read and assigned: `_level_logger_config`, `_level_logger_name` and `_log_level`. They may become vestigial, but the adapter saves and restores all three, and removing any one makes its tests raise `AttributeError`.
- Either those attributes, or `CandidateUnit__log_level_name` through `Logger.set_level`, must stop INFO at "WARNING". The adapter sets both.
- `candidate_unit.candidate_unit.CandidateUnit` keeps these keyword arguments: `CandidateUnit__input_size`, `__activation_function`, `__random_seed`, `__candidate_index`, `__learning_rate`, `__early_stopping`, `__patience`, `__convergence_threshold`, `__display_frequency`, `__status_frequency` and `__log_level_name`.
- `train_detailed(x=, epochs=, residual_error=, learning_rate=, display_frequency=)` returns an object with `.correlation`. `unit.weights` has shape `(p,)`, `unit.bias` has shape `(1,)`, and the forward pass is `activation(sum(x * w, dim=1) + b)`. The same `(random_seed, candidate_index)` gives the same weights.
- The adapter pins `juniper-cascor-model>=0.1.0,<0.2.0`. A 0.1.x release reaches it; 0.2.0 needs that session to raise the cap.
- If the reseeding is ever removed, one adapter control test fails by design. Tell the juniper-cambium session; that is not a regression.

## 2. Logging work to date (sources to evaluate)

**The cascor redesign arc, cascor#573 (OPEN, last touched 2026-09-22).** These are the documents of record. They are all in `juniper-ml/notes/`; `juniper-cascor/notes/` has none of them.
- `JUNIPER_2026-08-23_JUNIPER-CASCOR_CANDIDATE-WORKER-LOGGING-PATHOLOGY-FIX-DESIGN.md`
- `JUNIPER_2026-08-29_JUNIPER-CASCOR_LOGGING-REDESIGN-DESIGN.md` (superseded in part)
- `JUNIPER_2026-08-29_JUNIPER-CASCOR_LOGGING-CALL-SITE-MIGRATION-ANALYSIS.md`
- `JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-CURRENT-STATE-RECONCILIATION.md`
- `JUNIPER_2026-09-02_JUNIPER-CASCOR_LOGGING-REDESIGN-ROADMAP.md`, phases P0–P7. §13.1 holds the owner's decisions; decision 10 and the P7 Option-D question are still open.
- `JUNIPER_2026-09-09_JUNIPER-CASCOR_LOGGING-PER-LOGGER-LEVELS-DESIGN.md` (decision 5 ruled: A2-bind with a `_default` setter)

The latest state of the arc is in `juniper-ml/prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_logging-arc-consolidated.md`, with its predecessors `HANDOFF_2026-09-24_…` and `HANDOFF_2026-09-22_…`. Its evidence is in `juniper-ml/reports/2026-09-23_logging-arc-handoff-consensus/`. As of that handoff, P2.1 had not started and the round-2 reconciliation was unapplied. Nothing on cascor `main` since then mentions logging. Confirm both.

**Merged logging PRs on cascor `main`:** #644 (P1.1), #648 (P1.2), #652 (P1.3), #653 (P1.5), #667, #670 (P1.4), #675 (P6.4, hot files only), #680 (P0.4 harness), #681 (P1.4 fix half). **Open:** cascor#679 (`LogConfig` binds the custom-level closures so VERBOSE/TRACE records are lost, and B20: the record never reaches the file sink).

**The code each repo ships** (inventory and compare):
- juniper-cascor: `src/log_config/` (the custom `Logger` and `LogConfig`), `juniper-cascor-model/log_config/` (the divergent copy), `src/profiling/logging_utils.py`, `conf/logging_config.yaml`, `conf/logging.conf` and siblings.
- juniper-canopy: `src/logger/logger.py` (`CascorLogger`, `TrainingLogger`, `UILogger`, `ColoredFormatter`, `JsonFormatter`, stdlib-based with `addLevelName`) and `src/audit_log.py` (JR-ML-OBS-033).
- juniper-data: `conf/logging*.{conf,yaml}`, and `JUNIPER_DATA_LOG_LEVEL` / `JUNIPER_DATA_LOG_FORMAT`.
- juniper-recurrence: `juniper-recurrence/juniper_recurrence/logging_config.py`.
- juniper-ml: `juniper-observability/juniper_observability/logging.py` (`JuniperJsonFormatter`, `configure_logging`) and how juniper-service-core uses it.
- juniper-deploy: `k8s/helm/juniper/templates/cascor-pvc-logs.yaml` and the compose files. juniper-k8s as well.
- The client and worker repos: whatever they do. The worker gets cascor's logger through juniper-cascor-model.

The environment variables in use today include `JUNIPER_{CASCOR,CANOPY,DATA,RECURRENCE}_LOG_LEVEL`, `JUNIPER_{CASCOR,CANOPY,DATA,RECURRENCE}_LOG_FORMAT`, `JUNIPER_CASCOR_LOG_DIR`, `JUNIPER_SERVICE_LOG_DIR`, `JUNIPER_CANOPY_AUDIT_LOG_PATH` and the legacy `CASCOR_LOG_LEVEL`. Note their prefix conventions against juniper-config-tools' env-prefix migration helpers.

**Requirements already catalogued**: `juniper-ml/notes/requirements/by-area/OBS.md`, the logging rows in `by-repo/{cas,can,ml}.md` and `by-status/proposed.md`, and `notes/interface_proposals/*` (R0-02, R1-01, R1-03, R1-05, R2-02 and R3-02 all discuss logging). `juniper-cascor/notes/development/CASCOR_ENHANCEMENTS_ROADMAP.md` and `juniper-cascor/docs/source/{REFERENCE,MANUAL}.md` describe the logger as documented.

## 3. Owner requirements (2026-12-24): include all of them

- **Mode switching**, from the custom mode to a 12-factor mode:
  - The 12-factor mode logs to stdout, with the same log line structure as the custom mode.
  - Its output is plain, undecorated text.
  - Infrastructure redirects stdout to the appropriate `/var/log` file(s), where applicable, as part of system implementation and configuration (systemd units, compose, k8s).
- **Custom mode:**
  - It writes to local logging directories.
  - Its output is well decorated.
  - It supports the custom levels TRACE, VERBOSE, DEBUG, INFO, STATUS, WARNING, ERROR, CRITICAL and FATAL. **No Juniper logger defines STATUS today** (probed: cascor, canopy, data, recurrence and observability). Propose where it sits numerically and how stdlib and JSON consumers see it.
  - It has an object interface and a class interface.
  - It is configurable through these mechanisms, with one clearly defined order of precedence (state the order as a requirement):
    - 12-factor compliant environment variables;
    - configuration files, both project-wide and application-specific;
    - reasonable defaults set as constants, both project-wide and application-specific;
    - object input parameters whose defaults are the appropriate constants;
    - class input parameters whose defaults are the appropriate constants;
    - setter and getter methods for each parameter, in object and class versions.
  - **This defect is a precedence failure**: a class setter loses to an import-time environment read. The requirement must make that impossible and say how a test proves it.
- **Compatible contexts**:
  - Docker Compose containers;
  - k8s-managed containers;
  - on-host user-space applications;
  - on-host systemd services;
  - on-host GPU;
  - external-host CPU;
  - external-host GPU;
  - external compute on the LAN, including Intel macOS, ARM CPUs in a Raspberry Pi cluster, and dedicated neural-network accelerator boards.

  For each context, state where logs go in each mode, what must not happen, and how the requirement is checked. Things that must not happen include writing inside a conda env or site-packages (as now), writing to a read-only root filesystem, losing records when the log directory is missing, and one file shared unsafely by many worker processes.

## 4. Traps

- **A checkout is not a deployment.** Judge "fixed" separately for cascor `src/`, cascor's `juniper-cascor-model/` on `main`, and the PyPI wheel (which is what `JuniperCascor1` imports). Print `__file__` in every probe.
- Redirect the log in every probe: set `JUNIPER_CASCOR_LOG_DIR` to a directory under `juniper-ml/tmp/`.
- The roadmap's own §2.2 lists five sequencing traps. Read them before proposing an order.
- Line numbers in the 09-xx documents are at old revisions. Re-derive each one before citing it.
- No profiled timing counts (cProfile inflated the discarded path 3.17×, per round 1). Use unprofiled wall-clock A/B runs.
- `/tmp` is prohibited. Scratch goes in `juniper-ml/tmp/`, and scripts go in `util/ad-hoc/` with the standard header.
- The orphan reaper and `KILL_WORKERS` hazards in `juniper-ml/AGENTS.md` apply if you run any service.

## 5. Verify your starting state

```bash
cd /home/pcalnon/Development/python/Juniper
git -C juniper-cascor fetch -q origin && git -C juniper-cascor log --oneline -1 origin/main      # 2cd89ac on 2026-12-24
git -C juniper-cascor log --oneline origin/main -- juniper-cascor-model/log_config/logger/logger.py   # expect #652, #328 only
git -C juniper-cascor show --stat bbdcbb6 | grep '|'                                                 # #644 touched src/ only
grep -n '_INTENTIONAL_DIVERGENCE' juniper-cascor/juniper-cascor-model/tests/test_drift.py
curl -s https://pypi.org/pypi/juniper-cascor-model/json | python3 -c 'import json,sys;print(list(json.load(sys.stdin)["releases"]))'
gh issue view 573 -R pcalnon/juniper-cascor --json state,updatedAt; gh issue view 679 -R pcalnon/juniper-cascor --json state; gh issue view 814 -R pcalnon/juniper-cascor --json state
ls -la /opt/miniforge3/envs/JuniperCascor1/lib/python3.14/logs/juniper_cascor.log
```

## 6. Git state at handoff

- juniper-ml: this handoff file lands on `main` through a signed PR opened by thread T-01a2a678-3b17-7293-8d34-c1aeae2d3da5. Run `git pull` on `main` before you start.
- juniper-cascor: `main` at `2cd89ac`, read only.
- juniper-cambium: owned by the concurrent session. Do not touch it.
