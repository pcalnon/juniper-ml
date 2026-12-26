# Thread handoff: rate-limiter fix released as service-core 0.8.2 and cascor 0.16.1 (at the PyPI gates)

**Date**: 2026-12-26
**From thread**: https://ampcode.com/threads/T-01a2af86-0639-71cc-aa16-77ed64b826f9
**Supersedes**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-26_cascor-worker-pool-0-16-0-released-rate-limiter-fixes-open.md`
**Plan**: `juniper-ml/notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md` (the plan, v0.11.0; unchanged here)

## Goal

Ship the `ConnectionRateLimiter` fix (a new source's bucket was stamped with a later clock reading than the `now` it
consumed at, so at `burst_size=1` the first connection from every new source was refused). Both copies are fixed on
`main` and both patch releases are cut; they wait at the Overtoad's `pypi` gates. What remains:

1. **The Overtoad approves both `pypi` gates** (an agent never does): juniper-service-core 0.8.2, publish run
   51930399556 (TestPyPI and its install check passed); juniper-cascor 0.16.1, publish run 51934413919.
2. **After each gate**: confirm the upload on PyPI's JSON API (`/pypi/<pkg>/<ver>/json`; the unversioned `/json` can lag
   behind the CDN) and that `requires_dist` equals the previous release's. Then add a bullet for each to the release
   ledger in the unversioned `Juniper/AGENTS.md`, after the juniper-cascor 0.16.0 bullet.
3. **juniper-deploy pin to `juniper-cascor:0.16.1`**, once the image is on GHCR (publish-image run 51934414036): check
   the index digest, revision `5c9d6599`, and the versions inside, then pin `docker-compose.yml` (both cascor services)
   and `k8s/helm/juniper/values.yaml` with a CHANGELOG entry, as juniper-deploy#304 did for 0.16.0.
4. **Not this arc's**: juniper-deploy still pins `juniper-cascor-worker:0.6.1` while 0.7.0 is out (another session's
   release; its notes PR juniper-ml#3127 and its Release body's template placeholders are that session's).

## State at handoff

- **Fixes**: pcalnon/juniper-cascor#828 (merge `2273ea73`, closed cascor#827) and juniper-ml#3129 (merge `f7fa9ae4`,
  closed juniper-ml#3125). Each adds a frozen-clock test that a new source gets exactly `burst` admissions, which fails
  on the unfixed code.
- **juniper-service-core 0.8.2**: bump juniper-ml#3132 (merge `d1582814`; `pyproject.toml`, `_version.py`, CHANGELOG,
  `docs/REFERENCE.md` 0.6.144). Release `juniper-service-core-v0.8.2` 2026-12-26 09:48Z at `d1582814` (not `Latest`;
  juniper-ml v0.12.0 keeps it). Notes `notes/releases/RELEASE_NOTES_juniper-service-core_v0.8.2.md` (juniper-ml#3135,
  merged), hand-filled: no published service builds service-core's limiter (cascor uses its own copy), and no consumer
  floors 0.8.2.
- **juniper-cascor 0.16.1**: bump pcalnon/juniper-cascor#830 (merge `5c9d6599`; also bumps `AGENTS.md`'s
  `**Last Updated**`, which cascor's CI requires on any AGENTS.md edit). Release `v0.16.1` 2026-12-26 10:25Z at
  `5c9d6599`. Notes `notes/releases/RELEASE_NOTES_juniper-cascor_v0.16.1.md` (juniper-ml#3137, auto-merge on),
  hand-filled; the tag also carries #829 (`scripts/juniper-cascor.service` CPUQuota). Release body matches.
- **Pattern seen twice**: `main`'s push run of cascor's `ci.yml` is cancelled by a `repository_dispatch` run on the same
  commit, and the ceremony then waits for the second run. juniper-ml PRs fall `BEHIND` repeatedly while other sessions
  merge; update them server-side each time (never `--admin`).
- **Worktrees from this arc** (check each `tmp/` against the retention rule in `Juniper/AGENTS.md` before removing):
  `juniper-ml--release--juniper-service-core-v0.8.2--20261226-0307--75b75e2c`,
  `juniper-ml--release--juniper-service-core-0.8.2-cut--20261226-0327--d1582814` (manifest, ceremony log),
  `juniper-ml--release-notes--juniper-service-core-v0.8.2--20261226-0350--986e3ff8`,
  `juniper-cascor--release--juniper-cascor-v0.16.1--20261226-0308--2273ea73`,
  `juniper-ml--release--juniper-cascor-0.16.1--20261226-0355--d1582814` (ecosystem root, manifest, ceremony log),
  `juniper-ml--release-notes--juniper-cascor-v0.16.1--20261226-0426--c73ff4cc`, and this handoff's
  `juniper-ml--docs--rate-limiter-releases-handoff--20261226-0427--f367d725`; plus the earlier handoffs' lists.

## Verification to run first

```bash
for p in juniper-service-core/0.8.2 juniper-cascor/0.16.1; do curl -s -o /dev/null -w "$p %{http_code}\n" https://pypi.org/pypi/$p/json; done   # 200 once each gate is approved
gh run view 51930399556 -R pcalnon/juniper-ml --json status,conclusion
gh run view 51934413919 -R pcalnon/juniper-cascor --json status,conclusion
docker buildx imagetools inspect ghcr.io/pcalnon/juniper-cascor:0.16.1 | head -3
gh pr view 3137 -R pcalnon/juniper-ml --json state
```

## Rules that bite here

- Signed commits only (`git commit -S`); never `--no-gpg-sign`. Temp files under the repo's `tmp/`, never `/tmp`.
- Summaries name every document referenced or changed, by filename.
- The PyPI gate (`pypi` environment) belongs to the Overtoad.
- An edit to an archived `notes/releases/` file needs its own PR with an `Allow-Archive-Edit: <path>` trailer.
- `gh pr edit` fails on a Projects (classic) deprecation; use `gh api -X PATCH`. A `BEHIND` PR is updated server-side
  (`gh api -X PUT .../pulls/<n>/update-branch`), never force-pushed.
- Never touch juniper-ml #2985, #2747 or #2929 (the Overtoad's), nor #3127 (another session's release notes).
