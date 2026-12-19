# Phase 16's lane-probe archive runs

Each round of Phase 16's review (`notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`, Phase 16,
Consensus record) ran `util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py` once (round 1 twice) to copy its lanes'
own `.py` probes out of the lanes' scratch (tmpfs to round 7), then `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py --round rN` on the copies.
The archiver leaves out, by git blob id, every file equal to one in the blob listings it is given, and, with
`--exclude`, every file under the lane paths it names: reconstructions and controls, which no listing can recognise,
and extraction trees, most of whose files the listings would also have recognised (15,243 of round 2's 15,294
excluded, 18,365 of round 3's 18,463; round 4, Lane 16P-R4A). This file records what each run was given and what it
printed, so the left-out files can be accounted for after the lanes' scratch is gone.

The blob listings were plain `git ls-tree -r <commit> --format='%(objectname) %(path)'` outputs, made in the
session's scratch directory, and from round 8 in the worktree's gitignored `tmp/`.

## Round 1 (archived 2026-10-24, and again on 2026-10-25 to be fixed by the fixer's second version)

- **Lanes:** `a` = Lane 16P-A, `b` = Lane 16P-B, `c` = Lane 16P-C.
- **Blob listings:** not recorded at the time. Round 2's set, with or without juniper-ml `486e05ba`, reproduces the
  printed counts; without canopy `v0.6.0` to `v0.8.1` the run prints 63 / 2,242 (round 4, Lane 16P-R4A).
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
- **Printed:** `TOTAL archive=40 left-out-copies=0 excluded=18463 refused=0`, of 18,503 files.
- **By content** (round 4, Lane 16P-R4A): of the 18,463 excluded, 18,365 are copies the listings recognise, and 98 the
  lane generated (89 under `cq/`, 9 under `pairs/`). The globs left the blob check nothing to catch.
- **Fixed:** 3 predicted alerts in 2 files (1 `open()`, 1 import, 1 rename).

## Round 4 (archived 2026-10-25)

- **Lanes:** `a` = Lane 16P-R4A, `b` = Lane 16P-R4B.
- **Blob listings:** round 3's, and juniper-ml `45f3281f`.
- **Excludes:**
  - lane `a`: `objs/*`, `trees/*`, `replay/*`, `evidence/*`, `extract_dash/*`, `blobs/*`, `work/*`, `outputs/*`,
    `tmp/*`;
  - lane `b`: `freeze/*`, `fixer/*`, `mdl/*`, `sc/*`, `r3probes/*`, `replay/*`, `sim/*`, `canary/*`.
- **Printed:** `TOTAL archive=46 left-out-copies=0 excluded=11068 refused=0`, of 11,114 files, as its dry run had.
- **By content:** of the 11,068 excluded, 10,963 are copies the listings recognise, and 105 the lanes generated: 84
  under lane `a`'s `work/` (the fixer's test forms, a planted G5 literal and a prescreen canary), 20 under its `tmp/`
  (the fixer's staged copies of those test forms, from the check it runs before writing; `--self-test` writes no
  file: round 5, Lane 16P-R5A), and lane `b`'s canary.
- **Fixed:** 2 predicted alerts in 2 files (0 `open()`, 1 import, 1 rename).
- **Edited by hand:** `2026-10-25_phase16_r4_b_p10_precommit_generic.py`, which the `detect-private-key` hook refused:
  it re-implements that hook and held its ten marker strings whole. Each is split by `+`, so the file holds none whole,
  and its header says so; the list's values are unchanged, and no other line differs from the lane's source.

## Round 5 (archived 2026-10-25)

- **Lanes:** `a` = Lane 16P-R5A, `b` = Lane 16P-R5B.
- **Blob listings:** round 4's, and juniper-ml `11966d19`.
- **Excludes:**
  - lane `a`: `after/*`, `replay/*`, `pass_r4.py`, `t1196/*`, `fixrun/*`, `out/*`, `mylistings/*`, `triage/*`;
  - lane `b`: `ext/*`, `ext45/*`, `replay/*`, `sim/*`.
- **Printed:** `TOTAL archive=21 left-out-copies=0 excluded=2249 refused=0`, of 2,270 files, as its dry run had.
- **By content:** of the 2,249 excluded, 2,247 are copies the listings recognise, and 2 are lane `a`'s extractions of
  canopy's `dashboard_manager.py` at commits no listing covers (`v0.5.0`, `fbf01dff`).
- **Fixed:** none; the prescreen predicted no alert.

## Round 6 (archived 2026-10-26)

- **Lanes:** `a` = Lane 16P-R6A, `b` = Lane 16P-R6B.
- **Blob listings:** round 5's, and juniper-ml `78e5fd8f`, regenerated in the round-6 session's scratchpad; the
  sixteen round 5 also used are byte-identical to its copies.
- **Excludes:**
  - lane `a`: `replay/*`, `after/*`, `before/*`, `ext/*`, `mylistings/*`, `triage/*`, `pass_r5.py`, `archiver.py`,
    `fixer_78e5fd8f.py`, `reachability_tool.py`;
  - lane `b`: `ext/*`, `out/*`, `sim/*`, `r5probes/*`.
- **Printed:** `TOTAL archive=25 left-out-copies=0 excluded=2235 refused=0`, of 2,260 files, as its dry run had.
- **By content:** all 2,235 excluded are copies the listings recognise.
- **Fixed:** 2 predicted alerts in 2 files (0 `open()`, 1 import, 1 rename).
- **Markers:** no probe holds a whole `detect-private-key` marker.

## Round 7 (archived 2026-10-26)

- **Lanes:** `a` = Lane 16P-R7A, `b` = Lane 16P-R7B.
- **Blob listings:** round 6's, and juniper-ml `9c285e55`.
- **Excludes:**
  - lane `a`: `replay/*`, `before/*`, `after/*`, `ext/*`, `frozen_probes/*`, `rebuild_prefix/*`, `triage/*`,
    `pass_r6.py`;
  - lane `b`: `out/*`, `mdlint/*`, `gl/*`.
- **Printed:** `TOTAL archive=20 left-out-copies=0 excluded=256 refused=0`, of 276 files, as its dry run had.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 256 excluded, 254 are
  copies the listings recognise, and 2 are lane `a`'s reconstructions (`rebuild_prefix/`) of round 6's two
  fixer-edited probes as they were before the fixer.
- **Fixed:** 9 predicted alerts in 6 files (8 `open()`, 1 import, 0 rename).
- **Markers:** no probe holds a whole `detect-private-key` marker; `2026-10-26_phase16_r7_a_p08_markers.py` builds each
  from parts.

## Round 8 (archived 2026-10-26)

- **Lanes:** `a` = Lane 16P-R8A, `b` = Lane 16P-R8B.
- **Scratch:** from this round the lanes' scratch is the worktree's gitignored `tmp/phase16-round8/`, not a session
  scratchpad under `/tmp` (the owner's directive, 2026-10-26). The archiver's header says "scratch path" where it
  said "tmpfs scratch path"; rounds 1 to 7's headers are unchanged (Lane 16P-R8A's MINOR 1).
- **Blob listings:** round 7's, and juniper-ml `33d3605e`.
- **Excludes:**
  - lane `a`: `replay/*`, `after/*`, `before/*`, `ext_f694/*`, `ext_33d/*`, `frozen_probes/*`, `frozen_r7/*`,
    `rebuild_stage/*`, `triage/*`, `pass_r7.py`, and `p04_turing_named_msgs.py` (the lane's own request: re-run, it
    prints transcript entries the brief did not allow, one holding an email address; `p04b_…` replaced it);
  - lane `b`: `control_gctest/*`, `ext33/*`, `ext9c/*`, `ext_tar/*`, `replay/*`, `gl/*`, and its copied tools
    `codeql_prescreen.py`, `e2e_finding_triage.py`, `list_runs.py`, `push_tool.py`, `safe_merge.py`,
    `soak_run_probe.py` and `wait_for_checks.py`.
- **Printed:** `TOTAL archive=28 left-out-copies=0 excluded=291 refused=0`, of 319 files, as its dry run had.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 291 excluded, 284 are
  copies the listings recognise, 6 are lane `a`'s reconstructions (`rebuild_stage/`) of round 7's six fixer-edited
  probes as they were before the fixer, and 1 is lane `a`'s `p04`.
- **Not archived:** lane `b`'s bash control, `p01_worktree_remove_gc_control.bash` (the archiver takes `.py` only); its
  result is in the lane's report.
- **Fixed:** 1 predicted alert in 1 file (0 `open()`, 0 import, 1 rename).
- **Rewritten for G5:** six of lane `b`'s probes (`p02`, `p03`, `p04`, `p05`, `p06`, `p09`), which failed gate G5,
  five for their scratch path, now under the home directory, and `p03` for the turing transcript's path (`p06` also
  for pre-commit's gitleaks binary): 7 assignments, by `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`;
  each carries the marker line, and `--reverse` restores it as archived (recorded in round 9; corrected in round 10).
- **Markers:** no probe holds a whole `detect-private-key` marker.

## Round 9 (archived 2026-10-26)

- **Lanes:** `a` = Lane 16P-R9A, `b` = Lane 16P-R9B.
- **Blob listings:** round 8's, and juniper-ml `76d5f2c7`.
- **Excludes:**
  - lane `a`: `replay/*`, `frozen/*`, `before33/*`, `frozen_probes/*`, `tools/*`, `arch33/*`, `arch76/*`, `ext76/*`,
    `extf694/*`, `ext_tar/*`, `mylistings/*`, `rebuild_stage_r8/*`, `triage/*`, `pass_r8.py`;
  - lane `b`: `ext76/*`, `ext76_all/*`, `ext_f694/*`, `replay/*`, `dl_pr2360/*` (juniper-ml#2360's checker, baseline
    and test, downloaded and not run), `pass_r8.py`, `archiver_76d.py`.
- **Printed:** `TOTAL archive=21 left-out-copies=0 excluded=2203 refused=0`, of 2,224 files, as its dry run had.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 2,203 excluded, 2,202
  are copies the listings recognise, and 1 is lane `a`'s reconstruction of round 8's fixer-edited `p08` as it was
  before the fixer (`rebuild_stage_r8/`).
- **Fixed:** 2 predicted alerts in 2 files (0 `open()`, 0 import, 2 rename).
- **Rewritten for G5:** seven of lane `b`'s probes carried a home-directory literal, five their scratch path, `p01`
  this worktree's root and `p04` the parent `Juniper/AGENTS.md`: six (`p01`, `p02`, `p05`, `p06`, `p07`, `p08`) by
  `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`, 6 assignments, each with its marker line; and `p04`,
  whose literal is in a chained call the tool refuses, by hand, with a marker line that gives the archived text
  (corrected in round 10).
- **Markers:** no probe holds a whole `detect-private-key` marker.

## Round 10 (archived 2026-10-26)

- **Lanes:** `a` = Lane 16P-R10A, `b` = Lane 16P-R10B.
- **Blob listings:** round 9's, and juniper-ml `0f552d03`.
- **Excludes:**
  - lane `a`: `replay/*`, `frozen0f/*`, `src_f694/*`, `tree76/*`, `tree0f/*`, `arch0f/*`, `arch_all/*`, `full0f/*`,
    `dl_pr2360/*` (juniper-ml#2360's files, downloaded), `archiver_0f.py`, `fixer_0f.py`, `g5check_0f.py`, `pass8.py`,
    `pass9.py`, `precommit_helper_0f.py`, `prescreen_0f.py`, `rewrite_0f.py`, `triage_0f.py`;
  - lane `b`: `f/*`, `dl_pr2360/*`, `replay/*`, `want/*`, `sockt/*`, `replay_pass_r9.py`, `cascor_constants_main.py`,
    `cascor_constants_model_main.py`, `data_settings_main.py` (the last three downloaded from cascor's and
    juniper-data's `main`).
- **Printed:** `TOTAL archive=21 left-out-copies=0 excluded=8658 refused=0`, of 8,679 files, as its dry run had.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 8,658 excluded, 8,651
  are copies the listings recognise, and 7 are downloads no listing holds: lane `a`'s four juniper-ml#2360 files
  (`dl_pr2360/`) and lane `b`'s three from cascor's and juniper-data's `main`.
- **Names:** lane `b`'s probes sit under its `probes/`, so they are archived as `2026-10-26_phase16_r10_b_probes_*.py`.
- **Fixed:** 11 predicted alerts in 8 files (10 `open()`, 0 import, 1 rename). The twelfth, an `except` that only
  passes (`empty-except`) in lane `b`'s `p09`, has no rule in the fixer, which refused the batch: its `pass` gained a
  comment by hand, with a header line that says so, and the fixer then ran on the rest.
- **G5:** no probe holds a home-directory literal (0 lines in 21 files).
- **Markers:** no probe holds a whole `detect-private-key` marker.

## Round 11 (archived 2026-10-26)

- **Lanes:** `a` = Lane 16P-R11A, `b` = Lane 16P-R11B.
- **Blob listings:** round 10's, and juniper-ml `6a098df8`.
- **Excludes:**
  - lane `a`: `replay/*`, `want/*`, `mut/*`, `mutA/*`, `mutB/*`, `mutC/*`, `tars/*`, `full6a/*`, `arch_p16/*`,
    `rebuild_r10/*`, `tools/*`, `dl2360/*`, and its copies `pass_r10.py`, `triage_6a.py`, `precommit_helper_6a.py`,
    `check_doc_links_6a.py`, `doc_tools_cli_6a.py`, `restart_leg_preserving_env_6a.py`, `g5_rewrite_6a.py`,
    `archiver_6a.py`, `fixer_6a.py`, `prescreen_6a.py`;
  - lane `b`: `f/*`, `dl2360/*`.
- **Printed:** `TOTAL archive=21 left-out-copies=0 excluded=3164 refused=0`, of 3,185 files, as its dry run had.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 3,164 excluded, 3,155
  are copies the listings recognise, and 9 are lane `a`'s reconstructions (`rebuild_r10/`) of round 10's nine edited
  probes as they were before their edits.
- **Fixed:** no predicted alert.
- **Rewritten for G5:** two of lane `a`'s probes: `p06`, whose scratch base is a home-directory path, by
  `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py` (1 assignment, with its marker line, and its
  `from pathlib import Path`, which it placed inside the probe's `CHILD` string after that string's own import, so the
  probe as archived raised `NameError` at its `:22`; round 12 moved that line to module level by hand, after `:20`,
  and `--reverse` still restores the archived text: Lane 16P-R12A's MAJOR 1); and `p13`, whose
  literal is a `TMPDIR` value in a dict the tool refuses, by hand, with a marker line that gives the archived text.
- **Markers:** no probe holds a whole `detect-private-key` marker.
- **Round 10's orchestrator scripts**, archived in round 11 (Lane 16P-R11B's MINOR 1) by the same wrapper, as round
  10's lane `o`, with its outputs kept in round 11's scratch (`r10_archive_{dryrun,run}.txt`): `gtmp_exposure.py`,
  `gtmp_whole_scope_vs_baseline.py` and `af_unix_bound.py` from `tmp/phase16-round10/orch/`, excluding `dl2360/*`
  (#2360's files, downloaded), as `util/ad-hoc/2026-10-26_phase16_r10_o_*.py`. It printed `TOTAL archive=3
  left-out-copies=0 excluded=2 refused=0`. Their two unused imports are fixed, one by the fixer and one, in
  `af_unix_bound.py`, by hand (a form the fixer refuses), with a header line that also notes that its docstring's "76
  characters" should read 80.

## Round 12 (archived 2026-10-27)

- **Lanes:** `a` = Lane 16P-R12A, `b` = Lane 16P-R12B.
- **Blob listings:** round 11's, and juniper-ml `4dcd0cd7`.
- **Excludes:**
  - lane `a`: `replay/*`, `want/*`, `orig6a/*`, `src/*`, `tars/*`, `full6a/*`, `full4d/*`, `arch_all/*`, `tools/*`,
    `dl2360/*`, `canary/*` (a deliberate prescreen control), `fix/*`, its copy `pass_r11.py`, and its root `*.txt` and
    `*.md`;
  - lane `b`: `freeze/*`, `canopy/*`, `gh/*`, and its root `*.txt`.
- **Printed:** `TOTAL archive=27 left-out-copies=0 excluded=5991 refused=0`, as its dry run had.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 5,991 excluded, 5,990
  are copies the listings recognise, and 1 is lane `a`'s canary, `canary/canary_prescreen.py`, written to trip the
  prescreen on purpose.
- **Fixed:** no predicted alert.
- **G5:** no probe holds a home-directory literal (0 lines in 30 files, the orchestrator's three below included).
- **G-TMP:** 4 lines in 3 of the 30 files, by #2360's checker at its head `96c54b9f`: lane `b`'s `p06` (`:6`, its
  docstring, and `:19`, its regex text) and the orchestrator's `open_siblings.py` and `watch_siblings.py` (`:4`, each
  one's docstring).
- **Markers:** no probe holds a whole `detect-private-key` marker, and the email and secret scan finds nothing in
  the 30.
- **The orchestrator's own scripts:** three of its four `.py` scripts in `tmp/phase16-round12/`,
  `open_siblings.py`, `pytest92_exposure.py` and `watch_siblings.py`, archived by the same wrapper as round 12's
  lane `o`, as `util/ad-hoc/2026-10-27_phase16_r12_o_*.py`, with the archiver's outputs in a directory of their
  own, `tmp/phase16-round12/o/` (its `blobs` a link to round 12's; corrected in round 17, Lane 16P-R17B), so that
  the lanes' `r12_archive_{dryrun,run}.txt` stand; its outputs are `o/r12_archive_{dryrun,run}.txt`. It printed
  `TOTAL archive=3 left-out-copies=0 excluded=6032 refused=0`, leaving out the lanes' directories, `dup_fix/*` and
  `worker_fix/*` (the sources of juniper-ml#2376 and juniper-cascor-worker#219, both merged), `slacker1_head/*`
  (slacker#1's head, extracted to re-run its tests), `o/*`, `orch/*`, `blobs/*` and `memory_index_update.py`. That
  fourth script is not archived: it edits the auto-memory index outside the repository, measures nothing, and no
  record rests on it. A first run, under a label that held the temp directory's path, gave each of the three a
  G-TMP line in its header; the three were deleted and archived again under the label they carry.
- **Not archived:** `tmp/phase16-round11/make_r12_common_brief.py` (Lane 16P-R12B's NIT 8): it wrote round 12's
  common brief, which lands itself and was edited by hand at launch, so no record rests on the script. Nor is
  `tmp/phase16-round12/orch/memory_update_r12.py`, which, like `memory_index_update.py`, edits the auto-memory outside
  the repository and measures nothing (recorded in round 13, Lane 16P-R13A).
- **Round 11's `p06`**, fixed by hand in round 12 (Lane 16P-R12A's MAJOR 1): its `from pathlib import Path`, which
  the G5 tool had put inside its `CHILD` string (`:44`), now stands after `import sys` (`:21`), and `--reverse` still
  gives the archived text. The tool now finds its insertion point with `ast`, and all 83 files carrying its marker
  rebuild exactly (`rewrite(reverse(f)) == f`, by `tmp/phase16-round12/orch/g5_ast_rebuild_check.py`, archived in
  round 13 as `util/ad-hoc/2026-10-28_phase16_r12_o_g5_ast_rebuild_check.py`: Lane 16P-R13A's MINOR 6).

## Round 13 (archived 2026-10-28)

- **Lanes:** `a` = Lane 16P-R13A, `b` = Lane 16P-R13B.
- **Blob listings:** round 12's, and juniper-ml `cc2bd0ba`.
- **Excludes:**
  - lane `a`: `arch30/*`, `arch_p12/*`, `arch_r1_11/*`, `canary/*` (a deliberate prescreen control), `full4d/*`,
    `fullcc2/*`, `p16tools/*`, `tools/*`, `replay/*`, `want/*`, and its copies `canopy_main_*.py`,
    `canopy_security_*.py`, `p06_4d.py`, `p06_cc2.py` and `pass_r12.py`;
  - lane `b`: `canopy/*`, `tools/*`, `freeze/*`, `gh/*`, `mt/*`, and its copy `r12_pass.py`.
- **Printed:** `TOTAL archive=29 left-out-copies=0 excluded=6287 refused=0`, as its dry run had.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 6,287 excluded, 6,283
  are copies the listings recognise, and 4 are not: lane `a`'s canary, `canary/canary_prescreen.py`, and three exact
  copies, by blob id, of files no listing covers: #2360's checker at `96c54b9f` (lane `a`'s `tools/gtmp_96c5.py` and
  lane `b`'s `tools/tmp_path_literal_check_96c54b9f.py`) and canopy's `src/frontend/dashboard_manager.py` at
  `3f0fb949` (lane `b`'s `canopy/dm_3f0f.py`).
- **Fixed:** 4 predicted alerts in 3 files: lane `b`'s `p02` (an unused local, `typ` renamed `_typ`), and the
  orchestrator's `line_map.py` (2) and `main_commits_vs_2360.py` (1), each an `open()` outside a `with`; the
  prescreen is then silent on all 33 new files.
- **G5:** no probe holds a home-directory literal (0 lines in the 33 files and the G5 tool).
- **G-TMP:** 0 lines in the 33 files and the G5 tool, by #2360's checker at its head `96c54b9f`, with that head's
  baseline.
- **Markers:** no probe holds a whole `detect-private-key` marker, and the email and secret scan finds nothing in
  the 33.
- **The orchestrator's own scripts:** its three `.py` scripts in `tmp/phase16-round13/orch/`,
  `g5_shapes_probe.py`, `line_map.py` and `main_commits_vs_2360.py`, archived by the same wrapper as round 13's
  lane `o`, as `util/ad-hoc/2026-10-28_phase16_r13_o_*.py`, with the archiver's outputs in a directory of their
  own, `tmp/phase16-round13/o/` (its `blobs` a link to round 13's; corrected in round 17, Lane 16P-R17B):
  `TOTAL archive=3 left-out-copies=0 excluded=1 refused=0`, leaving out `canopy_dm_3f0fb949.py`, canopy's
  `dashboard_manager.py` at `3f0fb949`. Round 12's `g5_ast_rebuild_check.py`, in `tmp/phase16-round12/orch/`,
  is archived as round 12's lane `o`, with the archiver's outputs in `tmp/phase16-round13/o12/` (corrected in
  round 18, Lane 16P-R18A): `TOTAL archive=1 left-out-copies=0 excluded=2 refused=0`, leaving out the checker
  copy and `memory_update_r12.py`.
- **The G5 tool**, changed in round 13 (Lane 16P-R13A's MINOR 7): it refuses a needle line inside a multi-line
  string, `Path` imported only under another name, and, where it adds the import, a module-level use of `Path` before
  the module's last top-level import, each of which had compiled and round-tripped but raised `NameError` when run
  (`g5_shapes_probe.py`); its self-test passes 17 of 17, and all 83 files carrying its marker still rebuild exactly,
  by round 12's check. Where a module imports `Path` itself, a use before that import still passed until round 14
  (Lane 16P-R14A's MINOR 2).

## Round 14 (archived 2026-10-28)

- **Lanes:** `a` = Lane 16P-R14A, `b` = Lane 16P-R14B.
- **Blob listings:** round 13's, and juniper-ml `c5bb0300`.
- **Excludes:**
  - lane `a`: `ext/*`, `fixtest/*` (a deliberate control: its tested fix of the G5 tool), `gitobj/*`, `gtmpcheck/*`,
    `p15_mags_66s/*`, `rebuild/*`, `replay/*`, and its copy `pass_r13.py`;
  - lane `b`: `__pycache__/*`, `c5/*`, `canopy/*`, `freeze/*`, `mt/*` and `tools/*`.
- **Printed:** `TOTAL archive=28 left-out-copies=0 excluded=9497 refused=0`, as its dry run had.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 9,497 excluded, 9,318
  are copies the listings recognise, and 179 are not. By blob id
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py`), 151 of those are exact copies of files at
  `c77b7be5` and 6 of files at #2360's head `96c54b9f` (lane `a`'s `ext/`, lane `b`'s `tools/`), 21 are copies of
  lane `a`'s own probes (`gtmpcheck/`), and one is no copy: lane `a`'s `fixtest/g5_tool_fixed.py`, the control.
- **Fixed:** 4 predicted alerts in 3 files, each an unused local renamed: lane `a`'s `p12` (`n`), and lane `b`'s
  `p01` (`out_m`, `rc_m`) and `p04` (`typ`); the prescreen is then silent on all 28.
- **G5:** no probe holds a home-directory literal (0 lines in the 28 files and the G5 tool).
- **G-TMP:** 6 lines in 2 of the 28 files, by #2360's checker at its head `96c54b9f` with that head's baseline, run
  with `--root` set to this worktree (the copy's default root is its own file's grandparent, under which it reads no
  file and reports "0 files"): lane `a`'s `p10` (`:5`, `:34`, `:44`) and lane `b`'s `p05` (`:5`, `:8`, `:54`),
  search strings and docstrings that name the E2E run directory, as each lane declared; 0 in the G5 tool. They are
  among the lines #2360's baseline, regenerated once this PR is on `main`, is to list.
- **Markers:** no probe holds a whole `detect-private-key` marker, and the email and secret scan finds nothing in
  the 28.
- **The orchestrator's own scripts:** its five `.py` scripts in `tmp/phase16-round14/orch/`, archived by the same
  wrapper as round 14's lane `o`, as `util/ad-hoc/2026-10-28_phase16_r14_o_*.py`, with the archiver's outputs in a
  directory of their own, `tmp/phase16-round14/o/` (its `blobs` a link to round 14's; corrected in round 17, Lane
  16P-R17B): `TOTAL archive=5 left-out-copies=0 excluded=1 refused=0`, leaving out `dm_c7846b4e.py`, canopy's
  `dashboard_manager.py` at `c7846b4e`. A first run under a label naming the E2E run directory put a G-TMP line in
  each archived header; those five files, never frozen, were deleted and archived again under the label they now carry
  (that run's outputs are kept as `o/r14_archive_{dryrun,run}_first_label.txt`). The fixer predicts no alert in them,
  G5 finds no line, and G-TMP finds 2 lines in one, the census's own docstring and search string.
- **The G5 tool**, changed in round 14 (Lane 16P-R14A's MINOR 2 and NIT 2): it also refuses a mention of the name
  `Path` anywhere in a top-level statement that starts before the module's own first `from pathlib import Path`, as
  its docstring words it (corrected in rounds 16 and 17, Lanes 16P-R16B and 16P-R17A), by lane `a`'s tested patch, and
  its docstring and one message say its checks are wider than the failures they guard; its self-test passes 18 of 18,
  all 83 files carrying its marker still rebuild exactly, by round 12's check, and its `--check` finds nothing to
  rewrite or refuse in the 630 archived probes, the 182 of 2026-10-10 and Phase 16's 448 of rounds 1 to 14 (656 until
  round 15, Lane 16P-R15A's MAJOR 1).

## Round 15 (archived 2026-10-28)

- **Lanes:** `a` = Lane 16P-R15A, `b` = Lane 16P-R15B.
- **Blob listings:** round 14's, and juniper-ml `216b4985`.
- **Excludes:**
  - lane `a`: `c5bb_src/*`, `ext216/*`, `g5/*`, `gitobj/*`, `replay/*`, and its copy `pass_r14.py`;
  - lane `b`: `__pycache__/*`, `drv/*`, `mt/*`, `tools/*` and `x216/*`.
- **Printed:** `TOTAL archive=38 left-out-copies=0 excluded=2467 refused=0`, as its dry run had.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 2,467 excluded, 2,462
  are copies the listings recognise, and 5 are not. By blob id
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py`, which names round 14's lane directories, so it
  was given round 15's through two links in `tmp/phase16-round15/orch/lanes_as_r14/`), all 5 are exact copies of files
  no listing covers: #2360's checker and its test at `96c54b9f` (lane `a`'s `gitobj/gtmp/tmp_path_literal_check.py`
  and `gitobj/test_tmp_path_literal_check_96c5.py`, and lane `b`'s two in `tools/`) and canopy's
  `src/frontend/dashboard_manager.py` at `c7846b4e` (lane `a`'s `gitobj/dm_c7846b4e.py`).
- **Fixed:** 6 predicted alerts in 4 files: lane `b`'s `p05` (an unused local, `m` renamed `_m`), `p08` (two `open()`
  calls outside a `with`), and `p07` (1) and `p11` (2), each an `except` whose body is a lone `pass`, which the fixer's
  new `empty-except` rule comments; the prescreen is then silent on all 38.
- **G5:** no probe holds a home-directory literal (0 lines in the 38, in round 14's three below and in the fixer).
- **G-TMP:** 6 lines in 3 of the 38, by #2360's checker at its head `96c54b9f` with that head's baseline, run with
  `--root`: lane `a`'s `p11` (`:5`, `:9`, `:63`), `p12` (`:5`) and `p22` (`:7`, `:46`), docstrings and printed
  messages naming `/tmp`, as the lane declared; 0 in round 14's three and in the fixer. They are among the lines
  #2360's baseline, regenerated once this PR is on `main`, is to list.
- **Markers:** no probe holds a whole `detect-private-key` marker, and the email and secret scan finds nothing in
  the 38.
- **Round 14's three unarchived scripts:** `r14_pass_indent_check.py`, `r14_pass_reindent.py` and
  `r14_prescreen_pr_py.py`, archived as round 14's lane `o` from `tmp/phase16-round14/orch/`, with the archiver's
  outputs in `tmp/phase16-round15/o14/` (its `blobs` a link to round 15's):
  `TOTAL archive=3 left-out-copies=0 excluded=6 refused=0`, leaving out the five scripts round 14 archived and
  `dm_c7846b4e.py`. The prescreen, G5 and G-TMP find nothing in them.
- **The orchestrator's own scripts:** its three `.py` scripts in `tmp/phase16-round15/orch/`, `show.py`,
  `gen_pass_r15.py`, which generated this round's pass from `r15_spec.txt` and `pass_r15_template.py.txt` (both
  kept there), and `word_diff.py`, which showed that the pass changed only the words it meant to, archived as
  round 15's lane `o`, each equal byte for byte to its source in `tmp/phase16-round15/orch/`, with the archiver's
  outputs in `tmp/phase16-round15/o/` (its `blobs` a link to round 15's; corrected in round 16, Lane 16P-R16A):
  `TOTAL archive=3 left-out-copies=0 excluded=0 refused=0`. The prescreen predicts no alert in them, and G5 and
  G-TMP find no line.
- **The CodeQL fixer**, changed in round 15: its new `empty-except` rule comments a handler's lone `pass` as
  deliberately ignored, on its own line directly after a one-line `except` clause or on that line itself, and refuses
  any other body or layout (a blank line before the `pass`, a clause over several lines or continued with `\`,
  `pass;`; rounds 16 and 17, Lanes 16P-R16A and 16P-R17B); its self-test passes 22 of 22, six cases more.
- **The G5 tool**, its docstring changed in round 15 (Lane 16P-R15A's MINOR 1 and NIT 3): the self-test bullet counts
  18 checks, and the fourth refusal is described as wide as it checks; its self-test passes 18 of 18, all 83 files
  carrying its marker still rebuild exactly, and its `--check` finds nothing in the 630 archived probes, nor in the
  674 after round 15's archive (round 16, Lane 16P-R16A).
- **Archived headers naming `/tmp`** (Lane 16P-R15A's NIT 10): 24 in `216b4985`, each a G-TMP line: 19 of Phase 16's,
  every one of round 9's lane `b` (8) and round 10's lane `b` (11), whose labels name the `/tmp` writes, and 5 of the
  2026-10-10 round 4's lane `b`, whose headers give its tmpfs scratch directory. They are frozen and cited, so they
  stand; no label since round 14's second lane-`o` run names a `/tmp` path.

## Round 16 (archived 2026-10-29)

- **Lanes:** `a` = Lane 16P-R16A, `b` = Lane 16P-R16B.
- **Blob listings:** round 15's, and juniper-ml `cb1186d2`.
- **Excludes:**
  - lane `a`: `frozen/*`, `gen/*`, `nearmiss/*` (its deliberate controls), `orig/*`, `replay/*`, `src/*`, `tools/*`,
    `x_216/*`, `x_c77b/*`, `x_cb11/*`, `__pycache__/*`, and its copies `gen_frozen.py`, `pass_r15.py`,
    `show_frozen.py` and `word_diff_frozen.py`;
  - lane `b`: `x/*`.
- **Printed:** `TOTAL archive=13 left-out-copies=0 excluded=6966 refused=0`, as its dry run had. The first run's
  labels began "Phase 16 review, round 16,", which the archiver also prepends, so its 13 files, never frozen, were
  deleted and archived again with labels beginning "Lane"; the first run's outputs are kept as
  `tmp/phase16-round16/first_label/r16_archive_{dryrun,run}_first_label.txt`.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 6,966 excluded, 6,850
  are copies the listings recognise, and 116 are not. By blob id
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py`, given round 16's lanes through two links in
  `tmp/phase16-round16/orch/lanes_as_r14/` and the listings of `c77b7be5`, `c5350c98` and `96c54b9f`): 78 are exact
  copies at `c77b7be5` (lane `a`'s `x_c77b/`), 1 is #2360's checker at `96c54b9f` (lane `a`'s
  `src/tmp_path_literal_check.py`), and 37 are no copy: lane `a`'s near-miss controls for the fixer, in `nearmiss/`.
- **Fixed:** 1 predicted alert in 1 file: lane `b`'s `p01`, an unused `import sys`, dropped; the prescreen is then
  silent on all 13, and 12 of them equal their sources below the archiver's header.
- **G5:** no probe holds a home-directory literal.
- **G-TMP:** 4 lines in 3 of the 13, by #2360's checker at its head `96c54b9f` with that head's baseline, run with
  `--root`: lane `a`'s `p02` (`:4`) and `p07` (`:4`, `:36`), and lane `b`'s `p02` (`:7`), docstrings and search
  strings naming `/tmp`. They are among the lines #2360's baseline, regenerated once this PR is on `main`, is to
  list.
- **Markers:** no probe holds a whole `detect-private-key` marker, and the email and secret scan finds nothing in
  the 13.
- **The orchestrator's own scripts:** `r16_build_common_brief.py`, which assembled round 16's common brief from
  round 15's, `r16_build_template.py`, which assembled this round's pass template, `r16_archived_vs_source.py`,
  which compared each archived probe with its source, and `r16_joined.py`, which printed the paragraphs the spec's
  windows join, archived as round 16's lane `o` from `tmp/phase16-round16/o/` (its `blobs` a link to round 16's):
  `TOTAL archive=4 left-out-copies=0 excluded=0 refused=0`. The prescreen predicts no alert in them, and G5 and
  G-TMP find no line. The pass was generated by round 15's archived generator from
  `tmp/phase16-round16/orch/r16_spec.txt` and `pass_r16_template.py.txt`, both kept there.
- **The CodeQL fixer**, its docstring changed in round 16 (Lane 16P-R16A's NIT 1): it names the layouts the
  `empty-except` rule refuses; its self-test still passes 22 of 22.

## Round 17 (archived 2026-10-29)

- **Lanes:** `a` = Lane 16P-R17A, `b` = Lane 16P-R17B.
- **Blob listings:** round 16's, and juniper-ml `a2c5572e`.
- **Excludes:**
  - lane `a`: `arch16/*`, `arch_all/*`, `base/*`, `frozen/*`, `gen/*`, `gen_inputs/*`, `gtmp_root/*`, `listings/*`,
    `prefix16/*` (its deliberate pre-fix reconstructions), `probecheck/*`, `replay/*`, `replay2/*`, `tmpl/*`, and its
    copies `archive_wrapper.py`, `archiver.py`, `build_template_r16.py`, `check_doc_links_a2c5.py`,
    `e2e_finding_triage.py`, `excluded_by_content.py`, `fixer_a2c5.py`, `g5_check_a2c5.py`, `g5_tool_a2c5.py`,
    `gen_r15.py`, `gtmp_check_96c54b9f.py`, `p1wave_c5350c98.py`, `pass_r16.py`, `precommit_files.py`,
    `prescreen.py`, `show_r15.py`, `unrecognised_by_blob.py` and `word_diff_r15.py`;
  - lane `b`: `a2c5/*`, `cb11/*`, `x_c535/*` and `checker_96c5.py`.
- **Printed:** `TOTAL archive=28 left-out-copies=0 excluded=779 refused=0`, as its dry run had, run by
  `r17_archive_lanes.py` through the orchestrator's wrapper. Each label begins "Lane", so each header reads "Phase 16
  review, round 17, Lane …".
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 779 excluded, 750 are
  copies the listings recognise, and 29 are not. By blob id
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py`, given round 17's lanes through two links in
  `tmp/phase16-round17/orch/lanes_as_r14/` and the listings of `c77b7be5`, `c5350c98` and `96c54b9f`): 24 are copies
  of lane `a`'s own probes (its `probecheck/`), 2 are #2360's checker at `96c54b9f` (lane `a`'s
  `gtmp_check_96c54b9f.py`, lane `b`'s `checker_96c5.py`), and 3 are no copy those listings know: lane `b`'s
  `x_c535/main_new1.py` and `main_new2.py`, byte for byte `main` `110d5e40`'s two new `util/ad-hoc/2026-10-29_*`
  scripts, and lane `a`'s `prefix16/2026-10-29_phase16_r16_b_p01_ci_suite_count.py`, round 16's lane-`b` `p01`
  before the fixer's edit.
- **Fixed:** 9 predicted alerts in 7 files, by the CodeQL fixer (`--round r17`): 8 `open-not-closed`, in lane `a`'s
  `p04`, `p04b`, `p06` (2), `p07`, `p09`, `p11` and `p17`, and 1 `unused-global`, in its `p07`; the prescreen is then
  silent on all 28.
- **G5:** no probe holds a home-directory literal.
- **G-TMP:** 11 lines in 3 of the 28, by #2360's checker at its head `96c54b9f` with that head's baseline, run with
  `--root`: lane `a`'s `p10` (`:9`, `:50`, `:52`), `p12` (`:4`, `:7`, `:36`, `:41`) and `p12b` (`:4`, `:10`, `:46`,
  `:50`), docstrings, search strings and messages naming `/tmp`, as the lane declared. They are among the lines
  #2360's baseline, regenerated once this PR is on `main`, is to list.
- **Markers:** no probe holds a whole `detect-private-key` marker, and the email and secret scan finds nothing in the
  28, the report archive or the three briefs.
- **The orchestrator's own scripts:** `r17_build_common_brief.py`, which assembled round 17's common brief from
  round 16's, `r17_archive_lanes.py`, which ran this round's lane archive with its excludes, `r17_reflog_moves.py`,
  which counted the three primaries' reflog entries since the trio started, `r17_build_template.py`, which assembled
  this round's pass template, and `r17_wrap_debug.py`, which showed why the G-TMP step's window first found no clean
  width, archived as round 17's lane `o` from `tmp/phase16-round17/o/` (its `blobs` a link to round 17's), leaving
  out the copies of round 16's three scripts there: `TOTAL archive=5 left-out-copies=0 excluded=3 refused=0`. G5
  refused `…_r17_o_r17_build_common_brief.py`, whose line 23 holds the cascor primary's path inside a longer string,
  a form the rewrite tool refuses; it was edited by hand, by `tmp/phase16-round17/orch/g5_hand_edit_brief_builder.py`
  (archived in round 18 as `…_r17_o_g5_hand_edit_brief_builder.py`), the string an f-string deriving the home
  directory from `Path.home()`, with a marker line that gives the archived text, and on this host it still
  reproduces round 17's common brief byte for byte (corrected in round 18, Lane 16P-R18A). The prescreen then
  predicts no alert in the five, and G5 and G-TMP find no line. The pass was generated by round 15's archived
  generator from `tmp/phase16-round17/orch/r17_spec.txt` and `pass_r17_template.py.txt`, both kept there.

## Round 18 (archived 2026-10-29)

- **Lanes:** `a` = Lane 16P-R18A, `b` = Lane 16P-R18B.
- **Blob listings:** round 17's, and juniper-ml `8471c092`.
- **Excludes:**
  - lane `a`: `adhoc8471/*`, `adhoca2c5/*`, `arch17/*`, `bcb_root/*`, `ci/*`, `fixer_replay/*` and `g5_pre/*` (its
    deliberate pre-fix and pre-edit reconstructions), `frozen/*`, `gen_inputs/*`, `gen_tree/*`, `gtmp_mine/*`,
    `__pycache__/*`, `replay/*`, `tmpl_orch/*`, `x_c535/*`, and its copies `archiver_8471.py`, `bcb_archived.py`,
    `build_template_r17_archived.py`, `check_doc_links_8471.py`, `checker_96c5.py`, `e2e_finding_triage.py`,
    `excluded_by_content.py`, `fixer_8471.py`, `g5_check_8471.py`, `g5_tool_8471.py`, `gen_out_pass_r17.py`,
    `gen_r15.py`, `pass_r17_frozen.py`, `r11_a_p13.py`, `r16_b_p01_archived.py`, `r9_b_p04.py`, `show_r15.py`,
    `unrecognised_by_blob.py` and `word_diff_r15.py`;
  - lane `b`: `c535/*`, `rebuild_brief/*` (a deliberate reconstruction) and `x/*`.
- **Printed:** `TOTAL archive=23 left-out-copies=0 excluded=5235 refused=0`, as its dry run had, run by
  `r18_archive_lanes.py` through the orchestrator's wrapper.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 5,235 excluded, 5,213
  are copies the listings recognise, and 22 are not. By blob id
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py`, given round 18's lanes through two links in
  `tmp/phase16-round18/orch/lanes_as_r14/` and the listings of `c77b7be5`, `c5350c98`, `96c54b9f` and `56697c4d`):
  20 are copies of lane `a`'s own probes (its `gtmp_mine/`), 1 is #2360's checker at `96c54b9f` (lane `a`'s
  `checker_96c5.py`), and 1 is no copy: lane `a`'s `g5_pre/` reconstruction of `…_r17_o_r17_build_common_brief.py`
  before its hand edit.
- **Fixed:** 1 predicted alert in 1 file, by the CodeQL fixer (`--round r18`): an `unused-local`, `ind_nx` in lane
  `a`'s `p04`; the prescreen is then silent on all 23.
- **G5:** no probe holds a home-directory literal.
- **G-TMP:** 6 lines in 3 of the 23, by #2360's checker at its head `96c54b9f` with that head's baseline, run with
  `--root`: lane `a`'s `p13` (`:6`, `:43`, `:46`) and `p14` (`:5`), and lane `b`'s `p01` (`:5`, `:18`), docstrings,
  search patterns and messages naming `/tmp`. They are among the lines #2360's baseline, regenerated once this PR is
  on `main`, is to list.
- **Markers:** the `detect-private-key` hook refused lane `a`'s `p18`, which split nine of the hook's ten marker
  strings by `+` but held the PuTTY key file's whole (a check for `BEGIN … PRIVATE KEY` alone had missed it). It was
  split by `+` by hand, with a header line that says so, as round 4's `p10` was; its value is unchanged, and no other
  line differs from the lane's source. No probe now holds a whole marker, and the email and secret scan finds nothing
  in the 23, the report archive or the three briefs.
- **Round 17's hand-edit script:** `g5_hand_edit_brief_builder.py`, which made the G5 edit of
  `…_r17_o_r17_build_common_brief.py`, archived as round 17's lane `o` from `tmp/phase16-round17/orch/`, with the
  archiver's outputs in `tmp/phase16-round18/o17/` (its `blobs` a link to round 18's):
  `TOTAL archive=1 left-out-copies=0 excluded=5 refused=0`, leaving out the copies `f027_c535.py`, `m16_c535.py`,
  `p1wave_c535.py`, `seg17_c535.py` and `pass_r17.py` (Lane 16P-R18A's MINOR 2). The prescreen, G5 and G-TMP find
  nothing in it.
- **The orchestrator's own scripts:** `r18_build_common_brief.py`, which assembled round 18's common brief from
  round 17's, `r18_archive_lanes.py`, which ran this round's lane archive with its excludes, and
  `r18_build_template.py`, which assembled this round's pass template, archived as round 18's lane `o` from
  `tmp/phase16-round18/o/` (its `blobs` a link to round 18's):
  `TOTAL archive=3 left-out-copies=0 excluded=0 refused=0`. The prescreen predicts no alert in them, and G5 and
  G-TMP find no line. The pass was generated by round 15's archived generator from
  `tmp/phase16-round18/orch/r18_spec.txt` and `pass_r18_template.py.txt`, both kept there.

## Round 19 (archived 2026-10-29)

- **Lanes:** `a` = Lane 16P-R19A, `b` = Lane 16P-R19B.
- **Blob listings:** round 18's, and juniper-ml `7b300397`.
- **Excludes:**
  - lane `a`: `adhoc7b30/*`, `bcb_root/*`, `ci/*`, `frozen/*`, `gen/*`, `gen_tree/*`, `gtmp_root/*`, `h17/*` (a
    reconstruction that the archived hand-edit script then edited), `new_docs/*`, `__pycache__/*`, `replay/*`,
    `tmpl/*`, `x_c535/*`, and its copies `builder_r17_frozen.py`, `check_doc_links_7b30.py`, `g5_tool.py`,
    `h17_pre_edit_copy.py`, `pass_r17.py`, `pass_r18.py` and `r18_a_p13.py`;
  - lane `b`: `c535/*`, `r18new/*` and `x/*`.
- **Printed:** `TOTAL archive=22 left-out-copies=0 excluded=2723 refused=0`, as its dry run had, run by
  `r19_archive_lanes.py` through the orchestrator's wrapper. The first dry run and the first real run were each
  redirected into the file the wrapper itself writes (`r19_archive_dryrun.txt`, `r19_archive_run.txt`), so the
  wrapper's printed summary overwrote the first lines of its full output; both clobbered files are kept in
  `tmp/phase16-round19/o/first_run/`. Both runs were made again with the 22 archived files moved aside to
  `o/first_run/archived/` and each summary sent to `o/r19_archive_{dryrun,run}_stdout.txt`: the wrapper's two full
  outputs, `tmp/phase16-round19/r19_archive_{dryrun,run}.txt`, are byte-identical (the two summaries differ in their
  first line; round 20, Lane 16P-R20B's NIT 2), and the second real run rewrote the 22 files byte for byte.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 2,723 excluded, 2,721
  are copies the listings recognise, and 2 are not. By blob id
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py`, given round 19's lanes through two links in
  `tmp/phase16-round19/orch/lanes_as_r14/` and the listings of `c77b7be5`, `c5350c98`, `96c54b9f` and `56697c4d`): 1
  is #2360's checker at `96c54b9f` (lane `a`'s `ci/checker_96c5.py`), and 1 is no copy: lane `a`'s
  `h17_pre_edit_copy.py`, its reconstruction of `…_r17_o_r17_build_common_brief.py` before its hand edit.
- **Fixed:** nothing; the CodeQL fixer (`--round r19`) predicts no alert in the 22 and changed none of them.
- **G5:** no probe holds a home-directory literal.
- **G-TMP:** 5 lines in 2 of the 22, by #2360's checker at its head `96c54b9f` with that head's baseline, run with
  `--root`: lane `a`'s `p13` (`:4`, `:7`, `:59`) and `p14` (`:4`, `:7`), docstrings and messages naming `/tmp`. They
  are among the lines #2360's baseline, regenerated once this PR is on `main`, is to list.
- **Markers:** pre-commit's `detect-private-key` passed on the 22 at once, and the email and secret scan finds nothing
  in the 22, the report archive or the three briefs.
- **The orchestrator's own scripts:** `r19_build_common_brief.py`, which assembled round 19's common brief from round
  18's, `r19_archive_reports.py`, which ran the report archiver, `r19_archive_lanes.py`, which ran this round's lane
  archive with its excludes, `r19_wrap_spans.py`, `r19_exact_grow.py` and `r19_wrap_items.py`, which wrapped this
  pass's hand-written texts without breaking a code span, and `r19_build_template.py`, which assembled this round's
  pass template, archived as round 19's lane `o` from `tmp/phase16-round19/o/` (its `blobs` a link to round 19's),
  leaving out the 22 first-run copies in `first_run/archived/`:
  `TOTAL archive=7 left-out-copies=0 excluded=22 refused=0`. The prescreen predicts no alert in them, and G5 and G-TMP
  find no line. The pass was generated by round 15's archived generator from `tmp/phase16-round19/orch/r19_spec.txt`
  and `pass_r19_template.py.txt`, both kept there.

## Round 20 (archived 2026-10-30)

- **Lanes:** `a` = Lane 16P-R20A, `b` = Lane 16P-R20B.
- **Blob listings:** round 19's, and juniper-ml `bc31fc3c`.
- **Excludes:**
  - lane `a`: `adhoc_7b30/*`, `adhoc_bc31/*`, `all_bc31/*`, `arch/*`, `base7b30/*`, `bybl/*`, `frozen/*`, `gen/*`,
    `gtmp/*`, `handoffs_bc31/*`, `__pycache__/*`, `replay/*`, `srcs/*`, `tars/*`, `tmpl/*`, `triage/*`, `wrapin/*`,
    `wrapout/*` and `wraptools/*`, and its copy `pass_r19_frozen.py`;
  - lane `b`: `ctl/*`, `freeze/*` and `parent/*`.
- **Printed:** `TOTAL archive=26 left-out-copies=0 excluded=7816 refused=0`, by its dry run and its real run alike,
  run by `r20_archive_lanes.py` through the orchestrator's wrapper; each run's printed summary went to
  `o/r20_archive_{dryrun,run}_stdout.txt`, never into the wrapper's own
  `tmp/phase16-round20/r20_archive_{dryrun,run}.txt`, which hold its full output (lane `o`'s run wrote its own of
  those names in `o/`; round 21, Lane 16P-R21B's NIT 6).
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 7,816 excluded, 7,815
  are copies the listings recognise, and 1 is not. By blob id
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py`, given round 20's lanes through two links in
  `tmp/phase16-round20/orch/lanes_as_r14/` and the listings of `c77b7be5`, `c5350c98`, `96c54b9f` and `4a513dcf` in
  `orch/listings/`): that 1 is lane `a`'s `gtmp/tmp_path_literal_check_96c5.py`, a copy of #2360's checker at
  `96c54b9f`.
- **Fixed:** 3 predicted alerts in 2 files, by the CodeQL fixer (`--round r20`): lane `a`'s `p01`, an unused global,
  and lane `b`'s `p02`, an empty `except` and an unused local. Its date glob had matched only `2026-10-2x_` names, so
  its first `--check` found none of round 20's; it now globs `2026-1[0-2]-[0-3][0-9]_` (its `main()` and docstring),
  and its self-test passes 22 of 22. The prescreen is then silent on all 26.
- **G5:** lane `b`'s `p05` held the home directory inside a list, which the rewrite tool refuses, and was edited by
  hand, as round 17's brief builder was: a header line (`:5`), `from pathlib import Path` (`:12`), and `:15` built
  from `Path.home()`. G5 then passes on the 26.
- **G-TMP:** 6 lines in 1 of the 26, by #2360's checker at its head `96c54b9f` with that head's baseline, run with
  `--root`: lane `b`'s `p05` (`:16-21`), the paths the probe looks for. They are among the lines #2360's baseline,
  regenerated once this PR is on `main`, is to list.
- **Markers:** pre-commit's `detect-private-key` passed on the 26 at once, and the email and secret scan finds nothing
  in the 26, the report archive or the three briefs.
- **The orchestrator's own scripts:** of the reports and the probes, `r20_build_common_brief.py`, which assembled
  round 20's common brief from round 19's, `r20_archive_reports.py`, `r20_archive_lanes.py`, `r20_prescreen_list.py`
  and `r20_hook_on_list.py`, which ran the report archive, the lane archive with its excludes, the prescreen and one
  pre-commit hook on a list of paths; and of the pass, `r20_count_2360_vs_main.py`, `r20_main_overlap.py`,
  `r20_primary_fetch_reflogs.py` and `r20_primary_head_reflogs.py`, which re-derived #2360's conflicts and suite
  counts against `main`, the branch's overlap with it, and the primaries' fetches and pulls, `r20_spec_build.py`,
  which built this pass's spec, and `r20_build_pass.py`, which filled the record's figures before wrapping it,
  assembled the template and ran the generator; archived as round 20's lane `o` from `tmp/phase16-round20/o/` (its
  `blobs` a link to round 20's), leaving out `r20_memory_index_line.py`, which pointed the auto-memory index at the
  round-20 handoff: `TOTAL archive=11 left-out-copies=0 excluded=1 refused=0`. The brief builder holds the trio-stop
  copies' path inside a longer string, which the rewrite tool refuses, and was edited by hand for G5, with a header
  line. The prescreen predicts no alert in them, G5 then finds no line, and G-TMP finds 3 lines in 2 of them,
  recorded, not marked: the brief builder's `:28` and `:31`, text naming `/tmp/juniper-e2e`, and
  `r20_hook_on_list.py`'s `:5`, a usage line whose `<repo>/tmp` the checker reads as a temp path. The pass was
  generated by round 15's archived generator from `tmp/phase16-round20/orch/r20_spec.txt`, which `r20_spec_build.py`
  built from `r20_spec_src.txt`, and from `pass_r20_template.py.txt`, all kept there.

## Round 21 (archived 2026-10-30)

- **Lanes:** `a` = Lane 16P-R21A, `b` = Lane 16P-R21B.
- **Blob listings:** round 20's, and juniper-ml `5c27a3a6`.
- **Excludes:**
  - lane `a`: `adhoc_5c27/*`, `arch/*`, `arch37/*`, `base_bc31/*`, `briefs20/*`, `counts/*`, `frozen/*`, `frozen11/*`,
    `gtmp/*`, `__pycache__/*`, `rebuild/*`, `replay/*`, `srcs/*`, `tars/*` and `triage/*`;
  - lane `b`: `ctl/*`, `g2391/*` and `x/*`.
- **Printed:** `TOTAL archive=26 left-out-copies=0 excluded=2699 refused=0`, by its dry run and its real run alike,
  run by `r21_archive_lanes.py` through the orchestrator's wrapper; each run's printed summary went to
  `o/r21_archive_{dryrun,run}_stdout.txt`, and the wrapper's full outputs,
  `tmp/phase16-round21/r21_archive_{dryrun,run}.txt`, are byte-identical.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 2,699 excluded, 2,696
  are copies the listings recognise, and 3 are not. By blob id
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py`, given round 21's lanes through two links in
  `tmp/phase16-round21/orch/lanes_as_r14/` and the listings of `c77b7be5`, `c5350c98`, `96c54b9f`, `bc31fc3c` and
  `af17c984` in `orch/listings/`): 1 is lane `a`'s `gtmp/tmp_path_literal_check_96c5.py`, a copy of #2360's checker at
  `96c54b9f`, and 2 are not copies: lane `a`'s `rebuild/tmp/phase16-round19/o/r19_wrap_{items,spans}.py`, byte copies
  of round 19's scratch tools, which no commit holds byte for byte: their bodies are archived under round 19's lane
  `o` header as `2026-10-29_phase16_r19_o_r19_wrap_{items,spans}.py` (round 22, Lane 16P-R22A's NIT 5).
- **Fixed:** the CodeQL fixer (`--round r21`) predicted 7 alerts in 5 files. It refused lane `a`'s `p05`, an unused
  `defaultdict` in an import of several names, which was edited by hand, with a marker line (`:4`), so that `:14`
  imports `Counter` only; it then fixed the other 6 alerts in 4 files: lane `a`'s `p12`, an unused local, and lane
  `b`'s `p02`, `p03` and `p05`, five `open()` calls outside a `with`. The prescreen is then silent on all 26, and all
  compile.
- **G5:** passes on the 26.
- **G-TMP:** 1 line in 1 of the 26, by #2360's checker at its head `96c54b9f` with that head's baseline, run with
  `--root`: lane `b`'s `p04` (`:6`), a docstring naming `/tmp`. It is among the lines #2360's baseline, regenerated
  once this PR is on `main`, is to list.
- **Markers:** pre-commit's `detect-private-key`, given the 30 new files, ran on the 26 probes only: the
  configuration's top-level `exclude` (`.pre-commit-config.yaml:41-62`, `reports/.*` at `:51`) drops the report
  archive and the three briefs before any hook runs. None of those four holds a whole marker by the hook's own ten
  (round 22, Lane 16P-R22A's MINOR 1), and the email and secret scan finds nothing in the 30.
- **The orchestrator's own scripts:** of the reports and the probes, `r21_build_common_brief.py`, which assembled
  round 21's common brief from round 20's, and `r21_archive_reports.py` and `r21_archive_lanes.py`, which ran the
  report archive and the lane archive with its excludes; and of the pass, `r21_count_2360_vs_main.py` and
  `r21_main_overlap.py`, which re-derived #2360's conflicts and suite counts against `main` and the branch's overlap
  with it, `r21_show_lines.py` and `r21_grep_paths.py`, which displayed and searched cited lines,
  `r21_diff_z_controls.py`, which ran `diff -q -Z` on known-answer pairs, `r21_notice_search.py`, `r21_notice_list.py`
  and `r21_notice_show.py`, which found the stopping session's notice in the round-20 session's transcript and printed
  only it, `r21_spec_build.py`, round 20's builder with its `q` wrap, `#` test and window ends fixed,
  `r21_test_builder.py`, which tested it before use, `r21_wrap_q.py` and `r21_replace_lines.py`, which wrapped the
  round-21 handoff's banner and this pass's docstring by the builder's rule and put the banner in place,
  `r21_width_gate.py`, which ran the width and backtick gate, and `r21_build_pass.py`, which filled the record's, this
  section's and the docstring's figures before wrapping them (round 22, Lane 16P-R22A's NIT 4), assembled the template
  and ran the generator; archived on 2026-11-01 as round 21's lane `o` from `tmp/phase16-round21/o/` (its `blobs` a
  link to round 21's): `TOTAL archive=17 left-out-copies=0 excluded=0 refused=0`. The prescreen predicts no alert in
  them, and G5 and G-TMP find no line. The pass was generated by round 15's archived generator from
  `tmp/phase16-round21/orch/r21_spec.txt`, which `r21_spec_build.py` built from `r21_spec_src.txt`, and from
  `pass_r21_template.py.txt`, all kept there.

## Round 22 (archived 2026-11-01)

- **Lanes:** `a` = Lane 16P-R22A, `b` = Lane 16P-R22B.
- **Blob listings:** round 21's, and juniper-ml `1b79662c`.
- **Excludes:**
  - lane `a`: `replay/*`, `frozen/*`, `build/*`, `all63/*`, `arch43/*`, `adhoc_1b79/*`, `tree_5c27/*`, `dz/*` and
    `__pycache__/*`, and the copies `pass_r21.py`, `a_build_pass.py`, `a_spec_build.py`, `a_wrap_q.py`,
    `a_gen_pass_r15.py`, `a_show.py`, `b20_spec_build.py`, `fixer_5c27.py`, `fixer_1b79.py`, `prescreen.py`,
    `archiver.py` and `arch_a_p05.py`;
  - lane `b`: `frozen/*`, `prev/*`, `diffs/*`, `x1b79/*` and `ctl/*`.
- **Printed:** `TOTAL archive=30 left-out-copies=0 excluded=2835 refused=0`, by its dry run and its real run alike,
  run by `r22_archive_lanes.py` through the orchestrator's wrapper; each run's printed summary went to
  `o/r22_archive_{dryrun,run}_stdout.txt`, and the wrapper's full outputs,
  `tmp/phase16-round22/r22_archive_{dryrun,run}.txt`, are byte-identical.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 2,835 excluded, 2,833
  are copies the listings recognise, and 2 are not. By blob id
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py`, given round 22's lanes through two links in
  `tmp/phase16-round22/orch/lanes_as_r14/` and the listings of `c77b7be5`, `c5350c98`, `96c54b9f`, `bc31fc3c`,
  `af17c984` and `117d20d5` in `orch/listings/`), neither is a copy: they are lane `a`'s
  `build/tmp/phase16-round19/o/r19_wrap_{items,spans}.py`, byte copies of round 19's scratch tools, whose bodies are
  archived under round 19's lane `o` header as `2026-10-29_phase16_r19_o_r19_wrap_{items,spans}.py`.
- **Fixed:** the CodeQL fixer (`--round r22`) predicted 4 alerts in 4 files. It refused lane `a`'s `p05`, an unused
  `from pathlib import Path` (it handles only plain `import` lines), which was edited by hand, with a marker line
  (`:4`) that removes the import, so that lines from 16 on keep their numbers; it then fixed the other 3 alerts in 3
  files: unused locals in lane `a`'s `p09` and `p12` and lane `b`'s `p11`. The prescreen is then silent on all 30, and
  all compile.
- **G5:** it refused lane `b`'s `p06` (`:15`) and `p12` (`:11`), home-directory literals, which the rewrite tool
  rewrote; `--reverse` gives each pre-rewrite file exactly (`tmp/phase16-round22/r22_g5_before_p{06,12}.py.txt`), and
  G5 then passes on the 30.
- **G-TMP:** 5 lines in 3 of the 30, by #2360's checker at its head `96c54b9f` with that head's baseline, run with
  `--root`: lane `b`'s `p03` (`:6`, `:36`), `p04` (`:9`, `:49`) and `p07` (`:7`), recorded, not marked. They are among
  the lines #2360's baseline, regenerated once this PR is on `main`, is to list.
- **Markers:** pre-commit's `detect-private-key` passed on the 30 probes, run through
  `util/ad-hoc/2026-10-30_phase16_r20_o_r20_hook_on_list.py`. The round's four `reports/` files, the report archive
  and the three briefs, which the configuration's top-level `exclude` hides from every hook, hold none of the hook's
  ten markers whole, by `r22_marker_scan.py` (round 21's four too); and the email and secret scan finds nothing in the
  34 new files.
- **The orchestrator's own scripts:** of the reports and the probes, `r22_build_common_brief.py`, which assembled
  round 22's common brief from round 21's, and `r22_archive_reports.py` and `r22_archive_lanes.py`, which ran the
  report archive and the lane archive with its excludes; and of the pass, `r22_head_reflogs.py`, which read the eleven
  primaries' HEAD and `origin/main` reflogs as files, `r22_para_sweep.py`, which searched the round handoffs with
  their paragraphs joined, `r22_diff_z_controls.py`, which ran `diff -q -Z` on known-answer pairs,
  `r22_archived_body_equal.py`, which compared round 19's scratch tools with their archived bodies,
  `r22_transcript_times.py`, which read two transcripts' first and last record times, `r22_marker_scan.py`, which
  scanned the `reports/` files for the hook's markers, `r22_count_2360_vs_main.py` and `r22_main_overlap.py`, which
  re-derived #2360's conflicts and suite counts against `main` and the branch's overlap with it, `r22_show_lines.py`
  and `r22_grep_paths.py`, which displayed and searched cited lines, `r22_spec_build.py`, round 21's builder with its
  window-start check, block openers and stop label fixed, `r22_test_builder.py`, which tested it before use,
  rebuilding round 21's spec byte for byte, `r22_wrap_q.py` and `r22_replace_lines.py`, which wrapped the round-22
  handoff's banner and this pass's docstring by the builder's rule and put the banner in place, `r22_width_gate.py`,
  which ran the width and backtick gate, `r22_compile_check.py`, which compiled the archived files with every `.pyc`
  under `tmp/phase16-round22/pyc/` (named in round 23, Lane 16P-R23A's MINOR 3), and `r22_build_pass.py`, which filled
  the record's, this section's and the docstring's figures before wrapping them, assembled the template and ran the
  generator; archived on 2026-11-01 as round 22's lane `o` from `tmp/phase16-round22/o/` (its `blobs` a link to round
  22's): `TOTAL archive=20 left-out-copies=0 excluded=0 refused=0`, its full outputs,
  `o/r22_archive_{dryrun,run}.txt`, byte-identical. The prescreen predicts no alert in them, and all compile. G5
  refused `r22_build_common_brief.py`, whose round-22 brief text names the Juniper directory by its home path inside a
  longer string, which the rewrite tool refuses; it was edited by hand, with a marker line (`:4`), so that `:45`
  derives that path from `Path.home()`, and G5 then passes on the 20. G-TMP finds 1 line in 1 of them, recorded, not
  marked: `r22_archive_reports.py`'s `:24`, the report archive's opening text naming `/tmp`. The pass was generated by
  round 15's archived generator from `tmp/phase16-round22/orch/r22_spec.txt`, which `r22_spec_build.py` built from
  `r22_spec_src.txt`, and from `pass_r22_template.py.txt`, all kept there.

## Round 23 (archived 2026-11-01)

- **Lanes:** `a` = Lane 16P-R23A, `b` = Lane 16P-R23B.
- **Blob listings:** round 22's, and juniper-ml `7be65215`.
- **Excludes:**
  - lane `a`: `replay/*`, `frozen7/*`, `pristine1b79/*`, `build/*`, `trb/*`, `p01_out/*`, `p01_mut/*`, `adhoc7/*`,
    `p10_tree/*`, `x68/*`, `brief_arch/*`, `brief_orig/*`, `p13_pyc/*`, `p21_dz/*` and `__pycache__/*`, and the copies
    `pass_r22.py`, `arch_a_p05.py`, `arch_b_p06.py`, `arch_build_pass.py`, `arch_gen_r15.py`, `arch_o_brief.py`,
    `arch_r21_spec_build.py`, `arch_spec_build.py`, `arch_test_builder.py`, `arch_wrap_q.py`, `r21_builder_body.py`,
    `r22_builder_body.py`, `scratch_o_brief.py`, `show.py`, `g5_tool.py`, `g5_check.py`, `gtmp_check.py`,
    `m_script1.py` and `m_script2.py`;
  - lane `b`: `frozen/*` and `dz23/*`.
- **Printed:** `TOTAL archive=30 left-out-copies=0 excluded=2770 refused=0`, by its dry run and its real run alike,
  run by `r23_archive_lanes.py` through the orchestrator's wrapper; each run's printed summary went to
  `o/r23_archive_{dryrun,run}_stdout.txt`, and the wrapper's full outputs,
  `tmp/phase16-round23/r23_archive_{dryrun,run}.txt`, are byte-identical.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 2,770 excluded, 2,761
  are copies the listings recognise, and 9 are not. By blob id
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py`, given round 23's lanes through two links in
  `tmp/phase16-round23/orch/lanes_as_r14/` and the listings of `c77b7be5`, `c5350c98`, `96c54b9f`, `bc31fc3c`,
  `af17c984`, `117d20d5` and `50d2b229` in `orch/listings/`), 3 are copies: lane `a`'s `gtmp_check.py`, of `96c54b9f`,
  and its `m_script{1,2}.py`, of `af17c984`. The other 6 are not: lane `a`'s
  `build/tmp/phase16-round19/o/r19_wrap_{items,spans}.py`, `r21_builder_body.py`, `r22_builder_body.py` and
  `scratch_o_brief.py`, byte copies of rounds 19, 21 and 22's scratch tools, and
  `p01_mut/tmp/phase16-round22/o/r22_spec_build.py`, the lane's deliberate mutant of round 22's builder.
- **Fixed:** the CodeQL fixer (`--round r23`) predicted 7 alerts in 4 files, lane `a`'s `p01`, `p02`, `p12` and `p26`,
  and fixed all 7: two unused imports dropped (`p01`'s `re`, `p02`'s `sys`) and five unused names renamed (`p01`'s
  three locals, `p12`'s one and `p26`'s module-level `ctx`). The prescreen is then silent on all 30, and all compile.
- **G5:** it refused lane `a`'s `p06` (`:14`) and `p08` (`:19`), home-directory literals. The rewrite tool rewrote
  `p06`, and `--reverse` gives its pre-rewrite file exactly (`tmp/phase16-round23/r23_g5_before_p06.py.txt`); it
  refused `p08`, whose own `Path.home()` its `--reverse` would also undo, so `p08` was edited by hand, with a marker
  line (`:4`), and the reversal its marker gives was checked against `r23_g5_before_p08.py.txt`. G5 then passes on the
  30.
- **G-TMP:** 1 line in 1 of the 30, by #2360's checker at its head `96c54b9f` with that head's baseline, run with
  `--root`: lane `a`'s `p21` (`:6`), a docstring saying its pairs are written under the lane's scratch, never `/tmp`,
  recorded, not marked. It is among the lines #2360's baseline, regenerated once this PR is on `main`, is to list.
- **Markers:** pre-commit's `detect-private-key` passed on the 30 probes, run through
  `util/ad-hoc/2026-10-30_phase16_r20_o_r20_hook_on_list.py`. The round's four `reports/` files, the report archive
  and the three briefs, which the configuration's top-level `exclude` hides from every hook, hold none of the hook's
  ten markers whole, by `util/ad-hoc/2026-11-01_phase16_r22_o_r22_marker_scan.py`; and the email and secret scan finds
  nothing in the 34 new files.
- **The orchestrator's own scripts:** of the reports and the probes, `r23_build_common_brief.py`, which assembled
  round 23's common brief from round 22's, and `r23_archive_reports.py` and `r23_archive_lanes.py`, which ran the
  report archive and the lane archive with its excludes; and of the pass, `r23_head_reflogs.py`, which read the eleven
  primaries' HEAD and `origin/main` reflogs as files, `r23_open_pr_paths.py`, which listed the open PRs' paths by
  `gh api` and counted those among the branch's, `r23_count_2360_vs_main.py` and `r23_main_overlap.py`, which
  re-derived #2360's conflicts and suite counts against `main` and the branch's overlap with it, `r23_para_sweep.py`,
  which searched the living documents with their paragraphs joined, `r23_show_lines.py` and `r23_grep_paths.py`, which
  displayed and searched cited lines, `r23_marker_scan.py`, round 22's marker scan repointed, `r23_spec_build.py`,
  round 22's builder with any `>` opening a block quote, `r23_test_builder.py`, which tested it before use (T1
  rebuilding round 22's spec byte for byte; T2 round 21's, asserting its `stop: max end` in the builder's own stdout;
  T3 and T4 showing a `>=0.6.0` line stopping growth and refused as a continuation line's start, where round 22's
  builder does neither), `r23_block_words.py`, which printed each built block's changed words, `r23_wrap_q.py` and
  `r23_replace_lines.py`, which wrapped the two round-23 handoffs' banners and this pass's docstring by the builder's
  rule and put the banners in place, `r23_width_gate.py`, which ran the width and backtick gate,
  `r23_compile_check.py`, which compiled the archived files with every `.pyc` under `tmp/phase16-round23/pyc/`, and
  `r23_build_pass.py`, which filled the record's, this section's and the docstring's figures before wrapping them,
  assembled the template and ran the generator; archived on 2026-11-03 as round 23's lane `o` from
  `tmp/phase16-round23/o/` (its `blobs` a link to round 23's):
  `TOTAL archive=19 left-out-copies=0 excluded=0 refused=0`, its full outputs, `o/r23_archive_{dryrun,run}.txt`,
  byte-identical. The prescreen predicts no alert in them, and all compile. G5 and G-TMP pass on them, neither finding
  a literal line (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_g5_gtmp_on_files.py`). The pass was generated by round
  15's archived generator from `tmp/phase16-round23/orch/r23_spec.txt`, which `r23_spec_build.py` built from
  `r23_spec_src.txt`, and from `pass_r23_template.py.txt`, all kept there.

## Round 24 (archived 2026-11-03)

- **Lanes:** `a` = Lane 16P-R24A, `b` = Lane 16P-R24B.
- **Blob listings:** round 23's, and juniper-ml `da8a682d`.
- **Excludes:**
  - lane `a`: `replay/*`, `replay_check/*`, `frozen_da8a/*`, `build/*`, `tbuild/*`, `arch49/*`, `adhoc_da8a/*`,
    `adhoc_7be6/*`, `handoffs_da8a/*`, `added63/*`, `g5before/*`, `counts/*` and `__pycache__/*`, and the copies
    `pass_r21.py`, `pass_r22.py`, `pass_r23.py`, `arch_*.py`, `show.py`, `r22_spec_build_copy.py`, `g5_tool.py`,
    `g5_check.py`, `gtmp_check.py`, `prescreen.py`, `e2e_finding_triage.py`, `adapter_25c5.py`, `adapter_63fe.py`,
    `cascor_*.py` and `cc_client_741c.py`;
  - lane `b`: `frozen/*`, `e2e_da8a/*`, `handoffs_da8a/*`, `adhoc_da8a/*`, `replay7/*` and `__pycache__/*`.
- **Printed:** `TOTAL archive=31 left-out-copies=0 excluded=5616 refused=0`, by its dry run and its real run alike,
  run by `r24_archive_lanes.py` through the orchestrator's wrapper; each run's printed summary went to
  `o/r24_archive_{dryrun,run}_stdout.txt`, and the wrapper's full outputs,
  `tmp/phase16-round24/r24_archive_{dryrun,run}.txt`, are byte-identical.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 5,616 excluded, 5,604
  are copies the listings recognise, and 12 are not. By blob id
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py`, given round 24's lanes through two links in
  `tmp/phase16-round24/orch/lanes_as_r14/` and the listings in `orch/listings/`, round 23's seven, `ab5eda6d`'s,
  cascor `d042de23`'s and cascor-client `741c8fb9`'s), 5 are copies: lane `a`'s three `cascor_*.py`, of cascor
  `d042de23`, its `cc_client_741c.py`, of cascor-client `741c8fb9`, and its `gtmp_check.py`, of `96c54b9f`. The other
  7 are not: lane `a`'s `build/tmp/phase16-round19/o/r19_wrap_{items,spans}.py`, its two `g5before/` probes,
  `r22_spec_build_copy.py` and `tbuild/tmp/phase16-round2{1,2}/o/r2{1,2}_spec_build.py`, byte copies of round 19's
  scratch tools, round 23's two pre-G5 probes (`tmp/phase16-round23/r23_g5_before_p0{6,8}.py.txt`), round 22's builder
  (twice) and round 21's.
- **Fixed:** the CodeQL fixer (`--round r24`) predicted 4 alerts in 4 files, lane `a`'s `p02`, `p10` and `p13` and
  lane `b`'s `p01`, and fixed all 4: `p13`'s unused `re` dropped, and `p02`'s `comment`, `p10`'s `ind` and lane `b`'s
  `p01`'s `tz` renamed. The prescreen is then silent on all 31, and all compile.
- **G5:** it passes on the 31 as written, so no rewrite and no hand edit was made, and the G5 account stays 93.
- **G-TMP:** 2 lines in 1 of the 31, by #2360's checker at its head `96c54b9f` with that head's baseline, run with
  `--root`: lane `b`'s `p03` (`:6`, a docstring, and `:13`, a pattern naming `/tmp/juniper-e2e`), recorded, not
  marked. They are among the lines #2360's baseline, regenerated once this PR is on `main`, is to list.
- **Markers:** pre-commit's `detect-private-key` passed on the 31 probes, run through
  `util/ad-hoc/2026-10-30_phase16_r20_o_r20_hook_on_list.py`. The round's four `reports/` files, the report archive
  and the three briefs, which the configuration's top-level `exclude` hides from every hook, hold none of the hook's
  ten markers whole; and the email and secret scan finds nothing in the 35 new files.
- **The orchestrator's own scripts:** of the reports and the probes, `r24_build_common_brief.py`, which assembled
  round 24's common brief from round 23's, and `r24_archive_reports.py` and `r24_archive_lanes.py`, which ran the
  report archive and the lane archive with its excludes; and of the pass, `r24_head_reflogs.py`, which read the eleven
  primaries' HEAD and `origin/main` reflogs as files, `r24_open_pr_paths.py`, which listed the open PRs' paths by
  `gh api` and counted those among the branch's, `r24_count_2360_vs_main.py` and `r24_main_overlap.py`, which
  re-derived #2360's conflicts and suite counts against `main` and the branch's overlap with it, `r24_para_sweep.py`,
  which searched the living documents with their paragraphs joined, `r24_show_lines.py` and `r24_grep_paths.py`, which
  displayed and searched cited lines, `r24_marker_scan.py`, round 23's marker scan repointed, `r24_spec_build.py`,
  round 23's builder with its comment's attribution put back, `r24_test_builder.py`, which tested it before use (T1
  rebuilding round 23's spec byte for byte, both its `max end` stops asserted in the builder's own stdout; T2 round
  22's; T3 and T4 the `>=0.6.0` cases, round 22's builder failing both, now asserted; T5 the builder's code parsing to
  round 23's), `r24_block_words.py`, which printed each built block's changed words, `r24_wrap_q.py` and
  `r24_replace_lines.py`, which wrapped the round-24 handoff's banner and this pass's docstring by the builder's rule
  and put the banner in place, `r24_width_gate.py`, which ran the width and backtick gate, `r24_compile_check.py`,
  which compiled the archived files with every `.pyc` under `tmp/phase16-round24/pyc/`, and `r24_build_pass.py`, which
  filled the record's, this section's and the docstring's figures before wrapping them, assembled the template and ran
  the generator; archived on 2026-11-03 as round 24's lane `o` from `tmp/phase16-round24/o/` (its `blobs` a link to
  round 24's): `TOTAL archive=19 left-out-copies=0 excluded=0 refused=0`, its full outputs,
  `o/r24_archive_{dryrun,run}.txt`, byte-identical. The prescreen predicts no alert in them, and all compile. G5 and
  G-TMP pass on them, neither finding a literal line (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_g5_gtmp_on_files.py`).
  The pass was generated by round 15's archived generator from `tmp/phase16-round24/orch/r24_spec.txt`, which
  `r24_spec_build.py` built from `r24_spec_src.txt`, and from `pass_r24_template.py.txt`, all kept there.

## Round 25 (archived 2026-11-04)

- **Lanes:** `a` = Lane 16P-R25A, `b` = Lane 16P-R25B.
- **Blob listings:** round 24's, and juniper-ml `c356c26c` (36, as the wrapper printed; round 26, Lane 16P-R26A's
  MINOR 1 and Lane 16P-R26B's MINOR 1).
- **Excludes:**
  - lane `a`: `replay/*`, `frozen_da8a/*`, `frozen_c356/*`, `build/*`, `tbuild/*`, `arch50/*`, `unfixed31/*`,
    `g5root/*`, `src_cascor/*`, `src_canopy/*`, `mut/*`, `pyc/*` and `__pycache__/*`, and the copies `pass_r24.py`,
    `arch_*.py`, `show.py`, `archiver.py`, `prescreen.py`, `e2e_finding_triage.py`, `excluded_by_content.py`,
    `unrecognised_by_blob.py`, `g5_gtmp_on_files.py` and `g5_check.py`;
  - lane `b`: `replay8/*`, `frozen_c356/*`, `scripts_c356/*`, `src/*` and `__pycache__/*`, and the copies
    `pass_r24.py` and `e2e_finding_triage.py`.
- **Printed:** `TOTAL archive=23 left-out-copies=0 excluded=177 refused=0`, by its dry run and its real run alike, run
  by `r25_archive_lanes.py` through the orchestrator's wrapper; each run's printed summary went to
  `o/r25_archive_{dryrun,run}_stdout.txt`, and the wrapper's full outputs,
  `tmp/phase16-round25/r25_archive_{dryrun,run}.txt`, are byte-identical.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 177 excluded, 160 are
  copies the listings recognise, and 17 are not. By blob id
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py`, given round 25's lanes through two links in
  `tmp/phase16-round25/orch/lanes_as_r14/` and the listings in `orch/listings/`, round 24's ten and `c356c26c`'s), 4
  are copies: lane `a`'s three `src_cascor/*_d042.py`, of cascor `d042de23`, and its
  `g5root/gtmp/tmp_path_literal_check_96c54b9f.py`, of `96c54b9f`. The other 13 are not: lane `a`'s
  `build/…/r19_wrap_{items,spans}.py` and `tbuild/…/r2{2,3}_spec_build.py`, byte copies of round 19's scratch tools
  and of rounds 22 and 23's builders, checked with `cmp`; its four `unfixed31/` rebuilds of round 24's CodeQL-fixed
  probes, the archiver's header without the fixer's edits; and its five `mut/` builders, mutated as deliberate
  controls.
- **Fixed:** the CodeQL fixer (`--round r25`) predicted 1 alert in 1 file, lane `b`'s `p07` (an `open()` outside a
  `with`), and fixed it; the pre-fix copy is in `tmp/phase16-round25/orch/pre_codeql/`. The prescreen is then silent
  on all 23, and all compile.
- **G5:** it refused 2 of the 23, lane `a`'s `p05` and lane `b`'s `p03`, each a home-directory literal in
  `ROOT = Path(…)` (`:10` and `:13` as the lanes wrote them, `:13` and `:16` as archived, `:14` and `:17` below the
  tool's marker line; round 26, Lane 16P-R26A's MINOR 2 and Lane 16P-R26B's NIT 2), which
  `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py` rewrote to `Path.home()` (its self-test 18 of 18); its
  `--reverse` restores both exactly (`tmp/phase16-round25/r25_g5_reverse_*.txt` against `r25_g5_before_*.py.txt`), so
  the G5 account becomes 95: the tool's 88 and seven by hand.
- **G-TMP:** no line in the 23, by #2360's checker with its baseline as at `96c54b9f`, the same files at its head
  `0b256139`, run with `--root`.
- **Markers:** pre-commit's `detect-private-key` passed on the 23 probes. The round's four `reports/` files, the
  report archive and the three briefs, which the configuration's top-level `exclude` hides from every hook, hold none
  of the hook's ten markers whole; and the email and secret scan finds nothing in the 27 new files.
- **The orchestrator's own scripts:** of the reports and the probes, `r25_build_common_brief.py`, which assembled
  round 25's common brief from round 24's, `r25_approval_records.py`, which printed the transcripts' records that
  carry a merge approval, by kind and never by text, and `r25_archive_reports.py` and `r25_archive_lanes.py`, which
  ran the report archive and the lane archive with its excludes; and of the pass, `r25_ask_sweep.py`, which listed
  every session's AskUserQuestion since 2026-10-25 with its answer, `r25_head_reflogs.py`, which read the eleven
  primaries' HEAD and `origin/main` reflogs as files, `r25_open_pr_paths.py`, which listed the open PRs' paths by
  `gh api` and counted those among the branch's, `r25_count_2360_vs_main.py` and `r25_main_overlap.py`, which
  re-derived #2360's conflicts and suite counts against `main` and the branch's overlap with it, `r25_para_sweep.py`,
  which searched the living documents with their paragraphs joined, `r25_show_lines.py` and `r25_grep_paths.py`, which
  displayed and searched cited lines, `r25_marker_scan.py`, round 24's marker scan repointed, `r25_spec_build.py`,
  round 24's builder with its docstring's round words moved, `r25_test_builder.py`, which tested it before use (T1
  rebuilding round 24's spec byte for byte, its `max end` stop asserted in the builder's own stdout; T2 round 23's; T3
  and T4 the `>=0.6.0` cases, round 22's builder failing both, each for its own reason, now asserted; T5 the builder's
  code parsing to round 24's), `r25_block_words.py`, which printed each built block's changed words, `r25_wrap_q.py`
  and `r25_replace_lines.py`, which wrapped the two new handoffs' banners and this pass's docstring by the builder's
  rule and put the banners in place, `r25_width_gate.py`, which ran the width and backtick gate,
  `r25_compile_check.py`, which compiled the archived files with every `.pyc` under `tmp/phase16-round25/pyc/`, and
  `r25_build_pass.py`, which filled the record's, this section's and the docstring's figures before wrapping them,
  assembled the template and ran the generator; archived on 2026-11-04 as round 25's lane `o` from
  `tmp/phase16-round25/o/` (its `blobs` a link to round 25's):
  `TOTAL archive=21 left-out-copies=0 excluded=0 refused=0`, its full outputs, `o/r25_archive_{dryrun,run}.txt`,
  byte-identical. The prescreen predicts no alert in them, and all compile. G5 passes on them, finding no literal
  line; G-TMP finds 1 line in 1 of them, `…_r25_o_r25_archive_reports.py`'s `:23`, a string of the report archive's
  header that names a leg's `/tmp` log, recorded, not marked, among the lines #2360's baseline, regenerated once this
  PR is on `main`, is to list (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_g5_gtmp_on_files.py`). The pass was generated
  by round 15's archived generator from `tmp/phase16-round25/orch/r25_spec.txt`, which `r25_spec_build.py` built from
  `r25_spec_src.txt`, and from `pass_r25_template.py.txt`, all kept there. Its gate script,
  `r25_rebuild_and_gate.bash`, which rebuilt and applied the pass, replayed it and ran the gates, a `.bash` the
  archiver does not take (it copies `*.py` only) and written after this archive, was archived by hand in round 26 as
  `2026-11-04_phase16_r25_o_r25_rebuild_and_gate.bash`; its marker scan read pre-commit-hooks v5.0.0's
  `detect_private_key.py` (`ls … | head -1`), not that of v6.0.0, the pinned rev, whose ten markers are the same
  (round 26, Lane 16P-R26A's MINOR 3).

## Round 26 (archived 2026-11-04)

- **Lanes:** `a` = Lane 16P-R26A, `b` = Lane 16P-R26B.
- **Blob listings:** round 25's, and juniper-ml `1956d8d9` (37, as the wrapper printed).
- **Excludes:**
  - lane `a`: `replay/*`, `frozen_1956/*`, `build/*`, `tbuild/*`, `git_da8a/*`, `git_7be6/*`, `x1956/*`, `xc356/*`,
    `mut/*`, `triage/*`, `g5tool/*`, `pyc/*` and `__pycache__/*`, and the copies `pass_r25.py`, `arch_*.py`,
    `show.py`, `prescreen.py` and `block_words.py`;
  - lane `b`: `x/*`, `replay/*`, `frozen1956/*`, `cnt/*`, `src_cascor/*`, `src_canopy/*` and `__pycache__/*`, and the
    copies `replay_pass_r25.py` and `triage_copy.py`.
- **Printed:** `TOTAL archive=31 left-out-copies=0 excluded=5894 refused=0`, by its dry run and its real run alike,
  run by `r26_archive_lanes.py` through the orchestrator's wrapper; each run's printed summary went to
  `o/r26_archive_{dryrun,run}_stdout.txt`, and the wrapper's full outputs,
  `tmp/phase16-round26/r26_archive_{dryrun,run}.txt`, are byte-identical.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 5,894 excluded, 5,874
  are copies the listings recognise, and 20 are not. By blob id
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py`, given round 26's lanes through two links in
  `tmp/phase16-round26/orch/lanes_as_r14/` and the listings in `orch/listings/`, round 25's 11 and `1956d8d9`'s), none
  of the 20 is a copy. 14 are byte copies of earlier rounds' scratch tools, checked with `cmp`
  (`tmp/phase16-round26/r26_unrecognised_cmp.txt`): lane `a`'s `build/…/r19_wrap_{items,spans}.py` and
  `tbuild/…/r2{2,4}_spec_build.py`, and ten unmutated companions in its `mut/`. The other 6 are its `mut/` builders
  mutated as deliberate controls: `r22_raises` and `r22_stops_full`, of round 22's, and
  `r25_{comment,func_doc,no_gt,width_off}`, of round 25's.
- **Fixed:** the CodeQL fixer (`--round r26`, `TMPDIR` set) predicted 4 alerts in 3 files and fixed them: lane `a`'s
  `g5_markers` (`key` to `_key`) and `win_check` (`body` and `comment` to `_body` and `_comment`), and lane `b`'s
  `p11` (its unused `import json` dropped); the pre-fix copies of all 31 are in
  `tmp/phase16-round26/orch/pre_codeql/`. The prescreen is then silent on all 31, and all compile.
- **G5:** no literal line in the 31, so no rewrite, and the G5 account stays 95.
- **G-TMP:** 6 lines in 2 of the 31, lane `b`'s `p01_leg_starts` and `p01b_leg_env` (`:10`, `:19` and `:63` of each),
  the first two naming `/tmp/juniper-e2e` and the third, a comment, a `/tmp` path, all for reads by `stat` only (round
  27, Lane 16P-R27B's NIT 7), by #2360's checker with its baseline as at `0b256139`, run with `--root`; recorded, not
  marked, among the lines #2360's baseline, regenerated once this PR is on `main`, is to list.
- **Markers:** pre-commit's `detect-private-key` passed on the 31 probes. The round's four `reports/` files, the
  report archive and the three briefs, which the configuration's top-level `exclude` hides from every hook, hold none
  of the hook's ten markers whole (read from the pinned v6.0.0's copy); and the email and secret scan finds nothing in
  the 35 new files.
- **The orchestrator's own scripts:** of the reports and the probes, `r26_copy_tools.py`, which copied round 25's
  tools with their paths and names repointed, `r26_build_common_brief.py`, which assembled round 26's common brief
  from round 25's, `r26_agent_launches.py`, which printed round 25's lane launches so that round 26's were made the
  same way, `r26_session_activity.py` and `r26_session_cmds.py`, which summarised a transcript's records and the
  archive and scan commands it ran, `r26_approval_records.py`, which printed the transcripts' records that carry a
  merge approval, by kind and never by text, `r26_ask_sweep.py` and `r26_ask_options.py`, which listed every session's
  AskUserQuestion since 2026-10-25 with its answer and printed one question's options as asked, `r26_rewrap_item.py`,
  which rewrapped list items of the briefs and their sources by the builder's rule, and `r26_archive_reports.py` and
  `r26_archive_lanes.py`, which ran the report archive and the lane archive with its excludes; and of the pass,
  `r26_head_reflogs.py`, which read the eleven primaries' HEAD and `origin/main` reflogs as files,
  `r26_open_pr_paths.py` and `r26_2360_shared.py`, which listed the open PRs' paths by `gh api`, counted those among
  the branch's and listed the PRs that share a path with #2360, `r26_count_2360_vs_main.py` and `r26_main_overlap.py`,
  which re-derived #2360's conflicts and suite counts against `main` and the branch's overlap with it,
  `r26_para_sweep.py`, which searched the living documents with their paragraphs joined, `r26_show_lines.py` and
  `r26_grep_paths.py`, which displayed and searched cited lines, `r26_marker_scan.py`, round 25's marker scan
  repointed, `r26_spec_build.py`, round 25's builder with its docstring's round words moved, `r26_test_builder.py`,
  which tested it before use (T1 rebuilding round 25's spec byte for byte, its `max end` stop asserted in the
  builder's own stdout; T2 round 24's; T3 and T4 the `>=0.6.0` cases, round 22's builder failing both, each for its
  own reason, T3 printing the values observed; T5 the builder's code parsing to round 25's), `r26_block_words.py`,
  which printed each built block's changed words, `r26_wrap_q.py` and `r26_replace_lines.py`, which wrapped the two
  new handoffs' banners and this pass's docstring by the builder's rule and put the banners in place,
  `r26_width_gate.py`, which ran the width and backtick gate, `r26_compile_check.py`, which compiled the archived
  files with every `.pyc` under `tmp/phase16-round26/pyc/`, `r26_build_pass.py`, which filled the record's, this
  section's and the docstring's figures before wrapping them, assembled the template and ran the generator, and
  `r26_archive_bash.py`, which archived the two gate scripts by hand; archived on 2026-11-04 as round 26's lane `o`
  from `tmp/phase16-round26/o/` (its `blobs` a link to round 26's), twice: the first run (23:45:19Z dry, 23:45:36Z
  real) was given a label of 469 characters, which put each file's first header line at 531, over 512, and was set
  aside with its outputs, the fixer's copies and its hand copy of round 26's gate script,
  `archived/2026-11-04_phase16_r26_o_r26_rebuild_and_gate.bash` (23:46:32Z; its first header line 531, its third 171),
  in `tmp/phase16-round26/orch/o_archive_first/` (round 28, Lane 16P-R28B's NIT 6); the second (23:50:48Z), with a
  435-character label (497), printed `TOTAL archive=29 left-out-copies=0 excluded=0 refused=0`, its full outputs,
  `o/r26_archive_{dryrun,run}.txt`, byte-identical. Its 29 files differ from the first run's in their first header
  line only; their second and third header lines, 106 to 118 and 111 characters, were the same in both runs, so
  `bec1f529`'s freeze message, whose "put every header line at 531" cannot change, holds for the first line only
  (round 27, Lane 16P-R27A's MINOR 2 and Lane 16P-R27B's NIT 7). The CodeQL fixer then predicted 4 alerts in 4 of
  them, `r26_agent_launches.py`, `r26_ask_options.py`, `r26_session_activity.py` and `r26_session_cmds.py`, each an
  `open()` outside a `with`, and fixed them (the pre-fix copies in `tmp/phase16-round26/orch/pre_codeql_o/`), after
  which the prescreen is silent on them, and all compile. G5 and G-TMP pass on them, neither finding a literal line
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_g5_gtmp_on_files.py`). Its two gate scripts, `r25_rebuild_and_gate.bash`
  and `r26_rebuild_and_gate.bash`, `.bash` files the archiver does not take, were archived by hand by
  `r26_archive_bash.py` as `2026-11-04_phase16_r25_o_r25_rebuild_and_gate.bash` and
  `2026-11-04_phase16_r26_o_r26_rebuild_and_gate.bash`, each under the archiver's three header lines, the third naming
  the hand copy, with a file-wide `# shellcheck disable=SC2046` as a fourth on round 25's, whose three unquoted
  command substitutions pre-commit's shellcheck hook (v0.10.0.1, `--severity=warning`) would refuse; round 26's,
  written with arrays, needs none, and reads the `detect_private_key.py` of the rev the configuration pins, v6.0.0, by
  pre-commit's `db.db` (Lane 16P-R26A's MINOR 3). The pass was generated by round 15's archived generator from
  `tmp/phase16-round26/orch/r26_spec.txt`, which `r26_spec_build.py` built from `r26_spec_src.txt`, and from
  `pass_r26_template.py.txt`, all kept there.

## Round 27 (archived 2026-11-04)

- **Lanes:** `a` = Lane 16P-R27A, `b` = Lane 16P-R27B.
- **Blob listings:** round 26's, and juniper-ml `bec1f529` (38, as the wrapper printed).
- **Excludes:**
  - lane `a`: `ex/*`, `replay/*`, `frozen_bec1/*`, `x1956/*`, `xc356/*`, `xda8a/*`, `arch/*`, `r26paths/*`, `sc/*`,
    `triage/*`, `cnt/*`, `build/*`, `tbuild/*`, `tbuild_raise/*`, `tbuild_grow2/*`, `gh/*` and `__pycache__/*`;
  - lane `b`: `ext_bec/*`, `ext_1956/*`, `cnt/*`, `arch_r26/*`, `replay/*`, `replay_bec/*`, `gate/*`, `triage/*` and
    `__pycache__/*`.
- **Printed:** `TOTAL archive=32 left-out-copies=0 excluded=270 refused=0`, by its dry run and its real run alike, run
  by `r27_archive_lanes.py` through the orchestrator's wrapper; each run's printed summary went to
  `o/r27_archive_{dryrun,run}_stdout.txt`, and the wrapper's full outputs,
  `tmp/phase16-round27/r27_archive_{dryrun,run}.txt`, are byte-identical.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 270 excluded, 266 are
  copies the listings recognise, and 4 are not. By blob id
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py`, given round 27's lanes through two links in
  `tmp/phase16-round27/orch/lanes_as_r14/` and the listings in `orch/listings/`, round 26's 12 and `bec1f529`'s), none
  of the 4 is a copy. 2 are byte copies of round 19's scratch tools, checked with `cmp`
  (`tmp/phase16-round27/r27_unrecognised_cmp.txt`): lane `a`'s `build/…/r19_wrap_{items,spans}.py`. The other 2 are
  its `tbuild_raise/` and `tbuild_grow2/` `r22_spec_build.py`, round 22's builder mutated as deliberate controls.
- **Fixed:** the CodeQL fixer (`--round r27`, `TMPDIR` set) predicted 1 alert in 1 file and fixed it: lane `a`'s
  `cites` (`text` to `_text`); the pre-fix copies of all 32 are in `tmp/phase16-round27/orch/pre_codeql/`. The
  prescreen is then silent on all 32, and all compile.
- **G5:** 2 refused, lane `a`'s `reflogs` and lane `b`'s `q01_reflogs`, each a `ROOT = Path(…)` naming the home
  directory (`:11` and `:12` as the lanes wrote them, `:14` and `:15` as archived, `:15` and `:16` below the tool's
  marker line), rewritten by the tool (self-test 18 of 18), whose `--reverse` restores both exactly
  (`tmp/phase16-round27/r27_g5_reverse_*.txt` against `r27_g5_before_*.py.txt`); the G5 account becomes 97 (90 by the
  tool, seven by hand).
- **G-TMP:** no line in the 32, by #2360's checker with its baseline as at `0b256139`, run with `--root`.
- **Markers:** pre-commit's `detect-private-key` passed on the 32 probes. The round's four `reports/` files, the
  report archive and the three briefs, which the configuration's top-level `exclude` hides from every hook, hold none
  of the hook's ten markers whole (read from the pinned v6.0.0's copy); and the email and secret scan finds nothing in
  the 36 new files.
- **The orchestrator's own scripts:** of the reports and the probes, `r27_copy_tools.py`, which copied round 26's
  tools with their paths and names repointed, `r27_build_common_brief.py`, which assembled round 27's common brief
  from round 26's, `r27_agent_launches.py`, which printed round 26's lane launches so that round 27's were made the
  same way, `r27_session_activity.py` and `r27_session_cmds.py`, which summarised a transcript's records and the
  archive and scan commands it ran, `r27_approval_records.py`, which printed the transcripts' records that carry a
  merge approval, by kind and never by text, `r27_ask_sweep.py` and `r27_ask_options.py`, which listed every session's
  AskUserQuestion since 2026-10-25 with its answer and printed one question's options as asked, `r27_rewrap_item.py`,
  which rewrapped list items of the briefs and their sources by the builder's rule, and `r27_archive_reports.py` and
  `r27_archive_lanes.py`, which ran the report archive and the lane archive with its excludes; and of the pass,
  `r27_head_reflogs.py`, which read the eleven primaries' HEAD and `origin/main` reflogs as files,
  `r27_open_pr_paths.py` and `r27_2360_shared.py`, which listed the open PRs' paths by `gh api`, counted those among
  the branch's and listed the PRs that share a path with #2360, `r27_count_2360_vs_main.py` and `r27_main_overlap.py`,
  which re-derived #2360's conflicts and suite counts against `main` and the branch's overlap with it,
  `r27_para_sweep.py`, which searched the living documents with their paragraphs joined, `r27_show_lines.py` and
  `r27_grep_paths.py`, which displayed and searched cited lines, `r27_marker_scan.py`, round 26's marker scan
  repointed, `r27_spec_build.py`, round 26's builder with its docstring's round words moved and its account of that
  move corrected (Lane 16P-R27A's NIT 8), `r27_test_builder.py`, which tested it before use (T1 rebuilding round 26's
  spec byte for byte, every window's stop the one round 26's build printed; T2 round 25's, its `max end` stop asserted
  in the builder's own stdout; T3 and T4 the `>=0.6.0` cases, round 22's builder failing both, each for its own
  reason, T3 printing the values observed; T5 the builder's code parsing to round 26's), `r27_block_words.py`, which
  printed each built block's changed words, `r27_wrap_q.py` and `r27_replace_lines.py`, which wrapped the new
  handoff's banner and this pass's docstring by the builder's rule and put the banner in place, `r27_width_gate.py`,
  which ran the width and backtick gate, `r27_compile_check.py`, which compiled the archived files with every `.pyc`
  under `tmp/phase16-round27/pyc/`, `r27_build_pass.py`, which filled the record's, this section's and the docstring's
  figures before wrapping them, assembled the template and ran the generator, and `r27_archive_bash.py`, which
  archived the gate script by hand, round 26's with its third header line naming the round it is given; archived on
  2026-11-06 as round 27's lane `o` from `tmp/phase16-round27/o/` (its `blobs` a link to round 27's), twice: the first
  run (10:07:24Z dry, 10:07:33Z real) took `r27_archive_bash.py` as it was copied from round 26's, which wrote round
  26 into a hand copy's third header line whatever round it was given, so once the tool named the round it is given
  that run, its outputs, its fixed files, the fixer's copies and its hand copy of the gate script,
  `archived/2026-11-06_phase16_r27_o_r27_rebuild_and_gate.bash` (10:07:50Z), whose third header line names round 26,
  were set aside in `tmp/phase16-round27/orch/o_archive_first/` (round 28, Lane 16P-R28B's NIT 6); the second
  (10:08:38Z), with the same 434-character label (496), its files equal to the first run's but for
  `r27_archive_bash.py`, printed `TOTAL archive=29 left-out-copies=0 excluded=0 refused=0`, its full outputs,
  `o/r27_archive_{dryrun,run}.txt`, byte-identical. The CodeQL fixer then predicted 4 alerts in 4 of them,
  `r27_agent_launches.py`, `r27_ask_options.py`, `r27_session_activity.py` and `r27_session_cmds.py`, each an `open()`
  outside a `with`, and fixed them (the pre-fix copies in `tmp/phase16-round27/orch/pre_codeql_o/`), after which the
  prescreen is silent on them, and all compile. G5 and G-TMP pass on them, neither finding a literal line
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_g5_gtmp_on_files.py`). Its gate script, `r27_rebuild_and_gate.bash`, a
  `.bash` file the archiver does not take, was archived by hand by `r27_archive_bash.py` as
  `2026-11-06_phase16_r27_o_r27_rebuild_and_gate.bash`, under the archiver's three header lines, the third naming the
  hand copy; written with arrays, as round 26's was, it needs no `shellcheck disable` line. The pass was generated by
  round 15's archived generator from `tmp/phase16-round27/orch/r27_spec.txt`, which `r27_spec_build.py` built from
  `r27_spec_src.txt`, and from `pass_r27_template.py.txt`, all kept there.

## Round 28 (archived 2026-11-06)

- **Lanes:** `a` = Lane 16P-R28A, `b` = Lane 16P-R28B.
- **Blob listings:** round 27's, and juniper-ml `c5e1a1bb` (39, as the wrapper printed).
- **Excludes:**
  - lane `a`: `replay/*`, `bec1tree/*`, `bec1/*`, `c5e1/*`, `x1956/*`, `build27/*`, `testroot/*`, `testroot_mut/*`,
    `arch61/*`, `adhoc_c5e1/*`, `handoffs/*`, `rep4/*`, `r26o/*`, `g5rev/*`, `preg5/*`, `ban/*`, `sc/*`, `triage/*`,
    `pyc61/*` and `__pycache__/*`, and the copies `arch_*.py`, `pass_r25.py`, `pass_r26.py`, `pass_r27.py`,
    `archiver.py`, `g5tool.py`, `prescreen.py`, `triage.py`, `show.py`, `p1wave.py`, `r26b_p01.py` and `r26b_p01b.py`;
  - lane `b`: `c5e1/*`, `bec1/*`, `ext_c5e1/*`, `replay/*`, `tools/*`, `r26o_frozen/*`, `r27o_frozen/*` and
    `__pycache__/*`, and the copy `pass27_copy.py`.
- **Printed:** `TOTAL archive=26 left-out-copies=0 excluded=6211 refused=0`, by its dry run and its real run alike,
  run by `r28_archive_lanes.py` through the orchestrator's wrapper; each run's printed summary went to
  `o/r28_archive_{dryrun,run}_stdout.txt`, and the wrapper's full outputs,
  `tmp/phase16-round28/r28_archive_{dryrun,run}.txt`, are byte-identical.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`): of the 6,211 excluded, 6,202
  are copies the listings recognise, and 9 are not. By blob id
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py`, given round 28's lanes through two links in
  `tmp/phase16-round28/orch/lanes_as_r14/` and the listings in `orch/listings/`, round 27's 13 and `c5e1a1bb`'s), none
  of the 9 is a copy. All 9 are byte copies of scratch files, checked with `cmp`
  (`tmp/phase16-round28/r28_unrecognised_cmp.txt`): lane `a`'s `build27/…/r19_wrap_{items,spans}.py`, its `testroot/`
  and `testroot_mut/` copies of `r22_spec_build.py` and `r26_spec_build.py`, and its `preg5/` copies of round 27's
  three pre-fix probes, `cites`, `reflogs` and `q01_reflogs`, which equal round 27's `orch/pre_codeql/` copies.
- **Fixed:** the CodeQL fixer (`--round r28`, `TMPDIR` set) predicted 15 alerts in 7 files and fixed them: lane `a`'s
  `count_probes` (an unused global, `other_headers` to `_other_headers`) and `win_check` (two unused locals, `ind_ok`
  and `st`), and lane `b`'s `p02_pack_sim` (two `open()` outside a `with`, and two unused locals, `sha` and `typ`),
  `p04_item29_words` (one `open()`), `p06_open_pr_paths` (three), `p07_claim_sweep` (one) and `p09_handoff_lists`
  (three); the pre-fix copies of all 26 are in `tmp/phase16-round28/orch/pre_codeql/`. The prescreen is then silent on
  all 26, and all compile.
- **G5:** no literal line in the 26, so the G5 account stays 97 (90 by the tool, seven by hand).
- **G-TMP:** no line in the 26, by #2360's checker with its baseline as at `0b256139`, run with `--root`.
- **Markers:** pre-commit's `detect-private-key` passed on the 26 probes. The round's four `reports/` files, the
  report archive and the three briefs, which the configuration's top-level `exclude` hides from every hook, hold none
  of the hook's ten markers whole (read from the pinned v6.0.0's copy); and the email and secret scan finds nothing in
  the 30 new files.
- **The orchestrator's own scripts:** of the reports and the probes, `r28_copy_tools.py`, which copied round 27's
  tools with their paths and names repointed, `r28_build_common_brief.py`, which assembled round 28's common brief
  from round 27's, `r28_agent_launches.py`, which printed round 27's lane launches so that round 28's were made the
  same way, `r28_session_activity.py` and `r28_session_cmds.py`, which summarised a transcript's records and the
  archive and scan commands it ran, `r28_approval_records.py`, which printed the transcripts' records that carry a
  merge approval, by kind and never by text, `r28_ask_sweep.py` and `r28_ask_options.py`, which listed every session's
  AskUserQuestion since 2026-10-25 with its answer and printed one question's options as asked, `r28_rewrap_item.py`,
  which rewrapped list items of the briefs and their sources by the builder's rule, and `r28_archive_reports.py` and
  `r28_archive_lanes.py`, which ran the report archive and the lane archive with its excludes; and of the pass,
  `r28_head_reflogs.py`, which read the eleven primaries' HEAD and `origin/main` reflogs as files,
  `r28_open_pr_paths.py` and `r28_2360_shared.py`, which listed the open PRs' paths by `gh api`, counted those among
  the branch's and listed the PRs that share a path with #2360, `r28_count_2360_vs_main.py` and `r28_main_overlap.py`,
  which re-derived #2360's conflicts and suite counts against `main` and the branch's overlap with it, `r28_facts.py`,
  which read every fact since the freeze in one run, the legs' guards among them, `r28_fill_facts.py`, which filled
  round 28's own figures, the final facts and lane `o`'s, into the record's and this section's sources from their
  templates, `r28_o13_told.py` and `r28_transcript_grep.py`, which searched the plan's arc's and other sessions'
  transcripts for O13, the pulls of 2026-11-06, the fetches and the merge of #2467, `r28_pass_checks.py`, which
  re-derived the CodeQL fixes, the earlier send to the plan's arc, the round-27 reports-in handoff's open PRs, the
  report archive's long lines and the kept ask sweeps, `r28_ctx.py`, which searched the living documents with their
  lines joined, `r28_para_sweep.py`, which searched them with their paragraphs joined, `r28_show_lines.py` and
  `r28_grep_paths.py`, which displayed and searched cited lines, `r28_marker_scan.py`, round 27's marker scan
  repointed, `r28_spec_build.py`, round 27's builder with its docstring's round words moved and its paragraph on that
  move rewritten, `r28_test_builder.py`, which tested it before use, its output kept in
  `orch/r28_test_builder_stdout.txt` before the first build (T1 rebuilding round 27's spec byte for byte, every
  window's stop the one round 27's build printed; T2 round 26's likewise; T2b round 25's, its `max end` stop asserted
  in the builder's own stdout; T3 and T4 the `>=0.6.0` cases, round 22's builder failing both, each for its own
  reason, T3 printing the values observed; T5 the builder's code parsing to round 27's), `r28_block_words.py`, which
  printed each built block's changed words, `r28_wrap_q.py` and `r28_replace_lines.py`, which wrapped the new
  handoff's banner, h1025's new Remaining step and this pass's docstring by the builder's rule and put the banner in
  place, `r28_width_gate.py`, which ran the width and backtick gate, `r28_compile_check.py`, which compiled the
  archived files with every `.pyc` under `tmp/phase16-round28/pyc/`, `r28_build_pass.py`, which filled the record's,
  this section's and the docstring's figures before wrapping them, assembled the template and ran the generator, and
  `r28_archive_bash.py`, which archived the gate script by hand, naming the round it is given; archived on 2026-11-06
  as round 28's lane `o` from `tmp/phase16-round28/o/` (its `blobs` a link to round 28's), with a 434-character label
  (496; a first dry run with a 459-character label, its header line at 521, wrote nothing and was redone, the dry run
  at 13:46:10Z and the real one at 13:46:17Z), which printed
  `TOTAL archive=35 left-out-copies=0 excluded=0 refused=0`, its full outputs, `o/r28_archive_{dryrun,run}.txt`,
  byte-identical. The CodeQL fixer then predicted 5 alerts in 5 of them, `r28_agent_launches.py`,
  `r28_ask_options.py`, `r28_ctx.py`, `r28_session_activity.py` and `r28_session_cmds.py`, each an `open()` outside a
  `with`, and fixed them (the pre-fix copies in `tmp/phase16-round28/orch/pre_codeql_o/`), after which the prescreen
  is silent on them, and all compile. G5 and G-TMP pass on them, neither finding a literal line
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_g5_gtmp_on_files.py`). Its gate script, `r28_rebuild_and_gate.bash`, a
  `.bash` file the archiver does not take, was archived by hand by `r28_archive_bash.py` as
  `2026-11-06_phase16_r28_o_r28_rebuild_and_gate.bash`, under the archiver's three header lines, the third naming the
  hand copy and round 28; written with arrays, as round 27's was, it needs no `shellcheck disable` line. The pass was
  generated by round 15's archived generator from `tmp/phase16-round28/orch/r28_spec.txt`, which `r28_spec_build.py`
  built from `r28_spec_src.txt`, and from `pass_r28_template.py.txt`, all kept there.
- **Round 28's one-off, archived by hand in round 29:** `tmp/phase16-round28/orch/r28_main_3_edits.py`, written in
  `orch/` and run at 13:48:45Z, after lane `o`'s archive, moved four of round 28's sources, three of its pass's (the
  record's template, the docstring's source and `r28_src_rest.txt`) and the new banner's text (round 30, Lane
  16P-R30A's NIT 6), from `main`'s second merge to its third (juniper-ml#2482), which the final re-read at 13:47Z had
  found. It is not among lane `o`'s 35, and nothing above named it (round 29, Lane 16P-R29A's MINOR 3). Round 29
  archived it as `util/ad-hoc/2026-11-07_phase16_r28_o_r28_main_3_edits.py`, by `r29_archive_py_by_hand.py`, under the
  archiver's three header lines, built by its `header()`: the first gives round 28's lane-`o` label and the archive
  date, and the third names the hand copy and round 29. Its name carries that date, as every archived file's does,
  where the lane suggested `2026-11-06`. The prescreen predicts no alert in it, it parses, and G5 and G-TMP find no
  line in it.

## Round 29 (archived 2026-11-06)

- **Lanes:** `a` = Lane 16P-R29A, `b` = Lane 16P-R29B.
- **Blob listings:** round 28's, and juniper-ml `2c433c1b` (40, as the wrapper printed).
- **Excludes:**
  - lane `a`: `replay/*`, `ref2c43/*`, `c5e1/*`, `bec1/*`, `build/*`, `build_nocomma/*`, `fillroot/*`, `arch/*`,
    `arch61/*`, `arch_o/*`, `adhoc_2c43/*`, `adhoc_c5e1/*`, `handoffs_2c43/*`, `triage/*`, `sc/*`, `onefix/*`,
    `testroot/*`, `testroot_mut/*`, `pyc61/*` and `__pycache__/*`, and the copies `pass_r28.py`, `show.py`,
    `prescreen.py` and `r25_sweep_body.py`;
  - lane `b`: `at2c43/*`, `atc5e1/*`, `briefs/*`, `replay/*`, `m3/*` and `__pycache__/*`.
- **Printed:** `TOTAL archive=49 left-out-copies=0 excluded=6209 refused=0`, by its dry run and its real run alike,
  run by `r29_archive_lanes.py` through the orchestrator's wrapper; each run's printed summary went to
  `o/r29_archive_{dryrun,run}_stdout.txt`, and the wrapper's full outputs,
  `tmp/phase16-round29/r29_archive_{dryrun,run}.txt`, are byte-identical, as is the dry run's kept copy,
  `r29_archive_dryrun_kept.txt`.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`,
  `tmp/phase16-round29/r29_excluded_by_content.txt`): of the 6,209 excluded, 6,197 are copies the listings recognise,
  and 12 are not. By blob id (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py`, given round 29's
  lanes through two links in `tmp/phase16-round29/orch/lanes_as_r14/` and the listings in `orch/listings/`, round 28's
  14 and `2c433c1b`'s; `tmp/phase16-round29/r29_unrecognised_by_blob.txt`), none of the 12 is a copy. Ten are byte
  copies of scratch files, checked by `r29_unrecognised_cmp.py` (`tmp/phase16-round29/r29_unrecognised_cmp.txt`): lane
  `a`'s `build/` and `build_nocomma/` copies of `r19_wrap_{items,spans}.py`, its `onefix/` copy of
  `r28_main_3_edits.py`, its `r25_sweep_body.py`, a copy of `tmp/phase16-round25/o/r25_ask_sweep.py`, and its
  `testroot/` and `testroot_mut/` copies of `r22_spec_build.py` and `r27_spec_build.py`. The other two are lane `a`'s
  own variants (`tmp/phase16-round29/r29_unrecognised_two_diffs.txt`):
  `build/…/2026-11-06_phase16_ledger_round28_corrections.py`, round 28's pass rebuilt with the figures passed with
  commas, which differs from the frozen pass at `:114-115` only, and `testroot_mut/…/r28_spec_build.py`, round 28's
  archived builder with one mutation at `:170`, the lane's control.
- **Fixed:** the prescreen predicted 5 alerts in 5 of lane `a`'s probes; the CodeQL fixer refused its first run, since
  one of the five is a statement with no effect (`win_check` `:114` in the pre-fix copy, `:111` as the lane wrote it
  and `:115` as archived; round 30, Lane 16P-R30A's NIT 9), a rule it does not handle, and changed nothing; the
  orchestrator commented that line out, keeping its text, after copying all 49 to
  `tmp/phase16-round29/orch/pre_codeql/`; the fixer then fixed 5 alerts in 5 files, lane `a`'s `plan_lines` and
  `rebuild61` (each an unused global), `plan_o13_now` (an unused import), `shape` (an unused local) and `win_check`
  (`ind` to `_ind`), after which the prescreen is silent on all 49, and all compile.
- **G5:** one literal line, lane `a`'s `reflogs` `:16` as first archived (`:13` as the lane wrote it and `:17` as
  rewritten, below the tool's marker line; round 30, Lane 16P-R30A's MINOR 1), rewritten by the tool (self-test 18 of
  18), which `--reverse` restores exactly (`tmp/phase16-round29/r29_g5_reverse_a_reflogs.txt` against
  `r29_g5_before_a_reflogs.py.txt`), so the G5 account becomes 98 (91 by the tool, seven by hand).
- **G-TMP:** no line in the 49, by #2360's checker with its baseline as at `0b256139`, run with `--root`.
- **Markers:** pre-commit's `detect-private-key` passed on the 49 probes
  (`tmp/phase16-round29/r29_detect_private_key.txt`). The round's four `reports/` files, the report archive and the
  three briefs, which the configuration's top-level `exclude` hides from every hook, hold none of the hook's ten
  markers whole (read from the pinned v6.0.0's copy; `r29_marker_scan_reports.txt`); and the email and secret scan
  finds nothing in the 53 new files (`r29_email_secret_scan_archive.txt`).
- **The orchestrator's own scripts:** the tools that `r29_copy_tools.py` copied from round 28's, each with its paths
  and names moved to round 29, those the session that ran round 29 used (`r29_archive_reports.py` and
  `r29_archive_lanes.py`, which ran the report archive and the lane archive, and, for the briefs,
  `r29_build_common_brief.py` and `r29_rewrap_item.py`, with its own `r29_rewrap_briefs.py` and
  `r29_rewrap_common.py`, which rewrapped round 29's lane briefs' numbered items, Lane 16P-R29A's item 2 left out, and
  its common brief's new list items by the builder's rule, the rest left as sent; round 30, Lane 16P-R30A's MINOR 2),
  and those this pass used: `r29_move_tools.py`, which moved the copied pass tools one round on (32 replacements in
  six files, each required to match once; its output in `orch/r29_move_tools_stdout.txt`), the pass's file set then
  cut by hand to the eight its spec uses, with the build tool's docstring and the gate script's comment, which the
  move tool had given ten files, set to eight by hand (round 30, Lane 16P-R30A's NIT 1), `r29_test_builder.py`, which
  tested the builder before use, `r29_unrecognised_cmp.py`, which compared the twelve unrecognised files with scratch
  files byte for byte, `r29_archive_py_by_hand.py`, which archived round 28's one-off, `r29_facts.py` and
  `r29_fill_facts.py`, which read every fact since the freeze in one run and filled round 29's own figures into the
  record's and this section's sources, `r29_head_reflogs.py`, `r29_open_pr_paths.py`, `r29_2360_shared.py`,
  `r29_count_2360_vs_main.py` and `r29_main_overlap.py`, which those facts run, `r29_marker_scan.py`,
  `r29_short_lines.py`, which listed the round-29 reports-in handoff's short lines and split code spans,
  `r29_spec_build.py`, `r29_wrap_q.py`, `r29_replace_lines.py`, `r29_width_gate.py`, `r29_compile_check.py` and
  `r29_build_pass.py`, as round 28's were used, `r29_archive_o.py`, which ran this archive with its label read from
  `orch/r29_o_label.txt`, and `r29_archive_bash.py`, which archived the gate script by hand; archived on 2026-11-07 as
  round 29's lane `o` from `tmp/phase16-round29/o/` (its `blobs` a link to round 29's), with a 403-character label,
  which printed `TOTAL archive=42 left-out-copies=0 excluded=0 refused=0`, its full outputs,
  `o/r29_archive_{dryrun,run}.txt`, byte-identical. The CodeQL fixer then predicted 5 alerts in 5 of them,
  `r29_agent_launches.py`, `r29_ask_options.py`, `r29_ctx.py`, `r29_session_activity.py` and `r29_session_cmds.py`,
  each an `open()` outside a `with`, as round 28's five were, and fixed them (the pre-fix copies in
  `tmp/phase16-round29/orch/pre_codeql_o/`), after which the prescreen is silent on them, and they and the one-off's
  hand copy all compile (`orch/r29_o_compile.txt`). G5 and G-TMP pass on them, neither finding a literal line
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_g5_gtmp_on_files.py`). A gate run after lane `o`'s archive, its output
  overwritten (round 30, Lane 16P-R30A's NIT 8), found two lines of `r29_move_tools.py`, 740 and 718 characters, over
  512; each was split by an explicit `+`, in the source and the archived copy alike, so the archived body still equals
  the source, and its first form is the copy in `pre_codeql_o/`. Its gate script, `r29_rebuild_and_gate.bash`, a
  `.bash` file the archiver does not take, was archived by hand by `r29_archive_bash.py` as
  `2026-11-07_phase16_r29_o_r29_rebuild_and_gate.bash`, under the archiver's three header lines, the third naming the
  hand copy and round 29. Of lane `o`'s 42 scripts and its gate script, 24 were invoked by name in a Bash command in
  the two sessions' transcripts (the class of round 31, Lane 16P-R31A's NIT 9), among them `r29_transcript_grep.py`,
  which the list above leaves out (it found the plan's arc's message naming #2498 and its acknowledgement, kept as
  `pass_facts/r29_2498_messages.txt`, at 2026-11-06 14:08:48Z); six ran only through `r29_facts.py` or the gate
  script; and 13 never ran: `r29_agent_launches.py`, `r29_approval_records.py`, `r29_ask_options.py`,
  `r29_ask_sweep.py` (round 25's archived sweep ran instead), `r29_block_words.py`, `r29_ctx.py`, `r29_grep_paths.py`,
  `r29_o13_told.py`, `r29_para_sweep.py`, so the citation sweep that the round-29 reports-in handoff's step 4 asks for
  never ran, `r29_pass_checks.py`, `r29_session_activity.py`, `r29_session_cmds.py` and `r29_show_lines.py` (round 30,
  Lane 16P-R30A's NIT 11; `tmp/phase16-round30/orch/r30_r29_tools_run.txt`). The pass was generated by round 15's
  archived generator from `tmp/phase16-round29/orch/r29_spec.txt`, which `r29_spec_build.py` built from
  `r29_spec_src.txt`, and from `pass_r29_template.py.txt`, all kept there.

## Round 30 (archived 2026-11-07)

- **Lanes:** `a` = Lane 16P-R30A, `b` = Lane 16P-R30B.
- **Blob listings:** round 29's, and juniper-ml `63129d40` (41, as the wrapper printed).
- **Excludes:**
  - lane `a`: `replay/*`, `at6312/*`, `base2c43/*`, `buildroot/*`, `testroot/*`, `testroot_mut/*`, `fillroot/*`,
    `c5e1/*`, `briefs27/*`, `briefs29/*`, `recon_cm/*`, `f6/arch/*`, `f6/diffs/*`, `f6/fixer_test/*`,
    `f6/fixer_test_o/*`, `f7/post/*`, `f7/x/*` and `__pycache__/*`, and the copies `pass_r28.py`, `pass_r29.py`,
    `r28_build_pass_archived.py`, `r29_build_pass_archived.py`, `r29_move_tools_archived.py`,
    `block_words_archived.py`, `show.py`, `triage.py`, `count_2360.py`, `r29_a_reflogs_archived.py`, `f6/prescreen.py`
    and `f6/codeql_fixer.py`;
  - lane `b`: `ext/*`, `x92/*`, `xtri/*`, `ref6312/*`, `replay/*` and `__pycache__/*`.
- **Printed:** `TOTAL archive=37 left-out-copies=0 excluded=325 refused=0`, by its dry run and its real run alike, run
  by `r30_archive_lanes.py` through the orchestrator's wrapper; each run's printed summary went to
  `o/r30_archive_{dryrun,run}_stdout.txt`, and the wrapper's full outputs,
  `tmp/phase16-round30/r30_archive_{dryrun,run}.txt`, are byte-identical, as is the dry run's kept copy,
  `r30_archive_dryrun_kept.txt`.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`,
  `tmp/phase16-round30/r30_excluded_by_content.txt`): of the 325 excluded, 318 are copies the listings recognise, and
  7 are not. By blob id (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py`, given round 30's lanes
  through two links in `tmp/phase16-round30/orch/lanes_as_r14/` and the 16 listings in `orch/listings/`, round 29's 15
  and `63129d40`'s; `tmp/phase16-round30/r30_unrecognised_by_blob.txt`), none of the 7 is a copy. Six are byte copies
  of scratch files, checked by `r30_unrecognised_cmp.py` (`tmp/phase16-round30/r30_unrecognised_cmp.txt`): lane `a`'s
  `buildroot/` copies of `r19_wrap_{items,spans}.py`, its fork's `f6/fixer_test/` copy of round 29's lane-`a`
  `reflogs` and `f6/fixer_test_o/` copy of `r29_move_tools.py`, both the pre-fix archived copies, and its `testroot/`
  and `testroot_mut/` copies of `r22_spec_build.py`. The seventh, lane `a`'s `recon_cm/move_tools_first.py`, is
  `r29_move_tools.py`'s first form, its pre-fix archived copy without the archiver's three header lines
  (`tmp/phase16-round30/r30_unrecognised_recon_diff.txt`, the lane's reconstruction).
- **Fixed:** the prescreen predicted 1 alert in 1 of the 37, lane `a`'s `a_f6_rebuild92` (`:68` in the pre-fix copy,
  `:65` as the lane wrote it and `:69` as archived, an unused local, `rest`; round 31, Lane 16P-R31B's NIT 2), which
  the CodeQL fixer renamed `_rest`, after all 37 were copied to `tmp/phase16-round30/orch/pre_codeql/`; the prescreen
  is then silent on the 37 (`tmp/phase16-round30/r30_prescreen_probes_after.txt`), and all compile
  (`r30_compile_probes.txt`).
- **G5:** no literal line in the 37 (`tmp/phase16-round30/r30_g5_gtmp_lanes.txt`), so no rewrite and no hand edit, and
  the G5 account stays 98 (91 by the tool, seven by hand).
- **G-TMP:** no line in the 37, by #2360's checker with its baseline as at `0b256139`, run with `--root`.
- **Markers:** pre-commit's `detect-private-key` passed on the 37 probes
  (`tmp/phase16-round30/r30_detect_private_key.txt`). The round's four `reports/` files, the report archive and the
  three briefs, which the configuration's top-level `exclude` hides from every hook, hold none of the hook's ten
  markers whole (read from the pinned v6.0.0's copy; `r30_marker_scan_reports.txt`); and the email and secret scan of
  the 41 new files finds one email shape, at the report archive's `:140`, GitHub's ssh target named in Lane 16P-R30A's
  Disclosures, not an address, and no secret shape (`r30_email_secret_scan_archive.txt`).
- **The orchestrator's own scripts:** the tools that `r30_copy_tools.py` copied from round 29's, each with its paths
  and names moved to round 30, and the new ones the session that ran round 30 wrote, `r30_copy_tools.py` (written by
  hand; round 31, Lane 16P-R31A's NIT 4), `r30_prompt_records.py`, `r30_record_times.py`, `r30_window_heads.py`,
  `r30_brief_widths.py` and `r30_tools_run.py`; `r30_move_tools.py`, rewritten for this pass, moved six of the copied
  tools one round on (31 replacements, each required to match once; its output in `orch/r30_move_tools_stdout.txt`,
  the pre-move copies in `orch/pre_move/`), among them the build tool's file set, cut to the seven its spec uses, and
  `r30_replace_lines.py`, which now keeps a replacement's trailing blank line (Lane 16P-R30A's NIT 2); and, by hand
  before its first run in this pass, `r30_facts.py`'s reflog dates were extended to 2026-11-08. Of lane `o`'s 47
  scripts and its gate script, 30 were invoked by name in a Bash command in the two sessions' transcripts (round 31,
  Lane 16P-R31A's NIT 9), seven only through another (`r30_build_pass.py` and `r30_width_gate.py` through the gate
  script; `r30_main_overlap.py`, `r30_count_2360_vs_main.py`, `r30_open_pr_paths.py` and `r30_2360_shared.py` through
  `r30_facts.py`; `r30_rewrap_item.py` through `r30_rewrap_briefs.py` and `r30_rewrap_common.py`), and 11 never ran:
  `r30_approval_records.py`, `r30_archive_py_by_hand.py`, `r30_ask_options.py`, `r30_block_words.py`, `r30_ctx.py`,
  `r30_grep_paths.py`, `r30_o13_told.py`, `r30_pass_checks.py`, `r30_session_activity.py`, `r30_show_lines.py` and
  `r30_transcript_grep.py` (`r30_tools_run.py`, read before the final build, `orch/r30_r30_tools_run.txt`). The
  session that ran round 30 also ran Lane 16P-R30A's archived `util/ad-hoc/2026-11-07_phase16_r30_a_hand_breaks.py` on
  round 30's three briefs, for `orch/r30_briefs_hand_breaks.txt` (its transcript's line 1809, 2026-11-07 23:43:03Z;
  round 31, Lane 16P-R31A's NIT 5). Archived on 2026-11-08 as round 30's lane `o` from `tmp/phase16-round30/o/` (its
  `blobs` a link to round 30's), with a 442-character label, which printed
  `TOTAL archive=47 left-out-copies=0 excluded=0 refused=0`, its full outputs, `o/r30_archive_{dryrun,run}.txt`,
  byte-identical. The CodeQL fixer then predicted 5 alerts in 5 of them, `r30_agent_launches.py`,
  `r30_ask_options.py`, `r30_ctx.py`, `r30_session_activity.py` and `r30_session_cmds.py`, each an `open()` outside a
  `with`, as round 29's five were, and fixed them (the pre-fix copies in `tmp/phase16-round30/orch/pre_codeql_o/`),
  after which the prescreen is silent on them, and all 47 compile (`orch/r30_o_compile.txt`). G5 and G-TMP pass on
  them, neither finding a literal line (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_g5_gtmp_on_files.py`). Its gate
  script, `r30_rebuild_and_gate.bash`, a `.bash` file the archiver does not take, was archived by hand by
  `r30_archive_bash.py` as `2026-11-08_phase16_r30_o_r30_rebuild_and_gate.bash`, under the archiver's three header
  lines, the third naming the hand copy and round 30. The pass was generated by round 15's archived generator from
  `tmp/phase16-round30/orch/r30_spec.txt`, which `r30_spec_build.py` built from `r30_spec_src.txt`, and from
  `pass_r30_template.py.txt`, all kept there.

## Round 31 (archived 2026-11-08)

- **Lanes:** `a` = Lane 16P-R31A, `b` = Lane 16P-R31B.
- **Blob listings:** round 30's, and juniper-ml `36f40700` (42, as the wrapper printed).
- **Excludes:**
  - lane `a`: `replay/*`, `frozen/*`, `buildroot/*`, `moveroot/*`, `testroot/*`, `testroot_mut/*`, `fillroot/*`,
    `triage/*`, `f_facts/counts/*`, `f_facts/arch/*`, `f_probes/ext/*`, `f_probes/pyc/*`, `f_probes/sc/*` and
    `__pycache__/*`, and the copies `pass_r30.py`, `pass_r29.py`, `arch_build_pass.py`, `arch_fill_facts.py`,
    `arch_gen.py`, `arch_move_tools.py`, `arch_spec_build.py`, `arch_test_builder.py`, `arch_wrap_q.py`,
    `fill_body.py`, `block_words.py`, `show.py`, `para_sweep.py`, `short_lines.py`, `g5_rewrite_tool.py`,
    `r29_win_check_archived.py`, `r29_a_reflogs_archived.py`, `rebuild92_archived.py`,
    `builders/r{22,24,25,26,27,28,29,30}.py`, `f_probes/remake/r30_spec_build.py` and `f_probes/remake/r30_wrap_q.py`;
  - lane `b`: `count/*`, `x36/*`, `tools/*` and `__pycache__/*`.
- **Printed:** `TOTAL archive=55 left-out-copies=5 excluded=229 refused=0`, by its dry run and its real run alike, run
  by `r31_archive_lanes.py` through the orchestrator's wrapper; each run's printed summary went to
  `o/r31_archive_{dryrun,run}_stdout.txt`, and the wrapper's full outputs,
  `tmp/phase16-round31/r31_archive_{dryrun,run}.txt`, are byte-identical, as is the dry run's kept copy,
  `r31_archive_dryrun_kept.txt`. The five left-out copies are lane `a`'s fork's `f_probes/` copies
  `arch_r30_replace_lines.py`, `arch_r30_spec_build.py`, `arch_r30_wrap_q.py`, `archiver_lane_probes.py` and
  `prescreen.py`, which the archiver recognised as copies and left out itself.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`,
  `tmp/phase16-round31/r31_excluded_by_content.txt`): of the 229 excluded, 212 are copies the listings recognise, and
  17 are not. By blob id (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py`, given round 31's lanes
  through two links in `tmp/phase16-round31/orch/lanes_as_r14/` and the 17 listings in `orch/listings/`, round 30's 16
  and `36f40700`'s, read from `orch/r31_listings_args.txt`; `tmp/phase16-round31/r31_unrecognised_by_blob.txt`), none
  of the 17 is a copy. Fifteen are byte copies of scratch files, checked by `r31_unrecognised_cmp.py`
  (`tmp/phase16-round31/r31_unrecognised_cmp.txt`): lane `a`'s `buildroot/` copies of `r19_wrap_{items,spans}.py`; its
  `fill_body.py` and `fillroot/fill_facts.py`, copies of `r30_fill_facts.py`; its `moveroot/` copies of five of round
  30's tools (`r30_build_pass.py`, `r30_fill_facts.py`, `r30_replace_lines.py`, `r30_spec_build.py` and
  `r30_test_builder.py`); its `para_sweep.py` and `short_lines.py`, copies of `r30_para_sweep.py` and
  `r30_short_lines.py`; and its `testroot/` and `testroot_mut/` copies of `r22_spec_build.py` and `r29_spec_build.py`.
  The sixteenth, lane `a`'s fork's `f_facts/counts/move_tools_pre_codeql_body.py`, is round 29's move tool's pre-fix
  archived copy below the archiver's three header lines. The seventeenth, lane `a`'s
  `testroot_mut/tmp/phase16-round30/o/r30_spec_build.py`, is its deliberate control, the archived builder with one
  stop label mutated (`"full"` to `"fullX"`; `tmp/phase16-round31/r31_unrecognised_mut_diff.txt`).
- **Fixed:** the prescreen predicted 3 alerts in 2 of the 55 (`tmp/phase16-round31/r31_prescreen_probes.txt`): lane
  `a`'s `a_g5_classify` (`:20` in the pre-fix copy, `:17` as the lane wrote it and `:28` as archived, an `open()`
  outside a `with` statement) and `a_win_check` (`:144` and `:153` in the pre-fix copy, `:141` and `:150` as the lane
  wrote it and `:145` and `:154` as archived, two unused locals, `rk` and `b`; round 32, Lane 16P-R32A's NIT 2 and
  Lane 16P-R32B's NIT 1), which `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py --round r31` fixed
  (`r31_codeql_fix.txt`, `r31_codeql_diff_{g5_classify,win_check}.txt`), after all 55 were copied to
  `tmp/phase16-round31/orch/pre_codeql/`; the prescreen is then silent on the 55 (`r31_prescreen_probes_after.txt`),
  and all compile (`r31_compile_probes.txt`).
- **G5:** one literal line in the 55, in lane `a`'s fork's `a_f_facts_reflogs` (its `ROOT`;
  `tmp/phase16-round31/r31_g5_gtmp_lanes.txt`), which the G5 tool rewrote (three changes;
  `tmp/phase16-round31/r31_g5_{selftest,check,apply}.txt`, its self-test 18 of 18; the before and after copies
  `r31_g5_{before,after}_a_f_facts_reflogs.py.txt`), its `--reverse` output equal to the archived copy
  (`r31_g5_reverse_a_f_facts_reflogs.txt`); so the G5 account becomes 99 (92 by the tool, seven by hand).
- **G-TMP:** no line in the 55, by #2360's checker with its baseline as at `0b256139`, run with `--root`
  (`tmp/phase16-round31/r31_g5_gtmp_lanes{,_after}.txt`).
- **Markers:** pre-commit's `detect-private-key` passed on the 55 probes, run by `/opt/miniforge3/bin/pre-commit`
  (`tmp/phase16-round31/r31_detect_private_key{,_run}.txt`). The round's four `reports/` files, the report archive and
  the three briefs, which the configuration's top-level `exclude` hides from every hook, hold none of the hook's ten
  markers whole (read from the pinned v6.0.0's copy; `r31_marker_scan_reports.txt`); and the email and secret scan of
  the 59 new files finds no email shape and no secret shape (`r31_email_secret_scan_archive.txt`).
- **The orchestrator's own scripts:** the 47 tools that `r31_copy_tools.py` copied from round 30's, each with its
  paths and names moved to round 31 (`o/r31_copy_tools_stdout.txt`); `r31_copy_tools.py` itself, written by hand; the
  new ones the session that ran round 31 wrote, `r31_pull_actor.py`, `r31_window_activity.py` and
  `r31_since_launch2_edits.py`, and those it rewrote, `r31_build_common_brief.py`, `r31_rewrap_{briefs,common}.py` and
  `r31_archive_{reports,lanes}.py`; and, by hand, `r31_facts.py`'s docstring and `r31_unrecognised_cmp.py`'s
  `moveroot/` prefix. Inline `python3 -` heredocs and one `python3 -c`, never saved as files, made the hand edits of
  `r31_facts.py`, `r31_archive_lanes.py` (its excludes) and `r31_unrecognised_cmp.py`, ran the by-blob step (its 17
  listings read from `orch/r31_listings_args.txt`), an earlier form of the window count (rerun from
  `r31_window_activity.py`), a backtick-parity check of the briefs and the two memory edits, in the session that ran
  round 31; in the session that wrote this pass, `python3 -` heredocs wrote `orch/template_mid_consts.txt` and round
  32's `tmp/phase16-round32/o/r32_copy_tools.py`, fixed two of the latter's docstring phrases, inserted a missing
  space in `orch/banner_r31rp_src.txt`, a block into `orch/r31_src_rest.txt` and two clauses into
  `orch/r31_record_part2.txt`, and split `r31_move_tools.py`'s long line, and `python3 -B -c` commands wrote the two
  banners' `orch/banner_{r30f,r31rp}_{filled,repl}.txt` and ran `r31_fill_facts.py` with the final values at
  15:32:52Z, besides five read-only checks (`orch/r31_inline_heredocs_4f56.md` lists five of these, giving the space
  and the block about 15:35Z and 15:50Z, which the transcript puts at 15:25:53Z and 15:25:18Z; round 32, Lane
  16P-R32A's NIT 11 and its class, the orchestrator's). That session also ran Lane 16P-R30A's archived
  `util/ad-hoc/2026-11-07_phase16_r30_a_hand_breaks.py` on round 31's three briefs
  (`orch/r31_briefs_hand_breaks.txt`), and its fork, which re-derived round 31's findings
  (`orch/r31_findings_rederived.md`) and drafted the spec's three sources (`orch/r31_src_{h1025,ledger,rest}.txt`;
  round 32, Lane 16P-R32A's MINOR 1), ran Lane 16P-R31B's `sweep_sets.py` from that lane's scratch, archived as
  `util/ad-hoc/2026-11-08_phase16_r31_b_sweep_sets.py`, for `orch/fork_rd/sweep_sets_r25_r30.txt` at 14:57:37Z (round
  32, Lane 16P-R32A's NIT 11), and wrote eleven probes in `orch/fork_rd/`, copied to `o/` as `r31_rd_*.py` to be
  archived with the orchestrator's own. `r31_move_tools.py`, rewritten for this pass, moved six of the copied tools
  one round on (30 replacements, each required to match once; its output in `orch/r31_move_tools_stdout.txt`, the
  pre-move copies in `orch/pre_move/`), among them the build tool's file set, grown to the ten its spec uses. After
  it, by hand, `r31_archive_o.py`'s round argument, which the copy had kept at 30, and the rest of its docstring were
  moved (`orch/r31_archive_o_hand_edit_diff.txt`; round 32, Lane 16P-R32A's NIT 10), and `r31_move_tools.py`'s one
  line over 512 was split in two with an explicit `+`, its replay on the pre-move copies (`orch/move_replay/`) then
  reproducing the other five tools byte for byte. The orchestrator's `r31_sweep_classes.py`, new in the session that
  wrote this pass, written at 15:23:46Z and not among the 47 copied (round 32, Lane 16P-R32A's NIT 12), ran the
  citation sweep once per phrase class. Of lane `o`'s 62 scripts and its gate script, 29 were invoked by name in a
  Bash command in the two sessions' transcripts by 15:31:33Z, before the final build; `r31_tools_run.py` printed 30,
  its pattern having no word boundary before `bash`, so that it counted the gate script from a `cmp` of 15:27:43Z that
  named it after another `.bash` path, not from the command that archived it by hand, which the pattern cannot match,
  and the gate script was first invoked in the gate trial, at 15:33:08Z (`orch/r31_gate_trial1.txt`, 15:33:34Z), and
  again in the final gate, at 15:34:37Z (round 32, Lane 16P-R32A's MAJOR 1, and Lane 16P-R32B's NIT 6's count;
  recounted with the boundary by `tmp/phase16-round32/orch/fork_rd/rd_tools_run_fixed.py`); eight ran only through
  another (`r31_head_reflogs.py`, `r31_main_overlap.py`, `r31_count_2360_vs_main.py`, `r31_open_pr_paths.py` and
  `r31_2360_shared.py` through `r31_facts.py`; `r31_para_sweep.py` through `r31_sweep_classes.py`; `r31_width_gate.py`
  through the gate script, in the gate trial and the final gate; and `r31_rewrap_item.py` through
  `r31_rewrap_briefs.py` and `r31_rewrap_common.py`); `r31_spec_build.py` ran through `r31_build_pass.py` and
  `r31_test_builder.py`, was loaded by `r31_wrap_q.py`, `r31_rewrap_item.py` and `r31_rewrap_briefs.py`, and was
  invoked by name three times in the fork's transcript, at 15:13:29Z, 15:15:44Z and 15:16:03Z
  (`orch/fork_rd/spec_trial{,2,3}_stdout.txt`); the fork's eleven `r31_rd_*.py` ran in the fork's transcript, from
  `orch/fork_rd/` under their own names; and 13 never ran: `r31_agent_launches.py`, `r31_approval_records.py`,
  `r31_archive_py_by_hand.py`, `r31_ask_options.py`, `r31_block_words.py`, `r31_ctx.py`, `r31_grep_paths.py`,
  `r31_o13_told.py`, `r31_pass_checks.py`, `r31_session_activity.py`, `r31_show_lines.py`, `r31_transcript_grep.py`
  and `r31_window_heads.py` (`r31_tools_run.py`, `orch/r31_r31_tools_run.txt`). Archived on 2026-11-08 as round 31's
  lane `o` from `tmp/phase16-round31/o/` (its `blobs` a link to round 31's), with a 441-character label, which printed
  `TOTAL archive=62 left-out-copies=0 excluded=0 refused=0`, its full outputs, `o/r31_archive_{dryrun,run}.txt`,
  byte-identical. The CodeQL fixer then predicted 5 alerts in 5 of them, `r31_agent_launches.py`,
  `r31_ask_options.py`, `r31_ctx.py`, `r31_session_activity.py` and `r31_session_cmds.py`, each an `open()` outside a
  `with`, as round 30's five were, and fixed them (`orch/r31_o_codeql_fix.txt`; the pre-fix copies in
  `tmp/phase16-round31/orch/pre_codeql_o/`), after which the prescreen is silent on them
  (`orch/r31_o_prescreen_after.txt`), and all 62 compile (`orch/r31_o_compile.txt`). G5 and G-TMP pass on them,
  neither finding a literal line (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_g5_gtmp_on_files.py`). Its gate script,
  `r31_rebuild_and_gate.bash`, a `.bash` file the archiver does not take, was archived by hand by
  `r31_archive_bash.py` as `2026-11-08_phase16_r31_o_r31_rebuild_and_gate.bash`, under the archiver's three header
  lines, the third naming the hand copy and round 31. The pass was generated by round 15's archived generator from
  `tmp/phase16-round31/orch/r31_spec.txt`, which `r31_spec_build.py` built from `r31_spec_src.txt`, and from
  `pass_r31_template.py.txt`, all kept there.

## Round 32 (archived 2026-11-09)

- **Lanes:** `a` = Lane 16P-R32A, `b` = Lane 16P-R32B.
- **Blob listings:** round 31's, and juniper-ml `1067347f` (43, as the wrapper printed).
- **Excludes:**
  - lane `a`: `replay/*`, `frozen/*`, `buildroot/*`, `moveroot/*`, `testroot/*`, `testroot_mut/*`, `fillroot/*`,
    `rd/*`, `arch/*`, `builders/*`, `t6312/*`, `t2c43/*`, `triage/*`, `f_facts/t36/*`, `f_probes/ext/*`,
    `f_probes/pyc/*`, `f_probes/sc/*`, `f_shape/new/*`, `f_shape/at36f4/*`, `f_shape/at6312/*`, `f_shape/hall/*`,
    `f_windows/t36/*`, `f_windows/t1067/*`, `f_windows/t6312/*`, `f_windows/tools/*` and `__pycache__/*`, at its top
    and in each of its four forks' directories, and the copies `pass_r31.py`, `g5c_1067.py`,
    `f_facts/arch_pull_actor.py`, `f_facts/arch_window_activity.py`, `f_shape/arch_g5_classify.py`,
    `f_shape/arch_hand_breaks.py`, `f_shape/arch_rebuild92.py`, `f_shape/arch_short_lines.py`,
    `f_shape/arch_table_cells.py`, `f_shape/arch_win_check.py`, `f_shape/builder_copy.py`,
    `f_shape/safe_merge_1067.py`, `f_shape/test_tmp_0b25.py` and `f_shape/tmp_check_0b25.py`;
  - lane `b`: `ext/*`, `hx/*`, `hx36/*`, `hx63/*` and `__pycache__/*`.
- **Printed:** `TOTAL archive=77 left-out-copies=1 excluded=6692 refused=0` (62 of lane `a`'s probes and 15 of lane
  `b`'s), by its dry run and its real run alike, run by `r32_archive_lanes.py` through the orchestrator's wrapper;
  each run's printed summary went to `o/r32_archive_{dryrun,run}_stdout.txt`, and the wrapper's full outputs,
  `tmp/phase16-round32/r32_archive_{dryrun,run}.txt`, are byte-identical, as is the dry run's kept copy,
  `r32_archive_dryrun_kept.txt`. The one left-out copy is lane `a`'s shape fork's `f_shape/pass_r30.py`, which its
  Housekeeping does not name and the archiver recognised as a copy and left out itself.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`,
  `tmp/phase16-round32/r32_excluded_by_content.txt`): of the 6,692 excluded, 6,678 are copies the listings recognise,
  and 14 are not. By blob id (`o/r32_by_blob.py`, new in round 32, which runs
  `util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py` with round 32's lanes through two links in
  `tmp/phase16-round32/orch/lanes_as_r14/` and the 18 listings in `orch/listings/`, round 31's 17 and `1067347f`'s,
  which it writes to `orch/r32_listings_args.txt`; `tmp/phase16-round32/r32_unrecognised_by_blob.txt`), two of the 14
  are copies of files in the listing of `96c54b9f`, a commit on #2360's branch: lane `a`'s `f_shape/test_tmp_0b25.py`
  and `f_shape/tmp_check_0b25.py`, #2360's `tests/test_tmp_path_literal_check.py` and
  `util/tmp_path_literal_check.py`. The other 12 are not copies. Eleven of them are byte copies of scratch files,
  checked by `r32_unrecognised_cmp.py` (`tmp/phase16-round32/r32_unrecognised_cmp.txt`): lane `a`'s `buildroot/`
  copies of `r19_wrap_{items,spans}.py`; its `moveroot/` copies of five of round 31's tools, `r31_build_pass.py`,
  `r31_fill_facts.py`, `r31_spec_build.py` and `r31_test_builder.py` as they are and `r31_archive_o.py` as round 31's
  move replay left it (`tmp/phase16-round31/orch/move_replay/`); and its `testroot/` and `testroot_mut/` copies of
  `r22_spec_build.py` and `r30_spec_build.py`. The twelfth, lane `a`'s
  `testroot_mut/tmp/phase16-round31/o/r31_spec_build.py`, is its deliberate control, the archived builder with one
  stop label mutated (`"full"` to `"fullX"`; `tmp/phase16-round32/r32_unrecognised_mut_diff.txt`).
- **Fixed:** the prescreen predicted 6 alerts in 5 of the 77 (`tmp/phase16-round32/r32_prescreen_probes.txt`): lane
  `a`'s `a_f_probes_never_ran_usage` (an `except: pass` with no comment), `a_f_shape_narrowed` (an unused local,
  `i_old`, in its `main()`) and `a_f_shape_short_added2` (an unused `import re`), and lane `b`'s `b_lists_check` (an
  `open()` outside a `with` statement) and `b_pack_sim` (two), which
  `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py --round r32` fixed (`r32_codeql_fix.txt`,
  `r32_codeql_diff_{never_ran_usage,narrowed,short_added2,lists_check,pack_sim}.txt`), after all 77 were copied to
  `tmp/phase16-round32/orch/pre_codeql/`; the prescreen is then silent on the 77 (`r32_prescreen_probes_after.txt`),
  and all compile (`r32_compile_probes.txt`).
- **G5:** eight literal lines in the 77, one in each of eight of lane `a`'s probes, `a_cmp_build`,
  `a_f_facts_reflogs`, `a_f_windows_check_appends`, `a_fill_check`, `a_move_check`, `a_rd_check`, `a_setup_buildroot`
  and `a_setup_testroot` (`tmp/phase16-round32/r32_g5_lanes.txt`), which the G5 tool rewrote (16 changes, two in each;
  `tmp/phase16-round32/r32_g5_{selftest,check,apply}.txt`, its self-test 18 of 18; the before copies in
  `tmp/phase16-round32/g5_before/`), each file's `--reverse` output equal to its before copy, 8 of 8
  (`o/r32_g5_reverse_check.py`, new in round 32; `r32_g5_reverse.txt`); so the G5 account becomes 107 (100 by the
  tool, seven by hand).
- **G-TMP:** three lines in two of the 77, by #2360's checker with its baseline as at `0b256139`, run with `--root`
  (`tmp/phase16-round32/r32_g5_gtmp_lanes_after.txt`; the cite, round 33, Lane 16P-R33A's NIT 12): lane `a`'s
  `a_fill_check`, two docstring lines naming paths under `<fillroot>/tmp/phase16-round31/`, and its `a_move_check`,
  one naming `<moveroot>/tmp/phase16-round31/o/`, repository-relative paths under placeholder roots that the checker
  reads as `/tmp` literals. They are left as archived, for #2360's regeneration of its baseline after Phase 16 lands
  to count, as h1025's G-TMP step counts this branch's other literal lines.
- **Markers:** pre-commit's `detect-private-key` passed on the 77 probes, run by `/opt/miniforge3/bin/pre-commit`
  (`tmp/phase16-round32/r32_detect_private_key{,_run}.txt`). The round's four `reports/` files, the report archive and
  the three briefs, which the configuration's top-level `exclude` hides from every hook, hold none of the hook's ten
  markers whole (read from the pinned v6.0.0's copy by `o/r32_marker_scan.py`; `r32_marker_scan_reports.txt`); and the
  email and secret scan of the 82 new files finds no email shape and no secret shape
  (`r32_email_secret_scan_archive.txt`).
- **The orchestrator's own scripts:** the 51 tools that `r32_copy_tools.py` copied from round 31's, each with its
  paths and names moved to round 32 (`o/r32_copy_tools_stdout.txt`), round 31's copy tool and the eleven `r31_rd_*.py`
  of round 31's fork skipped; `r32_copy_tools.py` itself, written for round 32 by a `python3 -` heredoc of the session
  that wrote round 31's pass (its transcript's line 763, 2026-11-08 14:59:24Z), its docstring fixed by two more (lines
  767 and 979), and edited by hand before its first run, in the session that ran round 32, to skip those eleven (its
  handed-over form `orch/r32_copy_tools_as_handed_over.py.txt`); the new ones the session that ran round 32 wrote,
  `r32_phrase_records.py`, `r32_writer_version.py`, `r32_brief_checks.py`, `r32_by_blob.py` and
  `r32_g5_reverse_check.py`, and those it rewrote whole, `r32_build_common_brief.py`, `r32_rewrap_{briefs,common}.py`
  and `r32_archive_{reports,o,lanes}.py` (their copied forms in `orch/pre_hand/`); and, by hand in that session,
  `r32_facts.py`'s docstring and its reflog dates (2026-11-09 added), `r32_build_common_brief.py`'s count of its
  facts-suffix placeholder, after its first run refused, and `r32_writer_version.py`, made to take each tool call once
  by its `id`, after its first run refused the round-31 reports-in handoff's repeated Edit. That session ran no
  `python3 -` heredoc and no `python3 -c`; its shell one-liners that made or checked kept files (the blob listings,
  the lane links, the writers' versions' diffs, the control's diff, the new-file lists, the copies before the fixers,
  the CodeQL diffs, the pinned hook's path, the briefs' hashes and the launch time) are listed in
  `orch/r32_inline_cmds_0787.md`, but for six: `orch/r32_copied_tools_grep.txt`,
  `orch/r32_ask_sweep_all_1107_vs_r31final.diff`, `orch/r32_open_prs_{r31final,launch}.txt`,
  `r32_marker_paths_reports.txt` and the rewritten probes' copies in `g5_revtest/` (round 33, Lane 16P-R33A's MINOR
  1). In the session that wrote this pass, `r32_move_tools.py`, rewritten whole (its copied form
  `orch/pre_hand/r32_move_tools.py.txt`), moved five of the copied tools one round on (27 replacements, each required
  to match once; its output in `orch/r32_move_tools_stdout.txt`, the pre-move copies in `orch/pre_move/`), among them
  the build tool's file set, nine now, and the spec builder's docstring, corrected on where a window stops growing
  (Lane 16P-R32A's NIT 13); `r32_sweep_classes.py` was rewritten whole with round 32's seventeen phrase classes, those
  of the fork's `rd_sweep.py` (its copied form `orch/pre_hand/r32_sweep_classes.py.txt`); `r32_tools_run.py`'s pattern
  was given a word boundary before the interpreter, by hand (`orch/pre_hand/r32_tools_run.py.txt`; the cause of Lane
  16P-R32A's MAJOR 1); and the new `r32_banners.py` filled, wrapped and inserted the two new banners, so that no
  banner file was written by an inline command. That session's fork, which re-derived round 32's findings and drafted
  the spec's three sources, the two banners' sources and the record's two parts (`orch/r32_findings_rederived.md`),
  five of them then edited in place by the orchestrator after the fork returned at 09:57:25Z
  (`orch/r32_orchestrator_edits_to_fork_drafts.md`, written after the freeze; round 33, Lane 16P-R33A's MINOR 2),
  wrote sixteen probes in `orch/fork_rd/`, copied to `o/` as `r32_rd_*.py` to be archived with the orchestrator's own,
  and ran one read-only `python3 -` heredoc, a search of session `80aca1e5`'s transcript; a second, which would have
  edited `orch/r32_src_h1025.txt`, the worktree guard refused, and an Edit replaced it. The session's own inline
  commands that made or checked kept files to 10:06:17Z, when `orch/r32_inline_cmds_6290.md` was last written, are
  listed there, but for the `cp -p` that kept the two handoffs' pre-banner copies
  (`orch/{r31f,r32rp}_before_banner.md`, 09:31:04Z); the later ones are not: the record template's assembly from its
  two parts (`orch/r32_record_src_tmpl.txt`, at 10:06:50Z, 10:18:18Z and 10:21:06Z); the trial fill and the two final
  fills of these figures, each one `python3 -B -c` running `r32_fill_facts.py` with
  `orch/r32_fill_values_{trial,final}.json` (10:07:18Z, 10:18:18Z and 10:21:06Z, the last in the command that ran the
  final gate again); the `python3 -B -c` that wrote `orch/r32_fill_values_final.json` from the trial values
  (10:18:03Z), which the Edit tool then edited; and the commands that wrote `orch/r32_untracked_before_add.txt`
  (10:16:35Z), `orch/r32_toref.txt` (10:21:50Z) and `orch/r32_precommit{,_status}.txt` (10:21:53Z to 10:22:01Z) (round
  33, Lane 16P-R33A's MINOR 1, the fill's second final run and the values' command the orchestrator's). Of lane `o`'s
  73 scripts and its gate script, 30 were invoked by name in a Bash command in the two sessions' transcripts by
  10:16:59Z, before the final build, as `r32_tools_run.py`, its pattern given the word boundary, counts them
  (`orch/r32_r32_tools_run.txt`), the gate script among them, first in the gate trial at 10:07:21Z; twelve ran only
  through another (`r32_head_reflogs.py`, `r32_main_overlap.py`, `r32_count_2360_vs_main.py`, `r32_open_pr_paths.py`
  and `r32_2360_shared.py` through `r32_facts.py`; `r32_para_sweep.py` through `r32_sweep_classes.py` and the fork's
  `rd_sweep.py`; `r32_build_pass.py`, and with it `r32_wrap_q.py`, through the gate script, in the gate trial and the
  final gate's two runs, at 10:18:21Z and 10:21:06Z (round 33, Lane 16P-R33A's NIT 11); `r32_width_gate.py` through
  the gate script; `r32_spec_build.py` through `r32_build_pass.py`, `r32_test_builder.py` and the fork's
  `rd_spec_trial.py`, and loaded by `r32_wrap_q.py`, `r32_banners.py`, `r32_rewrap_item.py` and
  `r32_rewrap_briefs.py`; `r32_rewrap_item.py` through `r32_rewrap_briefs.py` and `r32_rewrap_common.py`; and
  `r32_fill_facts.py` through the inline `python3 -B -c` that passed it the figures, for the trial fill and the two
  final ones; round 34, Lane 16P-R34A's NIT 23); the fork's sixteen `r32_rd_*.py` ran in the fork's transcript, from
  `orch/fork_rd/` under their own names; and 16 never ran: `r32_agent_launches.py`, `r32_approval_records.py`,
  `r32_archive_py_by_hand.py`, `r32_ask_options.py`, `r32_block_words.py`, `r32_brief_widths.py`, `r32_ctx.py`,
  `r32_grep_paths.py`, `r32_o13_told.py`, `r32_pass_checks.py`, `r32_replace_lines.py`, `r32_session_activity.py`,
  `r32_session_cmds.py`, `r32_show_lines.py`, `r32_since_launch2_edits.py` and `r32_window_heads.py`. Archived on
  2026-11-09 as round 32's lane `o` from `tmp/phase16-round32/o/` (its `blobs` a link to round 32's), with a
  448-character label, which printed `TOTAL archive=73 left-out-copies=0 excluded=0 refused=0`, its full outputs,
  `o/r32_archive_{dryrun,run}.txt`, byte-identical. The CodeQL fixer then predicted 10 alerts in 9 of them
  (`orch/r32_o_prescreen.txt`): an `open()` outside a `with` in `r32_agent_launches.py`, `r32_ask_options.py`,
  `r32_ctx.py`, `r32_session_activity.py` and `r32_session_cmds.py`, as in round 31's five, and in the fork's
  `r32_rd_joined.py`, `r32_rd_parity.py` and `r32_rd_tools_run_cmp.py` (two there), and an `except: pass` with no
  comment in the fork's `r32_rd_relocated.py`, and fixed them (`orch/r32_o_codeql_fix.txt`, the diffs
  `orch/r32_o_codeql_diff_<name>.txt`; the pre-fix copies in `tmp/phase16-round32/orch/pre_codeql_o/`), after which
  the prescreen is silent on them (`orch/r32_o_prescreen_after.txt`), and all 73 compile (`orch/r32_o_compile.txt`).
  G5 and G-TMP pass on them, neither finding a literal line
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_g5_gtmp_on_files.py`). Its gate script, `r32_rebuild_and_gate.bash`, a
  `.bash` file the archiver does not take, was archived by hand by `r32_archive_bash.py` as
  `2026-11-09_phase16_r32_o_r32_rebuild_and_gate.bash`, under the archiver's three header lines, the third naming the
  hand copy and round 32. The pass was generated by round 15's archived generator from
  `tmp/phase16-round32/orch/r32_spec.txt`, which `r32_spec_build.py` built from `r32_spec_src.txt`, and from
  `pass_r32_template.py.txt`, all kept there.

## Round 33 (archived 2026-11-09)

- **Lanes:** `a` = Lane 16P-R33A, `b` = Lane 16P-R33B.
- **Blob listings:** round 32's, and juniper-ml `36ef1019` (44, as the wrapper printed).
- **Excludes:**
  - lane `a`: `replay/*`, `replay_check/*`, `orig_1067/*`, `frozen/*`, `frozen_h/*`, `buildroot/*`, `moveroot/*`,
    `testroot/*`, `testroot_mut/*`, `testroot_ref36f4/*`, `testroot_mut_ref36f4/*`, `fillroot/*`, `arch/*`,
    `triage/*`, `f_windows/t1067/*`, `f_windows/t36ef/*`, `f_windows/tools/*`, `f_facts/t36/*`, `f_facts/t1067/*`,
    `f_sessions/rd_arch/*`, `f_probes/ext/*`, `f_probes/arch36/*`, `f_probes/t36/*`, `f_probes/sc/*`,
    `f_shape/at36ef/*`, `f_shape/at1067/*`, `f_shape/adhoc/*` and `__pycache__/*`, at its top and in each of its five
    forks' directories, and the copies `pass_r32.py`, `f_sessions/arch_r31_tools_run.py`,
    `f_sessions/arch_r32_rd_tools_run_fixed.py`, `f_sessions/arch_r32_tools_run.py`, `f_shape/arch_hand_breaks.py`,
    `f_shape/arch_r31_g5_classify.py`, `f_shape/arch_r31_win_check.py`, `f_shape/arch_table_cells.py`,
    `f_shape/pass_r31_36ef.py`, `f_shape/pass_r32_copy.py`, `f_shape/push_groups_36ef.py`,
    `f_shape/safe_merge_36ef.py`, `f_shape/test_tmp_0b25.py` and `f_shape/tmp_check_0b25.py`;
  - lane `b`: `x36/*`, `x10/*`, `m4bae/*`, `f_banners/h36/*`, `f_banners/h10/*`, `f_cites/x36/*`, `f_cites/x10/*`,
    `f_cites/h36/*`, `f_cites/h10/*`, `f_cites/tools/*` and `__pycache__/*`, at its top and in each of its three
    forks' directories, and the copy `f_qg5/g5tool.py`.
- **Printed:** `TOTAL archive=107 left-out-copies=0 excluded=452 refused=0` (72 of lane `a`'s probes and 35 of lane
  `b`'s), by its dry run and its real run alike, run by `r33_archive_lanes.py` through the orchestrator's wrapper;
  each run's printed summary went to `o/r33_archive_{dryrun,run}_stdout.txt`, and the wrapper's full outputs,
  `tmp/phase16-round33/r33_archive_{dryrun,run}.txt`, are byte-identical, as is the dry run's kept copy,
  `r33_archive_dryrun_kept.txt`.
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`,
  `tmp/phase16-round33/r33_excluded_by_content.txt`): of the 452 excluded, 436 are copies the listings recognise, and
  16 are not. By blob id (`o/r33_by_blob.py`, its listing count moved to 19 by hand, which runs
  `util/ad-hoc/2026-10-28_phase16_r14_o_r14_unrecognised_by_blob.py` with round 33's lanes through two links in
  `tmp/phase16-round33/orch/lanes_as_r14/` and the 19 listings in `orch/listings/`, round 32's 18 and `36ef1019`'s,
  which it writes to `orch/r33_listings_args.txt`; `tmp/phase16-round33/r33_unrecognised_by_blob.txt`), five of the 16
  are copies of files in the listing of `96c54b9f`, a commit on #2360's branch, #2360's
  `tests/test_tmp_path_literal_check.py` and `util/tmp_path_literal_check.py`: lane `a`'s
  `f_probes/ext/test_tmp_path_literal_check_96c5.py`, `f_probes/ext/tmp_path_literal_check_96c5.py` and
  `f_probes/ext/tmp_check_0b25.py`, and its `f_shape/test_tmp_0b25.py` and `f_shape/tmp_check_0b25.py`. The other 11
  are not copies. Ten of them are byte copies of scratch files, checked by `r33_unrecognised_cmp.py`
  (`tmp/phase16-round33/r33_unrecognised_cmp.txt`): lane `a`'s `buildroot/` copies of `r19_wrap_{items,spans}.py`; its
  `moveroot/` copies of four of round 32's tools, `r32_build_pass.py`, `r32_fill_facts.py`, `r32_spec_build.py` and
  `r32_test_builder.py`; and its `testroot/` and `testroot_mut/` copies of `r22_spec_build.py` and
  `r31_spec_build.py`. The eleventh, lane `a`'s `testroot_mut/tmp/phase16-round32/o/r32_spec_build.py`, is its
  deliberate control, the archived builder with one stop label mutated (`"full"` to `"fullX"`;
  `tmp/phase16-round33/r33_unrecognised_mut_diff.txt`).
- **Fixed:** the prescreen predicted 47 alerts in 37 of the 107 (`tmp/phase16-round33/r33_prescreen_probes.txt`): 43
  an `open()` outside a `with` statement, in 35 files, seven of lane `a`'s (`a_f_probes_g5_by_round`,
  `a_f_probes_g5_classify`, `a_f_probes_probe_counts`, `a_f_sessions_ask_counts`, `a_f_sessions_ask_topics`,
  `a_f_sessions_classes_from_recount` and `a_f_sessions_pattern_test`) and 28 of lane `b`'s; one an unused import, in
  lane `b`'s `b_f_cites_banner_span`; and three unused locals, in lane `a`'s `a_f_probes_g5_classify`,
  `a_f_shape_short_lines` and `a_f_windows_split_sim` (by kind,
  `tmp/phase16-round33/orch/fork_rd/rd_prescreen_kinds_r33.txt`), which
  `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py --round r33` fixed, run with `TMPDIR` set to
  `tmp/phase16-round33/codeql_stage/` (`r33_codeql_fix.txt`), after all 107 were copied to
  `tmp/phase16-round33/orch/pre_codeql/`; the prescreen is then silent on the 107 (`r33_prescreen_probes_after.txt`),
  and all 107 compile, by `o/r33_compile_check.py`, which writes no `.pyc` into `util/ad-hoc/`
  (`r33_compile_probes.txt`).
- **G5:** 18 literal lines in 16 of the 107 (`tmp/phase16-round33/r33_g5_check_lanes.txt`; the list in
  `r33_g5_files.txt`), fifteen of lane `a`'s, `a_banner_check`, `a_cmp_build`, `a_f_facts_reflogs`, `a_fill_check`,
  `a_f_probes_g5_reverse_check`, `a_f_probes_gate_cmp`, `a_f_probes_rebuild_check`, `a_f_sessions_rd_compare`,
  `a_f_windows_append_short`, `a_f_windows_check_fill_wrap`, `a_f_windows_check_windows`, `a_move_check`, `a_reflogs`,
  `a_setup_buildroot` and `a_setup_testroot`, and one of lane `b`'s, `b_reflogs`. The G5 tool refused `a_reflogs`,
  whose literal is in its module docstring, and rewrote the other fifteen
  (`tmp/phase16-round33/r33_g5_{selftest,check,apply}.txt`, its self-test 18 of 18; the before copies in
  `tmp/phase16-round33/g5_before/`), each file's `--reverse` output equal to its before copy, 15 of 15
  (`o/r33_g5_reverse_check.py`; `r33_g5_reverse.txt`). `a_reflogs` was edited by hand by the Edit tool: its
  docstring's path made `~/`, its `ROOT` derived from `Path.home()`, and a marker line added at its `:4` (its pre-edit
  copy in `tmp/phase16-round33/g5_before_hand/`, the diff in `r33_g5_hand_diff_a_reflogs.txt`); so the G5 account
  becomes 123 (115 by the tool, eight by hand).
- **G-TMP:** three lines in two of the 107, by #2360's checker with its baseline as at `0b256139`, run with `--root`
  (`tmp/phase16-round33/r33_g5_gtmp_lanes_after.txt`): lane `a`'s `a_fill_check`, two docstring lines naming paths
  under `<fillroot>/tmp/phase16-round32/`, and its `a_move_check`, one naming `<moveroot>/tmp/phase16-round32/o/`,
  repository-relative paths under placeholder roots that the checker reads as `/tmp` literals. They are left as
  archived, for #2360's regeneration of its baseline after Phase 16 lands to count, as h1025's G-TMP step counts this
  branch's other literal lines.
- **Markers:** pre-commit's `detect-private-key` passed on the 107 probes, run by `/opt/miniforge3/bin/pre-commit`
  (`tmp/phase16-round33/r33_detect_private_key{,_run}.txt`). The round's four `reports/` files, the report archive and
  the three briefs, which the configuration's top-level `exclude` hides from every hook, hold none of the hook's ten
  markers whole (read from the pinned v6.0.0's copy by `o/r33_marker_scan.py`; `r33_marker_scan_reports.txt`); and the
  email and secret scan of the 111 new files finds no email shape and no secret shape
  (`r33_email_secret_scan_archive.txt`).
- **The orchestrator's own scripts:** the 57 tools that `r33_copy_tools.py` copied from round 32's, each with its
  paths and names moved to round 33 (`o/r33_copy_tools_stdout.txt`), round 32's copy tool and the sixteen
  `r32_rd_*.py` of round 32's fork skipped; `r33_copy_tools.py` itself, written for round 33 by the Write tool in the
  session that wrote round 32's pass, before its freeze, and run after it; and, in that same session, which then ran
  round 33, those it rewrote whole by the Write tool, `r33_build_common_brief.py`, `r33_rewrap_{briefs,common}.py` and
  `r33_archive_{reports,lanes}.py`, and by hand `r33_brief_checks.py`'s docstring line and brief names, by one
  `sed -i`, `r33_archive_o.py`'s docstring and round argument, by the Edit tool, and `r33_by_blob.py`'s listing count
  and docstring, by two `sed -i` (each one's copied form in `orch/pre_hand/`). That session ran one `python3 -c`,
  which printed only; its shell one-liners that made or checked kept files are listed in
  `orch/r33_inline_cmds_6290.md`, last written at 11:15:10Z, but for its command of 11:17:05Z that wrote
  `r33_new_files_with_handoff.txt` and `r33_marker_paths_handoff.txt` and scanned the 112 new files and the round-33
  reports-in handoff, finding no email or secret shape and no marker, printed only (that session's transcript, line
  3142; the class of Lane 16P-R33A's MINOR 1, the orchestrator's). In the session that wrote this pass,
  `r33_move_tools.py`, rewritten whole (its copied form `orch/pre_hand/r33_move_tools.py.txt`), moved five of the
  copied tools one round on (27 replacements, each required to match once; the pre-move copies in `orch/pre_move/`),
  among them the build tool's file set, ten, and its comment on how its own figures are filled (Lane 16P-R33A's NIT
  3), and the spec builder's docstring, its dating of the code that stops a window and its hand break corrected (its
  NITs 1 and 2); it ran three times, each on the pre-move copies, at 14:17:26Z with nine files, then with ten, once
  the round-30 reports-in handoff joined the set, and again once the gate script's header, still at nine, was
  corrected, the spec builder, the builder test and the fill tool byte-identical across the three runs (the first
  run's tools and form in `orch/move_run1/`, its output in `orch/r33_move_tools_stdout_run1.txt`; the last run's
  output in `orch/r33_move_tools_stdout.txt`; round 34, Lane 16P-R34A's NIT 22). `r33_sweep_classes.py` was rewritten
  whole with round 33's twenty-six phrase classes, those of the fork's `rd_sweep.py`, and `r33_banners.py` for the one
  new banner (their copied forms in `orch/pre_hand/`); and the new `r33_fill_json.py` ran each fill, and the banner's,
  from a JSON file of values (`orch/r33_fill_values_{trial,final}.json`), so that no fill was run by an inline
  command. That session's fork, which re-derived round 33's findings and drafted the spec's three sources and a
  fourth, the banner's source, the archive section's template, the pass's docstring and the record's two parts
  (`orch/r33_findings_rederived.md`; the drafts as it returned them in `orch/fork_drafts/`), wrote eighteen probes in
  `orch/fork_rd/`: sixteen were copied to `o/` as `r33_rd_*.py`, to be archived with the orchestrator's own, and two,
  `rd_parity.py` and `rd_relocated.py`, byte copies of round 32's fork's, archived in round 32 as
  `…_r32_o_r32_rd_{parity,relocated}.py`, were not; its inline commands are listed in
  `orch/fork_rd/rd_inline_cmds_fork.md`. The session's own inline commands that made or checked kept files are listed
  in `orch/r33_inline_cmds_4d06.md`, written after this freeze, last (Lane 16P-R33A's MINOR 1). Of lane `o`'s 74
  scripts and its gate script, 27 were invoked by name in a Bash command in session `6290230e`'s, this session's and
  its fork's transcripts by 15:07:39Z, before the final build, as `r33_tools_run.py` counts them
  (`orch/r33_r33_tools_run.txt`), the gate script among them, first in the gate trial at 14:58:07Z, and
  `r33_tools_run.py` itself; eleven ran only through another (`r33_main_overlap.py`, `r33_count_2360_vs_main.py`,
  `r33_open_pr_paths.py` and `r33_2360_shared.py` through `r33_facts.py`; `r33_para_sweep.py` through
  `r33_sweep_classes.py` and the fork's `rd_sweep.py`; `r33_build_pass.py`, and with it `r33_wrap_q.py`, through the
  gate script, in the gate trials and the final gate; `r33_width_gate.py` through the gate script; `r33_spec_build.py`
  through `r33_build_pass.py`, `r33_test_builder.py` and the fork's `rd_spec_trial.py`, and loaded by `r33_wrap_q.py`,
  `r33_banners.py`, `r33_rewrap_item.py` and `r33_rewrap_briefs.py`; `r33_rewrap_item.py` through
  `r33_rewrap_briefs.py` and `r33_rewrap_common.py`; and `r33_fill_facts.py` through `r33_fill_json.py`, for the trial
  fill and the final ones); the fork's sixteen `r33_rd_*.py` ran in the fork's transcript, from `orch/fork_rd/` under
  their own names; two ran after that count only, `r33_banners.py`, through `r33_fill_json.py`, at the first of the
  two final fills (15:15:04Z), and `r33_transcript_grep.py`, by name, at 15:18:38Z, between the final gate and the
  freeze (that session's transcript, line 1750; round 34, Lane 16P-R34A's MINOR 10); and 19 never ran:
  `r33_agent_launches.py`, `r33_approval_records.py`, `r33_archive_py_by_hand.py`, `r33_ask_options.py`,
  `r33_block_words.py`, `r33_brief_widths.py`, `r33_ctx.py`, `r33_grep_paths.py`, `r33_o13_told.py`,
  `r33_pass_checks.py`, `r33_phrase_records.py`, `r33_record_times.py`, `r33_replace_lines.py`,
  `r33_session_activity.py`, `r33_session_cmds.py`, `r33_show_lines.py`, `r33_since_launch2_edits.py`,
  `r33_window_heads.py` and `r33_writer_version.py`. Archived on 2026-11-09 as round 33's lane `o` from
  `tmp/phase16-round33/o/` (its `blobs` a link to round 33's), with a 448-character label, which printed
  `TOTAL archive=74 left-out-copies=0 excluded=0 refused=0`, its full outputs, `o/r33_archive_{dryrun,run}.txt`,
  byte-identical. The CodeQL fixer then predicted 5 alerts in 5 of them (`orch/r33_o_prescreen.txt`): an `open()`
  outside a `with` in `r33_agent_launches.py`, `r33_ask_options.py`, `r33_ctx.py`, `r33_session_activity.py` and
  `r33_session_cmds.py`, as in rounds 31's and 32's five, and none in the fork's sixteen, and fixed them, run with
  `TMPDIR` set to `tmp/phase16-round33/codeql_stage/` over all 181 of round 33's archived files, the 107 lane probes,
  already fixed, among them (`orch/r33_o_codeql_fix.txt`; the diffs `orch/r33_o_codeql_diff_<name>.txt`; the pre-fix
  copies in `tmp/phase16-round33/orch/pre_codeql_o/`), after which the prescreen is silent on them
  (`orch/r33_o_prescreen_after.txt`), and all 74 compile, by `o/r33_compile_check.py` (`orch/r33_o_compile.txt`). G5
  and G-TMP pass on them, neither finding a literal line
  (`util/ad-hoc/2026-10-28_phase16_r14_o_r14_g5_gtmp_on_files.py`). Its gate script, `r33_rebuild_and_gate.bash`, a
  `.bash` file the archiver does not take, was archived by hand by `r33_archive_bash.py` as
  `2026-11-09_phase16_r33_o_r33_rebuild_and_gate.bash`, under the archiver's three header lines, the third naming the
  hand copy and round 33. The pass was generated by round 15's archived generator from
  `tmp/phase16-round33/orch/r33_spec.txt`, which `r33_spec_build.py` built from `r33_spec_src.txt`, and from
  `pass_r33_template.py.txt`, all kept there.

## Round 34 (archived 2026-11-14)

- **Lanes:** `a` = Lane 16P-R34A, `b` = Lane 16P-R34B, as relaunched on `1e5ac104` in session `07e7105d`; the first
  launch's lanes, on `4963cb52`, wrote no report, and their scratch, moved to
  `tmp/phase16-round34/launch1_ratelimited/`, is not archived (the pre-launch pass's record).
- **Reports:** archived by `o/r34_archive_reports.py`, rewritten whole for the relaunch (its first-launch form in
  `orch/pre_hand/r34_archive_reports.py.launch1.txt`), from session `07e7105d`'s subagent transcripts, agents
  `a4e78eaacb7e0dd1d` (A) and `a189e900f9e317343` (B), with `--round 1` and a marker no record holds, as round 11's
  resumed lanes were archived: the archiver labels each "not resumed", its name for a transcript read whole, and the
  archive's introduction says each was resumed once. The texts are 30,458 and 34,825 characters;
  `o/r34_archive_report_check.py`, new, checks that each text's sha256 equals the launch record's and its read copy's
  (`tmp/phase16-round34/r34_archive_report_check.txt`, ALL EQUAL). The lanes' transcripts are under the juniper-ml
  primary's project directory since session `07e7105d`'s exit.
- **Blob listings:** round 33's 44, `4963cb52`'s and, new, `1e5ac104`'s (46).
- **Excludes:** each lane's Housekeeping list, by `o/r34_archive_lanes.py`, rewritten whole (its form as found in
  `orch/pre_hand/r34_archive_lanes.py.launch1.txt`).
- **Printed:** `TOTAL archive=194 left-out-copies=0 excluded=26381 refused=0` (154 of lane `a`'s probes, from its root
  and its twelve forks' directories, and 40 of lane `b`'s), its dry run and its real run byte-identical
  (`tmp/phase16-round34/r34_archive_{dryrun,run}.txt`, the dry run kept as `r34_archive_dryrun_kept.txt`), dated
  2026-11-14. A first dry run dated 2026-11-15 was re-dated; its outputs are kept as `*_dated1115.txt`, equal but for
  the date. Not archived: lane `a`'s `forkD1/replay_r33.bash` and `run_build.bash`, and lane `b`'s `stub_gh/gh`, the
  archiver taking `.py` files only (round 8's precedent).
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`,
  `tmp/phase16-round34/r34_excluded_by_content.txt`): of the 26,381 excluded, 24,725 are copies the listings
  recognise, and 1,656 are not. By blob id (`o/r34_by_blob.py`, its listing count moved to 23 by the Edit tool: round
  33's 19, `4963cb52`'s and, new, `1e5ac104`'s and `main`'s `187e3258`'s and `f9582a74`'s, whose files the lanes'
  merged trees copy; `r34_unrecognised_by_blob.txt`), 111 are no copies, 106 of lane `a`'s and five of lane `b`'s.
  `o/r34_unrecognised_cmp.py`, run per lane (`r34_unrecognised_cmp_{a,b}.txt`), finds lane `b`'s five and 92 of lane
  `a`'s byte copies of scratch files; lane `a`'s other 14 are its controls and rebuilds, each diffed against its
  original by `o/r34_none_diffs.py`, new (`r34_unrecognised_none_diffs.txt`): four one-line mutants of the spec
  builder (`forkA1/chk_mut_*`), two of round 33's (`forkD1/testroot_m_*`), the pass built from the fork's drafts and
  from the two trial values files (`forkA1/build_{drafts,trial1,trial2}/`, each with its applied copy), a one-line
  placeholder control (`forkA1/ph_ctl_1`), and the move tool's first-run form (`forkD1/moveroot_run1`).
- **Fixed:** the prescreen predicted 96 alerts in 62 of the 194 (`tmp/phase16-round34/r34_prescreen_probes.txt`): 82
  an `open()` outside a `with` statement, nine unused locals, three unused imports, one unused global and one empty
  `except`; the pre-fix copies are in `tmp/phase16-round34/orch/pre_codeql/`.
  `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py --round r34`, run with `TMPDIR` set to
  `tmp/phase16-round34/codeql_stage/`, refused once, on lane `a`'s `a_forkA1_a1_builder_features` (an unused
  `from pathlib import Path`, a from-import it does not drop), and stopped once, on lane `a`'s
  `a_forkA2_a2_minimal_windows` (`cover_end` bound twice, renamed at the flagged line only), its first two runs'
  outputs kept (`r34_codeql_fix_{refused1,still2}.txt`); both were edited by hand by the Edit tool, each with a header
  line (`r34_codeql_hand_diff_{a1_builder_features,a2_minimal_windows}.txt`), and its third run fixed 60 files, 94
  alerts (`r34_codeql_fix.txt`). The prescreen is then silent on the 194 (`r34_prescreen_probes_after.txt`), and 194
  of 194 compile, no `.pyc` written under `util/ad-hoc/` (`r34_compile_probes.txt`).
- **G5:** 13 literal lines in 13 of the 194 (`tmp/phase16-round34/r34_g5_check_lanes.txt`; the lists in
  `r34_g5_files{,_tool,_hand}.txt`), four of lane `a`'s, `a_forkD1_replay_move`, `a_forkD1_setup_testroot`,
  `a_forkN_reflogs_all` and `a_reflogs_all`, and nine of lane `b`'s, `b_f_record_fa_draft_diffs`,
  `b_f_record_fa_fill_check`, `b_f_record_fa_values_diff`, `b_f_record_fh_h1025_cites`, `b_f_untouched_u_cited_files`,
  `b_f_untouched_u_g5_markers`, `b_f_untouched_u_legs_state`, `b_f_untouched_u_reflog` and `b_f_untouched_u_sweep`.
  The G5 tool (its self-test 18 of 18, `r34_g5_selftest.txt`) rewrote eleven (`r34_g5_apply.txt`; the before copies in
  `tmp/phase16-round34/g5_before/`), each file's `--reverse` output equal to its before copy, 11 of 11
  (`r34_g5_reverse.txt`), and refused two, lane `a`'s `a_forkD1_replay_move` (`:29`) and `a_forkD1_setup_testroot`
  (`:73`), each a `TMPDIR=` keyword argument of `dict(os.environ, …)`: both were edited by hand, each value from
  `Path.home()` with a header line (their pre-edit copies in `g5_before_hand/`;
  `r34_g5_hand_diff_a_forkD1_{replay_move,setup_testroot}.txt`). G5 then passes on the 194, no literal line
  (`r34_g5_check_after.txt`). With lane `o`'s one hand edit (below), the G5 account becomes 137, 126 by the tool and
  eleven by hand.
- **G-TMP:** 13 lines in six of the 194, by `main`'s checker and baseline (copies in
  `tmp/phase16-round34/orch/pass_facts/gtmp_main/`, the same blobs as at `main`'s `16f2512b` and `a949d504`,
  `13695754` and `372c6ce1`), run with `--root .` (`tmp/phase16-round34/r34_gtmp_lanes_after.txt`): docstring and
  placeholder-root paths, two `split("/tmp/")` lines in a classifier, and lane `b`'s `u_legs_state`, a `stat`-only
  `RUN = Path("/tmp/juniper-e2e")` and three docstring lines. They are left as archived: the landing lists this
  branch's files in `main`'s baseline (the owner's ruling of 2026-11-12 22:59:33Z; h1025's G-TMP step).
- **Markers:** pre-commit's `detect-private-key` passed on the 194 probes
  (`tmp/phase16-round34/r34_detect_private_key{,_run}.txt`). The round's four `reports/` files, the report archive and
  the three briefs, which the configuration's top-level `exclude` hides from every hook, hold none of the pinned
  v6.0.0 hook's ten markers whole (`r34_marker_scan_reports.txt`); and the email and secret scan of the 199 new files,
  the 194, the report archive, the three briefs and the handoff of the pre-launch freeze, finds no email shape and no
  secret shape (`r34_email_secret_scan_archive.txt`).
- **The orchestrator's own scripts:** the 58 tools that `r34_copy_tools.py` copied from round 33's, each with its
  paths and names moved to round 34 (`o/r34_copy_tools_stdout.txt`), written and run in the session that wrote round
  33's pass; the pre-launch pass's tools, `o/r34_gtmp_branch_count.py`, its fork's eleven `o/r34_pre_*.py` and the
  orchestrator's `o/r34_pre_{banner,build_pass,test_builder}.py` and `o/r34_pre_rebuild_and_gate.bash`, with the
  relaunch's rewrites of the brief tools (each copied form in `orch/pre_hand/`); `r34_prompt_verbatim.py`, new in the
  session that launched round 34 first (2026-11-09 15:46:40Z), and `r34_last_report_text.py`, new in the relaunching
  session (2026-11-13 02:37:43Z); the archive session's `r34_archive_reports.py` and `r34_archive_lanes.py`, rewritten
  whole, `r34_by_blob.py`, edited, and `r34_none_diffs.py` and `r34_archive_report_check.py`, new; and this pass's,
  `r34_move_tools.py`, rewritten whole (its copied form `orch/pre_hand/r34_move_tools.py.txt`), which moved six of the
  copied tools one round on (35 replacements, each required to match once; the pre-move copies in `orch/pre_move/`):
  the build tool's file set, eight, its comment on its own figures and its test for an unfilled placeholder, now a
  pattern (Lane 16P-R34A's NIT 21), as the fill tool's is, the spec builder's docstring, the builder test's trees and
  its new T6 (Lane 16P-R34A's calls), the gate script's base, replay copy and filter and its two new G-TMP lines, and
  the two fill tools' round words; it ran twice, each on the pre-move copies, first at 00:58:02Z, which left one line
  of the JSON fill tool's docstring 143 characters wide, and again at 00:58:48Z once that move was rewrapped, the
  other five tools byte-identical across the two runs (the first run's form, tools and output in `orch/move_run1/`);
  `r34_fill_facts.py`, edited after the move to fill the spec's three sources from their templates too, and
  `r34_build_pass.py`, to fill and check the joined spec source (their moved forms in `orch/pre_hand/`);
  `r34_banners.py` and `r34_sweep_classes.py`, rewritten whole, the latter with the thirty-nine classes of the fork's
  `rd_sweep.py`, its block copied unchanged; `r34_pre_build_pass.py`'s `placeholders()` (Lane 16P-R34A's NIT 21) and
  `r34_gtmp_branch_count.py`'s pass pattern (its NIT 9), fixed, their as-run forms kept (`orch/pre_hand/`); and
  `r34_facts.py`, its reflog dates extended to 2026-11-15 and its docstring's stale round words made general (its
  prior form `orch/pre_hand/r34_facts.py.pre_pass.txt`). The fork that re-derived round 34's findings and drafted the
  spec's three sources, the two banners' sources, this section's template, the pass's docstring and the record's two
  parts (`orch/r34_findings_rederived.md`; the drafts as it returned them in `orch/fork_drafts/`) wrote its probes in
  `orch/fork_rd/` (`rd_*.py`), copied to `o/` as `r34_rd_*.py` to be archived with the orchestrator's own; its inline
  commands are listed in `orch/fork_rd/rd_inline_cmds_fork.md`, and the session's own in
  `orch/r34_inline_cmds_65ea.md`, written after this freeze, last. Of lane `o`'s 91 scripts and its two gate scripts,
  54 were invoked by name in a Bash command, as `r34_tools_run.py` counts them (`python3` or `bash` before a
  `tmp/phase16-round34/o/` path), in the transcripts of the four sessions that worked on round 34, `4d06bd18`,
  `07e7105d`, `0fe90bb3` and this one, and of the forks that worked for them (`4d06bd18`'s round-33 pass fork and its
  round-34 briefs fork, `07e7105d`'s fork, which drafted the pre-launch pass and rebuilt the relaunch's briefs, and
  this session's first), by 01:53:51Z, before the final fill (`orch/r34_r34_tools_run.txt`), and the same 54 at
  02:15:54Z with the second fork's transcript added (`orch/fork_check/fc_tools_run_0215.txt`), both gate scripts among
  them, `r34_pre_rebuild_and_gate.bash` first in the pre-launch pass's gate trial at 2026-11-13 00:03:48Z and
  `r34_rebuild_and_gate.bash` in this pass's at 01:43:33Z, and `r34_tools_run.py` itself; one more ran by name after
  that count only, `r34_archive_py_by_hand.py`, at 02:26Z, archiving the second fork's seven probes; ten ran only
  through another (`r34_main_overlap.py`, `r34_count_2360_vs_main.py` and `r34_2360_shared.py` through `r34_facts.py`;
  `r34_build_pass.py` through the gate script, in its trial and final runs; `r34_pre_build_pass.py` through the
  pre-launch pass's gate script; `r34_width_gate.py` through both gate scripts; `r34_spec_build.py` through
  `r34_build_pass.py`, `r34_pre_build_pass.py`, `r34_test_builder.py`, `r34_pre_test_builder.py`, the pre-launch
  fork's `r34_pre_fork_trial.py` and this pass's fork's `rd_spec_trial.py`, and loaded by `r34_wrap_q.py`,
  `r34_banners.py`, `r34_pre_banner.py`, `r34_rewrap_item.py` and `r34_rewrap_briefs.py`; `r34_rewrap_item.py` through
  `r34_rewrap_briefs.py` and `r34_rewrap_common.py`; `r34_fill_facts.py` through `r34_fill_json.py`, for this pass's
  trial fills and its final ones; and `r34_banners.py` through `r34_fill_json.py`, after that count only, at 01:57:56Z
  with `--banner-check` and at 01:58:07Z, when it inserted the two banners, whose files are kept in
  `orch/banner_run1/`, and again at the fill of 02:28:41Z, the last with `--banner`
  (`orch/r34_banners_stdout_final.txt`), when it inserted them as the second fork's check corrected them; round 35,
  Lane 16P-R35A's MINOR 10); fourteen ran under the names they were written with, outside `o/` (this pass's fork's
  eight `rd_*.py`, from `orch/fork_rd/`, in its transcript from 01:05:14Z to 01:38:05Z; the relaunch fork's five
  `rl_*.py`, from `orch/fork_relaunch/`, in session `07e7105d`'s fork's from 2026-11-13 00:47:38Z to 01:17:21Z; and
  #2360's regression
  runner, twice as `tmp/pr2360/run_regression_step_local.py` in worktree `wobbly-skipping-yao`, in session
  `07e7105d`'s, at 2026-11-12 01:51:22Z and 02:05:43Z (its lines 616 and 1007; `fc_tool_runs_strict.txt`'s four also
  count the two `api-request-blob` records, lines 1547 and 1613, that echo those calls; round 35, Lane 16P-R35A's
  MINOR 5)); and fourteen never ran, none named by another `o/` script or run in another form:
  `r34_approval_records.py`, `r34_block_words.py`, `r34_brief_widths.py`, `r34_ctx.py`, `r34_grep_paths.py`,
  `r34_o13_told.py`, `r34_pass_checks.py`, `r34_replace_lines.py`, `r34_session_cmds.py`, `r34_short_lines.py`,
  `r34_show_lines.py`, `r34_since_launch2_edits.py`, `r34_window_heads.py` and `r34_writer_version.py` (54, one, ten,
  14 and 14, 93 in all; `orch/fork_check/fc_tool_calls.txt` and `fc_tool_runs_strict.txt`). Archived on 2026-11-15 as
  round 34's lane `o` from `tmp/phase16-round34/o/` (its `blobs` a link to round 34's), with a 445-character label,
  which printed `TOTAL archive=91 left-out-copies=0 excluded=0 refused=0`, its full outputs,
  `o/r34_archive_{dryrun,run}.txt`, byte-identical. The CodeQL fixer then predicted 6 alerts in 6 of them
  (`orch/r34_o_prescreen.txt`): an `open()` outside a `with` in `r34_agent_launches.py`, `r34_ask_options.py`,
  `r34_ctx.py`, `r34_session_activity.py` and `r34_session_cmds.py`, as in rounds 31's to 33's five, and an unused
  local in the pre-launch fork's `r34_pre_addadd_probe.py`, none in the fork's eight `r34_rd_*.py`, and fixed them,
  run with `TMPDIR` set to `tmp/phase16-round34/codeql_stage/` over all 285 of round 34's archived Python files, the
  194 lane probes, already fixed, among them (`orch/r34_o_codeql_fix.txt`; the diffs
  `orch/r34_o_codeql_diff_<name>.txt`; the pre-fix copies in `tmp/phase16-round34/orch/pre_codeql_o/`), after which
  the prescreen is silent on them (`orch/r34_o_prescreen_after.txt`), and all 91 compile, by `o/r34_compile_check.py`
  (`orch/r34_o_compile.txt`). G5 found 3 literal lines in one of them, `r34_build_common_brief.py`
  (`orch/r34_o_g5_check.txt`), which the rewrite tool refused, two of its needles standing inside string literals
  (`orch/r34_o_g5_rewrite_check.txt`; its self-test 18 of 18, `orch/r34_o_g5_selftest.txt`): it was edited by hand by
  the Edit tool, its `WT` and the home directory in two lines of the brief's text derived from `Path.home()`, their
  values unchanged on this host, with a header line (its pre-edit copy in `tmp/phase16-round34/g5_before_hand_o/`;
  `orch/r34_o_g5_hand_diff_build_common_brief.txt`), after a first hand edit that kept those two lines under the
  checker's allow marker was undone so that the account's "rewritten to `Path.home()`" holds (that form kept as
  `g5_before_hand_o/build_common_brief_marker_form.py.txt` and its diff as
  `orch/r34_o_g5_hand_diff_build_common_brief_marker_form.txt`). G5 then passes on the 91
  (`orch/r34_o_g5_check_after.txt`), and the account becomes 137. G-TMP, by `main`'s checker and baseline, finds 6
  lines in three of them, `r34_build_common_brief.py`, `r34_rd_sweep.py` and `r34_sweep_classes.py`, in a brief's text
  and in two sweeps' patterns (`orch/r34_o_gtmp.txt`), left as archived, as the lanes' are. Its gate script,
  `r34_rebuild_and_gate.bash`, a `.bash` file the archiver does not take, was archived by hand by
  `r34_archive_bash.py` as `2026-11-15_phase16_r34_o_r34_rebuild_and_gate.bash`, under the archiver's three header
  lines, the third naming the hand copy and round 34. So was the pre-launch pass's gate script,
  `r34_pre_rebuild_and_gate.bash`, as `2026-11-15_phase16_r34_o_r34_pre_rebuild_and_gate.bash`; both pass
  `shellcheck --severity=warning` (`orch/r34_archive_bash_shellcheck.txt`), each body's sha256 its source's
  (`orch/r34_archive_bash_stdout.txt`). The relaunch fork's five brief builders (`orch/fork_relaunch/rl_*.py`) and
  #2360's regression runner, copied from the worktree in which that fix was made
  (`orch/pr2360_probe/wobbly_tmp_pr2360/run_regression_step_local.py`), were copied into `o/` as `r34_rl_*.py` and
  `r34_pr2360_run_regression_step_local.py` before the archive, with the fork's eight probes, so that the wrapper
  archived all fourteen with lane `o`. The second fork's seven probes (`orch/fork_check/fc_*.py`), written after that
  archive, were archived by hand by `r34_archive_py_by_hand.py` as `2026-11-15_phase16_r34_o_r34_fc_*.py`, under the
  archiver's three header lines, each body's sha256 its source's (`orch/r34_archive_fc_by_hand_stdout.txt`); the
  prescreen, G5, G-TMP and the compile check are clean on them (`orch/r34_fc_{prescreen,g5,gtmp,compile}.txt`). The
  pass was generated by round 15's archived generator from `tmp/phase16-round34/orch/r34_spec.txt`, which
  `r34_spec_build.py` built from `r34_spec_src.txt`, and from `pass_r34_template.py.txt`, all kept there.

## Round 35 (archived 2026-11-15)

- **Lanes:** `a` = Lane 16P-R35A, `b` = Lane 16P-R35B, launched on `9645cbbc` in session `71f42d9f` and not resumed
  (round 35's record).
- **Reports:** archived by `o/r35_archive_reports.py`, rewritten whole for round 35 (its copied form in
  `orch/pre_hand/r35_archive_reports.py.copied.txt`), from session `71f42d9f`'s subagent transcripts, agents
  `a2c862c09f4c78b06` (A) and `a0d3d3b782316f964` (B), with `--round 1` and a marker no record holds, each report its
  transcript's last assistant text, which the archiver labels "not resumed"; Lane A's last plain-string user record,
  its line 1751 (06:22:15Z), is a fork's task notification, by round 34's `o/r34_rl_record_kind.py`, which prints no
  text. The texts are 21,343 and 30,799 characters; `o/r35_archive_report_check.py`, rewritten whole, checks that each
  text's sha256 equals the one printed when it was read and its read copy's
  (`tmp/phase16-round35/r35_archive_report_check.txt`, ALL EQUAL). The lanes' transcripts are under the juniper-ml
  primary's project directory since session `71f42d9f`'s exit.
- **Blob listings:** round 34's 46, `57ab577a`'s and `9645cbbc`'s (48).
- **Excludes:** each lane's list of what to leave out of any archive, by `o/r35_archive_lanes.py`, rewritten whole
  (its copied form in `orch/pre_hand/r35_archive_lanes.py.copied.txt`).
- **Printed:** `TOTAL archive=100 left-out-copies=0 excluded=22611 refused=0` (70 of lane `a`'s probes, 29 from its
  root, 17 from its fork F1's directory and 24 from its fork F2's, and 30 of lane `b`'s, seven from its root and 13,
  six and four from its three forks'), its dry run and its real run byte-identical
  (`tmp/phase16-round35/r35_archive_{dryrun,run}.txt`, the dry run kept as `r35_archive_dryrun_kept.txt`), dated
  2026-11-15. Not archived: the lanes' `.bash` files, each a copy or an extraction (beside those in their copied
  trees, lane `a`'s two copies of round 34's archived gate scripts in `sc_copies/` and four repository scripts
  extracted at `187e3258` and `f694a450` in `ext/`, and lane `b`'s fork F1's eight, `*_187e.bash` and `*_f694.bash`,
  the same kind), the archiver taking `.py` files only (round 8's precedent).
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`,
  `tmp/phase16-round35/r35_excluded_by_content.txt`): of the 22,611 excluded, 22,368 are copies the listings
  recognise, and 243 are not. By blob id (`o/r35_by_blob.py`, rewritten whole, its listing count 26: round 34's 23,
  the two freezes' `57ab577a` and `9645cbbc`, and `main`'s `12cd4d22`, which Lane 16P-R35B's fork F1 extracted; it
  reads the lanes through `orch/lanes_as_r14/`, two links that give them the names it takes;
  `r35_unrecognised_by_blob.txt`), 217 are no copies, 128 of lane `a`'s and 89 of lane `b`'s; the other 26 copy 16
  files of `12cd4d22` and two of `117d20d5`, and eight of lane `a`'s own probes. `o/r35_unrecognised_cmp.py`, run per
  lane (`r35_unrecognised_cmp_{a,b}.txt`), finds 120 of lane `a`'s and 85 of lane `b`'s byte copies of scratch files.
  Lane `b`'s other four are in its fork F1's tree `fork1/r35o_tree/`, four of `o/`'s archive tools under their
  archived names as they stood before this archive's session rewrote them, each `cmp`-equal to its copied form in
  `orch/pre_hand/`; lane `a`'s other eight are its forks' rebuilds and controls, each diffed against its original by
  `o/r35_none_diffs.py`, rewritten whole with an explicit map of each file to its original
  (`r35_unrecognised_none_diffs.txt`; its first run, which took two header lines off the archived G-TMP tool where it
  has three, was corrected and run again, its output overwritten): round 34's pass built by fork F1 from the trial,
  second trial and two of the final values files (`forkF1/root10_{trial,trial2,final1,final2}/`), two one-line mutants
  of round 34's spec builder (`forkF1/root10_mut/`, `forkF1/root_tb_mut/`), round 34's move tool's first-run form
  (`forkF1/root_mv1/move_run1.py`, byte-identical to `tmp/phase16-round34/orch/move_run1/r34_move_tools_run1.py.txt`),
  and fork F2's copy of round 34's archived G-TMP count tool below its header (`forkF2/x/arch_gtmp_body.py`, equal to
  `util/ad-hoc/2026-11-15_phase16_r34_o_r34_gtmp_branch_count.py` below its first three lines).
- **Fixed:** the prescreen predicted 49 alerts in 41 of the 100 (`tmp/phase16-round35/r35_prescreen_probes.txt`): 43
  an `open()` outside a `with` statement, five unused locals and one unused import; the pre-fix copies are in
  `tmp/phase16-round35/orch/pre_codeql/`. `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py --round r35`, its
  self-test 22 of 22 (`r35_codeql_selftest.txt`), run with `TMPDIR` set to `tmp/phase16-round35/codeql_stage/`, first
  with `--check`, which counts and writes nothing (`r35_codeql_fix_check.txt`), fixed all 41 files, 49 alerts,
  refusing none, so that no probe was edited by hand for CodeQL (`r35_codeql_fix.txt`). The prescreen is then silent
  on the 100 (`r35_prescreen_probes_after.txt`), and 100 of 100 compile, no `.pyc` written under `util/ad-hoc/`
  (`r35_compile_probes.txt`), both again after the G5 edits below (`r35_prescreen_probes_after_g5.txt`,
  `r35_compile_probes_after_g5.txt`).
- **G5:** six literal lines in six of the 100 (`tmp/phase16-round35/r35_g5_check_lanes.txt`; the list in
  `r35_g5_files.txt`), five of lane `a`'s, `a_forkF1_ctl_refusals`, `a_forkF1_t6_mutation`, `a_forkF2_cite_mtimes`,
  `a_forkF2_count_lists` and `a_forkF2_win_check`, and one of lane `b`'s, `b_b_reflogs_all`. The G5 tool (its
  self-test 18 of 18, `r35_g5_selftest.txt`) rewrote four (`r35_g5_apply.txt`; the before copies in
  `tmp/phase16-round35/g5_before/`), each file's `--reverse` output equal to its before copy, 4 of 4
  (`r35_g5_reverse.txt`), and refused two, lane `a`'s `a_forkF1_ctl_refusals` (`:29`) and `a_forkF1_t6_mutation`
  (`:22`), each a `TMPDIR` value in a dict display: both were edited by hand by the Edit tool, each value from
  `Path.home()` with a header line at `:5` that gives the value's line both after its own insertion and before it,
  `:30` and `:29`, `:23` and `:22` (round 34's two gave the second only, Lane 16P-R35B's MINOR 15; their pre-edit
  copies in `g5_before_hand/`, beside the G5 tool's before copies of the two, kept as `*.g5_before_copy`;
  `r35_g5_hand_diff_a_forkF1_{ctl_refusals,t6_mutation}.txt`). G5 then passes on the 100, no literal line
  (`r35_g5_check_after.txt`). One of the six, `a_forkF2_win_check`, was also fixed for CodeQL, so that 46 of the 100
  changed, two of them by hand. The G5 account becomes 143, 130 by the tool and thirteen by hand.
- **G-TMP:** no line in the 100, by `main`'s checker and baseline (copies in
  `tmp/phase16-round35/orch/pass_facts/gtmp_main/`, the same blobs as at `main`'s `f181856f`, `13695754` and
  `372c6ce1`), run with `--root .` (`tmp/phase16-round35/r35_gtmp_lanes_after.txt`).
- **Markers:** pre-commit's `detect-private-key` passed on the 100 probes
  (`tmp/phase16-round35/r35_detect_private_key{,_run}.txt`). The round's four `reports/` files, the report archive and
  the three briefs, which the configuration's top-level `exclude` hides from every hook, hold none of the pinned
  v6.0.0 hook's ten markers whole (`r35_marker_scan_reports.txt`); and the email and secret scan of the 106 new files,
  the 100, the report archive, the three briefs and the two handoffs new to the tree, h1115f and h1115r, finds no
  email shape and no secret shape (`r35_email_secret_scan_archive.txt`).
- **The orchestrator's own scripts:** the 81 tools that `r35_copy_tools.py` copied from round 34's, each with its
  paths and names moved to round 35 (`o/r35_copy_tools_stdout.txt`), written and run in the session that wrote round
  35's pre-launch pass, with that session's `r35_pre_main_cites.py`, `r35_pre_blob_paths.py` and
  `r35_pre_grep_rev.py`, and its `orch/r35_tail_transcript.py`, written outside `o/` and run once, at 03:26:52Z, on
  session `65eabfc3`'s transcript, which lane `o`'s archive therefore missed, archived by hand in round 36 as
  `2026-11-16_phase16_r35_o_r35_tail_transcript.py` (round 36, Lane 16P-R36A's MAJOR 1); the pre-launch pass's tools,
  `o/r35_pre_build_pass.py`, `r35_pre_test_builder.py` and `r35_pre_rebuild_and_gate.bash`, round 34's pre-launch
  pass's moved by hand, with that session's edits of other copied tools (each copied form in `orch/pre_hand/`), and
  its fork's helpers, copied into `o/` by `r35_copy_fork_scripts.py`, new, as `r35_fb_*.py` (the brief-building fork's
  eleven, `orch/fork_briefs/fb_*.py`) and `r35_fp_extract_tree.py` (`orch/fork_pre/fp_extract_tree.py`);
  `r35_build_lanes.py`, which that fork wrote new in `o/` (its transcript's line 315, 04:09:27Z; round 36, Lane
  16P-R36A's NIT 11); the archive session's `r35_archive_reports.py`, `r35_archive_lanes.py`,
  `r35_archive_report_check.py`, `r35_by_blob.py` and `r35_none_diffs.py`, rewritten whole (each copied form in
  `orch/pre_hand/`), and `r35_agent_prompt.py`, new; and this pass's, `r35_move_tools.py`, written whole by the tools
  fork (its copied form `orch/pre_hand/r35_move_tools.py.copied.txt`), which moved seven of the copied tools one round
  on (34 replacements, each required to match once, in order; the pre-move copies in `orch/pre_move/`): the build
  tool's docstring, pass, file set, six, comments and record constants, the spec builder's docstring, the builder
  test's trees and file sets, round 34's spec on `1e5ac104`'s eight files and round 33's on `36ef1019`'s ten, the gate
  script's base, pass, replay copy and filter, the two fill tools' round words and, as in the build tool's and the
  G-TMP count tool's docstrings, a path that the copy tool had moved to a round-35 file that does not exist (three
  such paths in all, each replaced; round 36, Lane 16P-R36A's MINOR 5), and the G-TMP count tool's docstring; it ran
  twice, each on the pre-move copies, first at 12:22:10Z, without the G-TMP count tool's two moves, and again once
  they were added, the other six tools byte-identical across the two runs (the first run's form, tools and output in
  `orch/move_run1/`); `r35_banners.py`, rewritten whole by that fork for the two new banners (its copied form
  `orch/pre_hand/r35_banners.py.copied.txt`); `r35_sweep_classes.py`, rewritten whole with the forty-seven classes of
  the drafting fork's `rd_sweep.py`, its block copied unchanged, and `r35_sweep_classes_eq.py`, new, which finds the
  two files' classes equal by `ast`; and `r35_archive_o.py`, rewritten whole with its round argument moved to 35 (its
  copied form in `orch/pre_hand/`). The fork that re-derived round 35's findings and drafted the templates of the
  spec's three sources, the two banners' sources, this section's template, the pass's docstring and the record's two
  parts (`orch/r35_findings_rederived.md`; the drafts as it returned them in `orch/fork_drafts/`) wrote its probes in
  `orch/fork_rd/` (`rd_*.py`), and the fork that moved the pass's tools wrote its own in `orch/fork_tools/`
  (`ft_*.py`), copied to `o/` as `r35_rd_*.py` and `r35_ft_*.py` to be archived with the orchestrator's own; their
  inline commands are listed in `orch/fork_rd/rd_inline_cmds_fork.md` and `orch/fork_tools/ft_inline_cmds.md`, and the
  session's own in `orch/r35_inline_cmds_74ae.md`, begun at 12:05:17Z and finished after this freeze (its last part
  appended at 13:52:20Z; round 36, Lane 16P-R36A's NIT 11). Of lane `o`'s 116 scripts and its two gate scripts, 37
  were invoked by name in a Bash command, as `r35_tools_run.py` counts them (`python3` or `bash` before a
  `tmp/phase16-round35/o/` path), in the transcripts of the two sessions that worked on round 35, `71f42d9f` and this
  one, and of the forks that worked for them (`71f42d9f`'s fork, which built round 35's briefs and drafted its
  pre-launch pass, and this session's tools fork, drafting fork and check fork), by 13:34Z
  (`orch/fork_check/fc_tools_run_1334.txt`): 34 of them by 13:18:10Z, before the pass's first fill
  (`orch/r35_r35_tools_run.txt`), and three after it, `r35_fill_json.py` at 13:19:15Z, `r35_rebuild_and_gate.bash` at
  13:19:17Z and `r35_sweep_classes.py` at 13:30:31Z, in the check fork's sweep of the applied tree; both gate scripts
  among them, `r35_pre_rebuild_and_gate.bash` first in the pre-launch pass's gate trial at 04:29:57Z, and
  `r35_tools_run.py` itself; one more ran by name after that count only, `r35_archive_py_by_hand.py`, at 13:40Z,
  archiving the check fork's eleven probes; fifteen ran only through another (`r35_head_reflogs.py`,
  `r35_main_overlap.py`, `r35_count_2360_vs_main.py`, `r35_open_pr_paths.py` and `r35_2360_shared.py` through
  `r35_facts.py`, from the pre-launch session's first read at 03:29:16Z; `r35_build_pass.py` through the gate script,
  in its trial and final runs; `r35_pre_build_pass.py` through the pre-launch pass's gate script; `r35_width_gate.py`
  and `r35_gtmp_branch_count.py` through both gate scripts; `r35_spec_build.py` through `r35_build_pass.py`,
  `r35_pre_build_pass.py`, `r35_test_builder.py` and `r35_pre_test_builder.py`, and loaded by `r35_wrap_q.py`,
  `r35_banners.py`, `r35_rewrap_item.py` and `r35_rewrap_briefs.py`; `r35_wrap_q.py` through `r35_build_pass.py` and
  `r35_pre_build_pass.py` and through the drafting fork's `rd_text_trials.py`; `r35_rewrap_item.py` through
  `r35_rewrap_briefs.py` and `r35_rewrap_common.py`; `r35_fill_facts.py` through `r35_fill_json.py`, for the pass's
  trial and final fills; `r35_banners.py` through `r35_fill_json.py`, at 13:24:42Z with `--banner-check` and at
  13:24:46Z, when it inserted the two banners, whose files are kept in `orch/banner_run1/`, and loaded by the tools
  fork's `ft_banner_trial.py` on scratch copies at 12:24:07Z; and `r35_para_sweep.py` through `r35_sweep_classes.py`
  and the drafting fork's `rd_sweep.py`); twenty-nine ran under the names they were written with, outside `o/` (the
  brief-building fork's eleven `fb_*.py`, from `orch/fork_briefs/`, in its transcript from 03:39:39Z to 05:02:45Z, and
  its `fp_extract_tree.py`, from `orch/fork_pre/`, at 04:25:18Z; the tools fork's four `ft_*.py`, from
  `orch/fork_tools/`, from 12:21:51Z to 12:26:25Z; and the drafting fork's thirteen `rd_*.py`, from `orch/fork_rd/`,
  from 12:21:36Z to 13:11:06Z, round 36, Lane 16P-R36A's MINOR 7); and thirty-six never ran, none run by a script that
  ran or in another form, five of them named only by scripts that never ran (`r35_pre_fork_trial.py`,
  `r35_pre_join.py`, `r35_pre_sweep.py` and `r35_window_activity.py`) or by a docstring (`r35_rl_build_lanes.py`):
  `r35_approval_records.py`, `r35_ask_options.py`, `r35_block_words.py`, `r35_ctx.py`, `r35_grep_paths.py`,
  `r35_o13_told.py`, `r35_pass_checks.py`, `r35_phrase_records.py`, `r35_pr2360_run_regression_step_local.py`, round
  34's pre-launch probes as copied, `r35_pre_addadd_probe.py`, `r35_pre_banner.py`, `r35_pre_dryrun_classes.py`,
  `r35_pre_fill_old.py`, `r35_pre_fork_trial.py`, `r35_pre_h1025_cites.py`, `r35_pre_join.py`,
  `r35_pre_pull_contents.py`, `r35_pre_pull_windows.py`, `r35_pre_sweep.py`, `r35_pre_sweep_paras.py` and
  `r35_pre_window_cmds.py`, `r35_prompt_records.py`, `r35_prompt_verbatim.py`, `r35_record_times.py`,
  `r35_replace_lines.py`, round 34's relaunch fork's builders as copied, `r35_rl_build_head.py` and
  `r35_rl_build_lanes.py`, `r35_session_activity.py`, `r35_session_cmds.py`, `r35_short_lines.py`,
  `r35_show_lines.py`, `r35_since_launch2_edits.py`, `r35_transcript_grep.py`, `r35_window_activity.py`,
  `r35_window_heads.py` and `r35_writer_version.py` (37, one, fifteen, twenty-nine and 36, 118 in all;
  `orch/fork_check/fc_never_classify.txt` and `fc_mention_verbs.txt`). Archived on 2026-11-15 as round 35's lane `o`
  from `tmp/phase16-round35/o/` (its `blobs` a link to round 35's, `tmp/phase16-round35/blobs/`, 48 listings), with a
  392-character label, which printed `TOTAL archive=116 left-out-copies=0 excluded=0 refused=0`, its full outputs,
  `o/r35_archive_{dryrun,run}.txt`, byte-identical. The CodeQL fixer then predicted 7 alerts in 7 of them
  (`orch/r35_o_prescreen.txt`): an `open()` outside a `with` in `r35_agent_launches.py`, `r35_ask_options.py`,
  `r35_ctx.py`, `r35_session_activity.py` and `r35_session_cmds.py`, as in rounds 31's to 34's five, and in the
  drafting fork's `r35_rd_indents.py`, and an unused local in `r35_pre_addadd_probe.py`, round 34's pre-launch fork's,
  copied, and fixed them, run with `TMPDIR` set to `tmp/phase16-round35/codeql_stage/` over all 216 of round 35's
  archived Python files, the 100 lane probes, already fixed, among them (`orch/r35_o_codeql_fix.txt`; the pre-fix
  copies in `tmp/phase16-round35/orch/pre_codeql_o/`), after which the prescreen is silent on them
  (`orch/r35_o_prescreen_after.txt`), and all 116 compile, by `o/r35_compile_check.py` (`orch/r35_o_compile.txt`). G5
  and G-TMP, by `main`'s checker and baseline, find no literal line in them (`orch/r35_o_g5_check.txt`,
  `orch/r35_o_gtmp.txt`), so the G5 account stays at 143. Its gate script, `r35_rebuild_and_gate.bash`, a `.bash` file
  the archiver does not take, was archived by hand by `r35_archive_bash.py` as
  `2026-11-15_phase16_r35_o_r35_rebuild_and_gate.bash`, under the archiver's three header lines, the third naming the
  hand copy and round 35. So was the pre-launch pass's gate script, `r35_pre_rebuild_and_gate.bash`, as
  `2026-11-15_phase16_r35_o_r35_pre_rebuild_and_gate.bash`; both pass the pinned `shellcheck` hook
  (`orch/r35_archive_bash_shellcheck.txt`, shellcheck-py v0.10.0.1, `--severity=warning`), each body's sha256 its
  source's (`orch/r35_archive_bash_stdout.txt`). The check fork's eleven probes (`orch/fork_check/fc_*.py`), written
  after that archive, were archived by hand by `r35_archive_py_by_hand.py` as `2026-11-15_phase16_r35_o_r35_fc_*.py`,
  under the archiver's three header lines, each body's sha256 its source's (`orch/r35_archive_fc_by_hand_stdout.txt`);
  G5 and G-TMP find no literal line in them (`orch/r35_fc_{g5,gtmp}.txt`), and the prescreen predicted one alert, an
  `open()` outside a `with` in `fc_sweep_answered.py` (`orch/r35_fc_prescreen.txt`), which the CodeQL fixer then
  fixed, run over all 227 of round 35's archived Python files, the eleven among them (`orch/r35_fc_codeql_fix.txt`;
  the pre-fix copies in `tmp/phase16-round35/orch/pre_codeql_fc/`), after which the prescreen is silent on them and
  all eleven compile, as before it (`orch/r35_fc_{prescreen_after,compile,compile_after}.txt`; round 36's pre-launch
  pass). The pass was generated by round 15's archived generator from `tmp/phase16-round35/orch/r35_spec.txt`, which
  `r35_spec_build.py` built from `r35_spec_src.txt`, and from `pass_r35_template.py.txt`, all kept there.

## Round 36 (archived 2026-11-16)

- **Lanes:** `a` = Lane 16P-R36A, `b` = Lane 16P-R36B, launched on `b35c3e5e` in session `6d72d0f4` and not resumed
  (round 36's record).
- **Reports:** archived by `o/r36_archive_reports.py`, rewritten whole for round 36 (its copied form in
  `orch/pre_hand/r36_archive_reports.py.copied.txt`), from session `6d72d0f4`'s subagent transcripts, agents
  `a90a12a0655a55864` (A) and `a4ba67e50314046cc` (B), with `--round 1` and a marker no record holds (`grep -c`: 0 in
  each), each report its transcript's last assistant text, which the archiver takes whole and labels "not resumed"; in
  each transcript the only plain-string user record is its prompt, line 1 (`o/r36_prompt_records.py`). Lane A's text
  opens with a line written before its VERDICT line, archived as written. The texts are 16,960 and 24,870 characters;
  `o/r36_archive_report_check.py`, rewritten whole, checks that each text's sha256 equals the one printed when it was
  read and its read copy's (`tmp/phase16-round36/r36_archive_report_check.txt`, ALL EQUAL). The lanes' transcripts are
  under the juniper-ml primary's project directory since session `6d72d0f4`'s exit.
- **Blob listings:** round 35's 48, `f89a60a2`'s and `b35c3e5e`'s (50).
- **Excludes:** each lane's and each of its forks' lists of what to leave out of any archive, by
  `o/r36_archive_lanes.py`, rewritten whole (its copied form in `orch/pre_hand/r36_archive_lanes.py.copied.txt`): lane
  `a`'s seventeen directories in `p1/` and `p2/` (`p1/fig/` among them, which holds `g5root/`, the lane's G5 control
  with a home-path literal, never to be archived) and its copy `p2/block_words.py`, its fork F1's `x/` and `copies/`
  and its fork F2's eight directories; lane `b`'s six directories and six extracted scripts, its fork F1's `tools/`,
  `subs/` and `pass_r34.py`, and its fork F2's `x_hand/`, three `r34_*_copy.py` and `cascor_settings_f97e.py`.
- **Printed:** `TOTAL archive=65 left-out-copies=0 excluded=7755 refused=0` (43 of lane `a`'s probes, 15 from its
  root, 21 from its fork F1's `f1/s/` and 7 from its fork F2's directory, and 22 of lane `b`'s, 8 from its root and 7
  from each of its two forks'), its dry run and its real run byte-identical
  (`tmp/phase16-round36/r36_archive_{dryrun,run}.txt`, the dry run kept as `r36_archive_dryrun_kept.txt`), dated
  2026-11-16. Not archived: the lanes' `.bash` files, each a copy or an extraction (lane `b`'s
  `isolated_stack_{187e,f694}.bash` and those in the copied trees), the archiver taking `.py` files only (round 8's
  precedent).
- **By content** (`util/ad-hoc/2026-10-26_phase16_orchestrator_excluded_by_content.py`,
  `tmp/phase16-round36/r36_excluded_by_content.txt`): of the 7,755 excluded, 7,702 are copies the listings recognise,
  and 53 are not. By blob id (`o/r36_by_blob.py`, rewritten whole, its listing count 31: round 35's 26, the two
  freezes' `f89a60a2` and `b35c3e5e`, `main`'s `edea2eb1`, which Lane 16P-R36B read, juniper-cascor's `f97ea0c5`, its
  fork F2's extraction, and the pre-launch pass's dangling trial-1 commit `61d98435`, Lane 16P-R36A's `p1/ext/`; it
  reads the lanes through `orch/lanes_as_r14/`, two links that give them the names it takes;
  `r36_unrecognised_by_blob.txt`), 47 are no copies, 42 of lane `a`'s and 5 of lane `b`'s; the other 6 copy three
  files of `12cd4d22`, one of `61d98435`, one of `d042de23` (juniper-cascor's, the first cascor listing holding that
  blob) and one of lane `a`'s own probes. `o/r36_unrecognised_cmp.py`, run per lane
  (`r36_unrecognised_cmp_{a,b}.txt`), finds 40 of lane `a`'s and all 5 of lane `b`'s byte copies of scratch files;
  lane `a`'s other two are named by `o/r36_none_diffs.py`, rewritten whole with an explicit map
  (`r36_unrecognised_none_diffs.txt`): its fork F2's copy of round 35's move tool's first-run form
  (`f2/mv/tools/r35_move_tools_run1.py`), byte-identical to
  `tmp/phase16-round35/orch/move_run1/r35_move_tools_run1.py.txt`, a `.txt` file that the byte comparison's search for
  `*.py` files does not read, and the lane's G5 control (`p1/fig/g5root/…`), which its report names, its text never
  printed.
- **Fixed:** the prescreen predicted 5 alerts in 5 of the 65 (`tmp/phase16-round36/r36_prescreen_probes.txt`): two
  unused locals, one unused import and two an `open()` outside a `with` statement; the pre-fix copies are in
  `tmp/phase16-round36/orch/pre_codeql/`. `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py --round r36`, its
  self-test 22 of 22 (`r36_codeql_selftest.txt`), run with `TMPDIR` set to `tmp/phase16-round36/codeql_stage/`, first
  with `--check`, which counts and writes nothing (`r36_codeql_fix_check.txt`), fixed all 5 files, refusing none, so
  that no probe was edited by hand for CodeQL (`r36_codeql_fix.txt`). The prescreen is then silent on the 65
  (`r36_prescreen_probes_after.txt`), and 65 of 65 compile, no `.pyc` written under `util/ad-hoc/`
  (`r36_compile_probes.txt`), both again after the G5 rewrites below (`r36_prescreen_probes_after_g5.txt`,
  `r36_compile_probes_after_g5.txt`).
- **G5:** three literal lines in three of the 65 (`tmp/phase16-round36/r36_g5_check_lanes.txt`; the list in
  `r36_g5_files.txt`), each a home-directory path constant, lane `a`'s `a_reflog_since` and lane `b`'s
  `b_p01_fc_archive_verify` and `b_p06_reflogs`. The G5 tool (its self-test 18 of 18, `r36_g5_selftest.txt`) rewrote
  all three (`r36_g5_apply.txt`; the before copies in `tmp/phase16-round36/g5_before/`), each file's `--reverse`
  output equal to its before copy, 3 of 3 (`r36_g5_reverse.txt`), and refused none, so that none was edited by hand.
  G5 then passes on the 65, no literal line (`r36_g5_check_after.txt`). None of the three was also fixed for CodeQL,
  so that 8 of the 65 changed, none by hand. The G5 account becomes 146, 133 by the tool and thirteen by hand.
- **G-TMP:** one line in one of the 65, by `main`'s checker and baseline (copies in
  `tmp/phase16-round36/orch/pass_facts/gtmp_main/`, the same blobs as at `main`'s `0961e1ab`, `13695754` and
  `372c6ce1`), run with `--root .` (`tmp/phase16-round36/r36_gtmp_lanes_after.txt`): lane `a`'s `a_f1_s_all_runs`
  `:22`, a round-scratch path prefix that the probe searches for in the paths it reads, not a path it writes, left as
  archived for `main`'s baseline at the landing (the owner's ruling of 2026-11-12), as rounds 33 and 34 left theirs.
- **Markers:** pre-commit's `detect-private-key` passed on the 65 probes
  (`tmp/phase16-round36/r36_detect_private_key{,_run}.txt`). The round's four `reports/` files, the report archive and
  the three briefs, which the configuration's top-level `exclude` hides from every hook, hold none of the pinned
  v6.0.0 hook's ten markers whole (`r36_marker_scan_reports.txt`); and the email and secret scan of the 71 new files,
  the 65, the report archive, the three briefs and the two handoffs new to the tree, h1115g and h1115s, finds no email
  shape and no secret shape (`r36_email_secret_scan_archive.txt`).
- **Round 35's tail script, archived by hand:** `tmp/phase16-round35/orch/r35_tail_transcript.py`, which session
  `71f42d9f` wrote outside `o/` and ran once, at 03:26:52Z, and which round 35's lane-`o` archive therefore missed
  (Lane 16P-R36A's MAJOR 1), was archived by hand by `o/r36_archive_py_by_hand.py` as
  `2026-11-16_phase16_r35_o_r35_tail_transcript.py`, under round 35's lane-`o` label
  (`tmp/phase16-round35/orch/r35_o_label.txt`) and the archiver's three header lines, its body's sha256 its source's
  (`orch/r36_archive_tail_by_hand_stdout.txt`), dated as archived, as round 29 archived round 28's
  `r28_main_3_edits.py`; the prescreen, G5, G-TMP and the compile check are clean on it
  (`orch/r36_tail_{prescreen,g5,gtmp,compile}.txt`), so that round 35's archived Python files number 228.
- **The orchestrator's own scripts:** the 99 tools that `r36_copy_tools.py` copied from round 35's, each with its
  paths and names moved to round 36 (`o/r36_copy_tools_stdout.txt`), written and run in the session that wrote round
  36's pre-launch pass; the pre-launch pass's tools, `o/r36_pre_build_pass.py`, `r36_pre_test_builder.py` and
  `r36_pre_rebuild_and_gate.bash`, round 35's pre-launch pass's moved by hand, with that session's and its fork's
  edits of other copied tools (each copied form in `orch/pre_hand/`), and its fork's two scripts written outside `o/`,
  `orch/fork_briefs/fb_cite_check.py` and `fb_debug_guard.py`, copied into `o/` by `r36_copy_fork_scripts.py`,
  rewritten for round 36 with an infix (its copied form in `orch/pre_hand/`), as `r36_fbpre_cite_check.py` and
  `r36_fbpre_debug_guard.py` (`orch/r36_copy_fork_scripts_fbpre_stdout.txt`; Lane 16P-R36A's MAJOR 1's like), `o/`
  already holding a `r36_fb_cite_check.py`, round 35's tool as copied; the archive session's `r36_archive_reports.py`,
  `r36_archive_lanes.py`, `r36_archive_report_check.py`, `r36_by_blob.py` and `r36_none_diffs.py`, rewritten whole
  (each copied form in `orch/pre_hand/`), and `r36_dead_paths.py`, new, which lists every round-scratch path a tool
  names that does not exist; `r36_repoint_paths.py`, new, which moved 25 such paths and one live one,
  `r36_fb_cite_check.py`'s usage line, naming round 36's different script (`orch/r36_repoint_apply.txt`: 25
  `REPOINT DEAD` lines and one `REPOINT EXTRA`; round 37's pre-launch pass), in 17 copied tools this round neither
  rewrote nor moved, 16 in docstrings and 10 on 9 code lines, each tool's to the newest earlier round at which all of
  them exist (`orch/r36_repoint_{dryrun,dryrun2,apply}.txt`; the pre-edit copies in `orch/pre_repoint/`; Lane
  16P-R36A's MINOR 5 and Lane 16P-R36B's NIT 9), after `r36_was_now.py`, new, had re-classed the copy check's moved
  paths (`orch/r36_was_now_first.txt`); fourteen paths of three of those tools were then repointed by hand to each
  tool's home round, in `o/` and in the archived copies alike, after the check fork found that rule wrong for two
  tools that never run and six live paths passed over (`orch/r36_home_diff_*.txt`, the pre-edit copies in
  `orch/pre_home/`; round 36's record), the repoint tool's docstring gaining a paragraph that says so; and this
  pass's, `r36_move_tools.py`, written whole by the tools fork (its copied form
  `orch/pre_hand/r36_move_tools.py.copied.txt`), which moved seven of the copied tools one round on (33 replacements,
  each required to match once, in order; the pre-move copies in `orch/pre_move/`): the build tool's docstring, pass,
  file set, its comment's round words and record constants, the spec builder's docstring, pointed at round 35's kept
  copy and round 36's `pre_move/` copy, the builder test's trees, file sets and round constants, round 35's spec on
  `9645cbbc`'s six files and round 34's on `1e5ac104`'s eight, the gate script's base, pass, replay copy and filter,
  both its `pass_r35.py` names among them, the two fill tools' round words, and the G-TMP count tool's docstring;
  `r36_banners.py`, rewritten whole by that fork for the two new banners (its copied form
  `orch/pre_hand/r36_banners.py.copied.txt`); `r36_sweep_classes.py`, rewritten with the classes of the drafting
  fork's `rd_sweep.py`; and `r36_archive_o.py`, rewritten with its round argument moved to 36 (its copied form in
  `orch/pre_hand/`). The fork that re-derived round 36's findings and drafted the templates of the spec's three
  sources, the two banners' sources, this section's template, the pass's docstring and the record's two parts
  (`orch/r36_findings_rederived.md`; the drafts as it returned them in `orch/fork_drafts/`) wrote its probes in
  `orch/fork_rd/` (`rd_*.py`), and the fork that moved the pass's tools wrote its own in `orch/fork_tools/`
  (`ft_*.py`), copied to `o/` as `r36_rd_*.py` and `r36_ft_*.py` to be archived with the orchestrator's own; their
  inline commands are listed in `orch/fork_rd/rd_inline_cmds_fork.md` and `orch/fork_tools/ft_inline_cmds.md`, and the
  session's own in `orch/r36_inline_cmds_5c37.md`. Of lane `o`'s 114 scripts and its two gate scripts, 42 were invoked
  by name in a Bash command, as `r36_tools_run.py` counts them (`python3` or `bash` before a `tmp/phase16-round36/o/`
  path), in the transcripts of the two sessions that worked on round 36, `6d72d0f4` and this one, and of the forks
  that worked for them (`6d72d0f4`'s fork `a87a01113712dc2a7`, which drafted round 36's pre-launch pass and built its
  briefs, and this session's tools fork, drafting fork and check fork), by 09:22Z
  (`orch/fork_check/fc_tools_run_0922.txt`): 39 of them by 09:03:44Z, before the pass's first fill
  (`orch/r36_r36_tools_run.txt`), and three after it, `r36_fill_json.py` at 09:05:59Z, `r36_rebuild_and_gate.bash` at
  09:06:02Z and `r36_sweep_classes.py` at 09:18:59Z, in the check fork's sweep of the applied tree; both gate scripts
  among them, `r36_pre_rebuild_and_gate.bash` first in the pre-launch pass's gate trial at 2026-11-15 22:19:02Z, and
  `r36_tools_run.py` itself; two of the 42 the count takes from records that echo a request and carry no time,
  `r36_agent_prompt.py`, which first ran at this session's line 1271 (08:21:26Z), and `r36_sweep_classes_eq.py`, at
  its line 1977 (09:01:17Z); and three of the ten `r36_fb_*.py`, round 35's brief fork's tools as copied,
  `r36_fb_rebuild_lane_srcs.py` and `r36_fb_item_join.py`, which the pre-launch fork rewrote or used from 22:43:57Z,
  and `r36_fb_tool_calls.py`, run by the drafting fork at 08:36:17Z; fifteen ran only through another
  (`r36_head_reflogs.py`, `r36_main_overlap.py`, `r36_count_2360_vs_main.py`, `r36_open_pr_paths.py` and
  `r36_2360_shared.py` through `r36_facts.py`, from the pre-launch session's first read at 22:03:51Z;
  `r36_build_pass.py` through the gate script, in its trial and final runs; `r36_pre_build_pass.py` through the
  pre-launch pass's gate script; `r36_width_gate.py` and `r36_gtmp_branch_count.py` through both gate scripts;
  `r36_spec_build.py` through `r36_build_pass.py`, `r36_pre_build_pass.py`, `r36_test_builder.py` and
  `r36_pre_test_builder.py`, and loaded by `r36_wrap_q.py`, `r36_banners.py` and `r36_rewrap_item.py`; `r36_wrap_q.py`
  through `r36_build_pass.py` and `r36_pre_build_pass.py` and through the drafting fork's `rd_text_trials.py`;
  `r36_rewrap_item.py` through `r36_rewrap_briefs.py` and `r36_rewrap_common.py`; `r36_fill_facts.py` through
  `r36_fill_json.py`, for the pass's trial and final fills; `r36_banners.py` through `r36_fill_json.py`, at 09:09:10Z
  with `--banner-check` and at 09:09:15Z, when it inserted the two banners, whose files are kept in
  `orch/banner_run1/`, and loaded by the tools fork's `ft_banner_trial.py` on scratch copies at 08:34:42Z; and
  `r36_para_sweep.py` through `r36_sweep_classes.py` and the drafting fork's `rd_sweep.py`); thirteen ran under the
  names they were written with, outside `o/` (the pre-launch fork's two, `fb_debug_guard.py` at 22:51:24Z and
  `fb_cite_check.py` at 22:53:26Z, from `orch/fork_briefs/`; the tools fork's four `ft_*.py`, from `orch/fork_tools/`,
  first run from 08:32:32Z to 08:34:42Z; and the drafting fork's seven `rd_*.py`, from `orch/fork_rd/`, first run from
  08:28:35Z to 08:58:49Z), copied to `o/` as `r36_fbpre_*.py`, `r36_ft_*.py` and `r36_rd_*.py`; and 46 never ran, none
  run by a script that ran or in another form, five of them named only by scripts that never ran (`r36_pull_actor.py`
  and `r36_window_activity.py`, in `r36_pre_pull_windows.py`'s code) or by docstrings (`r36_pre_fork_trial.py`,
  `r36_pre_join.py` and `r36_pre_sweep.py`): `r36_approval_records.py`, `r36_ask_options.py`, `r36_block_words.py`,
  `r36_ctx.py`, the other seven `r36_fb_*.py` as copied (`r36_fb_banner_lines.py`, `r36_fb_blobs_at.py`,
  `r36_fb_cite_check.py`, `r36_fb_email_files.py`, `r36_fb_outline.py`, `r36_fb_pass_subs.py` and
  `r36_fb_shift_scan.py`), `r36_grep_paths.py`, `r36_o13_told.py`, `r36_pass_checks.py`, `r36_phrase_records.py`,
  `r36_pr2360_run_regression_step_local.py`, the pre-launch probes of rounds 34 and 35 as copied,
  `r36_pre_addadd_probe.py`, `r36_pre_banner.py`, `r36_pre_blob_paths.py`, `r36_pre_dryrun_classes.py`,
  `r36_pre_fill_old.py`, `r36_pre_fork_trial.py`, `r36_pre_grep_rev.py`, `r36_pre_h1025_cites.py`, `r36_pre_join.py`,
  `r36_pre_main_cites.py`, `r36_pre_pull_contents.py`, `r36_pre_pull_windows.py`, `r36_pre_sweep.py`,
  `r36_pre_sweep_paras.py` and `r36_pre_window_cmds.py`, `r36_prompt_verbatim.py`, `r36_pull_actor.py`,
  `r36_record_times.py`, `r36_replace_lines.py`, round 34's relaunch fork's builders as copied, `r36_rl_build_head.py`
  and `r36_rl_build_lanes.py`, `r36_session_activity.py`, `r36_session_cmds.py`, `r36_short_lines.py`,
  `r36_show_lines.py`, `r36_since_launch2_edits.py`, `r36_transcript_grep.py`, `r36_window_activity.py`,
  `r36_window_heads.py` and `r36_writer_version.py` (42, fifteen, thirteen and 46, 116 in all;
  `orch/fork_check/fc_through2.txt`). After that count, every tool run by name was one it counts,
  `r36_archive_py_by_hand.py` among them again, at 09:31:20Z and 09:31:25Z, archiving the check fork's eight probes,
  and `r36_facts.py` and `r36_ask_sweep.py` for the final read at 09:31:50Z to 09:31:53Z, so that a count over six
  transcripts, the check fork's among them, still gives 42 by name, the same 42 (`orch/r36_r36_tools_run_final.txt`,
  09:36:30Z). Archived on 2026-11-16 as round 36's lane `o` from `tmp/phase16-round36/o/` (its `blobs` a link to round
  36's, `tmp/phase16-round36/blobs/`, 50 listings), with a 432-character label, which printed
  `TOTAL archive=114 left-out-copies=0 excluded=0 refused=0`, its full outputs, `o/r36_archive_{dryrun,run}.txt`,
  byte-identical. The CodeQL prescreen then predicted 7 alerts in 7 of them (`orch/r36_o_prescreen.txt`): an `open()`
  outside a `with` in `r36_agent_launches.py`, `r36_ask_options.py`, `r36_ctx.py`, `r36_session_activity.py` and
  `r36_session_cmds.py`, as in rounds 31's to 35's five, an unused local in `r36_pre_addadd_probe.py`, round 34's
  pre-launch fork's, copied, as in round 35, and an unused `from pathlib import Path` in `r36_fbpre_debug_guard.py`,
  round 36's pre-launch fork's. Run with `TMPDIR` set to `tmp/phase16-round36/codeql_stage/` over all 179 of round
  36's archived Python files, the 65 lane probes, already fixed, among them, the fixer counted the seven with
  `--check` (`orch/r36_o_codeql_fix_check.txt`), then, run without it, refused that from-import, as it did in round
  34, and so wrote nothing (`orch/r36_o_codeql_fix.txt`); that file was edited by hand by the Edit tool, the import
  deleted and a header line added that says so (`orch/r36_codeql_hand_diff_fbpre_debug_guard.txt`), and the fixer's
  next run fixed the other six (`orch/r36_o_codeql_fix2.txt`; the pre-fix copies in
  `tmp/phase16-round36/orch/pre_codeql_o/`), after which the prescreen is silent on them
  (`orch/r36_o_prescreen_after.txt`), and all 114 compile, by `o/r36_compile_check.py` (`orch/r36_o_compile.txt`). G5
  and G-TMP, by `main`'s checker and baseline, find no literal line in them (`orch/r36_o_g5_check.txt`,
  `orch/r36_o_gtmp.txt`), so the G5 account stays at 146. The two gate scripts, which the archiver does not take, were
  archived by hand by `o/r36_archive_bash.py` under the same label, each body's sha256 its source's
  (`orch/r36_archive_bash_stdout.txt`, `orch/r36_archive_bash_pre_stdout.txt`): this pass's
  `r36_rebuild_and_gate.bash` as `2026-11-16_phase16_r36_o_r36_rebuild_and_gate.bash` and the pre-launch pass's
  `r36_pre_rebuild_and_gate.bash` as `2026-11-16_phase16_r36_o_r36_pre_rebuild_and_gate.bash`; both pass the pinned
  `shellcheck` hook (`orch/r36_archive_bash_shellcheck.txt`, shellcheck-py v0.10.0.1, `--severity=warning`). Fourteen
  paths of three of lane `o`'s tools and a paragraph of the repoint tool's docstring were later edited by hand in
  their archived copies as in `o/` (round 36's record), each archived copy then equal to its source below its three
  header lines, the four clean by the prescreen, G5, G-TMP and the compile check
  (`orch/r36_home_{prescreen,g5,gtmp,compile}.txt`). The check fork's eight probes, `orch/fork_check/fc_*.py`, were
  archived by hand by `o/r36_archive_py_by_hand.py` under lane `o`'s label before the final measure, as
  `2026-11-16_phase16_r36_o_r36_fc_*.py`, each body's sha256 its source's
  (`orch/r36_archive_fc_by_hand_stdout{,2}.txt`); the prescreen, G5 and the compile check are clean on them
  (`orch/r36_fc_{prescreen,g5,compile}.txt`), and G-TMP finds two lines in one of them, `r36_fc_maxend`'s `:6` and
  `:36`, the system temporary directory's path that the probe looks for in a line, left as archived for `main`'s
  baseline at the landing, as the lanes' line is (`orch/r36_fc_gtmp.txt`). The pass was generated by round 15's
  archived generator from `tmp/phase16-round36/orch/r36_spec.txt`, which `r36_spec_build.py` built from
  `r36_spec_src.txt`, and from `pass_r36_template.py.txt`, all kept there.
