# LMU follow-ups: recurrence model 0.8.1, client 0.4.0 and app 0.9.1 are cut and wait at their `pypi` gates

The Overtoad asked for the three recurrence releases and the client cap (2026-12-20). All three are cut and parked at
the `pypi` gate, which is the Overtoad's to approve: **never approve a gate.** juniper-ml#3037 moves the client cap on
`main`; it ships with the next juniper-ml release, which is also the Overtoad's call. **Merge approval** for this work
arc was granted by the Overtoad.

**Written**: 2026-12-20 ~23:40Z (`date -u`) by Amp thread `T-01a2954b-667c-71ea-9b3a-ce30cfd95cd8`
(<https://ampcode.com/threads/T-01a2954b-667c-71ea-9b3a-ce30cfd95cd8>). It continued
`HANDOFF_2026-12-20_lmu-followups-residue-ml2763-landed-pr3013-only-overtoad-rows-left.md` ("the predecessor"). Every
`HANDOFF_*` file named here is in `prompts/thread-handoff_automated-prompts/`.

- **Durable copy**: the primary's `tmp/lmu-followups-20261204/s-amp-T-01a2954b/`: the manifests, the dry runs, every
  reviewed render (`notes_*.md`) and its copy at the merge commit, each published body (`release_body_*.md`), the
  ceremony and `safe_merge.py` logs, the client co-change files and the cap PR body.

## Status

| Item | PR / Release | State |
|---|---|---|
| juniper-recurrence-model 0.8.1 (PATCH: #271's `ridge="gcv"` 1-D fix) | proposal juniper-recurrence#275 (`9b4ffda1`); Release `juniper-recurrence-model-v0.8.1`; archive juniper-ml#3035 | publish run 50688486200 at the `pypi` gate |
| juniper-recurrence-client 0.4.0 (MINOR: #270's `alignment`) | proposal #276 (`0f232d53`); Release `juniper-recurrence-client-v0.4.0`; archive juniper-ml#3036 | publish run 50688899547 at the `pypi` gate |
| juniper-recurrence 0.9.1 (PATCH: #269's README, the PyPI page) | proposal #277 (`6255f456`); Release `juniper-recurrence-v0.9.1` (Latest); archive juniper-ml#3038 | publish run 50689591199 at the `pypi` gate; GHCR image `0.9.1` published (no gate) |
| juniper-ml `[recurrence]` client pin `>=0.3.0,<0.5.0` | juniper-ml#3037 | MERGED; reaches PyPI with the next juniper-ml release |

The three archive PRs (juniper-ml#3035, #3036, #3038) are MERGED, and each archived file equals its reviewed render.

In each run, Build, `Publish to TestPyPI` and `Verify the TestPyPI install` succeeded and `pending_deployments` listed
`pypi` (checked by hand: trap 6 of the ceremony-traps memory). TestPyPI serves all three versions; PyPI still serves
model 0.8.0, client 0.3.1 and app 0.9.0. **Approve by 2027-01-19; GitHub cancels a run waiting 30 days.**

## Decisions this session made (the Overtoad may change them)

- **Versions**: `detect.py` proposed `minor` for the model (the repo-wide `feat:` confound; its `[Unreleased]` held one
  Fixed entry) and `UP_TO_DATE` for the app (a README change is outside `ship_paths`).
  `util/ad-hoc/2026-12-20_recurrence_releases_manifest_override.py` set 0.8.1 and 0.9.1, after asserting detect's
  exact entries.
- **The app's model floor and image lock stay at 0.8.0.** The model entry says `LMURegressor` always passes a 2-D `y`,
  so the service never reaches the fixed path. App 0.9.1 is the README release.
- **The client's notes name the cap.** `util/ad-hoc/2026-12-20_recurrence_client_0_4_0_cut_cochanges.py` added one
  sentence to the `[0.4.0]` entry (juniper-ml 0.11.6 caps the client at `<0.4.0` under `[recurrence]` and `[all]`) and
  moved `juniper-recurrence-client/AGENTS.md`'s header, which `propose.py` does not carry, to 0.4.0.
- **The cap PR keeps the floor at 0.3.0** (`>=0.3.0,<0.5.0`): a `>=0.4.0` floor would make the extra uninstallable
  until the client's gate is approved.
- The app's notes read "Primary focus: behavioural changes", which the renderer derives from `### Changed`. It was
  left as published.

## Remaining work

1. Confirm this handoff's PR is MERGED. (Under strict up-to-date, each merge left the other open PRs BEHIND, and an
   armed auto-merge then waits forever; each was repaired with
   `gh api -X PUT repos/pcalnon/juniper-ml/pulls/N/update-branch -f expected_head_sha=<head>`, and `safe_merge.py`
   restarted on the new head.)
2. **After the Overtoad approves each gate**, verify what PyPI serves with a new dated copy of
   `util/ad-hoc/2026-12-07_verify_model_0_8_0_data_0_18_0_published.py`: the PyPI files' sha256 equal TestPyPI's, every
   archive member is blob-identical to its tag (`9b4ffda1`, `0f232d53`, `6255f456`), and a `--control` against the
   previous version fails. Use the version-specific JSON endpoint (`/pypi/<pkg>/<version>/json`).
3. **The Overtoad's calls**: a juniper-ml release that publishes #3037's pin (raising the floor to 0.4.0 then is an
   option); the juniper-deploy image pin for app 0.9.1; `JuniperData` to juniper-data 0.18.0+ (unchanged from the
   predecessor).
4. Unchanged from the predecessor: item 2 (W1.9 `recurrence_launch.model_version`, not filed), ml#2831, ml#2945,
   rec#248, and the worktree removals.
5. **Worktrees of this session** (the Overtoad's to remove; none holds a `tmp/` this session wrote):
   `Juniper/worktrees/juniper-recurrence--read--rec-releases--20261220-1619--770d66e0`,
   `juniper-ml--read--rec-releases--20261220-1619--923e491c` and
   `juniper-ml--deps--recurrence-client-cap-0-5-0--20261220-1633--923e491c`, all detached.

## Key context

- **Three proposals in one repo must land one at a time**: each edits the root `AGENTS.md` (Last Updated and the
  version table). Propose the next from a tree at the previous merge commit.
- `--target-sha` needs the eco root's sibling checkout at that commit, and the lane's push run on it complete; the
  model, client and app lanes are path-scoped and each cancels only its own superseded runs.
- **Every Release fires all three publish workflows**, so "the newest run" of a workflow is often a skipped sibling's.
  Find a package's run with `gh run list --workflow publish-recurrence-<pkg>.yml --branch <tag>`.
- Ceremony order that worked: dry-run, then `--execute --monitor-timeout 30`, then `diff -B` the Release body against
  the reviewed render, and read the tag's ref.

## Changed

- juniper-recurrence: `juniper-recurrence-model/` (`_version.py`, `CHANGELOG.md`), `juniper-recurrence-client/`
  (`_version.py`, `CHANGELOG.md`, `AGENTS.md`), `juniper-recurrence/` (`_version.py`, `CHANGELOG.md`), `AGENTS.md`
  (#275, #276, #277); three Releases and tags.
- juniper-ml: `notes/releases/RELEASE_NOTES_juniper-recurrence-model_v0.8.1.md`,
  `RELEASE_NOTES_juniper-recurrence-client_v0.4.0.md`, `RELEASE_NOTES_juniper-recurrence_v0.9.1.md` (#3035, #3036,
  #3038); `pyproject.toml`, `tests/test_pyproject_extras.py`, `AGENTS.md`, `README.md`, `docs/QUICK_START.md`,
  `docs/REFERENCE.md` (0.6.127), `CHANGELOG.md` (#3037).
- This handoff's PR: this file, `util/ad-hoc/2026-12-20_recurrence_releases_manifest_override.py` and
  `util/ad-hoc/2026-12-20_recurrence_client_0_4_0_cut_cochanges.py`.

## Verify the state

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml && git fetch -q origin
for n in 3035 3036 3037 3038; do gh pr view $n --repo pcalnon/juniper-ml --json number,state --jq '"ml#\(.number) \(.state)"'; done
for t in juniper-recurrence-model-v0.8.1 juniper-recurrence-client-v0.4.0 juniper-recurrence-v0.9.1; do gh api repos/pcalnon/juniper-recurrence/git/ref/tags/$t --jq '"'$t' "+.object.sha[0:8]'; done   # 9b4ffda1 0f232d53 6255f456
for r in 50688486200 50688899547 50689591199; do gh run view $r --repo pcalnon/juniper-recurrence --json status,conclusion --jq '"'$r' \(.status)/\(.conclusion)"'; done   # waiting/ until approved
for pv in juniper-recurrence-model/0.8.1 juniper-recurrence-client/0.4.0 juniper-recurrence/0.9.1; do echo "$pv $(curl -s -o /dev/null -w '%{http_code}' https://pypi.org/pypi/$pv/json)"; done   # 404 until each gate, then 200
```
