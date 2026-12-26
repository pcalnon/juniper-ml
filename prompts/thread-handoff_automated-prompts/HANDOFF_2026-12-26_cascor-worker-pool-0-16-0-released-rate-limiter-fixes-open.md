# Thread handoff: cascor worker-pool migration, 0.16.0 released; rate-limiter fixes open

**Date**: 2026-12-26
**From thread**: https://ampcode.com/threads/T-01a2af86-0639-71cc-aa16-77ed64b826f9
**Supersedes**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-25_cascor-worker-pool-stage5-done-fork-drift-cleaned-release-0-16-0-next.md`
**Plan**: `juniper-ml/notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md` (the plan, v0.11.0 once the PR carrying this handoff merges)

## Goal

The worker-pool migration is finished and shipped: every stage of the plan (§4.1) has landed, and **juniper-cascor 0.16.0**
(stage 5, the deletion of cascor's own pool) is on PyPI and GHCR. What is left is follow-up, each item open or waiting on
the Overtoad:

1. **Confirm three auto-merge PRs landed**: juniper-deploy#304 (the 0.16.0 pin, all checks green, `CLEAN`),
   pcalnon/juniper-cascor#828 (rate-limiter fix, closes cascor#827) and juniper-ml#3129 (the same fix in
   juniper-service-core, closes juniper-ml#3125). If one is `BEHIND`, update it server-side.
2. **Releases for the rate-limiter fix, when the Overtoad asks**: juniper-service-core 0.8.2 (a patch; #3129) and
   juniper-cascor 0.16.1 (a patch; #828). Neither has been asked for. The bug: `ConnectionRateLimiter.allow` stamped a
   new source's bucket with a later clock reading than the `now` it consumed at, so at `burst_size=1` a new source's
   first connection was refused (an immediate retry was admitted; burst 3 is unaffected in practice; the limiter is off
   by default). 0.16.0's Known Issues name it.
3. **Optional checks the soak did not cover** (plan §6.1): a soak through juniper-deploy's Docker stack, a large dataset
   (the 1 MiB `task_assign` risk), and runs longer than about 15 minutes per pool.
4. **juniper-deploy's worker pin**: `verify_published_images.py` reports `juniper-cascor-worker:0.6.1 -> 0.7.0
   available`. Worker 0.7.0 (Release 2026-12-26, another session's; it contains pcalnon/juniper-cascor-worker#252, the
   #251 fix) is on PyPI. Its notes PR juniper-ml#3127 is open, and its Release body still holds template placeholders
   (`[PRIORITY_LEVEL]`, `[SEVERITY]`). Not this arc's; moving the pin is the Overtoad's call.

## State at handoff

- **juniper-cascor 0.16.0**: bump pcalnon/juniper-cascor#826 (merge `cdad021c`); Release `v0.16.0` 2026-12-26 00:33Z at
  `cdad021c`, cut by `util/release_train/ceremony.py --target-sha … --cross-repo --execute`; PyPI 03:22Z (publish run
  51871502502); `requires_dist` equals 0.15.2's. Notes `notes/releases/RELEASE_NOTES_juniper-cascor_v0.16.0.md`
  (juniper-ml#3128, merged), hand-filled: Overview, and Known Issues for `JUNIPER_CASCOR_REMOTE_WORKERS_POOL=own` (now
  fails startup) and the burst-1 rate-limiter bug. The Release body carries the same text.
- **GHCR**: index `sha256:0122d344…` (amd64, arm64; tags `0.16.0`, `0.16`, `latest`), revision `cdad021c`; Python 3.14.11,
  cascor 0.16.0, service-core 0.8.1, juniper-data 0.18.1; no `coordinator.py` or `registry.py` in `src/api/workers/`.
- **juniper-deploy#304** also restores the 0.15.2 pin's CHANGELOG entry, which juniper-deploy#301's merge dropped.
- **main CI on `cdad021c`**: the push run was cancelled by a `repository_dispatch` run of `ci.yml` on the same commit (its
  Quality Gate then failed on the cancelled unit tests); the dispatch run passed. The ceremony gates on `main`'s CI, so
  expect to wait for the second run.
- **`Juniper/AGENTS.md`** (unversioned, edited in place): a juniper-cascor 0.16.0 bullet follows the 0.15.2 one. Its
  meta-package bullet still calls 0.11.7 the latest juniper-ml (0.12.0 is); that is the 0.12.0 release session's to fix.
- **Worktrees from this arc** (check each `tmp/` against the retention rule in `Juniper/AGENTS.md` before removing):
  `juniper-cascor--release--juniper-cascor-v0.16.0--20261225-1732--a970644d`,
  `juniper-ml--release--juniper-cascor-0.16.0--20261225-1802--c29d56fc` (ceremony ecosystem root, manifest, log),
  `juniper-ml--release-notes--juniper-cascor-v0.16.0--20261225-1835--5944114d`,
  `juniper-deploy--chore--pin-cascor-0-16-0--20261225-2123--6a4443c9`,
  `juniper-cascor--fix--rate-limiter-new-bucket-stamp--20261225-2126--cdad021c`,
  `juniper-ml--fix--service-core-rate-limiter-new-bucket-stamp--20261225-2128--211f15ba` (its `tmp/sc-tests.log`: 1385
  passed), and this handoff's `juniper-ml--docs--cascor-0-16-0-released-plan-handoff--20261225-2131--211f15ba`; plus
  the earlier handoffs' lists. Merged PRs' remote branches remain; deleting them needs the Overtoad's approval.

## Verification to run first

```bash
J=/home/pcalnon/Development/python/Juniper
for p in "juniper-deploy 304" "juniper-cascor 828" "juniper-ml 3129"; do set -- $p; gh pr view $2 -R pcalnon/$1 --json state,mergeStateStatus --jq "\"$1#$2 \"+.state+\" \"+.mergeStateStatus"; done
curl -s https://pypi.org/pypi/juniper-cascor/json | python3 -c "import json,sys;print(json.load(sys.stdin)['info']['version'])"   # 0.16.0
cd $J/juniper-deploy && git fetch -q origin && git grep -n 'juniper-cascor:' origin/main -- docker-compose.yml          # 0.16.0
```

## Rules that bite here

- Signed commits only (`git commit -S`); never `--no-gpg-sign`. Temp files under the repo's `tmp/`, never `/tmp`.
- Summaries name every document referenced or changed, by filename.
- The PyPI gate (`pypi` environment) belongs to the Overtoad; an agent never approves it.
- Release notes need a hand fill every time; an edit to an archived `notes/releases/` file needs its own PR with an
  `Allow-Archive-Edit: <path>` trailer.
- `detect.py` exits 1 on success; run the ceremony with `python3 -u` or its log stays empty until it ends.
- `gh pr edit` fails on a Projects (classic) deprecation; use `gh api -X PATCH`. A `BEHIND` PR is updated server-side
  (`gh api -X PUT .../pulls/<n>/update-branch`), never force-pushed.
- Never touch juniper-ml #2985, #2747 or #2929 (the Overtoad's), nor #3127 (another session's release notes).
