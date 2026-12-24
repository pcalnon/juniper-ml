# LMU follow-ups closeout: both recurrence smokes pass against the published images, so the arc is complete

The last item that `HANDOFF_2026-12-22_lmu-followups-closeout-three-issues-stay-open-worktrees-removed.md` ("the
predecessor") left open is done. `scripts/test_recurrence_snapshots.sh` and `scripts/test_canopy_recurrence_smoke.sh`
both passed on 2026-12-23 against the images GHCR serves for juniper-deploy's pins. **This work arc is complete.**
Nothing was released and no gate was approved.

**Written**: 2026-12-23 (local) by Amp thread `T-01a2a2cb-909c-73de-9655-2f36747751e1`
(<https://ampcode.com/threads/T-01a2a2cb-909c-73de-9655-2f36747751e1>). Every `HANDOFF_*` file named here is in
`prompts/thread-handoff_automated-prompts/`.

## The smokes did not need an operator bring-up

The predecessor scheduled them for "the next juniper-deploy bring-up". Neither needs one: each brings up its own compose
project (`juniper-recurrence-snapshot-smoke`, `juniper-canopy-recurrence-smoke`), uses throwaway keys and scratch
snapshot roots, and tears itself down with `down -v`. No Juniper container was running beforehand, and none was left
afterwards. Both first ran from a clean juniper-deploy checkout at `8383e6e0`, which had not been fetched: it predated
juniper-deploy#299 (merged 01:46Z), which moved the cascor pin to `0.15.0`. Only the cascor pin differs, and only the
canopy smoke starts cascor, so it was rerun from `origin/main` at `44d3130` against cascor 0.15.0 and passed again.

| Smoke | Result | Images under test |
|---|---|---|
| `test_recurrence_snapshots.sh` (W1.12) | 8/8 steps pass: train, save to the host side of the mount, survive restart and `--force-recreate`, no restore on boot, explicit restore | `juniper-recurrence:0.9.1` = `sha256:bfc9d5d1…` (labels `0.9.1`, revision `6255f456`), `juniper-data:0.18.0`, both pulled from GHCR |
| `test_canopy_recurrence_smoke.sh --published` (W1.11), both runs | 5/5 steps pass; pytest 3/3: canopy Start answers 200 with a regression metrics block, juniper-data minted the staged request, `equities_seq` labeled `regression` | GHCR digests for `juniper-recurrence:0.9.1` (`bfc9d5d1…`), `juniper-data:0.18.0` (`332d76a1…`, revision `5d842200`), `juniper-canopy:0.10.0` (`d9a966ff…`), `juniper-cascor:0.14.0` (`6b3e64bd…`) in the first run, `juniper-cascor:0.15.0` (`d66c4874…`, revision `8a449e35`) in the rerun |

The 0.9.0 pin owed these smokes. The 0.9.1 image runs the same packages as 0.9.0's (its lock still pins model 0.8.0),
so a pass against 0.9.1 covers both pins. The full logs are in juniper-ml's primary checkout at
`tmp/rec-smokes-20261223/snapshots.log`, `tmp/rec-smokes-20261223/canopy.log` (cascor 0.14.0) and
`tmp/rec-smokes-20261223/canopy-cascor-0.15.0.log` (the rerun).

## What stays open, outside this arc

- **ml#2831, ml#2945 and rec#248 stay open** (the Overtoad, 2026-12-22). ml#2831 and rec#248 belong to the LMU
  reevaluation's scheduling and ml#2945 to the plans of record; the predecessor says why each is still real work.
- **juniper-cascor 0.15.0 reached PyPI on 2026-12-23 at 01:31Z**, and juniper-deploy pins its image since
  juniper-deploy#299. The parent `Juniper/AGENTS.md` writes it up since 2026-12-23 (unversioned; the Overtoad asked for
  it in this thread). Its `juniper-service-core>=0.8.0` floor cannot share an environment with canopy 0.10.0, so a
  fresh `juniper-ml[servers]` or `[all]` still resolves cascor 0.14.0.

## Remaining work

None.

## Changed

- juniper-ml (this handoff's PR): this file, and row 1 of
  `prompts/latest-handoff-prompts/handoff_2026-12-12_latest-handoff-prompts-list-1.md` (marked complete).
- A follow-up PR corrected the cascor-pin account above; the parent `Juniper/AGENTS.md` (unversioned) gained the
  juniper-cascor 0.15.0 bullet.
- No GitHub issue changed state, and juniper-deploy is unchanged.

## Verify the state

```bash
for i in "juniper-ml 2831" "juniper-ml 2945" "juniper-recurrence 248"; do set -- $i; gh issue view $2 -R pcalnon/$1 --json number,state --jq '"\(.number) \(.state)"'; done   # all OPEN
tail -1 tmp/rec-smokes-20261223/snapshots.log   # All recurrence snapshot-persistence checks passed.
tail -1 tmp/rec-smokes-20261223/canopy.log      # The canopy -> recurrence -> juniper-data smoke passed.
tail -1 tmp/rec-smokes-20261223/canopy-cascor-0.15.0.log   # The canopy -> recurrence -> juniper-data smoke passed.
docker ps -a --format '{{.Names}}' | grep -c smoke                                                       # 0
```
