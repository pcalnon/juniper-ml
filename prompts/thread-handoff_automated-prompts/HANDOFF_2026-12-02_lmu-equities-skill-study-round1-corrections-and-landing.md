# Handoff: LMU x equities skill study -- round 1 fully in, code and evidence fixed; note corrections, round 2 and landing next

**Written**: 2026-12-02 (UTC) by session `75283d98`, worktree
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver` (branch
`worktree-mossy-swimming-beaver` at `8da31214`; NOTHING committed -- every file below is uncommitted there).
**Merge approval**: granted by the Overtoad for this work arc (2026-12-01 prompt). **Supersedes**
`HANDOFF_2026-12-01_lmu-equities-skill-study-validation-and-landing-next.md` (same directory; keep both).

## Goal

Finish the study the Overtoad asked for ("investigate, develop and validate juniper-recurrence's LMU architectures,
configuration and metaparameters to improve measured skill on the equities datasets; validated by adversarial agents
and measured duplication; documented, reproducible; trends noted and used for future design; merge approval
granted"): apply round 1's corrections to the note, rewrite the README recipe, run round 2, land, merge.

## Completed in this thread

- **Round 1 is complete** -- all four reports in `reports/2026-12-01_lmu-equities-skill-study/validation/`:
  `round1_laneA_numbers.md`, `round1_laneB_conclusions.md`, `round1_laneC_code.md` (no number in the note's text
  changes; S2 figure wrong), `round1_laneD_reproducibility.md` (BLOCKER: 17 gitignored evidence files; README recipe
  broken). Lane scripts: `validation-laneA/` (its 4.9 MB `cells/` copy removed; retained in the worktree's
  `tmp/validation-laneA/cells`), `validation-laneB/`, `validation-laneC/`, `validation-laneD/` (its
  `verified_commands.txt` = the working command forms for the README).
- **Fixed in code** (each verified; all files in `util/ad-hoc/`):
  - `..._plots.py`: a block varying two knobs gets one row per value of the smaller knob (lane C #1). The S2 figure was
    regenerated (`figures/s2_return_prototypes.png`, now 5 rows). The S1/S3 figures regenerate byte-identically.
  - CodeQL (lane D #3): the `gzip.open if/else` pattern was replaced in `analyze/plots/select/service_tables`, and
    `defaultdict` dropped. The prescreen now predicts 0 alerts.
  - `..._service_tables.py` (lane C #5): it pairs on the protocol keys too, and a fold-count mismatch now gives None
    instead of truncating. The three `service/*_service_tables.json` were regenerated from the live run root; they
    are content-identical to the old ones, and L1's now comes from the current script.
  - `..._harness.py`:
    - `sweep` refuses to resume into records from another harness sha unless `--allow-foreign-resume` (lane C #2).
    - `registry` pairs metadata and NPZ by stem and exits 1 when nothing is found.
    - `parity` / `holdout-parity` pick the run's own NPZ via the manifest's dataset id and exit 1 when nothing is
      compared. holdout records now carry the fingerprint.
    - The fingerprint gains `source_tree_sha256_portable`, `juniper_data_client` and `git` (lane D #5-#7).
    - `null --ticker-mean` (lane C #6).
  - `..._archive_evidence.py`: `--pack-cells` (deterministic; reproduces a committed tarball's 155 members exactly).
    The docstring records the GNU tar command that made the committed tarballs.
  - NEW `..._rehome.py` (registry / suite modes: re-point paths into an extracted archive, verify sha256, exit 1 on
    a missing file).
  - NEW `..._environment.py` -> `environment.json`.
- **Re-verified after the fixes**:
  - both registries regenerate byte-identically;
  - parity 4/4 and holdout-parity 4/4 are bit-exact;
  - lane C's 141-record recompute gives 0 differences (`validation/recompute_141_after_round1_fixes.txt`);
  - `null` default output, and `null` from the rehomed archive, are byte-identical to `null_reference_dev.json`.
- **Layout**:
  - The base configs now live at `util/ad-hoc/2026-12-01_lmu_equities_base_{2015-2022,2017-2024,2019-2026}.yaml`.
    The suites name them as `../../../ad-hoc/...`, and `python3 -m unittest tests/test_experiment_suite_yamls.py`
    passes (26 OK).
  - L1, C0 and C3 are `mode: sequential`, with comments.
  - Header NITs and the L1 look-back-256 comment are fixed (all six lb256 cells have 4 folds).
  - `service/cell_id_mapping_base_move.json`: all 69 ids changed, overrides unchanged. Materialised configs differ
    only in `experiment.name`, which embeds the cell id -- say exactly that.
- **Evidence**:
  - `reports/.../.gitignore` re-includes `*.tar.gz` and `*.log`; `git status --ignored` now shows nothing there.
  - The g10 results are gzipped, their hashes appended to `results/jsonl_sha256_before_gzip.txt`.
  - `__pycache__` removed.
  - The note was restructured (Part E now before F, G.3a after G.3; a line-multiset diff is empty). It is otherwise
    unedited; sha256 prefix `90716f265aa576a1`.
- **Memory**: `reference_experiment_stack_same_second_port_race.md` + an index line.

## New measurements to put in the note

- **Per-ticker train mean** (`results/null_reference_ticker_{dev,confirm}.json`, harness `null --ticker-mean`):
  - **Target |y|**, R2 vs train mean (dm_t):
    - AAPL: 0 (a single ticker);
    - megacap5 D: +0.0361 to +0.0457 (8.1 to 8.3);
    - sector5 D: +0.0239 to +0.0296 (7.0 to 9.6);
    - C1: +0.0016 / +0.0020 (0.75 / 0.99);
    - C2: +0.0035 / +0.0038 (1.97 / 2.21);
    - megacap5 2019-2026: +0.0556 / +0.0628 (10.3 / 9.95);
    - sector5 2019-2026: +0.0282 / +0.0371 (7.10 / 6.62).
  - **Target y:** -0.0014 to +0.0000.
  - **Meaning:** a ticker-only model passes A.6 on |y| on 8/8 D panels, 4/4 C3 and one C2 set. F.2's "panels carry
    the skill" must be split into this level effect and the rest. The positive control (+0.11 to +0.26, and AAPL
    too) is not a level effect.
- **Post-hoc g10** (labelled post-hoc; `grids/g10_posthoc.json`, `results/g10_posthoc_{dev,confirm}.jsonl.gz`):
  - `rawvol-rff-1000` (raw inputs, target |y|):
    - dev: R2 > 0 on 12/12, skill 10/12;
    - confirmation: R2 > 0 on 8/8, skill 5/8, cv_r2 mean -0.0711, pooled IC negative on all 8;
    - so F.1's "readout cannot scale raw levels" is refuted, but this is level skill, not ranking.
  - `returns_min` / `ret_range` linear/1000:
    - IC is negative on all 8 confirmation sets (-0.001 to -0.086; 0.000 to -0.079);
    - R2 > 0 on 0/8, skill 0/8 (dev: 1/12 and 0/12);
    - so D's reversal sign persists, with no usable skill.
- **Service duplicates (G.3)**:
  - C3 c001/c002 shared data port 8110 (lane D); both succeeded, within 2.2e-16 of the harness. All 12 C3 cells
    agree within 6.9e-13 (c011 linear/gcv is the largest).
  - Harness vs service: L1 36/36 bit-exact at native threads (lane D #7; check B.3's "5 of 36" wording).
- **Environment** (`environment.json`):
  - Ryzen 7 2700, 16 logical CPUs.
  - JuniperCascor1:
    - Python 3.14.7, numpy 2.5.3, OpenBLAS 0.3.34 (pthreads);
    - recurrence 0.8.1 and model-core 0.3.2 from wheels; model 0.6.0 editable at juniper-recurrence `1342ec72`
      (`task/owner-is-the-overtoad`);
    - the model source equals tag `juniper-recurrence-model-v0.6.0` except one comment line in `data.py`;
    - data-client 0.6.0 editable at `861ae435`.
  - JuniperData: free-threaded Python 3.14.2, juniper-data 0.17.1 wheel, OpenBLAS 0.3.30.
  - The harcot study dir was last committed at `88bb83a6`, on harcot `task/owner-is-the-overtoad`.
  - Service BLAS threads per suite: L1, C3 and the first C1 run 2; C0 4; the C1 rerun native.

## Remaining, in order

1. **Correct the note** `notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`. Read it whole first.
   Apply:
   - the old handoff's correction list (clamp; alignment; Part D; reversal -> g10; overlap disclosure; power;
     F.1; yardstick; counts; lane A MINOR/NIT; lane B #6, #9, #10; the H1-H4 adjudication table);
   - lane C's points: S2 figure fixed; 4 identity rows are the service model; 241 distinct vectors;
   - lane D's points:
     - the harness changed during the study (8 shas; S1 resumed under a changed harness);
     - recomputes show no drift (141 + 90);
     - a new environment subsection;
     - delete the private auto-memory slug citation;
     - name `juniper-harcot/conf/base/recurrence-equities.yaml`;
     - README "1e-15 vs 6.9e-13".
   - the new measurements above.
   - Fill Part J with round 1, one table per lane: finding, verdict, what changed.
   - Bump the Status line.
2. **Rewrite `reports/2026-12-01_lmu-equities-skill-study/README.md`**, starting from
   `validation/validation-laneD/verified_commands.txt`. Cover:
   - the registration order (harcot first);
   - `select.py --top 12 --out`; the g06 byte-match caveat (argv embedded);
   - every table with its `--by`; the fast-check grids g00-g00e; the probes; `null --datasets` and `--ticker-mean`;
   - the service tables; the four figure commands (inputs are now `.jsonl.gz`);
   - rehome and the archive extraction with `tar -xzmf`. `-m` matters: juniper-data's SEC shares cache is trusted
     for 7 days by mtime (`juniper-data/juniper_data/generators/equities/generator.py:138`, `:1194-1202`).
   - `environment.json` and the cell-id mapping;
   - `JUNIPER_EXP_PROJECT_DIR`: the recurrence suites do not need it (base configs resolve literally;
     `run_suite.py:500-528`). Setting it to the worktree only redirected the Prometheus targets
     (`experiment_stack.bash:178-181`). For a worktree run, use the ecosystem root or leave it unset.
   - The binary archive is a single copy, which is an OWNER action, and it holds third-party price data: keep it out
     of git.
3. **Round 2** (memory: round 2 finds the damage round 1's fixes did). Run 2-4 independent agents (Agent tool,
   general-purpose, in the background), each told to refute, with outputs to the worktree's `tmp/validation-r2-*/`:
   - (a) every changed number and claim in the note vs the evidence files;
   - (b) the changed scripts (the diffs above) for regressions;
   - (c) the README recipe, executed end to end from a clean extraction (rehome + tables + null + selection).
   Re-derive their claims before accepting; record round 2 in Part J; save the reports beside round 1's.
4. **Checks**:
   - `python3 util/ad-hoc/2026-10-05_codeql_python_prescreen.py util/ad-hoc/2026-12-01_lmu_equities_*.py`;
   - `python3 util/tmp_path_literal_check.py` (G-TMP) on the new files;
   - `python3 -m unittest tests/test_experiment_suite_yamls.py`;
   - `git status --ignored --short reports/2026-12-01_lmu-equities-skill-study/` must be empty;
   - the doc-link check with `--exclude tmp`.
5. **Land**:
   - `util/open_signed_pr.py`: first batch = note, scripts, suites, base configs, README; body draft in the
     worktree's `tmp/pr_body_lmu_study.md` (update it).
   - `util/push_signed_commit.py` batches for the evidence. Read its size limits first; the results `.gz` files run
     to 1 MB.
   - The 4 PNGs go via Git LFS (the pointer route).
   - Never `git commit`.
   - Merge with `python3 -u util/safe_merge.py` and read its `MERGED` line.
   - Then follow-ups as issues (note Part H R1-R5: const_guard, null_abstain, opt-in alignment, scale-free features
     in juniper-data, the port race).

## Key context

- Interpreter: `/opt/miniforge3/envs/JuniperCascor1/bin/python`.
- The worktree guard refuses compound commands that mix `cd`, assignments, heredocs or `git`: split them, or write
  a script to the worktree's `tmp/` and run it.
- Background shells from earlier in the session are all stopped; lanes A-D are finished.
- `tmp/` holds the lane scratch (lane D 62 MB, including an extracted archive at `tmp/validation-laneD/archive`).
  Keep it until the arc lands (retention rule).

## Verify the starting state

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver
git status --short | head -40; sha256sum notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md   # 90716f26...
python3 -m unittest tests/test_experiment_suite_yamls.py 2>&1 | tail -1                                           # OK
python3 util/ad-hoc/2026-10-05_codeql_python_prescreen.py util/ad-hoc/2026-12-01_lmu_equities_*.py              # 0 predicted
python3 util/ad-hoc/2026-12-01_lmu_equities_select.py reports/2026-12-01_lmu-equities-skill-study/results/{s1_ofat,g02_prototypes,g04_std_guard_abstain,g05_clamp}.jsonl.gz --registry reports/2026-12-01_lmu-equities-skill-study/datasets.json --top 12 --out tmp/sel.json && cmp tmp/sel.json reports/2026-12-01_lmu-equities-skill-study/results/selection.json
git status --ignored --short reports/2026-12-01_lmu-equities-skill-study/ | grep '^!!'                       # nothing
```
