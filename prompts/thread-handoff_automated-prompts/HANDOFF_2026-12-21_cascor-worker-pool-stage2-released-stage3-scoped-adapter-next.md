# Thread handoff: cascor worker-pool migration, stage 3 (cascor's adapter behind a switch)

**Date**: 2026-12-21
**From thread**: https://ampcode.com/threads/T-01a295b6-08b5-7188-91e0-38da77a587df
**Plan**: `juniper-ml/notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md` (the plan; v0.4.0 once juniper-ml#3051 merges)

## Goal

Build stage 3 of the plan in juniper-cascor: a `CascorWorkerTaskProtocol` (rows 1, 2, 13, 16 of §3 of the plan) and a
switch `JUNIPER_CASCOR_REMOTE_WORKERS_POOL=own|shared`, default `own`. With `shared`, `src/api/app.py` builds
juniper-service-core's registry and coordinator, mounts `build_worker_router(path="/ws/v1/workers")` and calls
`attach_worker_pool`. cascor floors `juniper-service-core>=0.8.0,<0.9.0`. **The Overtoad approved stage 3 with merge
approval on 2026-12-21** ("Yes, start stage 3 with merge approval"). Stage 4 (default `shared`) and stage 5 (delete the
fork) are NOT authorized; ask first.

Acceptance (the plan's §4.1 stage 3 row): every cascor pool suite runs under both switch values; the three-pool probe
with cascor `shared` as a fourth pool equals service-core on every row; a real juniper-cascor-worker runs a remote round
end to end under both values. Report honestly whichever of these could not be run.

## State at handoff

- **juniper-service-core 0.8.0 is on PyPI** (Release `juniper-service-core-v0.8.0` at juniper-ml `e4e850bc`, publish
  run 50749917248; wheel + sdist in the simple index; the wheel exports `RoundResult`). Stage 2 PRs, all merged:
  juniper-ml#3042 (`31287531`), #3043 (`fc523bfd`), #3047 (`9f9acb25`), #3048 (`e4e850bc`; also widened juniper-ml's
  `[tools]` pin to `>=0.7.2,<0.9.0`).
- **Merged** (both juniper-ml): #3050 (`a6ba7270`, the release-train archive of
  `notes/releases/RELEASE_NOTES_juniper-service-core_v0.8.0.md`) and #3051 (`9653e66a`: the plan note's stage 2
  update, plus this handoff file).
- **No cascor worktree exists yet.** The one made while scoping was empty and was removed (with its unpushed local
  branch) when the Overtoad deferred stage 3 on 2026-12-21. Create a fresh one off juniper-cascor `origin/main` (it was
  `39f0e3b5` at deferral; take whatever `main` is when you resume) under the centralized `worktrees/` directory, named
  per `Juniper/AGENTS.md` § Worktree Procedures, on branch `feature/worker-pool-stage3-shared-adapter`. The Verification
  block below does this. If `main` moved past `39f0e3b5`, re-read the anchors in the design section before relying on
  them.
- **Environment hazard**: `JuniperCascor1` has juniper-service-core **0.7.1**, and juniper-recurrence (which caps
  `<0.8.0`) has been run from that env. Do NOT `pip install -U` 0.8.0 into it. Build a throwaway venv under the cascor
  worktree's `tmp/` (never `/tmp`) from `JuniperCascor1`'s Python 3.14 with `juniper-service-core==0.8.0` plus cascor's
  test deps, or ask the Overtoad first.
- Other threads: orchestrator T-01a28c8c, release thread T-01a2954b (no reply owed). Never touch juniper-ml #2985,
  #2747 or #2929 (the Overtoad's).

## Design found while scoping (read, not yet built)

- **Keep the cascade's call site unchanged.** `src/cascade_correlation/cascade_correlation.py:1298` calls
  `submit_tasks(round_id, task_specs, tensors)` and `:1305` `collect_results(timeout=...)`, then filters by
  `tr.round_id` (`:1330-1338`) and reads `TaskResult` fields. A small cascor facade over service-core's coordinator can
  expose exactly that API: `submit_tasks` packs each spec plus the shared `tensors` as the opaque payload;
  `collect_results` calls `collect_round_results` and sets `TaskResult.round_id` from `RoundResult.round_id` (ruling
  Q10). It also needs `start_monitor`, `shutdown`, `cancel_round`, `pending_tasks_count` (read by
  `src/api/workers/metrics.py:232`). Plan row 2 assumed the call site changes; the facade avoids that. Decide and record.
- **`CascorWorkerTaskProtocol`** (service-core's `WorkerTaskProtocol`: `build_assignment`, `result_attachments`,
  `parse_result` returning `ParsedResult(success, result, score, duration)`):
  - `build_assignment`: today's `src/api/workers/coordinator.py:449-466` (manifest + `BinaryFrame.encode` per tensor +
    `WorkerProtocol.build_task_assign`). The wire must not change (ruling Q8: no protocol version).
  - `result_attachments`: the `tensor_manifest` dict's keys in order; a non-dict returns `[]` (ruling Q6), so
    `parse_result` rejects it.
  - `parse_result`: decode frames with `BinaryFrame.decode`, then cascor's checks from `coordinator.py:553-589`
    (schema, success-without-weights, `validate_tensors`), returning `None` on any failure; build cascor's `TaskResult`;
    `score=correlation`, `duration=training_duration` (row 16).
  - cascor's per-frame cap and 32-entry manifest cap: service-core's stream has its own; check what text/limits change
    (row 21 says texts may differ).
- **Wiring in `src/api/app.py` under `shared`** (today `:368-383`, `:450-452`, `:857`):
  - service-core `WorkerRegistry(heartbeat_timeout=...)` and `WorkerCoordinator(registry, protocol,
    task_reassignment_timeout=...)`.
  - `attach_worker_pool(app, registry=..., coordinator=..., ws_manager=<cascor's manager>, endpoint="workers"`
    (ruling Q9), `admission=<adapter>`, `max_total_binary_size=<setting, default 100 MiB>` (ruling Q5)`)`.
  - The admission adapter is two lines: `admit(ws) -> await ws_manager.try_admit(ws, endpoint="workers",
    identity=None)` and `release(ws) -> await ws_manager.release_admission(identity=None)` (cascor's
    `src/api/websocket/worker_stream.py:77-87`).
  - Auth: service-core's `ws_authenticate` reads `app.state.api_key_auth` exactly as cascor's does
    (`app.py:809`). Compatible.
  - `ws_manager.register_endpoint_connection` / `unregister_endpoint_connection` exist on cascor's manager
    (`src/api/websocket/manager.py:282`, `:302`).
  - Registry consumers: `src/api/routes/workers.py` and cascor's `WorkerRegistryCollector` read
    `get_all_workers` / `get_idle_workers` / `get_stale_workers` / `snapshot_for_metrics` and the same
    `WorkerRegistration` fields. Service-core's registry has all of them, so both can stay.
  - Security: in `shared`, use service-core's `ConnectionRateLimiter`, `AuditLogger`, `WorkerMetrics` and
    `AnomalyDetector` (the handler imports service-core's `AuditEventType`). Same constructor args, except the
    detector's `perfect_corr_threshold` is `perfect_score_threshold` (row 16). Set the detector via the coordinator's
    `anomaly_detector` property, not the private attribute (`app.py:290`). Give the audit logger cascor's logger name
    and the metrics cascor's prefix (§3's "Configuration, not design").
  - `lifecycle.set_worker_coordinator(...)` takes the facade.
- The ten cascor pool test files are listed in §6.2 of the plan. Many read private state of cascor's coordinator;
  running "every pool suite under both values" means parametrizing what exercises behavior and recording which
  internal-state pins cannot run against `shared`.

## Verification to run first

```bash
J=/home/pcalnon/Development/python/Juniper
cd $J/juniper-cascor && git fetch -q origin && git status -sb | head -1 && git log -1 --oneline origin/main
git diff --stat 39f0e3b5 origin/main -- src/api/workers src/api/websocket src/api/app.py src/cascade_correlation/cascade_correlation.py pyproject.toml
sha=$(git rev-parse origin/main)
WT=$J/worktrees/juniper-cascor--feature--worker-pool-stage3-shared-adapter--$(date +%Y%m%d-%H%M)--${sha:0:8}
git worktree add -b feature/worker-pool-stage3-shared-adapter "$WT" origin/main && cd "$WT" && git status -sb
pip download juniper-service-core==0.8.0 --no-deps -d "$WT/tmp/sc080" -q && ls "$WT/tmp/sc080"
```

## Rules that bite here

Signed commits only (`git commit -S`; never `--no-gpg-sign`). Temp files under the repo's `tmp/`. Summaries name every
document referenced or changed, by filename. cascor's own `AGENTS.md` governs its tests and commands; read it first.
One PR per coherent piece is fine; each must keep `own` the default and behavior-identical.
