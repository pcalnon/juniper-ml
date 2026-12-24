# Thread handoff: cascor worker-pool migration, 0.15.1 released with the disconnect fix; stage 5 next

**Date**: 2026-12-24
**From thread**: https://ampcode.com/threads/T-01a29fb4-0999-70e0-8261-5b7414426054
**Supersedes**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-23_cascor-worker-pool-stage4-released-0-15-0-deploy-pinned-stage5-next.md`
**Plan**: `juniper-ml/notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md` (the plan, v0.8.0 once the PR carrying this handoff merges)

## Goal

Stage 4 of the plan is shipped, and the one bug its soak found in the shared pool is fixed and shipped too:
juniper-service-core 0.8.1 logs a worker disconnect at INFO (pcalnon/juniper-ml#3072, CLOSED), juniper-cascor 0.15.1
locks it, and juniper-deploy pins 0.15.1. What remains:

1. **Land the floor** (no ruling needed). pcalnon/juniper-cascor#818 raises cascor's floor to
   `juniper-service-core>=0.8.1,<0.9.0`. 0.15.1 moved only the locks, so its published `requires_dist` equals 0.15.0's
   and `pip install juniper-cascor` can still resolve 0.8.0. The repo's lockfile workflow added a commit to #818
   (`b4675784`) that also moves `juniper-data` 0.18.0 -> 0.18.1 in both locks; the CHANGELOG records it. The floor
   reaches PyPI only in the next cascor release, which the Overtoad has not asked for yet: ask whether to cut 0.15.2.
2. **Correct 0.15.1's Known Issues** (no ruling needed). The archived notes
   (`notes/releases/RELEASE_NOTES_juniper-cascor_v0.15.1.md`) and the GitHub Release body say no juniper-ml extra
   reaches 0.15.x and do not name the floor. A separate juniper-ml PR with an `Allow-Archive-Edit:` trailer fixes the
   archive (the Release-Train Archive Guard fails a PR that mixes archive edits with other files), and `gh release edit`
   fixes the Release body.
3. **Stage 5, delete cascor's own pool** (needs a ruling). The `own` pool still logs disconnects at ERROR; stage 5
   removes it. Ask the Overtoad what "has carried real training" means before building anything. Stage 5 is the first
   stage whose rollback needs a release.
4. **pcalnon/juniper-cascor-worker#251** (OPEN): the worker's WebSocket CLI (`juniper_cascor_worker/cli.py:98-106`)
   builds `WorkerConfig` without `health_port` / `health_bind`, so `JUNIPER_CASCOR_WORKER_HEALTH_PORT` is ignored and
   two workers on one host collide on 8210.
5. **Optional checks the soak did not cover**: the soak through juniper-deploy's Docker stack, a large dataset (plan
   §6.1's 1 MiB `task_assign` risk), and runs longer than about 15 minutes per pool.

## State at handoff

- **juniper-service-core 0.8.1** (PyPI 2026-12-24, publish run 51492445268): the fix is juniper-ml#3085 (the stream's
  `_receive` helper raises `WebSocketDisconnect` on a disconnect message); bump juniper-ml#3087 (`760f155a`); Release
  `juniper-service-core-v0.8.1`; notes `notes/releases/RELEASE_NOTES_juniper-service-core_v0.8.1.md` (juniper-ml#3093).
  Its `requires_dist` equals 0.8.0's.
- **juniper-cascor 0.15.1** (PyPI 2026-12-24 20:34Z, publish run 51584030285): pcalnon/juniper-cascor#815 (`4108d0e`)
  pins service-core 0.8.1 in `requirements.lock` and `requirements-cpu.lock`; #816 (`8c5af6ef`) bumps the version.
  Release `v0.15.1` at `8c5af6ef`. GHCR: tags `0.15.1`, `0.15` and `latest` resolve to index
  `sha256:c4df41ebefbe90f4bee466e52e2c1dd1f92be50b28437386f7c63ef0701723e8` (amd64 and arm64); run with no network the
  image reports cascor 0.15.1, service-core 0.8.1, observability 0.4.4, Python 3.14.11. Notes
  `notes/releases/RELEASE_NOTES_juniper-cascor_v0.15.1.md` (juniper-ml#3100, merged as `a6741d52`).
- **juniper-deploy#300** (merged as `e0577086`) pins `ghcr.io/pcalnon/juniper-cascor:0.15.1` in both cascor services of
  `docker-compose.yml` and in `k8s/helm/juniper/values.yaml`. `scripts/verify_published_images.py --fail-on-stale`
  reported three other pins behind on 2026-12-24 (canopy 0.11.0, data 0.18.1 and recurrence 0.9.2 are published);
  this arc left them alone.
- **juniper-ml's extras, measured 2026-12-24** with `pip install --dry-run --ignore-installed` on Python 3.14:
  - a fresh `juniper-ml[servers]==0.11.7` now resolves **cascor 0.15.1** with service-core 0.8.1, canopy 0.11.0 and
    data 0.18.1, because canopy 0.11.0, data 0.18.1 and recurrence 0.9.2 (all PyPI 2026-12-24) cap service-core
    `<0.9.0`;
  - a fresh `juniper-ml[all]==0.11.7` still resolves **cascor 0.14.0** with service-core 0.7.2, because 0.11.7's
    `[tools]` caps service-core `<0.8.0`. `main`'s `[tools]` caps `<0.9.0`, so a juniper-ml release moves it.
- **Release notes need a hand fill** every time: the renderer (`util/release_train/notes_render.py`) leaves the
  Overview and writes "None known at time of release." under Known Issues.
- **`main` moves every 20 to 25 minutes** in juniper-ml on busy days, and its CI takes 16 to 28 minutes, so an
  auto-merge PR can go `BEHIND` several times in a row. #3100 needed five branch updates; the Overtoad merged it.
- **Worktrees on disk from this arc** (check each `tmp/` against the retention rule in `Juniper/AGENTS.md` before
  removing): `juniper-ml--release--juniper-cascor-0.15.1--20261224-0556--0ef803e0` (22 MB: the ceremony's ecosystem
  root, manifest and log), `juniper-cascor--fix--service-core-floor-0-8-1--20261224-1645--9beb5ee5` (#818, open),
  `juniper-ml--docs--cascor-0-15-1-plan-handoff--20261224-1646--d8a51dca` (this handoff; its `tmp/` holds the pip
  dry-run reports `r-servers.json` and `r-all.json`), plus merged ones:
  `juniper-cascor--release--juniper-cascor-v0.15.1--20261224-0528--4108d0e0`,
  `juniper-cascor--deps--service-core-0.8.1-lock--20261223-2015--2cd89ac9`,
  `juniper-ml--chore--service-core-0.8.1-bump--20261223-1902--50d95305`,
  `juniper-ml--release--service-core-0.8.1--20261223-2015--760f155a`,
  `juniper-ml--fix--service-core-worker-disconnect-log--20261223-1607--74446ac6`,
  `juniper-deploy--chore--pin-cascor-0-15-1--20261224-0653--4da96e0d`. The 2026-12-23 handoff's worktrees remain, among
  them the stage 4 one, whose `tmp/` holds the soak evidence. The merged PRs' remote branches remain; deleting them
  needs the Overtoad's approval.

## Verification to run first

```bash
J=/home/pcalnon/Development/python/Juniper
cd $J/juniper-cascor && git fetch -q origin && git log -3 --oneline origin/main
gh pr view 818 -R pcalnon/juniper-cascor --json state,mergeCommit
git grep -n '"juniper-service-core>=' origin/main -- pyproject.toml          # >=0.8.1 once #818 merges
curl -s https://pypi.org/pypi/juniper-cascor/json | python3 -c "import json,sys;print(json.load(sys.stdin)['info']['version'])"
cd $J/juniper-deploy && git fetch -q origin && git grep -n "juniper-cascor:0" origin/main -- docker-compose.yml   # 0.15.1
gh issue view 251 -R pcalnon/juniper-cascor-worker --json state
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
- The PyPI gate (`pypi` environment) belongs to the Overtoad; an agent never approves it.
- Never touch juniper-ml #2985, #2747 or #2929 (the Overtoad's).
