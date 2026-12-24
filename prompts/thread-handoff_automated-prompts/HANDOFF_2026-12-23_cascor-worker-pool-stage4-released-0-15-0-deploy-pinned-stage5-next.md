# Thread handoff: cascor worker-pool migration, stage 4 released; stage 5 next

**Date**: 2026-12-23
**From thread**: https://ampcode.com/threads/T-01a29fb4-0999-70e0-8261-5b7414426054
**Supersedes**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-22_cascor-worker-pool-stage3-merged-stage4-default-shared-next.md`
**Plan**: `juniper-ml/notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md` (the plan, v0.6.0 on `main`)

## Goal

Stage 4 of the plan is done end to end: juniper-cascor 0.15.0 serves `/ws/v1/workers` from juniper-service-core's
pool by default, it is on PyPI and GHCR, and juniper-deploy pins it. What remains is follow-up, and each item needs
the Overtoad's choice of what comes next:

1. **Bring the plan up to date** (small, no ruling needed). Its status line and §4.1 stage 4 row still say the release
   and juniper-deploy's pin "wait on the Overtoad". Record: release `v0.15.0` at cascor `8a449e35`, PyPI
   2026-12-23 01:31Z (publish run 51216001559), GHCR index `sha256:d66c4874…` (publish-image run 51216001499), archived
   notes juniper-ml#3076, juniper-deploy#299 (merged 2026-12-23). Bump the plan to v0.7.0 and update §6.3.
2. **Stage 5, delete cascor's own pool** (needs a ruling). The plan holds it until the shared pool "has carried real
   training". So far it has carried only the local soak below; production juniper-deploy has run it only since #299
   merged. Ask the Overtoad what counts as enough before building anything. Stage 5 is the first stage whose rollback
   needs a release.
3. **Optional checks the soak did not cover**: the soak through juniper-deploy's Docker stack (`docker compose up`
   with the 0.15.0 image and `juniper-cascor-worker:0.6.1`), a large dataset (plan §6.1's 1 MiB `task_assign` risk),
   and runs longer than about 15 minutes per pool.
4. **Two bugs the soak found**, neither stage 4's:
   - pcalnon/juniper-ml#3072 (OPEN): both pools log every worker disconnect as `ERROR` with
     `RuntimeError: Cannot call "receive" once a disconnect message has been received`. The message loop in
     `juniper-service-core/juniper_service_core/websocket/worker_stream.py` (`_message_loop`, `receive()` at `:306` in
     0.8.0) ignores `websocket.disconnect`. Cleanup still runs. The fix belongs in service-core; cascor's copy goes
     away in stage 5.
   - pcalnon/juniper-cascor-worker#251 (OPEN): the worker's WebSocket CLI (`juniper_cascor_worker/cli.py:98-106`)
     builds `WorkerConfig` without `health_port` / `health_bind`, so `JUNIPER_CASCOR_WORKER_HEALTH_PORT` is ignored
     and two workers on one host collide on 8210.

## State at handoff

- **juniper-cascor**
  - pcalnon/juniper-cascor#812 merged as `448a5509`: `_JUNIPER_CASCOR_API_REMOTE_WORKERS_POOL_DEFAULT = "shared"`
    (`src/api/settings.py:122`), a test that an app built without the switch serves `SharedPoolCoordinator`
    (`src/tests/unit/api/test_worker_pool_switch.py`, now 20 cases), the docs (`AGENTS.md`, `docs/REFERENCE.md`,
    `docs/DEVELOPER_CHEATSHEET.md`, `CHANGELOG.md`), and the soak script
    `util/ad-hoc/2026-12-22_worker_pool_real_worker_soak.py`.
  - pcalnon/juniper-cascor#813 merged as `8a449e35`: the 0.15.0 bump (release train gate 1). Release `v0.15.0` is cut
    at that commit, marked Latest. `origin/main` has moved on since (#798, #808); none touches the pool.
  - The four integration files the old handoff flagged (`test_api_full_lifecycle.py`, `test_can_015h_roundtrip.py`,
    `test_golden_api_snapshots.py`, `test_websocket_streaming.py`) read the coordinator only to call `shutdown()`, so
    they follow the default unchanged.
  - The fork-drift gate's `worker-result-total-byte-budget-cascor` (juniper-ml `tests/test_service_fork_drift.py`)
    stays `KNOWN_GAP` until stage 5 deletes the `own` fork.
- **The soak** (local, uvicorn over TCP, juniper-cascor-worker 0.6.1, two workers, 200 rounds of 8 candidates per
  pool, one worker SIGKILLed mid-round on every fifth round): 1,600 of 1,600 tasks trained under both pools through 40
  kills each; each killed task was requeued on disconnect, never via the 120 s sweep; each round's correlations were
  identical between pools in all 200 rounds. An interleaved A/B without kills put the pools level (3.47 s vs 3.44 s per
  round); the sequential runs' 19% gap was host load. Run it with
  `--worker-python <venv>/bin/python`: the script's shim sets each worker's health port because of #251.
- **juniper-cascor 0.15.0's release notes** (`juniper-ml/notes/releases/RELEASE_NOTES_juniper-cascor_v0.15.0.md`,
  juniper-ml#3076) carry a hand-filled Overview, Primary focus and Known Issues (#3072, the 1 MiB risk, #251, the
  ignored pillow CVE from cascor#810). The renderer (`util/release_train/notes_render.py:389-391`) hard-codes "None
  known at time of release.", so every release needs that fill until the renderer changes.
- **juniper-deploy**: juniper-deploy#299 pins `ghcr.io/pcalnon/juniper-cascor:0.15.0` in both cascor services of
  `docker-compose.yml` and `k8s/helm/juniper/values.yaml`. The stack sets no `JUNIPER_CASCOR_REMOTE_WORKERS_POOL`, so
  it runs `shared`. **Rollback without a re-pin: `JUNIPER_CASCOR_REMOTE_WORKERS_POOL=own`.** The worker pin stays
  `juniper-cascor-worker:0.6.1`.
- **No published juniper-ml extra reaches cascor 0.15.0**: its `juniper-service-core>=0.8.0` floor cannot share an
  environment with juniper-canopy 0.10.0 (`<0.8.0`), so `juniper-ml[servers]` still resolves cascor 0.14.0. That is
  recorded in `Juniper/AGENTS.md` § Data Contract. Moving it needs a canopy release that admits service-core 0.8.
- **Worktrees on disk** (check each `tmp/` against the retention rule in `Juniper/AGENTS.md` before removing):
  - `worktrees/juniper-cascor--feature--worker-pool-stage4-default-shared--20261222-1544--8f25042b`: its `tmp/`
    (189 MB) holds the soak evidence (`worker-pool-soak/run200/`, the `ab-*.jsonl` A/B files), `venv-sc080`
    (service-core 0.8.0, `--system-site-packages` from `JuniperCascor1`) and `venv-worker061` (worker 0.6.1). Keep it
    while the soak may be cited or re-run.
  - `juniper-cascor--release--juniper-cascor-v0.15.0--20261222-1817--448a5509`,
    `juniper-ml--release--cascor-0-15-0--20261222-1815--d08f2a6d` (its `tmp/` holds the release manifests, the notes
    preview and `c015-fill.json`), `juniper-ml--release-notes--juniper-cascor-v0.15.0--20261222-1913--fd2bc11d`,
    `juniper-ml--docs--worker-pool-plan-stage4--20261222-1554--cda49768`,
    `juniper-deploy--chore--pin-cascor-0-15-0--20261222-1934--8383e6e0`, and the older
    `juniper-cascor--fix--worker-pool-stage1--20261220-1708--179af142`. All their PRs are merged.
  - The stage 3 cascor worktree was removed by another session during this arc.
  - The merged PRs' remote branches remain; deleting them needs the Overtoad's approval.

## Verification to run first

```bash
J=/home/pcalnon/Development/python/Juniper
cd $J/juniper-cascor && git fetch -q origin && git log -3 --oneline origin/main
git grep -n "_JUNIPER_CASCOR_API_REMOTE_WORKERS_POOL_DEFAULT: str" origin/main -- src/api/settings.py   # "shared"
gh release view v0.15.0 -R pcalnon/juniper-cascor --json tagName,targetCommitish
curl -s -o /dev/null -w "%{http_code}\n" https://pypi.org/pypi/juniper-cascor/0.15.0/json                # 200
cd $J/juniper-deploy && git fetch -q origin && git grep -n "juniper-cascor:0" origin/main -- docker-compose.yml
gh issue view 3072 -R pcalnon/juniper-ml --json state; gh issue view 251 -R pcalnon/juniper-cascor-worker --json state
```

## Rules that bite here

- Signed commits only (`git commit -S`); never `--no-gpg-sign`.
- Temp files under the repo's `tmp/`, never `/tmp`.
- Summaries name every document referenced or changed, by filename.
- cascor's own `AGENTS.md` governs its tests and commands; an edit to it must bump its `**Last Updated**` (a CI gate).
- Do NOT `pip install -U` juniper-service-core 0.8.0 into `JuniperCascor1` (it holds 0.7.1, and juniper-recurrence,
  which caps `<0.8.0`, runs from it). Use the stage 4 worktree's `tmp/venv-sc080` or a new venv under a `tmp/`.
- The working pre-commit is `/opt/miniforge3/bin/pre-commit`.
- `gh pr edit` fails on a Projects (classic) deprecation; update a PR body with
  `gh api -X PATCH repos/<owner>/<repo>/pulls/<n> -F body=@file`.
- A PR that is `BEHIND` with auto-merge on stays unmerged; update it server-side
  (`gh api -X PUT .../pulls/<n>/update-branch`), never force-push.
- A required check that reads `success` while still `in_progress` blocks the merge ("base branch policy prohibits");
  rerun that one job (`gh run rerun --job <id>`).
- The PyPI gate (`pypi` environment) belongs to the Overtoad; an agent never approves it.
- Never touch juniper-ml #2985, #2747 or #2929 (the Overtoad's).
