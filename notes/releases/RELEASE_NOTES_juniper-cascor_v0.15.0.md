# juniper-cascor v0.15.0 Release Notes

**Release Date:** 2026-12-23
**Version:** 0.15.0
**Release Type:** MINOR

---

## Overview

`juniper-cascor` v0.15.0 serves `/ws/v1/workers` from juniper-service-core's worker pool by default: `JUNIPER_CASCOR_REMOTE_WORKERS_POOL` defaults to `shared`, was `own` (stage 4 of juniper-ml's `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md`). The wire does not change, so every juniper-cascor-worker that works against 0.14.0 works against 0.15.0. **Rollback: set `JUNIPER_CASCOR_REMOTE_WORKERS_POOL=own`**, a configuration change that needs no release. The release also carries the worker-pool fixes of stage 1, Sentry on sentry-sdk 3, a pause and resume that can no longer win a race against a stop or a start, and the `juniper-service-core>=0.8.0,<0.9.0` floor.

---

## Release Summary

- **Release type:** MINOR
- **Primary focus:** the shared worker pool as the default, worker-pool fixes, Sentry on sentry-sdk 3
- **Breaking changes:** NO
- **Package:** `juniper-cascor` v0.15.0

---

## What's New

### Added

- **`JUNIPER_CASCOR_REMOTE_WORKERS_POOL=shared` serves `/ws/v1/workers` from juniper-service-core's worker pool.**
  Stage 4 (under Changed below) makes it the default. Stage 3 of juniper-ml's
  `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md`: `src/api/workers/shared_pool.py`
  adapts cascor's task and result format to service-core's coordinator (`CascorWorkerTaskProtocol`), keeps the
  cascade's `submit_tasks` / `collect_results` calls as they are, and keeps cascor's admission cap and `"workers"`
  bucket. The wire does not change, so no juniper-cascor-worker release is needed. Under `shared`, one result's
  frames may not sum past `JUNIPER_CASCOR_REMOTE_WORKERS_MAX_TOTAL_BINARY_SIZE` (100 MiB by default), and a few
  malformed-result paths answer as the plan's rulings set (`docs/REFERENCE.md` § Remote Worker System Reference).
  The `juniper-service-core` floor moves to `>=0.8.0,<0.9.0`, and both locks pin 0.8.0.
- **`util/run_tests.py` runs any subset of the tests locally, with the commands CI runs.** It is a thin spec over the
  shared engine, `juniper_ci_tools.run_tests` in juniper-ci-tools 0.10.1: step 5 of § 4.3 of juniper-ml's
  `notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md`. It reads the twelve pytest
  jobs of six workflows as lanes. `all` is the seven a pull request gates on: `unit-tests`,
  `quick-integration-tests`, `integration-tests`, the WS-6 gates `conformance` and `golden-regression`, and the
  `packages` group (`cascor-model`, `protocol`). `security` is opt-in, and `scheduled-tests.yml`'s four lanes are
  optional. The script removes `JUNIPER_CASCOR_LOG_DIR` before the engine starts: CI never sets it, and six unit
  tests assert its unset fallback. An engine outside `juniper-ci-tools>=0.10.1,<0.12.0` exits 3 and names the
  install, since 0.10.0 refuses the conformance and performance-smoke lanes.
  - `src/tests/unit/test_run_tests.py` (marked `unit`, so `unit-tests` collects it) pins the spec against the real
    workflows, the engine's range and `docs/REFERENCE.md`'s new § Running Tests Locally. Without the engine it is one
    collection error that names the install, not an INTERNALERROR that stops the whole session.
  - `pyproject.toml`'s `[test]` extra gains `juniper-ci-tools>=0.10.1,<0.12.0` (pin policy B: § 9.4 of juniper-ml's
    `notes/JUNIPER_2026-11-29_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-0-11-0-DESIGN.md`), which every CI job that runs
    `src/tests` installs through `[all]`. `ci.yml`'s `dependency-docs` installs `.[all]` and then juniper-ci-tools
    again, so its range moves from `>=0.9.0,<0.10.0` to the same one. The lint, screen and per-file-gate installs
    keep theirs.
  - `AGENTS.md` lists the runner; `docs/REFERENCE.md` documents it (§ Running Tests Locally, and the `[test]` table).
    The guides that install the test dependencies by hand (`docs/testing/ENVIRONMENT_SETUP.md`,
    `docs/install/ENVIRONMENT_SETUP.md`, `docs/ci_cd/QUICK_START.md`, `docs/ci_cd/ENVIRONMENT_SETUP.md`) install the
    engine too, and the test file holds every range they state to the spec's.
- **CI runs the tests on Python 3.15 as well, as informational legs that block nothing.** Phase 1 of the ecosystem's
  Python 3.15 migration (the Overtoad's request of 2026-11-14): 3.15 results are reported, and no merge, commit or
  deployment waits on them.
  - `ci.yml`'s `unit-tests` gains `Unit Tests + Coverage (Python 3.15 on ubuntu-latest)`, an `include` entry with
    `experimental: true`. The job's existing `continue-on-error: ${{ matrix.experimental == true }}` applies to that
    leg alone, so a red 3.15 leg leaves `needs.unit-tests.result`, the Quality Gate and the jobs that
    `needs: [unit-tests]` (`quick-integration-tests`, `integration-tests`, `build`) unchanged. The context is not in
    ruleset 15081045. The comment above `continue-on-error` no longer says the macOS leg is in its soak, which #168
    ended on 2026-05-01.
  - The `test` jobs of `ci-protocol.yml` (3.12, 3.13) and `ci-cascor-model.yml` (3.12) gain the same informational
    `Test (Python 3.15)` leg and the job-level expression, so a red 3.15 leg does not stop their `build` jobs. No
    ruleset requires either workflow's contexts.
  - The pattern was measured on juniper-data#538 (run 43655144734): with the 3.15 leg failed on purpose, the leg's
    check read `failure`, that repository's Quality Gate printed `Unit Tests: success` and passed, and every job that
    `needs: [unit-tests]` ran.
  - Unchanged on purpose: `pre-commit` (3.12-3.14; the Overtoad ruled out a 3.15 pre-commit in phase 1), the
    single-version `scheduled-tests.yml`, `golden-regression.yml` and `conformance.yml` lanes, `requires-python`, the
    classifiers, the black, mypy and ruff targets, and the Docker base.
  - `docs/ci_cd/BRANCH_PROTECTION.md` (0.4.5), `docs/ci_cd/MANUAL.md` (0.3.21), `docs/ci_cd/REFERENCE.md` and
    `docs/install/ENVIRONMENT_SETUP.md` describe the legs.
- **One table of `/ws/training` resume frames and answers, shared with juniper-service-core and tested on the
  wire** (the Overtoad's ruling of 2026-11-13, "Four rules + shared table"). `src/tests/fixtures/ws_resume_answers.json`
  holds 60 resume frames (31 `last_seq` values and 29 whole frames) and the reply frames a client reads in four
  server states (`fresh`, `buffered5`, `evicted`, `disabled`). It was seeded from this repository's `main`
  (`a1b0409d`), so it records the answers #754 gave: no handler code changes.
  - `src/tests/unit/api/test_websocket_resume_answer_table.py` serves the app (`create_app` with its own lifespan)
    with uvicorn on a loopback port and drives all 240 cases with the `websockets` client: a handler whose answer
    to any row changes, or a row edited without its handler, fails the unit lane.
  - juniper-ml holds the same bytes at `juniper-service-core/tests/fixtures/ws_resume_answers.json`, which
    juniper-service-core's own handler is tested against, and its `tests/test_ws_resume_answer_table_drift.py`
    compares the two copies (weekly, where juniper-cascor is cloned). Change both copies in the same pair of pull
    requests.
  - `docs/api/API_SCHEMAS.md` (0.3.26) names the table in its resume section.
- **A telemetry test that runs on every FastAPI the floor admits.** In `src/tests/unit/api/test_api_app.py`, the
  port of juniper-data#454's test, `test_create_app_disables_fastapi_native_telemetry`, reads `app._telemetry` and
  skips below FastAPI 0.142. There `telemetry=` is not a parameter, and FastAPI keeps it, as given, in `app.extra`.
  The new `test_create_app_passes_the_telemetry_opt_out_on_every_fastapi` reads whichever the installed FastAPI has,
  so it runs there too. It sets `FASTAPI_OTEL_AUTO_CONFIGURE=true` before building the app: from 0.143 an omitted
  `auto_configure` takes its default from that variable, so a dropped `auto_configure` reads `True`; the other four
  switches default to `True` anyway.
  - Measured against 11 mutants of `create_app`'s `telemetry=` (the keyword removed, each switch dropped, each turned
    on), under `JuniperCascor1`'s FastAPI 0.137.0 and under 0.163.1, the lock's. The new test fails on all 22 runs
    and passes on the unmutated source. The ported test skips on 0.137.0 and passes on 0.163.1 with
    `auto_configure` dropped.

### Changed

- **`/ws/v1/workers` is served by juniper-service-core's worker pool by default.**
  `JUNIPER_CASCOR_REMOTE_WORKERS_POOL` defaults to `shared`, was `own`: stage 4 of juniper-ml's
  `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md`. The wire does not change, so
  every juniper-cascor-worker that works against `own` works against `shared`. **Rollback: set
  `JUNIPER_CASCOR_REMOTE_WORKERS_POOL=own`**, a configuration change; no release is needed. The differences `shared`
  brings are the plan's rulings, listed in `docs/REFERENCE.md` § Remote Worker System Reference. `own` stays until
  stage 5 deletes it.
- **The dependency locks moved** (`requirements.lock`, and `requirements-cpu.lock`, which the image installs),
  through the Dependabot updates merged since 0.14.0 (#770, #775, #786, #791, #797) and this release's floors. The
  notable runtime pins in `requirements-cpu.lock`: `juniper-service-core` 0.7.2 -> 0.8.0 (the shared pool),
  `juniper-observability` 0.4.2 -> 0.4.4 and `sentry-sdk` 2.74.0 -> 3.1.0 (Sentry on sdk 3, Fixed below),
  `fastapi` 0.162.2 -> 0.168.4, `starlette` 1.10.0 -> 1.11.2, `uvicorn` 0.54.0 -> 0.58.0, `uvloop` 0.23.0 -> 0.24.0,
  `pydantic` 2.14.3 -> 2.14.4, `numpy` 2.5.4 -> 2.5.5 and `juniper-data` 0.17.1 -> 0.18.0; 25 pins move in all, and
  none is added or removed.
- **`WorkerRegistry.heartbeat_timeout` is a public, read-only property, and the coordinator reads it** instead of the
  private `_heartbeat_timeout` attribute in its stale-worker re-check. No behavior changes. Stage 1, row 17 of
  juniper-ml's `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md`, matching
  juniper-service-core's registry (the Overtoad's ruling Q2 of 2026-12-20). `test_worker_registry.py` pins the
  property's value.
- **`CI — juniper-cascor-model` runs on every PR, and its new `Model required checks` is a required context.** Owner
  ruling of 2026-11-16. `Test (Python 3.12)` caught #687's drift on 2026-09-24, but no ruleset required it, so the PR
  merged and `main` stayed red for seven weeks. Requiring `Test (Python 3.12)` itself would have stalled every other
  PR: the workflow's `pull_request` trigger was path-filtered, and a required context from a workflow that did not
  run never reports.
  - `pull_request` is unfiltered. A new `changes` job, `Detect cascor-model changes`, diffs the PR against its base,
    and `test` and `build` run only when the PR touches `juniper-cascor-model/**`, `src/candidate_unit/**`,
    `src/utils/**`, `src/log_config/**`, `src/cascor_constants/**` or the workflow: the paths `on.push` still filters
    on.
  - A new `required-checks` job, `Model required checks` (`if: always()`), fails when change detection did not
    succeed, passes when `test` and `build` succeeded, and passes on `skipped` only when the PR touched none of those
    paths.
  - The detector captures the diff before `grep` reads it. The piped form, `git diff … | grep -q` under `pipefail`,
    can fail open: grep exits at its first match, a `git` still writing a long file list dies of SIGPIPE, and the PR
    reads as unchanged. Measured with a 200,000-line list.
  - The design follows juniper-recurrence's package workflows (2026-08-12). The 3.15 leg stays informational:
    `Model required checks` reads `needs.test.result`, which a red 3.15 leg leaves at `success`.
  - Ruleset 15081045 gains the context, from 24 to 25, once this merges. `docs/ci_cd/BRANCH_PROTECTION.md` (0.4.6),
    `docs/ci_cd/MANUAL.md` (0.3.23), `docs/ci_cd/REFERENCE.md`, `docs/ci_cd/QUICK_START.md`, `docs/REFERENCE.md` and
    `AGENTS.md` describe it.
- **The service profiles with Sentry, as the CLI already did: `profile_session_sample_rate=1.0` and
  `profile_lifecycle="trace"`, from `src/api/observability.py`'s `configure_sentry`, which both init sites now
  call** (R15 of juniper-ml's R-OBS-SC-2 follow-ups; juniper-observability 0.4.4).
  - With a DSN set, the SDK profiles every thread while a sampled trace runs, and cascor's traces rate is 1.0. A
    profile chunk carries code locations and thread names, but no frame locals, request data or source context,
    and no hook sees it (juniper-observability 0.4.4's measurement).
  - Before this, only `src/main.py`'s bootstrap passed the two options, and it runs only in the CLI. The service
    starts from `src/server.py` (the Dockerfile's `CMD`) or `uvicorn api.app:create_app --factory`, and neither
    imports `main`, so the service profiled nothing.
  - One wrapper for both sites also keeps the SDK's re-init rule. The SDK keeps one continuous profiler per process,
    and a later `sentry_sdk.init` can turn profiling off or leave an earlier init's profiler running, depending on
    the sentry-sdk release (2.38.0 changed it) and that init's options. A process that initializes twice must pass
    the same profiling options each time.
  - `AGENTS.md`'s Sentry section says so.
- **The image ships torch 2.15.0, the torch whose CUDA stack `requirements.lock` has held since 2026-11-03:
  `ARG TORCH_VERSION` and the `torch==X.Y.Z+cpu` line of `requirements-cpu.lock`'s header move from 2.14.0** (the
  Overtoad's ruling of 2026-11-30, "cascor: 2.15.0 + port #240").
  - #744's regen commit (`af6b7fec`, the lockfile bot's `[dependabot skip]` commit on a Dependabot group bump)
    resolved torch unpinned, so `requirements.lock` took the CUDA stack of PyPI's newest torch, 2.15.0 (on PyPI since
    2026-10-28): `cuda-toolkit` 13.2.2, `nvidia-cudnn-cu13` 9.26.0.51, `nvidia-nvshmem-cu13` 3.7.2 and `triton` 3.9.0,
    where 2.14.0 requires 13.0.3, 9.24.0.43, 3.4.5 and `triton~=3.8.0`. The Dockerfile and the CPU lock's header stayed
    at 2.14.0, and the conf freezes already said `torch==2.15.0`. This moves the image to the lock, not the lock back.
  - Both locks are regenerated with `lockfile-update.yml`'s own steps (uv 0.11.8, Python 3.14). The torch move changes
    no pin: torch 2.15.0's requirements outside the CUDA stack are 2.14.0's except `typing-extensions>=4.13.0` (was
    `>=4.10.0`), which the locks' 4.16.0 meets. `requirements-cpu.lock`'s header now says a torch bump regenerates
    `requirements.lock` first.
  - The PyTorch CPU index serves `torch-2.15.0+cpu` cp314 wheels for manylinux_2_28 x86_64 and aarch64 (checked
    2026-11-30), so neither arch of the image builds torch. `publish-image.yml`'s header names the aarch64 wheel.
  - CI's unit tests already ran on 2.15.0: `ci.yml` installs the newest torch, unpinned, from the CPU index (PyPI on
    macOS).

### Fixed

- **A rejected worker result is requeued once per task per round, not without limit (juniper-cascor#792, behavior
  change).** `submit_result`'s schema, weightless-success and tensor rejects freed the worker and put the task straight
  back on the queue every time. They are deterministic: the requeued task carries the same `candidate_seed` and round
  tensors, so the worker returned the same result, it was rejected again, and the task cycled until the next round or
  `cancel_round`, keeping a worker busy and the remote round waiting for its whole collection budget.
  `_reject_and_requeue_task` now takes R53-F1's shape and shares its counter: it frees and requeues only while
  `PendingTask.fast_reclaims` is below `_MAX_FAST_RECLAIMS` (1), and a further reject leaves the task with its worker
  until the reassignment sweep (`JUNIPER_CASCOR_REMOTE_WORKERS_TASK_REASSIGNMENT_TIMEOUT`, 120 s by default), a new
  round or `cancel_round`. A task the over-32 refusal already requeued in the round is not requeued again by a reject.
  The other tasks of the round still go out and complete. Stage 1 of juniper-ml's
  `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md` (the Overtoad's ruling Q7 of
  2026-12-20: a cap in both pools; juniper-service-core's follows in stage 2).
  - **Tests**: `test_worker_refused_result_release.py`'s new `TestARejectedResultIsRequeuedOncePerRound` (5 cases)
    drives the real message loop. A result rejected every time (weights above 100, NaN, a weightless success) comes
    back once and then waits for the sweep; with three tasks, the two others are accepted and the rejected one stays
    put; and the cap is shared with the over-32 refusal. All five fail on the old coordinator.
    `docs/REFERENCE.md`, `docs/api/JUNIPER_CASCOR_API_REFERENCE.md` and `docs/testing/REFERENCE.md` describe it, and
    no longer say that the weightless-success reject does not requeue (it has requeued through
    `_reject_and_requeue_task` since before this change).
- **The stale-worker sweep requeues every task the coordinator assigned to the dead worker (behavior change).**
  `_check_stale_workers` requeued only the task named by the worker's registry slot. cascor's coordinator and registry
  can disagree: after a soft abort naming an unknown id the slot is empty while the coordinator still assigns the task
  to the worker, so the task stayed on a deregistered worker until the reassignment sweep (up to 120 s more); and after
  a soft abort that took the worker's task for another worker, the slot still named it, so the sweep took it back from
  the worker the coordinator gave it to. The sweep now requeues every unfinished task the coordinator has assigned to
  the worker, each at most once, and nothing else, as juniper-service-core's pool does. Stage 1, row 7 of juniper-ml's
  `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md` (the Overtoad's ruling Q2 of
  2026-12-20).
  - **Tests**: `test_worker_refused_result_release.py`'s dropped-worker case, which pinned the task left on the swept
    worker, now drops the worker through the disconnect path (which still requeues only the slot's task), and a new
    case pins the sweep's requeue; `test_worker_coordinator.py` pins that the sweep leaves another worker's task with
    it. Both new cases fail on the old sweep. `docs/REFERENCE.md` and `docs/api/JUNIPER_CASCOR_API_REFERENCE.md`
    describe it.
- **The reassignment sweep frees a worker only while it holds the timed-out task, and queues the task once (behavior
  change).** `_check_task_timeouts` called `complete_task` on a timed-out task's assignee whatever its registry slot
  held, and appended the task to the queue without checking it. A worker whose slot was emptied (a soft abort naming
  an unknown id) and refilled with a second task lost that task's slot when the first timed out, so it could be handed
  a third task while it still computed the second, and the second could be computed twice (session 24's c8). The sweep
  now frees the assignee only while its slot holds this task, and appends the task only when it is not queued already,
  as in juniper-service-core's pool. Stage 1, row 6 of juniper-ml's
  `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md` (the Overtoad's ruling Q2 of
  2026-12-20).
  - **Tests**: three in `test_worker_coordinator.py`'s `TestHealthMonitor`. The sweep frees the worker holding the
    timed-out task and counts a failure; it leaves a worker that holds another task on that task, uncharged; and it
    does not queue a task twice. The last two fail on the old sweep. `docs/REFERENCE.md` and
    `docs/api/JUNIPER_CASCOR_API_REFERENCE.md` describe it.
- **A result from the wrong worker frees nothing (juniper-cascor#793, behavior change).** `submit_result` refused a
  result for a task assigned to another worker and then freed the submitter's registry slot
  (`complete_task(worker_id, success=False)`). A late valid result for a task the reassignment sweep took back arrives
  while its sender computes its next task, so the free emptied that task's slot: the worker looked idle and could be
  handed a second task while the first stayed assigned to it. The reject now frees nothing, as in
  juniper-service-core's pool; the task stays with its assignee, and the submitter keeps its slot. Stage 1, row 5 of
  juniper-ml's `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md` (the Overtoad's
  rulings Q2 and Q7 of 2026-12-20).
  - **Tests**: `test_worker_refused_result_release.py`'s wrong-worker case, which pinned the empty slot, now pins the
    kept one (the submitter's slot and failure count, and the assignee's task); the refused-result release still frees
    the submitter's task once and then holds the cap. `docs/REFERENCE.md`, `docs/api/JUNIPER_CASCOR_API_REFERENCE.md`
    and `docs/testing/REFERENCE.md` describe it.
- **A worker result refused for its `tensor_manifest` size frees its worker and requeues its task when it names that
  task, once per task per round (behavior change).** R53-F1: the Overtoad's flood-4 rulings S23-Q1 (2026-12-12,
  "Keyed + one retry") and S24-Q1 (2026-12-13, "Wait, like an unknown id"), landed in juniper-service-core's worker
  pool by juniper-ml#2963 and ported to this pool under ruling S24-Q2. `_handle_task_result` refuses a `task_result` whose
  `tensor_manifest` has more than 32 entries before it reads a frame, and the worker kept its task until the
  reassignment sweep (`JUNIPER_CASCOR_REMOTE_WORKERS_TASK_REASSIGNMENT_TIMEOUT`, 120 s by default), so the dispatch
  after the refusal sent nothing. The refusal now calls the new `WorkerCoordinator.release_refused_result`: when the
  result names the task the coordinator has assigned to the worker, and the worker's registry slot holds that task or
  nothing, the task goes to the tail of the queue and the worker is freed (`complete_task(..., success=False)`, which
  counts a failure when the slot held the task), so that dispatch hands the worker the next task.
  - **Keyed.** A refused result that names no task (no `task_id`, or `null`), an id of no task, or another task (a late
    copy of a task the round boundary dropped, another worker's, a finished one) frees nothing. The id is compared by
    equality, never hashed. cascor's coordinator and registry can disagree, and the release follows the coordinator's
    assignment unless that would take something back:
    - **An empty slot frees.** A soft abort naming an unknown id, or a wrong-worker reject (juniper-cascor#793), frees
      the registry slot without requeueing, and the stale-worker sweep can then drop the worker's entry; the
      coordinator still assigns the task to the worker. The slot holds nothing to take back, so the release frees the
      task once, as juniper-service-core's release, keyed on its coordinator's assignment, does.
    - **A slot that holds a different task waits.** After such a slot release the worker can be handed a second task,
      and freeing the first would clear the second's slot.
    - **Another worker's task waits.** A soft abort that names another worker's task takes the task from that worker
      and a later dispatch hands it on, while the worker it was taken from still has it in its registry slot; freeing
      for that worker would take the task from the one the coordinator gave it to.
  - **Capped.** One such reclaim per task per round (`PendingTask.fast_reclaims`, a new last field defaulting to 0;
    `_MAX_FAST_RECLAIMS` = 1). A second refusal of the same task leaves it with its worker until the sweep, as before.
  - **Unchanged.** `submit_result` (a result with no `task_id` that reaches it is still rejected as an unknown id), the
    soft result-frame aborts (`abort_in_flight_result`), the schema and tensor rejects (`_reject_and_requeue_task`),
    the wrong-worker reject, the sweep, the disconnect path, and the refusal of a `tensor_manifest` that is not an
    object: no ruling covers them (juniper-cascor#792 and #793, juniper-cascor-worker#245). cascor has no total
    attachment budget, so there is no second refusal site. juniper-cascor-worker sends at most four tensors and
    always names its task, so it does not reach the changed path.
  - **Tests**: the new `src/tests/unit/api/test_worker_refused_result_release.py` (30 cases). The release frees and
    requeues once, a next round's task gets its own reclaim, and frames sent after a refusal are strays while the
    round completes. It frees once and then waits at the cap for a task whose slot is empty (after a soft abort, and
    after a wrong-worker reject), and frees, without raising, a task whose worker the registry has dropped. It keeps
    the task for a result with no `task_id` (refused at the stream, or rejected by `submit_result`, then swept), an id
    of no task (garbled, falsy, unhashable), a late copy after a new round or after `cancel_round` and the next round,
    a finished task, a second refusal (until the sweep), another worker's task, a slot that holds a different task, and
    a task a soft abort took from the worker; it does not queue a task twice, and the refusal of a `tensor_manifest`
    that is not an object frees nothing. The lookup, the slot read, the requeue and the release run in one section of
    the coordinator lock. `docs/REFERENCE.md`, `docs/api/JUNIPER_CASCOR_API_REFERENCE.md`,
    `docs/DEVELOPER_CHEATSHEET.md` (1.0.15), `docs/testing/REFERENCE.md` and `AGENTS.md` (the reassignment-timeout row)
    describe it.
- **The lockfile regen's own failure message never printed: a GraphQL error ended the step at the `gh` line**
  (`.github/workflows/lockfile-update.yml`, banner 0.2.2). `gh api graphql` exits 1, not 0, on a response that
  carries GraphQL `errors` (it writes the body to stdout and `gh: <message>` to stderr; cli/cli
  `pkg/cmd/api/api.go`, `processResponse`), and on an HTTP failure. Called bare under `set -euo pipefail`, that
  exit ended the signed-commit step before its `.errors` check, so
  `createCommitOnBranch failed — lockfile NOT committed:` was unreachable and a failing run would have logged only gh's line.
  The step now captures gh's exit status and stderr, prints gh's message with the `CROSS_REPO_DISPATCH_TOKEN`
  value masked, and fails with its own diagnostic: the GraphQL `errors`, gh's exit status and what to do, or,
  when the response carries no `errors`, `gh api graphql failed` and the branch to check, because that log
  cannot show whether the commit of the two locks landed. A successful run prints what it printed before. The
  new `src/tests/unit/test_lockfile_commit_gh_failure.py` runs the step's own shell against a stub `gh` that
  fails as the real CLI does (the body on stdout, then its message on stderr, then the exit status): eight
  cases pin both diagnostics, the mask and gh's exit status, and all eight fail against the old step; a ninth
  pins a successful run's exact output and its one request carrying both locks. A port of juniper-canopy#814,
  under the Overtoad's ruling 26 (2026-11-12) of the Cursor flood-4 evaluation.
- **`CI — juniper-cascor-model` can pass on `main` again: the extracted `constants_api` carries
  `_PROJECT_API_START_FRESH_REQUIRED_MARKER`.** #687 (merged 2026-09-24 as `ec8b5bdb`) added that marker, the
  machine-readable prefix on the Start refusal for a staged dataset wider than the network, to
  `src/cascor_constants/constants_api/constants_api_defaults.py` and `__init__.py`, but not to their
  `juniper-cascor-model/` copies. `juniper-cascor-model/tests/test_drift.py` requires the extracted trees to be
  byte-identical to `src/`. So `ci-cascor-model.yml`'s `Test (Python 3.12)` failed on #687 itself, and on every run on
  `main` since `ec8b5bdb`. That context is in no ruleset, so nothing held the merge.
  - The two files are re-extracted from `src/`. The copies gain the marker's definition, its import and its two
    `__all__` entries (11 lines), and lose nothing.
  - juniper-cascor-model's next release exports the marker as well. Its `[Unreleased]` section records the change.
- **h5py installs on the informational Python 3.15 leg.** Phase 2 of the ecosystem's Python 3.15 migration (approved
  by the Overtoad on 2026-11-15) works through what the 3.15 legs found, and this is the first item: h5py publishes no
  CPython 3.15 wheel (3.16.0, 2026-03-06, the newest release on PyPI when re-probed on 2026-11-15, ships
  cp310-cp314), so pip builds it from the sdist there, and the runner image lacks the libhdf5 headers and
  pkg-config that build needs. On `main`'s 3.15 leg (run 43678353051) h5py's wheel build stopped at `Unable to load dependency
  HDF5`, which failed `pip install -e ".[all]"` (h5py is in the `ml` extra), so pytest and coverage were never
  installed and the leg ran no test.
  - `ci.yml`'s `unit-tests` gains `Install the HDF5 headers h5py builds against (Python 3.15 only)`, which installs
    `libhdf5-dev` and `pkg-config` before `Install dependencies`, on the 3.15 leg alone
    (`if: matrix.experimental == true && runner.os == 'Linux'`). Like the job's other steps it carries an `id` and
    the leg's `continue-on-error` expression, so the 3.15 report step lists it.
  - The blocking legs skip the step and still install h5py's wheel. The 3.15 leg stays informational.
  - Drop the step once h5py ships a cp315 wheel. Applied by juniper-ml's
    `util/ad-hoc/2026-11-15_py315_h5py_hdf5_headers.py`.
- **`check_object_pickleability` no longer crashes on Python 3.15: an attribute whose pickling raises now reads as
  not pickleable.** Phase 2 of the ecosystem's Python 3.15 migration, the second item (the Overtoad's ruling of
  2026-11-15). dill 0.4.1, the newest release on PyPI when re-probed on 2026-11-15 (its classifiers stop at 3.14),
  reads `code.co_lnotab`, which Python 3.15 removed, so `dill.pickles` raised `AttributeError` for any object that
  holds a code object, such as a lambda. Unless it is called with `safe=True`, `dill.pickles` returns False only for
  TypeError, AssertionError, NotImplementedError and the pickling errors, so the error escaped the check. On #762's
  3.15 leg it failed `test_utils_coverage.py::TestCheckObjectPickleabilityExtended::test_check_object_pickleability_with_unpickleable_attr`
  and `test_utils_extended.py::TestCheckObjectPickleabilityFalsePath::test_pickleability_returns_false_for_problematic_attr`,
  and `ci-cascor-model.yml`'s `Test (Python 3.15)` failed the same two tests in its copy.
  - `src/utils/utils.py` and its drift-checked copy `juniper-cascor-model/utils/utils.py` pass `safe=True` to all
    three `dill.pickles` calls. Two of them sit inside debug f-strings, which are evaluated whatever the log level.
    `safe=True` only widens what dill catches, to `Exception`, so an input that used to return gives the same answer,
    and one that used to raise now reads False. On 3.15 with dill 0.4.1, a lambda attribute reads False.
  - The helper is a debugging aid with no caller outside the tests. cascor's own multiprocessing pickles with the
    standard library, not dill.
  - `test_pickling_error_outside_dills_default_list_reads_false`, in both test copies, pins it on every version: an
    attribute whose `__reduce__` raises RuntimeError. It fails without `safe=True` (measured on 3.14.7).
  - Raise the dill floor once a release handles 3.15. dill's `master` has done so since 2026-05-23, unreleased.
- **The informational Python 3.15 legs no longer show as failed checks** (the Overtoad's report of 2026-11-15: they
  "are supposed to produce an informational message without affecting the ability of code to commit, push, PR, or
  merge"). The job-level `continue-on-error` that came with the legs (#759) kept `needs.unit-tests.result` and the
  Quality Gate green, but each leg's own check still concluded `failure`. `Unit Tests + Coverage (Python 3.15 on
  ubuntu-latest)` fails at `Install dependencies` (h5py 3.16.0 has no CPython 3.15 wheel, and its sdist build finds
  no `libhdf5.so`), and `ci-cascor-model.yml`'s `Test (Python 3.15)` fails three tests; both were red on #759 and on
  `main`. So every pull request would show a red X and "Some checks were not successful", read `UNSTABLE`, and fail
  `gh pr checks` and any tool that reads every check.
  - Every step of `ci.yml`'s `unit-tests` and of the `test` jobs of `ci-protocol.yml` and `ci-cascor-model.yml` now
    carries an `id` and `continue-on-error: ${{ matrix.experimental == true }}`, so on the 3.15 leg a failing step
    neither stops the job nor turns its check red. A last step, `Report the informational Python 3.15 result`
    (`if: always() && matrix.experimental == true`), reports each failed step as a `::warning` annotation and as a
    table in the job summary, and emits a `::notice` when every step passed. The blocking legs are unchanged: the
    expression is false on them, so `ci-cascor-model.yml`'s drift-guard failure still fails its 3.12 leg.
  - The same change was measured on juniper-ml#2578 (head `91591864`): its `Regression Tests (Python 3.15)` check
    concluded `success` while two of its steps failed, and carried the warning annotation naming them.
  - Applied by juniper-ml's `util/ad-hoc/2026-11-15_py315_informational_green_legs.py` (juniper-ml#2578), a textual
    edit checked by re-parsing the workflow: the same steps in the same order plus the report step, and no other job
    changed.
- **A pull request's Gitleaks scan now covers every commit in its `base..head` range, and what its merge commits
  changed themselves; gitleaks-action dropped what merges brought in, and stopped at the 30th commit (ruling 10 in
  section 8 of juniper-ml's `notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md`: the port of
  juniper-data#530, as juniper-data-client#260 ported it there).** gitleaks-action v3.0.0 lists a pull request's
  commits with one unpaginated `GET /repos/{owner}/{repo}/pulls/{pull_number}/commits` (30 per page, oldest first)
  and scans `--no-merges --first-parent <page[0]>^..<page[-1]>` (`src/gitleaks.js` at `e0c47f4f…`). Commit 31
  onwards is never scanned, and on a pull request of any length `--first-parent` from the page's last commit drops
  every commit a merge brought into the branch. **The second loss happened here**: of the 734 pull requests before
  this change (#1 to #760, read on 2026-11-15) none had more than 30 commits (the largest had 14), but a simulation of
  the action's window over each one's commit listing finds six whose own non-merge commits its scan never reached
  (#94, #178, #179, #302, #308 and #633). The run of #633 (9 commits, 4 of them merges) logged `2 commits scanned.`
  and never reached 3 of its 5 non-merge commits. Because the action passes `--no-merges`, no pull-request scan here
  saw what a merge commit changed itself, such as a conflict resolution, either.
  - **The fix**, in the `security` job (`Security Scans`) of `.github/workflows/ci.yml`. The action skips
    `pull_request` as well as `repository_dispatch`; `push` and `workflow_dispatch` still run it.
    `Install Gitleaks (pull request)` downloads the same 8.24.3 release tarball and checks it with
    `sha256sum --check --strict` against `GITLEAKS_SHA256` (`9991e0b2…`, the release's `linux_x64` checksum) before
    unpacking it. `Run Gitleaks over the pull request` is juniper-data's step with its shell unchanged: it scans
    `<base>..<head>` from the event payload with the action's detect flags and `--remerge-diff`, refuses a base or
    head the checkout does not hold and a range that holds an octopus merge, reads `git log` through a filter that
    deletes git's `remerge ...` notes, and fails the way the action does (a leak with 1, any other gitleaks failure
    with its own code). It loads the same `.gitleaks.toml` as the action. The redacted report is `gitleaks.sarif` in
    the `security-reports` artifact; on a pull request the action's own `gitleaks-results.sarif` artifact is no
    longer produced.
  - **The action step now states its engine**, `GITLEAKS_VERSION: "8.24.3"`: the action's default at the pinned SHA
    and the version its log named here (pull request #759's run), so no engine changes. Unset, a bump of the action
    SHA could move the engine on `push` while pull requests stayed on the installed one. Its stale v2.3.9 comments
    now describe v3.0.0; `FORCE_JAVASCRIPT_ACTIONS_TO_NODE24` stays.
  - **Pins**, in the new `src/tests/unit/test_gitleaks_pr_scan.py` (25 cases, juniper-data-client's file adapted to
    this repository's job, unit lane, events and `.gitleaks.toml`): six read the workflow, eleven run the scan step's
    own shell under `bash -e` with a stand-in engine, and eight run it with the real engine in scratch repositories
    that carry this repository's `.gitleaks.toml` (a token in the 1st and the 35th commit of a 35-commit range, one a
    merge brought in, one that only a merge commit's own changes hold, a finding's commit and path under a conflict
    note that says `commit`, a clean range, and a clean merge of a base branch that holds a token). The six also pin
    what makes a leak fail the required check: the job keeps its name and has no `if` and no `continue-on-error`, the
    install, the scan, the self-test and its tools carry no `continue-on-error`, and the report upload runs after a
    failed scan. The `unit-tests` job's `-m "unit and not slow" src/tests/unit` selects the file by its module-level
    `unit` mark, and the real-engine cases skip there without a binary. Two new `Security Scans` steps, after
    pip-audit, install pytest, pytest-asyncio, pytest-timeout and PyYAML and run the file with
    `GITLEAKS_PARITY_REQUIRED=1` and `--noconftest`, which turns a missing binary into a failure, on every event but
    `repository_dispatch`, where neither path installs one.
    `util/ad-hoc/2026-11-14_verify_gitleaks_pr_scan_tests_are_not_vacuous.py` makes 72 edits, one at a time, each
    undoing one property (two of them weaken `.gitleaks.toml`), and the tests catch each. The action's window is
    reproduced by juniper-data's and juniper-data-client's own scripts, which this change does not copy.
  - Not covered on a pull request, as before: a commit a force-push removed before any run scanned it
    (juniper-data#536 tracks that gap), and whatever a `.gitleaks.toml` or `.gitleaksignore` changed by the pull
    request itself allows.
  - Docs: `docs/ci_cd/REFERENCE.md` § Secret Scan (Gitleaks), new, and its security-lanes row.
- **PyPI now receives the files TestPyPI took: `publish.yml` builds once, and the run checks every upload by sha256
  against TestPyPI** (the Overtoad's directive of 2026-11-15: "deploy to pypi should send the same artifact that was
  already sent to testpypi. an identical hash check, of the artifacts after testpypi deploy and prior to pypi deploy,
  might also be helpful here to prevent this from slipping through the cracks again."). `publish.yml` ran
  `python -m build` in its TestPyPI job and again in its PyPI job, so PyPI served a second build of each release. For
  0.13.0 the wheel's sha256 is `eda26e26…` on PyPI and `f5dbc1b6…` on TestPyPI, and the sdist's `25ae6898…` against
  `701e9f33…`; for 0.14.0 they are `b70f3d39…` against `c5c9a5dc…` and `79cc0da3…` against `92f0b146…`. Each job ran
  an unpinned `pip install build twine`, so a long `pypi` gate could also change the build backend between the build
  TestPyPI verified and the one PyPI took.
  - **Build once.** A new `build` job, `Build and Validate`, runs the same commands once (`pip install build twine`,
    `python -m build`, `twine check dist/*`). Its `Record SHA256SUMS` step hashes the files, and
    `Upload dist artifacts` uploads `dist/` and `SHA256SUMS` as one artifact, `juniper-cascor-dist`, kept 90 days so
    it outlives the `pypi` gate (at most 30 days) and the 30-day re-run window. The `v*` tag guard moved to this job;
    both publish jobs depend on it, so a sub-package Release still skips all three.
  - **A re-run reuses the first build.** download-artifact takes the newest artifact of a name, so "Re-run all jobs"
    would make a rebuild the file every later job uploads. juniper-ml's run 38045867684 did exactly that to
    juniper-ci-tools 0.9.1, whose PyPI files (`1dc8e01e…`) are not TestPyPI's (`ade363e8…`). On any attempt after the
    first, the build job's new first step, `Reuse an earlier attempt's artifact`, lists the run's artifacts and, when
    `juniper-cascor-dist` is there, skips every later step of the job; the jobs after it download that artifact.
  - **TestPyPI.** `Publish to TestPyPI` downloads the artifact and checks the files against `SHA256SUMS` before it
    uploads them. `Verify TestPyPI serves exactly these files` then requires TestPyPI's JSON for the version to list
    exactly those files with those sha256. It polls up to 20 times, 15 s apart, while the version or a file is
    missing (CDN lag), and fails at once on a file listed with another sha256 or one the run did not build. The
    install check follows, unchanged.
  - **PyPI.** `Publish to PyPI` keeps its `pypi` environment and gate, and no longer checks out or builds anything.
    It downloads the same artifact, checks it against `SHA256SUMS`, checks TestPyPI's JSON again before it uploads,
    and checks PyPI's JSON after. An index never takes a second file under a name it already holds, so TestPyPI's
    record cannot change after the TestPyPI job: it witnesses the files the run built, whose wheel the install check
    installs; no check installs the sdist.
  - **Only the jobs that upload hold `id-token: write`**, as the pypa action's README at the pinned SHA asks. The
    workflow's `permissions` is now `{}`: `Build and Validate` gets `contents: read` and `actions: read`,
    `Publish to TestPyPI` `contents: read` and `id-token: write`, and `Publish to PyPI` `id-token: write`. So the
    build, which runs the package's build backend, can mint no OIDC token and holds no environment.
  - **Recovery, in the Overtoad's order (ruling of 2026-11-15).** A `workflow_dispatch` from the release tag with
    `republish_from_testpypi` runs only the new job `Republish the tested files (dispatch only)`, behind the same
    `pypi` gate. It builds nothing: it downloads the version's files from TestPyPI, checks each file's bytes against
    TestPyPI's JSON and, while the release run's artifact exists, against its `SHA256SUMS`, uploads them, and checks
    PyPI's JSON. If that fails, within 30 days of the release run, "Re-run failed jobs" on it; after that, cut a new
    patch version. The job's name carries no "pypi", so juniper-ml's release-train ceremony, which tells the publish
    jobs apart by that substring and reads release-event runs only, never counts it.
  - `publish-cascor-model.yml` and `publish-protocol.yml` already handed both jobs one artifact. They gain the same
    checks, the reuse step, per-job permissions (`contents: read` at the top) and the republish job, and their
    artifact's retention rises from 7 days to 90: juniper-ci-tools 0.9.1's PyPI job, approved on day 11, failed at its
    download because its 7-day artifact had expired. A dispatch without the new input still re-fires the whole
    publish, as before.
  - **A template.** Every new step reads only the workflow `env` values `PUBLISH_PACKAGE` and `PUBLISH_DIST_DIR`, a
    step's `INDEX_URL`, and the runner's own variables, so the other Juniper publishers can copy them verbatim, the
    republish job whole. The version comes from the file names in `SHA256SUMS`, or, in the republish job, from the
    tag.
  - Unchanged: the `release: published` trigger (no `push: tags`), the `testpypi` and `pypi` environments, the job
    names `Publish to TestPyPI` and `Publish to PyPI` (juniper-ml's release-train ceremony finds the two jobs by
    them), the sub-package publishers' `concurrency`, and `publish-image.yml`. A build failure now fails
    `Build and Validate` rather than `Publish to TestPyPI`, so the ceremony reports it as `HALT_PUBLISH` rather than
    `HALT_TESTPYPI`; both stop the train.
  - **Pins**, in the new `src/tests/unit/test_publish_one_artifact.py` (87 cases). The static ones read the three
    workflows: one build, in a job without an environment or `id-token`; the job chain, names and per-job
    permissions; the reuse step first in the build job and guarding every later step; each upload after the dist
    check; TestPyPI's JSON checked after the TestPyPI upload, before the install check and before the PyPI upload,
    and PyPI's after; no `skip-existing`; the artifact's name, paths and retention; the republish job's trigger, gate,
    steps and name; the triggers and tag guards; and every copy of a template step byte-identical. The rehearsals run
    each template step's own Python, extracted from `publish.yml`, in a scratch workspace, against a stand-in index and
    a stand-in GitHub API on 127.0.0.1. `util/ad-hoc/2026-11-15_verify_publish_one_artifact_tests_are_not_vacuous.py`
    makes 43 edits to a copy of the workflows, one at a time, each undoing one property, and the tests catch
    each.
  - Docs: `docs/ci_cd/MANUAL.md` (0.3.22) § One Artifact, Checked Against TestPyPI and § Recovering a Release That
    Did Not Reach PyPI, `docs/ci_cd/REFERENCE.md` § One-Artifact Contract, `docs/ci_cd/QUICK_START.md`,
    `docs/DEVELOPER_CHEATSHEET.md` (1.0.12) and `AGENTS.md`.
- **The republish job copies nothing a release run did not pass, and the install check can mint no credential**
  (rulings 1 and 2 of 2026-11-16, on the one-artifact template above). `publish.yml`, `publish-cascor-model.yml` and
  `publish-protocol.yml` get the same changes, and the other Juniper publishers copy them.
  - **The install check has a job of its own** (ruling 2). `Verify the TestPyPI install` needs `Publish to TestPyPI`,
    and `Publish to PyPI` needs both. It runs the package TestPyPI serves, so it holds `contents: read` alone: no
    environment and no `id-token`. Until now the check ran in the TestPyPI job, so the package it imported ran with
    that job's OIDC token-request variables in its environment. Its steps moved with it: the same `--no-deps` install
    from TestPyPI alone and the same import or metadata check, now run from `$RUNNER_TEMP`. `python -c` puts its
    working directory first on `sys.path`, and the repository's root holds `juniper_cascor/`, so `publish.yml`'s check,
    run in a full checkout, could import the checkout's package and pass without the wheel. The TestPyPI job drops its
    checkout and `setup-python` and holds `id-token: write` alone, so the job that can mint runs only the template steps
    and the upload. The new job's name holds "TestPyPI", so juniper-ml's release-train ceremony reads its failure as
    `HALT_TESTPYPI` with no change on its side.
  - **Each install check makes 5 tries, 10 s apart, then names the lag.** After the fifth failed install it fails with
    "… is not installable from TestPyPI after 5 tries (index lag?): Re-run failed jobs; a real failure repeats". The
    sub-package checks had the loop but fell through to an import that failed as if the package were broken, and
    `publish.yml`'s had no retry. `publish.yml`'s reads the release's tag through the step's `env`, never pasted into
    the script by an expression. The sub-packages' sparse checkout keeps no credential (`persist-credentials: false`).
    The protocol's check also finds the package with `importlib.util.find_spec`, without running it, so a wheel that
    lacks the package no longer passes on its metadata alone; it fails through `SystemExit`, which `PYTHONOPTIMIZE`
    keeps, where it would strip an `assert` statement.
  - **A sub-package publisher's plain dispatch builds only from a ref named with its own tag prefix**, as its release
    builds only from its own tag: from the app's `v` tag it would have published the sub-package's files under that
    tag's run. Its PyPI job drops `contents: read`, so every PyPI job holds `id-token: write` alone.
  - **The republish job refuses unless the tag's release run passed its TestPyPI jobs** (ruling 1).
    `Find the release run's artifact` takes the tag's newest release run, whether or not its artifact has expired, and
    refuses unless each of its jobs whose name holds "TestPyPI" concluded success in its latest attempt
    (`GET actions/runs/{id}/jobs?filter=all`, each job's record with the highest attempt). It refuses as well when the
    tag has no release run. Rung 1 of the recovery ladder could otherwise copy files whose install check had failed, or
    never ran.
  - **`PUBLISH_TAG_PREFIX`**, the template's third parameter: `v` here, `juniper-cascor-model-v` and
    `juniper-cascor-protocol-v` in the sub-package publishers. The republish job takes the version from a tag only
    after this prefix, so a sub-package publisher dispatched from a `v<version>` tag now refuses before any request,
    and `publish.yml` refuses a `juniper-cascor-v<version>` tag. Each build guard repeats its prefix, since a job-level
    `if:` cannot read `env`.
  - **Comments.** The republish job's no longer says the ceremony never reads a dispatch run: since juniper-ml#2592 its
    monitor reads them and classifies a republish run by the run's own status. The find step's says "Re-run failed
    jobs" copies each job it carries over into the new attempt (a new id, the new attempt, the earlier conclusion), as
    a live re-run shows, and its log names "the latest attempt". The PyPI job's says TestPyPI's record witnesses the
    files the run built, whose wheel the install check installed (`MANUAL.md` now says so too), and that no check
    installs the sdist. The sub-package publishers' top comment says a job's `permissions` replace the workflow's
    rather than add to them. `publish.yml`'s `v` guard notes that a future `rc*` or `hf*` tag convention must widen it.
  - **Docs.** `docs/ci_cd/MANUAL.md` (0.3.24) says when rung 1 refuses; that a TestPyPI job which failed on index lag
    is re-run ("Re-run failed jobs" uploads the same bytes, which the index accepts) while a failed install check
    needs a new patch version, because the index refuses new bytes under a name it holds, and to re-run first when
    unsure, since lag passes on a re-run and a real failure repeats; never to re-cut a Release to retry, because once
    TestPyPI holds the version the re-cut's run, refused by it, becomes the tag's newest and rung 1 then refuses the
    tag; that for tags cut after this change a plain dispatch builds only from a ref whose name starts with the
    package's tag prefix; that once the artifact expires the republish takes every file TestPyPI lists; that a failed
    `Verify PyPI serves exactly these files` comes after the upload; which tags the ladder covers; and what a version
    a plain dispatch published needs. `docs/ci_cd/REFERENCE.md` § One-Artifact Contract, its permissions table and its
    install-check contract, `docs/ci_cd/QUICK_START.md`, `docs/DEVELOPER_CHEATSHEET.md` (1.0.13) and `AGENTS.md`
    follow.
  - **Pins**, in `src/tests/unit/test_publish_one_artifact.py` (159 cases, 87 before): the new job's name, `needs`,
    permissions and lack of an environment; the PyPI job needing both TestPyPI jobs; each job's permissions, keys (a
    workflow may add `run-name` and a `concurrency` group without `cancel-in-progress`, a job `timeout-minutes`, and no job
    a `concurrency` group of its own, which by default cancels its pending job when another queues), runner and exact
    steps, actions compared by name, and each action pinned to one ref in all three files; no `continue-on-error` and
    no `if:` beyond the listed ones; no `PIP_*` variable in any `env`; each build step's command; each install step's
    exact commands, run from `$RUNNER_TEMP`; no `skip_existing` and no `attestations: false`; retention of exactly 90
    days; the release-convention gate exempt from the reuse condition by its name; workflow names ending in "to PyPI",
    which juniper-ml's monitor requires; and each prefix with its guard. A new module,
    `src/tests/unit/test_publish_docs_bounds.py`, reads the poll and retry bounds from the workflows and requires the
    docs to state them, whitespace aside, so a rewrapped paragraph passes. The rehearsals run the new find step against
    the stand-in GitHub API: no release run, a failed upload, a failed or unfinished install check, a failed build, a
    job a re-run carried over, with and without GitHub's copies, a failure a re-run repaired, a "Re-run all jobs" whose
    second attempt failed, each listing order, a listing over two pages, an older run that passed behind a newer one
    that failed, and both prefixes; the fetch step against a release run and a TestPyPI that name different files; and
    each install check's own shell against stand-in `pip`, `python` and `sleep`: five failed tries, a try that
    installs, a check that fails after the install, and a tag that holds shell text. Each of 45 edits to a
    copy of the workflows, one at a time, fails the tests.
- **A pause holds only the run it was accepted for, and a pause or resume that loses its race is refused.** Two
  routes left the pause gate closed under a run the pause was never meant for, and that run was held at its first
  checkpoint while `state_machine.status` read `STARTED`: `resume` and `start` answered `409`, and only a `pause` then
  a `resume` freed it.
  - `pause_training` checked the FSM, then closed the gate, then issued PAUSE and ignored its answer, with no lock. A
    `stop` and a `start` landing between its check and its close left the gate closed after the `start` had reopened
    it, and the `pause` still answered `paused`. Over REST alone the three cannot overlap, because the routes run the
    lifecycle on the event loop; a `pause` sent over `/ws/control`, which runs each command on a worker thread, can.
    Now the check, the transition and the gate write are one step under `_pause_lock`, which `resume_training` and
    the gate open before a `start`'s or a live swap's submit also take, and a `pause` whose transition is refused
    reopens the gate and is refused.
  - Only the completion settle reopened the gate. After a live swap whose join on the old fit timed out, the FSM still
    read `STARTED`, so a `pause` sent then, over REST too, was accepted for the old fit, and once that fit stopped the
    closed gate held the swapped run. Now a `pause` is refused while the run that owns the lifecycle has its stop
    raised, and the stop, interrupted and failure settles reopen the gate too, after their transition and inside
    their ownership check.
  - Three answers change from `200` to `409`:
    - a `pause` whose FSM check passed but whose transition a `stop`, a `reset` or the run's own settle beat answers
      `409` "Training cannot be paused in the current state" (on `/ws/control` an `error` ack, "Command execution failed"),
      as one sent a moment later does; it answered `200` `paused`, with nothing paused;
    - a `pause` sent after a live swap has stopped the old fit and before that fit settles (over REST, after a swap
      whose join on the old fit timed out; over `/ws/control`, also while the swap joins it) answers the same `409`, as
      one sent after a `stop` does, and the swapped run trains on; it answered `200` `paused`, and after a timed-out
      join the swapped run was then held at its first checkpoint;
    - a `resume` whose FSM check passed but whose transition a `stop`, a `reset` or the paused run's own settle beat
      answers `409` "Training cannot be resumed in the current state" (on `/ws/control` an `error` ack,
      "Command execution failed") and writes nothing; it answered `200` `resumed` and left `training_state.status`
      `Started` beside `STOPPED` or `COMPLETED`.
  - `docs/api/API_SCHEMAS.md` (0.3.25) describes the fixed behaviour in place of the "Known, not fixed" entry
    that listed it, and `docs/api/JUNIPER_CASCOR_API_REFERENCE.md`'s `POST /v1/training/pause` and
    `POST /v1/training/resume` say what a refused `pause` or `resume` answers. The new
    `src/tests/unit/api/test_lifecycle_pause_check_then_act.py` (29 tests) pins both routes and the three answers: 25
    of them fail on the code before this change, and four guards pass on it.
- **The documentation no longer lists `/docs`, `/openapi.json` and `/redoc` as auth-exempt.** #599 took them out of
  `EXEMPT_PATHS` on 2026-08-30 (APD-DATA-024): `_is_exempt()` ignores whether a key is configured, so an exempt docs
  surface made "docs enabled" and "docs public" one switch. Three texts still listed them, the "Exempt paths" row of
  `docs/api/JUNIPER_CASCOR_API_REFERENCE.md`'s REST auth and rate-limit contract, `AGENTS.md` § Rate Limiting and
  `docs/testing/REFERENCE.md`'s auth and rate-limit scenario. Each now names the set `src/api/middleware.py` holds
  (the three health paths, `/metrics` and `/metrics/`) and says why the docs surface is not in it. Documentation only:
  no code or test changes (finding B-10 of the R-OBS-SC-2 follow-ups' validation fix pass).
- **Sentry initializes on sentry-sdk 3.x, in the service and the CLI: `juniper-observability>=0.4.4`,
  `sentry-sdk>=2.35.0,<4`, the CLI's bootstrap through the service's wrapper, and a test that runs both on the real
  SDK** (R15 of juniper-ml's R-OBS-SC-2 follow-ups,
  `notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md`).
  - **The defect.** Until #785 (2026-11-30 15:31Z), both locks pinned `sentry-sdk==3.0.0` beside
    `juniper-observability==0.4.2`. Once `JUNIPER_CASCOR_SENTRY_DSN` was set, both init sites raised
    `TypeError: Unknown option 'send_default_pii'`. The service's lifespan did, because 0.4.2's `configure_sentry`
    passes that option and three more that sentry-sdk 3.0.0 removed. So did the CLI's bootstrap in `src/main.py`,
    whose own `sentry_sdk.init` passed three of them. An image built from `main` (it installs
    `requirements-cpu.lock`) therefore did not start with a DSN set. #785's lock regeneration moved both locks to
    observability 0.4.4 and sentry-sdk 3.0.2, which mended the service but not the CLI, and the floors still
    admitted 0.4.2. No deployment sets a DSN, so nothing failed in service.
  - **The floors.** `juniper-observability>=0.4.4` (was `>=0.4.2`): 0.4.3 (PyPI, 2026-11-27) passes 3.x's options on
    3.x and 0.4.2's on 2.x, and 0.4.4 (PyPI, 2026-11-30) adds the two profiling arguments the wrapper now passes.
    `sentry-sdk>=2.35.0,<4` (was `>=2.0.0`): below 2.35.0, `configure_sentry` raises
    `TypeError: Unknown option 'enable_logs'`, and no 4.x has been measured.
  - **The bootstrap** calls `api.observability.configure_sentry`, the lifespan's wrapper, instead of
    `sentry_sdk.init`, so the CLI and the service pass the same options on either major. Its release becomes
    `juniper-cascor@<version>`, the service's; it passed none before. Without the `[observability]` extra it still
    warns and skips (CFG-02), and a pool worker's re-import still skips it (#568).
  - **The locks** stay as #785 left them. Regenerated with `lockfile-update.yml`'s own commands (uv 0.11.8, Python
    3.14) under the new floors, both come out byte-identical to #785's, which already pin observability 0.4.4 and
    sentry-sdk 3.0.2. sentry-sdk 3.0.2 (PyPI, 2026-11-30 08:53Z) differs from 3.0.1 in its version string, one
    `await` in the Google GenAI integration and one comment.
  - **The tests.**
    - `src/tests/unit/test_sentry_real_init.py` (new) runs each site on the real SDK, in a child interpreter: the
      service (`create_app` and its lifespan) and the CLI (`import main` with a DSN set). It checks the client each
      one left: active, the DSN, the service's release, the traces rate and both profiling options.
    - Measured before the port: on the pair `main` pinned until #785 (0.4.2 with 3.0.0) both cases fail with
      `send_default_pii`. With 0.4.4, as `main` pins now, the service case fails for want of the profiling options;
      the CLI case fails with `send_default_pii` on 3.x and on the missing release on 2.x.
    - After it, both cases pass on 0.4.4 with sentry-sdk 2.35.0, 2.58.0, 2.77.0, 3.0.0, 3.0.1 and 3.0.2. They fail
      on 0.4.4 with 2.34.1 (`enable_logs`), and on 0.4.3 and 0.4.2 (the profiling arguments).
    - `test_main_sentry_no_local_variables.py` checks the new structure from the AST: the bootstrap and the
      lifespan call the wrapper, no module under `src/` calls `sentry_sdk.init`, and only the wrapper uses
      juniper-observability's `configure_sentry`. Its `_turns_local_variables_off` helper is gone (an
      `Allow-Symbol-Loss` trailer waives it).
    - `test_api_observability.py` checks the options the wrapper passes, and `test_cfg_02_sentry_sdk_optional.py`'s
      docstring states the new floor.
- **`requirements.lock` follows the torch the image ships: the lockfile bot resolves it, and the Lockfile Freshness
  gate checks it, at the Dockerfile's `ARG TORCH_VERSION`** (a port of juniper-cascor-worker#240, under the
  Overtoad's ruling of 2026-11-30). `lockfile-update.yml` regenerated the GPU lock with torch unpinned, so the lock took
  the CUDA stack of PyPI's newest torch, while `requirements-cpu.lock` and the image follow the Dockerfile's pin.
  `ci.yml`'s required Lockfile Freshness gate resolved torch unpinned as well, and
  `src/tests/unit/test_dockerfile_cpu_torch_pin.py`'s lock-parity test compares only the pins outside the CUDA stack,
  so #744's regen (torch 2.15.0's stack under a Dockerfile pinning 2.14.0) went unnoticed from 2026-11-03 until it was
  measured on 2026-11-29.
  - Both steps read `ARG TORCH_VERSION` out of the Dockerfile, refuse when it is absent, and write
    `torch==${TORCH_VERSION}` to `tmp/torch-constraint`, which `uv pip compile` takes as `--constraint`. The path is
    repo-relative because uv writes the bot's command into the lock's header; `tmp/` is gitignored, and the bot commits
    the two locks only. The bot still compiles to a fresh path under the runner's `/tmp/` and moves it onto the lock,
    and its step now runs under `set -euo pipefail`, as the CPU step does.
  - The gate now fails a lock resolved for another torch: its CUDA pins contradict the constraint, so uv finds no
    solution, or the pins differ. Its error gives the constrained recipe with the Dockerfile's torch filled in, and
    says to re-derive `requirements-cpu.lock`; the old hint's command resolved torch unpinned. Measured with uv 0.11.8
    by running the gate's own step against `main`'s lock: it passes with the Dockerfile at 2.15.0 and fails at 2.14.0
    (`No solution found`: torch 2.14.0 needs `triton` 3.8, the lock pins 3.9.0), while `main`'s gate passed it at
    2.14.0.
  - `requirements.lock`'s header records the constrained recipe. `lockfile-update.yml` (banner 0.3.0) and the gate's
    comment carry it, and so do `notes/DEPENDENCY_UPDATE_WORKFLOW.md` (1.2.0), `docs/ci_cd/REFERENCE.md`,
    `docs/ci_cd/QUICK_START.md`, `docs/ci_cd/MANUAL.md` (0.3.25) and `docs/DEVELOPER_CHEATSHEET.md` (1.0.14), whose
    recipes resolved torch unpinned.
  - `src/tests/unit/test_cuda_lock_follows_dockerfile_torch.py` (7 tests, `unit`) runs each step's own `run:` block
    against a stand-in `uv` and a Dockerfile naming torch 9.8.7: the constraint the bot and the gate pass, the extras
    both resolve, the bot's fresh output path, the gate's three outcomes, both refusals, and the lock's header.
    juniper-ml's `util/ad-hoc/2026-11-30_cascor_lock_bot_mutation_check.py` measured it: the control passes, and all
    16 mutants are killed, among them `main`'s copy of each of the three files.
  - Unchanged: the bot still runs only on a `pyproject.toml` change or a Dependabot push. A pull request that moves
    `ARG TORCH_VERSION` alone now fails the gate whenever the new torch's dependencies differ from the lock's, until
    both locks are regenerated. pytest's `filterwarnings` holds no `error`, so the worker's macOS Metal-warning ignore
    (juniper-cascor-worker#239) has no counterpart here.

---

## Known Issues

- **Every worker disconnect is logged as `ERROR`**, with a `RuntimeError: Cannot call "receive" once a disconnect message has been received` traceback, under both pools (pcalnon/juniper-ml#3072). The session's cleanup still runs: the worker's tasks are requeued and it is deregistered. Only the log level is wrong.
- **A `task_assign` whose largest shared tensor is over 1 MiB may close juniper-cascor-worker's socket with 1009** (read, not probed; §6.1 of the plan). The worker connects with `websockets`' default 1 MiB `max_size`. Both pools send the same frames, so this is not new in 0.15.0.
- **Two juniper-cascor-workers on one host collide on health port 8210**: the worker's CLI ignores `JUNIPER_CASCOR_WORKER_HEALTH_PORT` (pcalnon/juniper-cascor-worker#251). One worker per container is unaffected.
- **pip-audit ignores pillow CVE-2026-137940** until a fixed pillow ships (#810). cascor reaches pillow only through matplotlib.

---

## Links

- [Full Changelog](https://github.com/pcalnon/juniper-cascor/blob/v0.15.0/CHANGELOG.md)
- Archive target: `notes/releases/RELEASE_NOTES_juniper-cascor_v0.15.0.md`
