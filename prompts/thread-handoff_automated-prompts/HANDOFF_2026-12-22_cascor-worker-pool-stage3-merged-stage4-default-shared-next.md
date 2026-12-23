# Thread handoff: cascor worker-pool migration, stage 4 (default to the shared pool)

**Date**: 2026-12-22
**From thread**: https://ampcode.com/threads/T-01a29db8-2e1d-7645-a5be-69a42833ad1d
**Plan**: `juniper-ml/notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md` (the plan, v0.5.0)

## Goal

Stage 4 of the plan (§4.1): juniper-cascor's `JUNIPER_CASCOR_REMOTE_WORKERS_POOL` defaults to `shared` instead of
`own`, "for one release at least", tested "as stage 3, plus a soak with real workers". Rollback is setting the switch
back to `own`, a configuration change.

**Stage 4 is NOT yet authorized.** On 2026-12-22 the Overtoad asked for this handoff instead of starting stage 4. Ask
the Overtoad before building, merging, or cutting a cascor release. Stage 5 (delete cascor's own pool) is a separate
ruling after stage 4 has carried real training.

## State at handoff

- **Stage 3 is done and merged.**
  - pcalnon/juniper-cascor#809 merged as `8f25042b` (2026-12-22). It added `src/api/workers/shared_pool.py`
    (`CascorWorkerTaskProtocol`, `SharedPoolCoordinator`, `WorkerAdmission`, `attach_shared_worker_pool`), the switch
    `JUNIPER_CASCOR_REMOTE_WORKERS_POOL=own|shared`, `JUNIPER_CASCOR_REMOTE_WORKERS_MAX_TOTAL_BINARY_SIZE`
    (`shared` only, default 100 MiB), the floor `juniper-service-core>=0.8.0,<0.9.0`, and
    `src/tests/unit/api/test_worker_pool_switch.py` (19 cases).
  - pcalnon/juniper-cascor#810 merged as `4c8ed806`: pip-audit ignores pillow CVE-2026-137940 (pillow 13.0.0, no
    fixed release; cascor reaches pillow only through matplotlib). Remove the ignore once a fixed pillow ships.
  - juniper-ml#3067 merged as `a1096c6d`: the plan at v0.5.0 records stage 3 (status line, §4.1 stage 3 row, §4.2,
    §6.1, §6.3).
- juniper-cascor `origin/main` is `8f25042b`. Its `pyproject.toml` says `0.14.0`, but **PyPI's 0.14.0 predates stage
  3**: no published cascor release carries the switch. juniper-deploy's `docker-compose.yml` pins
  `ghcr.io/pcalnon/juniper-cascor:0.14.0` and `ghcr.io/pcalnon/juniper-cascor-worker:0.6.1`, and sets no
  `JUNIPER_CASCOR_REMOTE_WORKERS_POOL`.
- The default lives in one place: `src/api/settings.py:122`
  (`_JUNIPER_CASCOR_API_REMOTE_WORKERS_POOL_DEFAULT: str = "own"`), read by `remote_workers_pool` at `:594`. The docs
  that state the default: cascor's `AGENTS.md:180`, `docs/DEVELOPER_CHEATSHEET.md:154`, `docs/REFERENCE.md:401`
  ("the default `own` is everything above"), and `CHANGELOG.md`.
- The fork-drift gate's `worker-result-total-byte-budget-cascor` (juniper-ml `tests/test_service_fork_drift.py`) stays
  `KNOWN_GAP` on purpose: the `own` fork still lacks the total budget, and stage 5 removes it. Stage 4 does not change
  that.
- Stage 3 worktrees still on disk (check each `tmp/` against the retention rule in `Juniper/AGENTS.md` before
  removing): `worktrees/juniper-cascor--feature--worker-pool-stage3-shared-adapter--20261222-0627--39f0e3b5` (its
  `tmp/venv-sc080` is a throwaway venv with service-core 0.8.0, `--system-site-packages` from `JuniperCascor1`, plus
  the e2e logs), `worktrees/juniper-cascor--ci--ignore-pillow-cve-2026-137940--20261222-0803--39f0e3b5` and
  `worktrees/juniper-ml--docs--worker-pool-plan-stage3--20261222-0652--8f6325b8`. The merged PRs' remote branches
  remain; deleting them needs the Overtoad's approval.

## What stage 4 needs (scoped, not built)

1. **Flip the default** in `src/api/settings.py:122` and every doc above; a CHANGELOG entry that names `own` as the
   rollback.
2. **Find the tests that change pool silently.** Tests that build the app through `create_app(Settings(...))` without
   `remote_workers_pool` switch to `shared` with the default. At `8f25042b`, four files both build the app through
   `Settings(` / `create_app` and read `worker_coordinator` / `worker_registry`:
   `src/tests/integration/api/test_api_full_lifecycle.py`, `test_can_015h_roundtrip.py`,
   `test_golden_api_snapshots.py` and `test_websocket_streaming.py`. Each one either pins behavior both pools share
   (let it follow the default) or reads cascor's own internals (pin it to `own` explicitly until stage 5). Golden API
   snapshots may change if a snapshot records the pool. `src/tests/unit/api/test_lifecycle_manager.py`,
   `test_lifecycle_manager_coverage_ext.py`, `test_worker_stream.py`, `test_worker_coordinator.py` and
   `src/tests/unit/test_candidate_result_collection_dualpath_regression.py` read the coordinator too, but build
   cascor's classes directly, never through `Settings`, so the flip does not move them. This list came from `git grep`;
   running the whole suite with the new default is what settles it.
3. **Soak with real workers.** Stage 3's e2e (`util/ad-hoc/2026-12-22_worker_pool_real_worker_e2e.py` in juniper-cascor)
   ran juniper-cascor-worker **0.4.0** for two rounds per pool. The deployed worker is **0.6.1**. A soak should run the
   deployed worker version against `shared` for many rounds, with reconnects (kill and restart a worker mid-round),
   and compare candidate correlations with `own`. Decide with the Overtoad how long, and whether through
   juniper-deploy's stack or locally.
4. **A release.** "For one release at least" means a cascor release with `shared` as default (0.15.0 by SemVer: a
   behavior default changes). Cutting it follows the release convention in juniper-ml's `AGENTS.md` (GitHub Release,
   notes from `notes/templates/TEMPLATE_RELEASE_NOTES.md`, archived under `notes/releases/`) and needs the Overtoad's
   approval. juniper-deploy's image pin follows it.
5. **Update the plan** (`notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md`): status
   line, §4.1 stage 4 row, §6.1 ("Stage 4 is the first time the shared pool carries real training"), §6.3.

Open risk the plan already lists (§6.1, read, not probed): juniper-cascor-worker opens its socket with `websockets`'
1 MiB default `max_size`, so a round whose largest shared tensor exceeds 1 MiB would close it with 1009 on
`task_assign`. Both pools build the same frames, so stage 4 neither causes nor fixes it, but a soak on a large dataset
may hit it. Do not misread it as a shared-pool regression.

## Verification to run first

```bash
J=/home/pcalnon/Development/python/Juniper
cd $J/juniper-cascor && git fetch -q origin && git log -3 --oneline origin/main
git grep -n "_JUNIPER_CASCOR_API_REMOTE_WORKERS_POOL_DEFAULT" origin/main -- src
git diff --stat 8f25042b origin/main -- src/api/workers src/api/websocket src/api/app.py src/api/settings.py pyproject.toml
pip index versions juniper-cascor 2>/dev/null | head -1; pip index versions juniper-service-core 2>/dev/null | head -1
cd $J/juniper-deploy && git fetch -q origin && git grep -n "juniper-cascor:\|juniper-cascor-worker:" origin/main -- docker-compose.yml
```

If juniper-cascor `main` moved past `8f25042b` in those paths, re-read the anchors above before relying on them.

## Rules that bite here

- Signed commits only (`git commit -S`); never `--no-gpg-sign`.
- Temp files under the repo's `tmp/`, never `/tmp`.
- Summaries name every document referenced or changed, by filename.
- cascor's own `AGENTS.md` governs its tests and commands; an edit to it must bump its `**Last Updated**` (a CI gate).
- cascor's lockfile-update bot may push to a PR branch: rebase onto it, do not force-push.
- Do NOT `pip install -U` juniper-service-core 0.8.0 into `JuniperCascor1` (it holds 0.7.1, and juniper-recurrence,
  which caps `<0.8.0`, runs from it). Use the stage 3 throwaway venv or a new one under a worktree's `tmp/`.
- The working pre-commit is `/opt/miniforge3/bin/pre-commit`.
- Never touch juniper-ml #2985, #2747 or #2929 (the Overtoad's).
