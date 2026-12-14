# LMU follow-ups residue: harcot#32 and harcot#31 landed (harcot#33, #34); juniper-ml#2965 filed; the #2954 follow-ups next

**Written**: from 2026-12-13 23:58Z to 2026-12-14 00:26Z (`date -u`), by the session in juniper-ml worktree `refactored-herding-kettle` (Claude
Code session `91af1fca-eaeb-4682-a90f-a90ecc288aa4`). It started on
`HANDOFF_2026-12-13_lmu-followups-residue-rec253-item3-landed-rulings-ml2763-harcot31-harcot32-next.md` (juniper-ml#2960;
"the predecessor" below). Every `HANDOFF_*` file named here is in `prompts/thread-handoff_automated-prompts/`. **Merge
approval** for this work arc was granted by the Overtoad.

- **Durable copy**: the primary's `tmp/lmu-followups-20261204/s-refactored-herding-kettle/`, with a `SHA256SUMS` manifest
  that `sha256sum -c` passes. Its `README.md` lists the contents:
  - `harcot32/` and `harcot31/`: the mutation runs, logs, PR texts, gate payloads and CI logs;
  - `harcot31/rerender.log`: the stored-report re-render;
  - `harcot31/issue_preflight_version.md`: juniper-ml#2965's text;
  - `validation/`: this handoff's independent review.
- **Rulings.** No new ruling this session. These still hold:
  - R-Q1 to R-Q4 (the Overtoad's rulings of 2026-12-12, carried by the predecessor), recorded by the session
    rustling-frolicking-wren in the primary's
    `tmp/lmu-followups-20261204/s-rustling-frolicking-wren/s-rustling/rulings/2026-12-12_owner_rulings.md`: one PR per
    issue, smallest first, merged under this arc's approval; **cutting any release waits for the Overtoad's word**;
    leave ml#2831, ml#2945 and rec#248 alone;
  - S-Q1 (ml#2763) and S-Q2 (harcot#31), in
    `tmp/lmu-followups-20261204/s-peaceful-meandering-charm/rulings/2026-12-13_owner_rulings.md`.

## Status

| Item | PR | State |
|---|---|---|
| harcot#32 `feature_set` | juniper-harcot#33 | MERGED 2026-12-13 23:33:59Z (`408f528`); harcot#32 closed |
| harcot#31 NULL_MODEL text (S-Q2) | juniper-harcot#34 | MERGED 2026-12-14 00:00:28Z (`3a629a8`); harcot#31 closed |
| A wrong dataset id in Part C (C.4) | juniper-harcot#35 | MERGED 2026-12-14 00:25:18Z (`d59832e`); docs only |
| Import-time model version | none | **juniper-ml#2965 filed**; not started |
| #2954 follow-ups | none | **next**; not started |
| ml#2763 teardown (S-Q1) | none | ruled; not started; the largest |
| Releases | none | **the Overtoad's**: model (#271), client MINOR (#270), app (#269's README) |

**juniper-harcot#33 (harcot#32).** A study may state `dataset.fixed.feature_set`, `levels` or `log_return_range`.
`log_return_range` with `normalize_features: true` is refused. `compile` sends the key only when it is stated, so every
older study compiles byte for byte as before.

- The stack's juniper-data is 0.17.1, which drops the key. Through the create route's own steps, a request carrying it
  gets the same dataset id as one without: `equities_seq-6.0.0-685bef82b91f3705`, for AAPL, 2015-01-01 to 2022-01-01,
  fill `zero`, seed 7, look-back 32. So `collect` reads the stored `data/<id>.meta.json` of a non-default run and records
  a problem unless it shows the set and `n_features` 2. That makes the cell `unreadable`.
- Part C of juniper-harcot's `notes/JUNIPER_2026-11-10_JUNIPER-HARCOT_PHASE-1-STUDY-DEFINITION-PLAN-AND-STATUS.md`
  records it.
- Measured locally (`-m "not integration and not contract"`): 1209 unit tests passed and 3 skipped (CI: 1210 passed,
  25 skipped); 100.00% branch coverage; 23 contract tests passed against juniper-ml `main`
  `44bffd59`; 15 of 15 mutants killed (`util/ad-hoc/2026-12-13_feature_set_mutation_check.py`); 10 of 10 CI checks.
- A real `log_return_range` run needs juniper-data 0.18.0 or later in the `JuniperData` environment. That is the
  Overtoad's call.
- Part C (C.4) first quoted `equities_seq-6.0.0-d7d71b632b6a3050`. That is the hash before the route's
  `bind_deployment_defaults`, which juniper-data 0.17.1's `juniper_data/api/routes/datasets.py` applies first.
  - juniper-harcot#35 corrects the note, docs only.
  - #33's description was corrected on 2026-12-14 through the REST API; its old text is kept in the durable copy as
    `harcot32/pr/body_live_before_fix.md`.

**juniper-harcot#34 (harcot#31, S-Q2).** The `null-model` wording follows each run's juniper-recurrence-model version,
read from its stored launch log's preflight pin line.

- Below 0.7.0 the text is unchanged. From 0.7.0: "the returned fit is the intercept-only model (the train mean); ridge X
  is the best grid point, not the returned fit's penalty". With no placeable version, both fits are named.
- The `gcv-at-edge` action and the report legend follow the same version. `evaluation.json` records it per attempt.
- `collect` only locates the log, and `evaluate` opens it, so every stored `reproduction.json` stays current.
- Part C of juniper-harcot's `notes/JUNIPER_2026-11-10_JUNIPER-HARCOT_PHASE-3-EVALUATE-AND-REPORT-PLAN.md` records it.
- Measured locally (`-m "not integration and not contract"`): 1260 unit tests passed and 3 skipped (CI: 1261 passed,
  25 skipped); 100.00% branch coverage; 23 contract tests passed against `d1898426`; 17 of 17
  mutants killed (`util/ad-hoc/2026-12-13_null_model_text_mutation_check.py`).
- Both stored reports re-render with `REPORT.md` and `results.csv` byte-identical to the committed ones
  (`util/ad-hoc/2026-12-13_stored_reports_rerender_check.py`).

**juniper-ml#2965.** The preflight's version comes from `importlib.metadata`, which for an editable install is the
version at install time. The issue proposes printing the imported module's `__version__`, its path and git state, and
making a mismatch a finding. A harcot follow-up would then prefer that line.

## Remaining work

1. **#2954 follow-ups**, in one juniper-ml PR. The facts were re-checked at source on 2026-12-13.
   - **Linux-only.** Mark `TestKillGroup` (`tests/test_experiment_stack_script.py:2977`) and
     `util/ad-hoc/2026-12-13_kill_group_mutation_check.py` Linux-only. On BSD and macOS, `killpg` with a negative id may
     misbehave, and there is no `/proc` for the ancestor check. This is unverified on a Mac, and it matters for turing.
   - **The census.** `util/ad-hoc/2026-12-12_stack_test_leak_census.py` (`main`'s copy, sha256 `77cd781f…`) scans every
     process (`processes_with_env`, `:50`) and SIGKILLs the matches (`os.kill`, `:114`). That is the forbidden shape,
     though guarded. Make it **report-only**, as the predecessor chose.
   - The copies in the dead worktrees `rustling-frolicking-wren` (`a2a47626…`) and `zazzy-juggling-rivest` (`e35f9eea…`)
     lack the guard. Leave them alone (Key context).
2. **juniper-ml#2965**, then a harcot PR that reads the new line first and the pin line as fallback. It is smaller than
   ml#2763, so it comes first under R-Q1.
3. **ml#2763 (S-Q1)**, in `util/experiment_stack.bash`. Item 4 of
   `HANDOFF_2026-12-13_lmu-followups-residue-rec253-item3-landed-rulings-ml2763-harcot31-harcot32-next.md` holds unchanged, and its
   line numbers still match `main` (`d1898426`); read it there in full.
   - First read `notes/JUNIPER_2026-12-03_JUNIPER-ECOSYSTEM_UUTILS-MKDIR-RACE-REPORT.md`.
   - Per-run process groups: `( cd X && exec setsid nohup … ) &`, recording `$!` as the group id with the leader's start
     time. F-6 (`:788`) must be revised; prove that `setsid` does not fork.
   - Teardown signals only recorded groups, through a bash port of `group_kill_refusal`. Keep the pid path for old run
     directories, and keep the leader's pid in `<svc>.pid` for the reaper.
   - S-Q1 breaks #2954's own cleanup (`_run_own_group`, `tests/process_cleanup.py`). Re-run the leak census before and
     after.
   - **Signaling mutants run only inside `bwrap`** (`--ro-bind / / --dev /dev --proc /proc --unshare-pid --unshare-user
     --die-with-parent`, plus `--bind` for the checkout and `tmp/`). Assert that `/proc` is private before anything
     signals. `unshare --mount-proc` fails on this host.
4. **Releases** (the Overtoad's). PyPI serves app 0.9.0, model 0.8.0 and client 0.3.1. Waiting:
   - a model release carrying #271;
   - a client MINOR (0.4.0) carrying #270's `alignment`, with juniper-ml's `[recurrence]` cap
     `juniper-recurrence-client>=0.3.0,<0.4.0` (`pyproject.toml:111`) moving alongside;
   - an app release carrying #269's README.
5. **Worktrees.** This session removed both harcot worktrees after their merges, every file equal to `main` and each
   `tmp/` empty. The rule stands: remove each later PR's `Juniper/worktrees/` worktree after its merge, and check its
   `tmp/` first.
   - `.claude/worktrees/drifting-munching-aurora`, the worktree of
     `HANDOFF_2026-12-13_lmu-followups-residue-oom-was-a-kill-helper-mutant-ml2947-ml2944-rec267-landed-rec253-next.md`, is still
     there, and its `tmp/` holds `s-drifting/`. `.claude/worktrees/peaceful-meandering-charm`, the worktree of
     `HANDOFF_2026-12-13_lmu-followups-residue-rec253-item3-landed-rulings-ml2763-harcot31-harcot32-next.md`, is still there too,
     with an empty `tmp/`. Check each against the retention rule in
     `notes/JUNIPER_2026-10-26_JUNIPER-ECOSYSTEM_REPO-TMP-DIRECTORY-CONVENTION.md` before any removal.

## Key context

- **Do not resume the sessions `7de4beda…` or `407c9c78…`.** Their worktrees, `rustling-frolicking-wren` and
  `zazzy-juggling-rivest`, stay defused, and removing them is the Overtoad's call. The lesson is the auto-memory
  `reference_kill_helper_mutant_killed_the_desktop.md`. The warning `README_SUPERSEDED_HAZARD.md` sits in the primary's
  `tmp/lmu-followups-20261204/s-rustling-frolicking-wren/ml2947_uncommitted/`, and each worktree's root holds an untracked
  `HAZARD_DO_NOT_RESUME_THIS_SESSION.md`; `grep -c kill_by_env <worktree>/tests/process_cleanup.py` gives 0 in both.
- **The rule #2954 enforces**:
  - a cleanup kills only what it made, a pid or its own group;
  - refused values go only to a pure check;
  - a mutant that could widen a kill set runs only in a private PID namespace;
  - mutate a copy, set `PYTHONDONTWRITEBYTECODE=1`, and clear `__pycache__`.
- **The PR route.**
  - Spelling: `util/ad-hoc/2026-11-30_british_spelling_sweep_draft_hits.py <dict> <file>`, with `<dict>` the primary's
    `tmp/lmu-followups-20261204/s-rustling-wondering-treasure/codespell-2.4.1/dictionary_en-GB_to_en-US.txt`. Only new lines count; harcot's
    `"most regularised"` text is kept verbatim by S-Q2.
  - Hooks: `/opt/miniforge3/bin/pre-commit run --files …`. It skips `prompts/` entirely, and black and mypy skip
    `util/ad-hoc/`.
  - Before the gate, for juniper-ml: `util/ad-hoc/2026-10-24_sequence_safety_on_paths.py`, then
    `util/ad-hoc/2026-10-05_codeql_python_prescreen.py <paths>`.
  - The gate: `util/ad-hoc/2026-11-30_pre_push_gate_payload.py`, run from the target checkout with the changes
    unstaged, then `util/ad-hoc/2026-11-15_pre_push_gate_run.bash`.
    - **For an issue body**, put it in both `text/` and `files/`. An empty `files/` makes that part exit 3.
  - Landing: `util/open_signed_pr.py` (a `--dry-run` shows the base it resolves), a blob check, then
    `python3 -u util/safe_merge.py --pr N --repo R --execute`.
  - **On harcot**: `gh pr checks N --repo pcalnon/juniper-harcot --watch`, read every check, then
    `gh pr merge N --squash --match-head-commit <sha>`. `safe_merge.py` fails there: `allow_auto_merge=false`, and the
    rulesets API answers 403.
- **harcot's contract tests, run locally.** On 2026-12-13 the juniper-ml primary checkout was on the branch
  `cursor/technical-documentation-upkeep-refused-result` (`428416a3`), and the tests take the first sibling checkout
  they find. Run them as CI lays them out:
  - `git archive origin/main` from a juniper-ml worktree into `<dir>/juniper-ml`;
  - a copy of the harcot checkout into `<dir>/juniper-harcot`;
  - `HARCOT_REQUIRE_CONTRACT=1 python -m pytest tests -m contract` from the copy.
- **`JuniperHarcot` now has juniper-ci-tools 0.10.1**, so `tests/test_run_tests.py` runs locally.
- **Do not move the juniper-recurrence primary** (`f8536a1`, which lacks #251) while `JuniperCascor1` imports the model
  editable from it (`pip show`: 0.6.0, editable). Moved forward without a reinstall, the stack would return #251's
  intercept-only fit while every launch log still says 0.6.0, so harcot would print the pre-0.7.0 wording; past R3a it
  also breaks the LMU harness's `ProtoLMU` (juniper-ml#2831). juniper-ml#2965 is the fix. Part C (C.6) of
  juniper-harcot's `notes/JUNIPER_2026-11-10_JUNIPER-HARCOT_PHASE-3-EVALUATE-AND-REPORT-PLAN.md` records the trap.
- **Read a worktree path from where you recorded it.** A Write to a path typed from memory (`…-1738-…` for `…-1734-…`)
  created a stray directory, removed the same minute.
- **Gate findings that live on `main`**, closing keywords, owner dialogs and test environments: as in the Key context of
  `HANDOFF_2026-12-13_lmu-followups-residue-rec253-item3-landed-rulings-ml2763-harcot31-harcot32-next.md`.

## Carried unchanged

The "Carried unchanged" section of
`HANDOFF_2026-12-13_lmu-followups-residue-rec253-item3-landed-rulings-ml2763-harcot31-harcot32-next.md` stands: rec#248, rec#253's items 1 and 2, ml#2831, ml#2945, the P3-03 /
P3-09 waiver row, and the Overtoad's rows. Their homes are in
`HANDOFF_2026-12-12_lmu-followups-arc-closed-canopy-drift-fixed-residue-filed.md` (juniper-ml#2950), with its list of
13 `.claude/worktrees/` worktrees whose `tmp/` must be checked before any removal.

## Validation

One independent lane re-checked the draft at source and filed 0 BLOCKER, 4 MAJOR, 4 MINOR and 7 NIT findings. They are in
`validation/findings.txt` in the durable copy, with 18 exact fixes in `validation/fixes.json`.

- MAJOR 1: the durable copy's `SHA256SUMS` was missing. It is written last, after this section.
- MAJOR 2: the wrong dataset id. This session re-ran it at source: with the binder, `685bef82b91f3705` for both requests;
  without it, `d7d71b632b6a3050`. Fixed here, in juniper-harcot#35 and in #33's description.
- MAJOR 3: the dropped hazard (do not move the juniper-recurrence primary). Restored in Key context and the Verify block.
- MAJOR 4: the dropped pre-gate screens, and the hooks' scope. Restored in Key context.
- The MINOR and NIT findings were applied: worktree ownership, the hazard files, document names, ordering and counts.
  This session checked the hazard files and the CI counts itself before applying them.

## Changed

- juniper-harcot#33: `juniper_harcot/study.py`, `juniper_harcot/compile.py`, `juniper_harcot/collect.py`,
  `tests/stored_study.py`, `tests/test_study.py`, `tests/test_compile.py`, `tests/test_collect.py`,
  `tests/test_runner_contract.py`, `util/ad-hoc/2026-12-13_feature_set_mutation_check.py`, and
  `notes/JUNIPER_2026-11-10_JUNIPER-HARCOT_PHASE-1-STUDY-DEFINITION-PLAN-AND-STATUS.md`.
- juniper-harcot#34: `juniper_harcot/collect.py`, `juniper_harcot/evaluate.py`, `juniper_harcot/report.py`,
  `tests/stored_study.py`, `tests/test_collect.py`, `tests/test_evaluate.py`, `tests/test_report.py`,
  `util/ad-hoc/2026-12-13_null_model_text_mutation_check.py`, `util/ad-hoc/2026-12-13_stored_reports_rerender_check.py`,
  and `notes/JUNIPER_2026-11-10_JUNIPER-HARCOT_PHASE-3-EVALUATE-AND-REPORT-PLAN.md`.
- juniper-harcot#35: `notes/JUNIPER_2026-11-10_JUNIPER-HARCOT_PHASE-1-STUDY-DEFINITION-PLAN-AND-STATUS.md`.
- juniper-harcot#33's description: the dataset id sentence, through the REST API.
- Issues: juniper-ml#2965 filed. harcot#32 and harcot#31 are closed by their PRs.
- This handoff's PR: this file.
- Outside git: the durable copy.

## Verify the state

```bash
# from a juniper-ml checkout at main: the census and TestKillGroup lines use relative paths
for n in 33 34 35; do gh pr view $n --repo pcalnon/juniper-harcot --json state,mergeCommit --jq "\"harcot#$n \(.state) \(.mergeCommit.oid[0:9])\""; done   # MERGED 408f5287e, 3a629a803, d59832e87
for i in 31 32; do gh issue view $i --repo pcalnon/juniper-harcot --json state --jq "\"harcot#$i \(.state)\""; done      # CLOSED CLOSED
for i in 2763 2965; do gh issue view $i --repo pcalnon/juniper-ml --json state --jq "\"ml#$i \(.state)\""; done          # OPEN OPEN
(cd /home/pcalnon/Development/python/Juniper/juniper-ml/tmp/lmu-followups-20261204/s-refactored-herding-kettle && sha256sum -c --quiet SHA256SUMS && echo manifest OK)
sha256sum util/ad-hoc/2026-12-12_stack_test_leak_census.py | cut -c1-8                                                  # 77cd781f, until item 1 changes it
grep -n 'class TestKillGroup' tests/test_experiment_stack_script.py                                                       # 2977
/opt/miniforge3/envs/JuniperData/bin/python -s -m pip show juniper-data | grep ^Version                                  # 0.17.1
git -C /home/pcalnon/Development/python/Juniper/juniper-recurrence merge-base --is-ancestor 177f33e HEAD || echo "primary lacks #251"   # primary lacks #251: expected; do not move it
/opt/miniforge3/envs/JuniperCascor1/bin/python -s -m pip show juniper-recurrence-model | grep -E '^(Version|Editable)'   # 0.6.0, editable from the recurrence primary
```

**Git**: worktree `refactored-herding-kettle`, on branch `worktree-refactored-herding-kettle` at `4b70096da`, two
commits behind `main` (`d1898426f`; juniper-ml#2963 and #2964 touch no file named here). This file
lands through this handoff's PR (GraphQL), so it stays uncommitted locally. Nothing is staged.
