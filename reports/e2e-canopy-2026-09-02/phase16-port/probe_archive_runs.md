# Phase 16's lane-probe archive runs

Each round of Phase 16's review (`notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`, Phase 16,
Consensus record) ran `util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py` once to copy its lanes' own `.py` probes
out of tmpfs, then `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py --round rN` on the copies. The archiver
leaves out, by git blob id, every file equal to one in the blob listings it is given, and, with `--exclude`, every
file under a lane's extractions, reconstructions and controls, which no listing can recognise. This file records what
each run was given and what it printed, so the left-out files can be accounted for after the lanes' scratch is gone.

The blob listings were plain `git ls-tree -r <commit> --format='%(objectname) %(path)'` outputs, made in the
session's scratch directory.

## Round 1 (archived 2026-10-24, and again on 2026-10-25 to be fixed by the fixer's second version)

- **Lanes:** `a` = Lane 16P-A, `b` = Lane 16P-B, `c` = Lane 16P-C.
- **Excludes:** none; the option did not exist yet.
- **Printed:** `TOTAL archive=55 left-out-copies=2250 refused=0`.
- **Fixed:** 45 predicted alerts in 26 files (35 `open()`, 6 imports, 4 renames).

## Round 2 (archived 2026-10-25, under round 1's date prefix)

- **Lanes:** `a` = Lane 16P-R2A, `b` = Lane 16P-R2B.
- **Blob listings:** juniper-ml `1c38266a`, `2a69b817`, `3050eaec`, `486e05ba` and `f694a450`; canopy `25c5c887`,
  `4f69524b`, `afed03f0`, `bd001153`, `v0.6.0`, `v0.7.0`, `v0.8.0` and `v0.8.1`.
- **Excludes:**
  - lane `a`: `after/*`, `after_rerun/*`, `before/*`, `replay/*`, `g5cq/orig/*`, `g5cq/pyc/*`, `g5cq/runs/*`,
    `g5cq/scope486/*`, `g5cq/t3050/*`, `g5cq/t486/*`, `reloc/canopy/*`, `reloc/port/*`, `pair/orig_*`, `dm_*.py`;
  - lane `b`: `p16port/*`, `plant_root/*`, `prescreen_canary/*`, `replay_root/*`, `target_root/*`, `tree*/*`.
- **Printed:** `TOTAL archive=51 left-out-copies=31 excluded=15294 refused=0`, of 15,376 files.
- **By content** (round 3, Lane 16P-R3A): the 15,325 left out are 15,276 copies of repository files, 47
  reconstructions (`g5cq/orig/*`, their 20 pair-run copies, and `pair/orig_reloc_tally.py`) and 2 control copies
  Lane 16P-R2B's archived probes write (`plant_root/…/2026-10-10_phase12_r1_a1_deps_diff.py` and
  `prescreen_canary/canary_2026-10-04_f058_census_v2_live.py`).
- **Fixed:** 18 predicted alerts (12 `open()`, 4 imports, 2 renames).

## Round 3 (archived 2026-10-25)

- **Lanes:** `a` = Lane 16P-R3A, `b` = Lane 16P-R3B.
- **Blob listings:** round 2's, and juniper-ml `5b6fdb57`.
- **Excludes:**
  - lane `a`: `replay/*`, `want/*`, `src/*`, `t5b6f/*`, `t3050/*`, `ta0c7/*`, `t486e/*`, `gate_tree/*`, `canopy/*`,
    `blobs/*`, `reloc/relocator_486e.py`, `arch/fixer_work/*`, `pairs/*/*`, `cq/rebuilt/*`, `cq/refusal_work/*`;
  - lane `b`: `out/*`, `tree_*/*`, `replay/*`.
- **Printed:** `TOTAL archive=40 left-out-copies=0 excluded=18463 refused=0`.
- **Fixed:** 3 predicted alerts in 2 files (1 `open()`, 1 import, 1 rename).
