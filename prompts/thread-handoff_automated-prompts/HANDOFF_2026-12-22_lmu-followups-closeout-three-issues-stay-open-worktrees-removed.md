# LMU follow-ups closeout: the three issues stay open, the read worktrees are gone, only the recurrence smokes remain

The Overtoad settled both decisions that
`HANDOFF_2026-12-22_lmu-followups-recurrence-0-9-1-pinned-parent-agents-releases-written-up.md` ("the predecessor")
left open. ml#2831, ml#2945 and rec#248 stay open, because they are real work. The two read worktrees are removed. The
only item left in this arc is the two recurrence smokes, and they can run only at the next juniper-deploy bring-up.
**Merge approval** for this work arc was granted by the Overtoad. Cut no release and approve no gate without the
Overtoad's word.

**Written**: 2026-12-22 (local) by Amp thread `T-01a29fbb-2b29-7547-bb98-8bd2bd69862b`
(<https://ampcode.com/threads/T-01a29fbb-2b29-7547-bb98-8bd2bd69862b>). It continued the predecessor, whose
remaining-work items 1 and 2 are now settled. Every `HANDOFF_*` file named here is in
`prompts/thread-handoff_automated-prompts/`.

## Status

| Item | Where | State |
|---|---|---|
| ml#2831, ml#2945, rec#248 (predecessor item 1) | GitHub issues | **Stay open** (Overtoad, 2026-12-22: "they're real work, I misspoke"). Each still describes undone work; see below |
| Remove the two read worktrees (item 2) | `worktrees/` | Done 2026-12-22: `juniper-ml--read--rec-releases--20261220-1619--923e491c` and `juniper-recurrence--read--rec-releases--20261220-1619--770d66e0` removed (both clean, `tmp/` empty, only caches and `egg-info` ignored); `git worktree prune` run in both repos |
| Recurrence smokes for the 0.9.0 pin (item 3) | juniper-deploy | **Owed** at the next juniper-deploy bring-up; the 0.9.1 pin adds none |

Why each issue is still open, as checked on 2026-12-22:

- **rec#248** (the variable-step memory loses accuracy as `d` grows): `main`'s
  `juniper-recurrence-model/juniper_recurrence_model/units/lmu_varstep.py` still builds every step from
  `np.linalg.eig(A)` (line 140), and no merged pull request changes that route.
- **ml#2831** (the study harness's `ProtoLMU` collides with model 0.8.0's `alignment`):
  `util/ad-hoc/2026-12-01_lmu_equities_harness.py` line 465 still assigns `self.alignment`, which raises
  `AttributeError` against model 0.8.0's read-only property. The issue also holds R2C-5 (the fast path fits without
  R1's constant-column mask).
- **ml#2945** (the arc's releases and the Overtoad's rulings of 2026-12-04 to 12-11 are missing from the plans of
  record): neither `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md` nor
  `notes/JUNIPER_2026-11-12_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN-V2.md` mentions model 0.8.0, juniper-ml
  0.11.6 or 0.11.7, or #2945.

None of the three belongs to this arc: ml#2831 and rec#248 belong to the LMU reevaluation's scheduling, and ml#2945 to
the plans of record.

## Remaining work

1. At the next juniper-deploy bring-up, run `scripts/test_recurrence_snapshots.sh` and
   `scripts/test_canopy_recurrence_smoke.sh` (the 0.9.0 pin owes them). When both pass, this arc is complete.

## Changed

- juniper-ml (this handoff's PR): this file, and row 1 of
  `prompts/latest-handoff-prompts/handoff_2026-12-12_latest-handoff-prompts-list-1.md`.
- No GitHub issue changed state.

## Verify the state

```bash
for i in "juniper-ml 2831" "juniper-ml 2945" "juniper-recurrence 248"; do set -- $i; gh issue view $2 -R pcalnon/$1 --json number,state --jq '"\(.number) \(.state)"'; done   # all OPEN
ls ../worktrees | grep -c rec-releases                                                                   # 0
grep -n 'juniper-recurrence:0.9.1' ../juniper-deploy/docker-compose.yml                                  # line 598
python3 -I util/ad-hoc/2026-11-07_parent_agents_released_paragraph_reprobe.py                            # nothing newer than the parent AGENTS.md bullets
```
