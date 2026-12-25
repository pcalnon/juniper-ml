# Thread handoff: cascor worker-pool migration, 0.15.2 released, worker#251 fixed; stage 5 PR open

**Date**: 2026-12-25
**From thread**: https://ampcode.com/threads/T-01a29fb4-0999-70e0-8261-5b7414426054
**Supersedes**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-24_cascor-worker-pool-0-15-1-released-disconnect-fix-floor-stage5-next.md`
**Plan**: `juniper-ml/notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md` (the plan, v0.9.0 once the PR carrying this handoff merges)

## Goal

Stages 0 to 4 of the plan are shipped, and so is everything the stage 4 soak found: juniper-cascor 0.15.2 serves
`/ws/v1/workers` from juniper-service-core's pool by default, floors `juniper-service-core>=0.8.1` (disconnects logged at
INFO), and juniper-deploy pins it. **The Overtoad asked for stage 5 on 2026-12-25** ("let's get started on stage 5"),
which is the ruling the plan said stage 5 waited on. What remains:

1. **Land stage 5's cascor half: pcalnon/juniper-cascor#824** (open, auto-merge on, head `808c8c7`; worktree
   `juniper-cascor--feature--worker-pool-stage5-delete-fork--20261225-0909--b5f43b76`). It deletes
   `src/api/workers/coordinator.py`, `registry.py` and `src/api/websocket/worker_stream.py`, the `own` branches of
   `src/api/app.py` and cascor's own `AnomalyDetector`; moves `TaskResult` to `api.workers.shared_pool`; narrows
   `remote_workers_pool` to `Literal["shared"]`, so a leftover `JUNIPER_CASCOR_REMOTE_WORKERS_POOL=own` fails startup
   (`Settings` is `extra="ignore"`; deleting the field would drop `own` silently; the PR asks the Overtoad to say if
   he would rather drop it). Five fork-internal suites are deleted, `test_worker_pool_switch.py` is now
   `test_worker_pool.py`, and the docs follow. Verified: the touched suites (262 passed); the whole unit suite except
   two host-environment failures named in the PR body; a real juniper-cascor-worker 0.6.1 trained 3 of 3 in each of
   two remote rounds over TCP (`util/ad-hoc/2026-12-22_worker_pool_real_worker_e2e.py --pool shared`). If CI fails,
   fix it on the branch.
2. **Then, before Monday 2026-12-28 06:00Z, juniper-ml's half** (plan §4.1 row 5): drop cascor's worker-pool sites from
   `tests/test_service_fork_drift.py` (`_CASCOR_COORDINATOR`, `_CASCOR_WORKER_STREAM`, `_coordinator_sites`' cascor
   half, the `KNOWN_GAP` guard `worker-result-total-byte-budget-cascor`), update the counts its docstring and
   `docs/REFERENCE.md` state, and add a CHANGELOG entry. Its cross-repo checks run only in the weekly
   `docs-full-check.yml` (cron `0 6 * * 1`), which clones the siblings: once #824 merges, that job fails
   `test_fork_files_named_by_the_registry_exist` until this lands. Then the plan records stage 5 as done.
3. **A cascor release** (0.16.0, a minor: removing `own` is the first change only a release undoes) when the Overtoad
   asks for it.
4. **Report, not yet filed: cascor's `ConnectionRateLimiter` admits `burst - 1`.** `allow()`
   (`src/api/workers/security.py`) reads `now` before it creates a new source's `_TokenBucket`, whose `last_refill`
   (`time.time()` at construction) is then later than `now`; the first `consume` sees a negative elapsed time and
   holds just under `burst` tokens. At `burst_size=1` the first connection from a source is refused (measured
   2026-12-25). Both pools used it, so stage 5 does not move it. Ask the Overtoad whether to file and fix it.
5. **Optional checks the soak did not cover** (plan §6.1): a soak through juniper-deploy's Docker stack, a large dataset
   (the 1 MiB `task_assign` risk), and runs longer than about 15 minutes per pool.
6. **juniper-cascor-worker release**: #252 fixes #251 on `main` only; no worker release has been asked for.

## Stage 5 census (juniper-cascor `origin/main` `b5f43b7`, 2026-12-25; what #824 acts on)

- **Production imports of the fork**: `src/api/app.py:33-35` (`worker_stream_handler`, `WorkerCoordinator`,
  `WorkerRegistry`), the switch at `app.py:285`, `:383` and `:875`; `src/api/workers/__init__.py` re-exports both
  classes; `src/api/workers/metrics.py:67-68` imports them for typing; `src/api/routes/workers.py` reads the registry
  (it must work against service-core's registry, as it already does under `shared`).
- **The switch**: `src/api/settings.py:122` (`_JUNIPER_CASCOR_API_REMOTE_WORKERS_POOL_DEFAULT = "shared"`) and `:595`
  (`remote_workers_pool: Literal["own", "shared"]`); `shared_pool.py:36` defines the values. Decide how a leftover
  `JUNIPER_CASCOR_REMOTE_WORKERS_POOL=own` behaves after removal: refuse at startup with a clear error, or warn and
  serve the shared pool. Silently ignoring it hides a rollback that no longer happens. State the choice in the PR.
- **Test modules that touch the fork** (12, plus two log-envelope fixtures that name `worker_stream`):
  `src/tests/unit/api/test_coordinator_health_monitor_race.py`, `test_lifecycle_manager.py`,
  `test_metrics_obs_wire_02.py`, `test_metrics_r5_4_pre.py`, `test_worker_coordinator.py`, `test_worker_protocol.py`,
  `test_worker_refused_result_release.py`, `test_worker_registry.py`, `test_worker_routes.py`,
  `test_worker_security_integration.py`, `test_worker_stream.py`, and
  `src/tests/unit/test_candidate_result_collection_dualpath_regression.py`;
  fixtures `src/tests/fixtures/log_envelope/reference_service_{file,stdout}_sink.txt`. Per the plan: rewrite each test
  that pins behavior against the shared pool, or delete it when service-core's own suite already pins that behavior.
  `test_worker_pool_switch.py`, `test_worker_routes.py` and `test_worker_security_integration.py` parametrize over
  both pools; they keep the `shared` half.
- **Verify** with a real juniper-cascor-worker round end to end after the deletion (the stage 4 soak script,
  `util/ad-hoc/2026-12-22_worker_pool_real_worker_soak.py` in juniper-cascor, drives one), and run cascor's whole unit
  suite: the cascade's `_dispatch_to_remote_workers` path calls `SharedPoolCoordinator` only after the deletion.

## State at handoff

- **juniper-cascor 0.15.2** (PyPI 2026-12-25 14:37Z, publish run 51694160269; Release `v0.15.2` 00:29Z at `0022c110`):
  pcalnon/juniper-cascor#818 (`71b854c`) floors `juniper-service-core>=0.8.1,<0.9.0` and moves `juniper-data` 0.18.1
  into both locks; #819 bumps the version. GHCR index `sha256:93879cc3d7dcceae2d20ace7e401e1f6b591d6f391f0f2c6d9c7e72019eff97f`
  (tags `0.15.2`, `0.15`, `latest`; amd64 and arm64; Python 3.14.11, service-core 0.8.1, juniper-data 0.18.1). Notes
  `notes/releases/RELEASE_NOTES_juniper-cascor_v0.15.2.md` (juniper-ml#3111). juniper-ml#3110 corrected 0.15.1's Known
  Issues in the archive and in the Release body.
- **juniper-deploy pins are all current**: #302 (`f9372fc`) pins cascor 0.15.2; #301 (`f3965c5`, merged by the
  Overtoad) pins canopy 0.11.0, data 0.18.1 and recurrence 0.9.2. `scripts/verify_published_images.py --fail-on-stale`
  passed on 2026-12-25.
- **juniper-cascor-worker#251 is fixed on `main`** by pcalnon/juniper-cascor-worker#252 (merged 2026-12-25, all checks
  green): `_run_websocket` resolves
  `health_port` and `health_bind` as `WorkerConfig.from_env` does; `tests/test_cli.py` pins defaults, canonical and
  legacy names, and the canonical name winning (three of its four cases fail without the fix).
- **juniper-ml's extras, measured 2026-12-25** (fresh `pip install --dry-run --ignore-installed`, Python 3.14): a fresh
  `juniper-ml[servers]==0.11.7` resolves cascor 0.15.2 with service-core 0.8.1, canopy 0.11.0 and data 0.18.1.
  `[all]==0.11.7` still resolves cascor 0.14.0, because 0.11.7's `[tools]` caps service-core `<0.8.0`.
  **juniper-ml#3108** (opened 2026-12-24 by the release-train app, from another session) proposes juniper-ml 0.12.0,
  which publishes `main`'s `<0.9.0` cap and floors canopy 0.11.0, data 0.18.1 and recurrence 0.9.2 (the Overtoad's
  ruling of 2026-12-23). That release moves `[all]`; this arc does not own it.
- **`Juniper/AGENTS.md`** (unversioned, edited in place) carries the service-core 0.8.1, cascor 0.15.1 and cascor 0.15.2
  bullets; its "re-probed" date is 2026-12-25.
- **Worktrees on disk from this arc** (check each `tmp/` against the retention rule in `Juniper/AGENTS.md` before
  removing): the 2026-12-24 handoff's list, plus
  `juniper-ml--release--juniper-cascor-0.15.2--20261224-1816--59db3e58` (the ceremony's ecosystem root, manifest and
  log), `juniper-ml--release-notes--juniper-cascor-v0.15.2--20261224-1831--2c84aef1`,
  `juniper-cascor--release--juniper-cascor-v0.15.2--20261224-1758--71b854c0`,
  `juniper-deploy--chore--pin-cascor-0-15-2--20261224-1849--e0577086`,
  `juniper-cascor-worker--fix--cli-health-port-env--20261225-0858--82e5454c` (#252, merged),
  `juniper-cascor--feature--worker-pool-stage5-delete-fork--20261225-0909--b5f43b76` (#824; its `tmp/` holds the
  test logs and the e2e log `e2e-stage5.log`) and
  `juniper-ml--docs--cascor-0-15-2-plan-handoff--20261225-0907--7f4a331f` (this handoff). The primary juniper-ml
  checkout's `tmp/c0152-docs/` holds the 2026-12-25 `[servers]` dry-run report. Merged PRs' remote branches remain;
  deleting them needs the Overtoad's approval.

## Verification to run first

```bash
J=/home/pcalnon/Development/python/Juniper
cd $J/juniper-cascor && git fetch -q origin && git log -3 --oneline origin/main
git grep -n "remote_workers_pool" origin/main -- src/api/settings.py      # Literal["shared"] once #824 merges
curl -s https://pypi.org/pypi/juniper-cascor/json | python3 -c "import json,sys;print(json.load(sys.stdin)['info']['version'])"   # 0.15.2
cd $J/juniper-deploy && git fetch -q origin && git grep -n "juniper-cascor:0" origin/main -- docker-compose.yml   # 0.15.2
gh pr view 824 -R pcalnon/juniper-cascor --json state,mergeCommit,mergeStateStatus
gh pr view 3108 -R pcalnon/juniper-ml --json state,mergedAt
```

## Rules that bite here

- Signed commits only (`git commit -S`); never `--no-gpg-sign`.
- Temp files under the repo's `tmp/`, never `/tmp`.
- Summaries name every document referenced or changed, by filename.
- cascor's own `AGENTS.md` governs its tests and commands; an edit to it must bump its `**Last Updated**` (a CI gate).
- Do NOT `pip install -U` juniper-service-core 0.8.x into `JuniperCascor1`. Use a venv under a `tmp/`.
- A `pyproject.toml` change in juniper-cascor triggers its lockfile workflow, which pushes a lock commit onto the PR
  branch and cancels the first CI run; that cancel shows up as a Quality Gate failure. Check what the commit moved.
- The working pre-commit is `/opt/miniforge3/bin/pre-commit`.
- `gh pr edit` fails on a Projects (classic) deprecation; update a PR body with
  `gh api -X PATCH repos/<owner>/<repo>/pulls/<n> -F body=@file`.
- A PR that is `BEHIND` with auto-merge on stays unmerged; update it server-side
  (`gh api -X PUT .../pulls/<n>/update-branch -f expected_head_sha=<sha>`), never force-push.
- An edit to an archived `notes/releases/` file needs its own PR and an `Allow-Archive-Edit: <path>` trailer that the
  squash commit message keeps.
- Release notes need a hand fill every time: the renderer leaves the Overview and writes "None known at time of
  release." under Known Issues.
- The PyPI gate (`pypi` environment) belongs to the Overtoad; an agent never approves it.
- Never touch juniper-ml #2985, #2747 or #2929 (the Overtoad's), nor #3108 (another session's release).
- `/dev/shm/juniper_train_lift5rt` (2026-12-22, not this arc's) makes cascor's
  `TestSharedTrainingMemoryReconstruct::test_roundtrip_including_zero_dim_tensor` fail locally; `JuniperCascor1`'s
  stale juniper-cascor 0.11.0 metadata fails `TestBugCC04VersionSingleSource`. Neither is a regression.
