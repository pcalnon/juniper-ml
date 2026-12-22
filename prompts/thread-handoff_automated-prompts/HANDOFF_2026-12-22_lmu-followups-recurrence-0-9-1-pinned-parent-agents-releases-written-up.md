# LMU follow-ups: recurrence 0.9.1 is pinned in juniper-deploy, and the parent AGENTS.md writes up every release since 2026-11-15

juniper-deploy pins `juniper-recurrence:0.9.1` (juniper-deploy#298, merged 2026-12-22). The parent `Juniper/AGENTS.md`
RELEASED paragraph now writes up all ten releases since its 2026-11-15 re-probe, and its date reads 2026-12-22. Only
the Overtoad's decisions remain in this arc. **Merge approval** for this work arc was granted by the Overtoad. Cut no
release and approve no gate without the Overtoad's word.

**Written**: 2026-12-22 by Amp thread `T-01a29dd1-0b0e-73d9-8912-de0a3be6b4aa`
(<https://ampcode.com/threads/T-01a29dd1-0b0e-73d9-8912-de0a3be6b4aa>). It continued
`HANDOFF_2026-12-21_lmu-followups-juniper-ml-0-11-7-verified-post-release-docs-landed.md` ("the predecessor"), whose
remaining-work items 1, 2, 5 and 6 are now done. Every `HANDOFF_*` file named here is in
`prompts/thread-handoff_automated-prompts/`.

- **Durable copy**: the primary's `tmp/lmu-followups-20261204/s-amp-T-01a29dd1/parent-agents/AGENTS.md.before-nine-releases`
  (the parent `Juniper/AGENTS.md` before this edit).

## Status

| Item | Where | State |
|---|---|---|
| Upgrade `JuniperData` to 0.18.0+ (predecessor item 1) | `JuniperData` env | Done outside this arc: `pip show` gives 0.18.0, `pip check` is clean |
| Deploy pin for recurrence 0.9.1 (item 2) | juniper-deploy#298 (`8383e6e0`) | Merged 2026-12-22. The image runs 0.9.0's packages (lock unchanged); `verify_published_images.py --fail-on-stale` exits 0 |
| Handoff list row 1 (item 5) | juniper-ml#3058, then this handoff's PR | Points at this file |
| Write up the releases in the parenthesis (item 6) | `util/ad-hoc/2026-12-22_parent_agents_released_paragraph_writeup_and_reprobe.py` | Applied 2026-12-22; `--check` exits 0. Ten releases, not nine: the re-probe also found juniper-service-core 0.8.0 (PyPI 2026-12-21 07:25Z) |

## Remaining work (the Overtoad's decisions)

1. ml#2831, ml#2945 and rec#248. The Overtoad said on 2026-12-22 that they are no longer open, but GitHub still shows
   all three as OPEN issues (`closedAt` null, checked 2026-12-22). Close them, or say they stay open.
2. Remove the worktrees `juniper-ml--read--rec-releases--20261220-1619--923e491c` and
   `juniper-recurrence--read--rec-releases--20261220-1619--770d66e0` (clean detached read checkouts, empty `tmp/`).
3. The recurrence smokes (`scripts/test_recurrence_snapshots.sh`, `scripts/test_canopy_recurrence_smoke.sh`) the
   0.9.0 pin owes, at the next juniper-deploy bring-up. The 0.9.1 pin adds none.

## Changed

- juniper-deploy#298: `docker-compose.yml`, `CHANGELOG.md`, `README.md`, `docs/REFERENCE.md`, `docs/USER_MANUAL.md`,
  `scripts/test_recurrence_snapshots.sh`.
- juniper-ml (this handoff's PR): this file, `CHANGELOG.md`,
  `util/ad-hoc/2026-12-22_parent_agents_released_paragraph_writeup_and_reprobe.py`,
  `prompts/latest-handoff-prompts/handoff_2026-12-12_latest-handoff-prompts-list-1.md`.
- Unversioned: the parent `Juniper/AGENTS.md` (`**Last Updated**`, the RELEASED paragraph's date and parenthesis, four
  new bullets before the meta-package bullet).

## Verify the state

```bash
grep -n 'juniper-recurrence:0.9.1' ../juniper-deploy/docker-compose.yml                                    # line 598
python3 -I util/ad-hoc/2026-12-22_parent_agents_released_paragraph_writeup_and_reprobe.py --check          # exit 0
python3 -I util/ad-hoc/2026-11-07_parent_agents_released_paragraph_reprobe.py                              # nothing newer than the bullets
```

`util/ad-hoc/2026-12-21_parent_agents_released_paragraph_0_11_7.py --check` now exits 1, because `**Last Updated**`
moved past its target. That is expected.
