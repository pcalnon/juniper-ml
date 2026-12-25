# Thread handoff: cascor worker-pool migration, stage 5 done; a cascor 0.16.0 release is next

**Date**: 2026-12-25
**From thread**: https://ampcode.com/threads/T-01a29fb4-0999-70e0-8261-5b7414426054
**Supersedes**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-25_cascor-worker-pool-0-15-2-released-worker-251-fixed-stage5-started.md`
**Plan**: `juniper-ml/notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md` (the plan, v0.10.0 once juniper-ml#PRNUM merges)

## Goal

Every stage of the plan (§4.1, stages 0 to 5) has landed. juniper-cascor `main` serves `/ws/v1/workers` from
juniper-service-core's pool only: pcalnon/juniper-cascor#824 (merge `815b36cf`, 2026-12-25) deleted cascor's own pool,
and juniper-ml#PRNUM drops its sites from the fork-drift gate. **Nothing in the arc is running.** What remains, each
waiting on the Overtoad:

1. **Confirm juniper-ml#PRNUM merged** (auto-merge on). It must land before the weekly `docs-full-check.yml` run on
   **Monday 2026-12-28 06:00Z** (cron `0 6 * * 1`), which otherwise fails
   `test_fork_files_named_by_the_registry_exist` on every file #824 deleted. Measured locally against the primary
   juniper-cascor checkout at `815b36cf`: unchanged `main` fails 16 subtests; the branch passes all 18 tests. If it is
   `BEHIND`, update it server-side (below).
2. **A cascor release, 0.16.0** (a minor: removing `own` is the first change only a release undoes, plan §4.1 row 5),
   when the Overtoad asks. Use the release train as for 0.15.x: a version-bump PR in juniper-cascor, the ceremony with
   `--target-sha`, hand-filled notes archived under `juniper-ml/notes/releases/`, the Overtoad's PyPI gate, then a
   juniper-deploy pin. **Known Issues must say** that a leftover `JUNIPER_CASCOR_REMOTE_WORKERS_POOL=own` now fails
   settings validation at startup (`remote_workers_pool` is `Literal["shared"]`); #824's body asked the Overtoad to say
   if he would rather it were ignored, and he has not objected.
3. **Report, not yet filed: cascor's `ConnectionRateLimiter` admits `burst - 1`.** `allow()`
   (`src/api/workers/security.py`, still in cascor after #824) reads `now` before it creates a new source's
   `_TokenBucket`, whose `last_refill` (`time.time()` at construction) is then later than `now`; the first `consume`
   sees a negative elapsed time and holds just under `burst` tokens. At `burst_size=1` the first connection from a
   source is refused (measured 2026-12-25). Ask the Overtoad whether to file and fix it.
4. **Optional checks the soak did not cover** (plan §6.1): a soak through juniper-deploy's Docker stack, a large dataset
   (the 1 MiB `task_assign` risk), and runs longer than about 15 minutes per pool.
5. **juniper-cascor-worker release**: pcalnon/juniper-cascor-worker#252 fixes #251 on `main` only (PyPI still serves
   0.6.1); no worker release has been asked for.

## State at handoff

- **Stage 5, cascor half**: pcalnon/juniper-cascor#824, all checks green on head `eabbdad`, merged as `815b36cf`
  (2026-12-25 16:01Z). It deletes `src/api/workers/coordinator.py`, `registry.py` and `src/api/websocket/worker_stream.py`,
  the `own` branches of `src/api/app.py` and cascor's `AnomalyDetector`; `TaskResult` moves to `api.workers.shared_pool`.
  Deleted suites: `test_worker_coordinator.py`, `test_worker_registry.py`, `test_worker_stream.py`,
  `test_worker_refused_result_release.py`, `test_coordinator_health_monitor_race.py`; `test_worker_pool_switch.py` is
  now `test_worker_pool.py`. A real juniper-cascor-worker 0.6.1 trained 3 of 3 in each of two remote rounds
  (`util/ad-hoc/2026-12-22_worker_pool_real_worker_e2e.py --pool shared`). Sequence Safety was waived by an empty signed
  commit with enumerated `Allow-Symbol-Loss:` and `Allow-Docs-Rewrite:` trailers. **Unreleased.**
- **Stage 5, juniper-ml half**: juniper-ml#PRNUM. `tests/test_service_fork_drift.py` drops the 16 cascor worker-pool
  sites and the `KNOWN_GAP` row `worker-result-total-byte-budget-cascor`; the 12 worker-pool rows keep their shared
  package sites, so the gate holds 21 guards at 49 sites and no `KNOWN_GAP` row. Also in it: `docs/REFERENCE.md` 0.6.143,
  a CHANGELOG `[Unreleased]` entry, the plan at v0.10.0 (status line, §4.1 row 5, §6.1, §6.3), and this handoff.
- **Releases on PyPI** (checked 2026-12-25): juniper-cascor 0.15.2, juniper-service-core 0.8.1, juniper-cascor-worker
  0.6.1, and **juniper-ml 0.12.0** (juniper-ml#3108, another session's, merged 14:59Z). juniper-deploy pins
  `juniper-cascor:0.15.2` (#302).
- **juniper-ml's extras, measured 2026-12-25** (fresh `pip install --dry-run --ignore-installed`, Python 3.14): a fresh
  `juniper-ml[all]==0.12.0` resolves cascor 0.15.2 with service-core 0.8.1, canopy 0.11.0, data 0.18.1, recurrence
  0.9.2 and worker 0.6.1, so `[all]` reaches the shared pool too (0.11.7's resolved cascor 0.14.0). Report:
  `juniper-ml/tmp/ml0120/all.json` in this arc's worktree (below).
- **`Juniper/AGENTS.md`** (unversioned, edited in place): the cascor 0.15.2 bullet now records the `[all]==0.12.0`
  measurement. Its meta-package bullet still calls 0.11.7 the latest juniper-ml; that is the 0.12.0 release session's
  to update.
- **Worktrees on disk from this arc** (check each `tmp/` against the retention rule in `Juniper/AGENTS.md` before
  removing): the two earlier handoffs' lists, plus
  `juniper-ml--chore--fork-drift-drop-cascor-pool--20261225-1650--6d96e4e3` (juniper-ml#PRNUM; its `tmp/` holds the
  guard-count script `count_guards.py`, the REFERENCE rewrite helper and the `[all]` dry-run report). The stage 5
  cascor worktree `juniper-cascor--feature--worker-pool-stage5-delete-fork--20261225-0909--b5f43b76` holds the #824
  test logs and `e2e-stage5.log`. Merged PRs' remote branches remain; deleting them needs the Overtoad's approval.

## Verification to run first

```bash
J=/home/pcalnon/Development/python/Juniper
gh pr view PRNUM -R pcalnon/juniper-ml --json state,mergedAt,mergeStateStatus
cd $J/juniper-cascor && git fetch -q origin && git log -3 --oneline origin/main     # 815b36cf or later
git grep -n "remote_workers_pool:" origin/main -- src/api/settings.py              # Literal["shared"]
curl -s https://pypi.org/pypi/juniper-cascor/json | python3 -c "import json,sys;print(json.load(sys.stdin)['info']['version'])"   # 0.15.2 until 0.16.0 ships
cd $J/juniper-ml && git fetch -q origin && git checkout -q --detach origin/main && \
  JUNIPER_DRIFT_TEST_FORCE_LOCAL=1 python3 -m unittest tests/test_service_fork_drift.py   # OK (needs the cascor primary at >= 815b36cf)
```

## Rules that bite here

- Signed commits only (`git commit -S`); never `--no-gpg-sign`.
- Temp files under the repo's `tmp/`, never `/tmp`.
- Summaries name every document referenced or changed, by filename.
- cascor's own `AGENTS.md` governs its tests and commands; an edit to it must bump its `**Last Updated**` (a CI gate).
- Do NOT `pip install -U` juniper-service-core into `JuniperCascor1`: it already imports 0.8.1 editable from the
  juniper-ml checkout, which is what cascor's tests run against.
- A `pyproject.toml` change in juniper-cascor triggers its lockfile workflow, which pushes a lock commit onto the PR
  branch and cancels the first CI run; that cancel shows up as a Quality Gate failure. Check what the commit moved.
- The working pre-commit is `/opt/miniforge3/bin/pre-commit`.
- `gh pr edit` fails on a Projects (classic) deprecation; update a PR body with
  `gh api -X PATCH repos/<owner>/<repo>/pulls/<n> -F body=@file`.
- A PR that is `BEHIND` with auto-merge on stays unmerged; update it server-side
  (`gh api -X PUT .../pulls/<n>/update-branch -f expected_head_sha=<sha>`), never force-push.
- Sequence Safety on a deletion: an empty signed commit with one `Allow-Symbol-Loss: <symbol>` trailer per lost symbol
  (wildcards are rejected) and `Allow-Docs-Rewrite: <paths>`; list the symbols with
  `PYTHONPATH=juniper-ml/juniper-ci-tools python3 -m juniper_ci_tools.cli_symbol_loss_check --json`.
- An edit to an archived `notes/releases/` file needs its own PR and an `Allow-Archive-Edit: <path>` trailer that the
  squash commit message keeps.
- Release notes need a hand fill every time: the renderer leaves the Overview and writes "None known at time of
  release." under Known Issues.
- The PyPI gate (`pypi` environment) belongs to the Overtoad; an agent never approves it.
- Never touch juniper-ml #2985, #2747 or #2929 (the Overtoad's).
- `/dev/shm/juniper_train_lift5rt` (2026-12-22, not this arc's) makes cascor's
  `TestSharedTrainingMemoryReconstruct::test_roundtrip_including_zero_dim_tensor` fail locally; `JuniperCascor1`'s
  stale juniper-cascor 0.11.0 metadata fails `TestBugCC04VersionSingleSource`. Neither is a regression.
