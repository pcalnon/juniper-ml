# Handoff: LMU x equities skill study -- measured and written; adversarial validation, two layout fixes and landing next

**Written**: 2026-12-02 (UTC) by session `75283d98` in worktree
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver`
(branch `worktree-mossy-swimming-beaver`, nothing committed: every file below is UNCOMMITTED in that worktree).
**Merge approval**: granted by the Overtoad for this work arc (2026-12-01 prompt).

## Goal

Continue the study the Overtoad asked for: "Using the juniper-recurrence experiment interface, investigate, develop,
and validate juniper-recurrence's LMU architectures, configuration, and metaparameters to improve the measured skill
... on the equities datasets. Findings validated by adversarial agents and measured result duplication; well
documented and reproducible; note significant trends; trends should inform future experiment design."

## Completed

- Write-up: `notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`, Parts A (pre-registration) to
  I (conclusions); Part J (adversarial validation) has only its header.
- Evidence: `reports/2026-12-01_lmu-equities-skill-study/` (README.md = layout + reproduction recipe). Raw results are
  `results/*.jsonl.gz` (uncompressed hashes in `results/jsonl_sha256_before_gzip.txt`); suite records are archived
  under `service/suites/<suite_id>/` (per-run files in `cells.tar.gz`); binaries (NPZs + equities cache, 16 MB) in
  `/home/pcalnon/Development/python/Juniper/backups/2026-12-01_lmu-equities-skill-study/lmu-equities-skill-study-binaries.tar.gz`,
  pinned by `binaries_manifest.json`.
- Instruments: `util/ad-hoc/2026-12-01_lmu_equities_{harness,analyze,plots,select,service_tables,gcv_abstention_probe,archive_evidence}.py`.
  The harness is bit-exact against the service (note Part B).
- Suites: `util/experiments/suites/lmu-equities/` (L1 look-back, C0 mint, C1 + C3 confirmation, three base configs).
- Headline: no skill on next-day log returns (302 configs; best = constant predictor); positive control (|return|)
  shows skill everywhere; GCV blow-up defect characterised; experiment_stack port race found (note G.3).
- Round-1 adversarial validation LAUNCHED (4 lanes: numbers, conclusions/statistics, code, reproducibility);
  findings arrive as task notifications in session 75283d98 -- if that session is gone, re-run the round.

## Round 1 status (2026-12-02)

Reports are saved, with the agents' scripts, in `reports/2026-12-01_lmu-equities-skill-study/validation/`:
`round1_laneA_numbers.md` (0 BLOCKER, 5 MAJOR, 10 MINOR, 5 NIT; every headline number re-derived) and
`round1_laneB_conclusions.md` (1 BLOCKER, 4 MAJOR). Lanes C (code) and D (reproducibility) were still running at
writing; if their reports are not saved beside these, re-run those two lanes.

Already re-derived and archived by session 75283d98 (accept these; the numbers are measured):
- lane B #1 CONFIRMED (`validation/dm_lags.jsonl`, harness `dm-lags`): positive-control dm_t > 2 on 20/20 datasets
  at the rule lag 7, 13/20 at lag 15 (D 9/12; C: only the 4 C3 datasets; C1/C2 1.65-1.72), 7/20 at lag 30; its R2 vs
  train mean +0.11 to +0.26 on all 20. Return row (a): dm_t lag-insensitive, about 0 or negative.
- lane A #5 / lane B #9: the column ratios are now archived (`probes/gcv_abstention_*.json`, key `feature_ratios`):
  fold 0 of AAPL 2017-2024 lb64, `week52_low` constant at 28.69 in training; orders 1-15 std/own-max 1.05e-3 to
  0.45; every order std/input scale 2.2e-13 to 4.2e-10; order 0 std/own-max 6e-11.
- lane A #13: coverage gap closed -- `grids/g00e_fast_check_coverage.json`, 28 of 28 identical in `fast_check.jsonl`.

Corrections still to make in the note (each verified against the tables except where marked):
- clamp: improves theta 42 to 91, worsens 126 to 365 (E.1 text, H.2 "not supported" line);
- alignment on volatility: true for ret_range, absret, absret_range, window_z (+0.010 to +0.030 cv_r2; R2 vs train
  mean up), but dm_t DOWN for ret_range and absret (lane B: 12/12), and linear/gcv blows up `returns` and `logrel`
  under `current` -- F.2, R3, I.2;
- D: worst S2 numbers are multitheta-linear-gcv (-1e12 to -6e12) and logrel+current (-113,106); the `current`
  blow-ups are NOT constant-column failures (guards do not move them) -- delete the "Part E shows these are the
  defect" sentence and the logrel "turns slow columns into constants" mechanism; say mechanism unmeasured;
- D's reversal: "untested out of sample" (G carried no returns_min/ret_range row) -- or run it as a labelled
  post-hoc check;
- disclose overlap (A.4, G.2, G.4): C3 shares 67-68% of rows with D 2017-2024; D's megacap5/sector5 2017-2024 test
  partitions lie inside C3's pool; C1/C2 share D's period;
- power (lane B #2, `validation/validation-laneB/s04*`, `s06*`): oracle detection needs R2 about 0.006-0.025
  (one ticker), 0.0013-0.006 (five-ticker pool) -- reword I.1, F.1, G.1, G.2, I.3.1 ("informative only about
  effects above ...");
- F.1 "readout cannot scale raw price levels" is refuted (lane B #3: rff ridge 1000 raw -> R2 > 0 on 12/12) --
  verify with a 12-task sweep before rewriting; note rows (c) and (d) cannot detect |y| on raw inputs (0/12, 1/12);
- headline yardstick: use the A.6 criterion (0 return cells with skill) and say 30 cells have R2 vs train mean > 0
  and dm_t > 0 (max +0.0015, +1.60) (lane B #7, lane A #9);
- counts: S1 = 99 grid points / 95 distinct configurations / 1,140 distinct cells; 302 ranked = 241 distinct result
  vectors (lane A #6);
- the rest of lane A's MINOR/NIT list and lane B #6, #9, #10 as worded in the reports;
- add a Part I table adjudicating H1-H4 (lane B #10).

## Remaining (in order)

1. **Move the three base configs out of the suites tree** (CI gate `tests/test_experiment_suite_yamls.py` treats
   every YAML under `util/experiments/suites/` as a suite: 3 failures + 3 errors today). Precedent:
   `suites/p4/*` reference `../../../ad-hoc/2026-08-16_h2h_wide_nrot3.yaml`. Move to
   `util/ad-hoc/2026-12-01_lmu_equities_base_{2015-2022,2017-2024,2019-2026}.yaml`, repoint every suite's
   `base_config` to `../../../ad-hoc/<file>` (and C0's include `config:` keys), re-run the test, dry-run every suite,
   and say in the README that cell ids change with the move (run_suite hashes the relative base path) while the
   materialised configs are byte-identical (`config_sha256`).
2. Apply the round-1 findings (re-derive each in source before accepting it), record them in Part J; run a round 2
   on the corrections (memory: round 2 finds the damage round 1's fixes did).
3. CodeQL prescreen: `python3 util/ad-hoc/2026-10-05_codeql_python_prescreen.py util/ad-hoc/2026-12-01_lmu_equities_*.py`;
   G-TMP: `python3 util/tmp_path_literal_check.py` on the new files.
4. Land: `util/open_signed_pr.py` (first batch: note, scripts, suites, README; body draft in the worktree's
   `tmp/pr_body_lmu_study.md`), then `util/push_signed_commit.py` batches of at most ~300 KB for the evidence; the 4 PNGs
   are Git LFS (stage, read the pointer, `git lfs push --object-id origin <oid>`, upload the pointer -- memory
   `reference_headless_commit_signing_hangs_use_api_commits`). Never `git commit` (YubiKey hangs). Merge with
   `python3 -u util/safe_merge.py` once checks are green (approval granted); read its `MERGED` line.
5. Follow-ups (not this arc's PR): note Part H R1-R5 -- model guards (const_guard, abstention), opt-in alignment,
   scale-free feature set in juniper-data, experiment_stack port race.

## Key context

- Interpreter: `/opt/miniforge3/envs/JuniperCascor1/bin/python` (recurrence 0.8.1, model 0.6.0 editable from the
  juniper-recurrence PRIMARY checkout, branch `task/owner-is-the-overtoad`).
- Run recurrence suites SEQUENTIALLY (port race). `JUNIPER_EXP_PROJECT_DIR=$PWD` for a `.claude/worktrees/` suite.
- The worktree session guard refuses compound commands that mix `cd`, assignments and heredocs; split them.
- Numbers reproduce bit-exactly at a fixed BLAS thread count; ~1e-15 across thread counts.

## Verify the starting state

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver
git status --short | head -40
python3 util/ad-hoc/2026-12-01_lmu_equities_select.py reports/2026-12-01_lmu-equities-skill-study/results/{s1_ofat,g02_prototypes,g04_std_guard_abstain,g05_clamp}.jsonl.gz --registry reports/2026-12-01_lmu-equities-skill-study/datasets.json --top 12 --out tmp/sel.json && cmp tmp/sel.json reports/2026-12-01_lmu-equities-skill-study/results/selection.json
python3 -m unittest tests/test_experiment_suite_yamls.py   # fails until step 1
```
