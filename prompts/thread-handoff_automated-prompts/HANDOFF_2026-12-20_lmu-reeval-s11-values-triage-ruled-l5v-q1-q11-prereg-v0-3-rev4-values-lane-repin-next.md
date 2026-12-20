# Handoff: LMU skill-study reevaluation, session 11 -- the values preparation triaged; 11 rulings L5V-Q1 to L5V-Q11 (all candidate A, archived in this handoff's pull request); line L5's draft v0.3 rev4; next: re-pin and change the values code, the timing probe and the predictor table, then the values lane

**Written**: 2026-12-20 (UTC) by session 11, Amp thread T-01a28e4c-da26-7687-8bdf-4a87afe4a206 (the same thread as session
10's run 3), in the arc's worktree `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor`
(scratch `tmp/`).
**Predecessor**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-19_lmu-reeval-s10-l5-open-points-ruled-prereg-v0-3-drafted-values-prep-gaps-next.md`
(juniper-ml#3019): its item 1 is done (below); its items 2 to 5 carry forward, item 2 now split into its prerequisites.
**Merge approval**: granted by the Overtoad for this arc ("Merge approval granted for this work arc").
**Plan of record**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, v0.11, unchanged.
**Pre-registration of record**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md`, v1.5 (sha256
`837bb5de74b4d6a62e00809aaa329cbabd8370cb85501483f16d86ebbc05b645`), unchanged.
**Line L5's rulings of record**: `reports/2026-12-03_lmu-skill-reevaluation/validation/l5-prereg-rulings/` (L5D-Q1 to Q23,
2026-12-13), `validation/l5-open-points-rulings/` (L5P-Q1 to Q22, 2026-12-14 and -19) and, added by this handoff's pull
request, `validation/l5-values-rulings/` (L5V-Q1 to Q11, 2026-12-20).
**Running log (read first)**: `tmp/reeval/RUNNING_LOG.md` (session 11's lines start "S11" or "SESSION 11").
**Agent rules**: every brief extends the files `tmp/reeval/briefs/COMMON_RULES_S11.md` names, and that file. Write a
session-12 addendum before briefing any agent.

## Goal

Continue the reevaluation of why the LMU equities skill study (`notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`)
found no skill. Line L5's pre-registration draft now settles every choice the values lane needs. Next: change the
prepared values code to the draft, run its prerequisites, run the values lane, print the values (v0.4), then L5's review
round and push.

## Done in session 11

| What | Where | When (UTC) |
| --- | --- | --- |
| **Lane L5VP's values preparation triaged** (lane L5T): 46 items, SETTLED 23, FOLLOWS 7, WORDING 3, MOOT 5, QUESTION 8; L5VP's finding 2 VERIFIED (model-core's `splits.py` cuts the pooled design's folds over all its rows by date, so at look-back 64, on a synthetic shared calendar, nine of 20 pooled tickers' eval rows differ from their sources' in lane L5T's ticker order (at least six in any order: lane L5TQ); the sources' fits are reused only where the rows are equal); the values lane's CPU is outside the 763-hour cap (ruling L5D-Q21, L5-0.3 (e)); checked by lane L5TQ (0/4/8/3: two more questions, L5V-Q1's cost corrected) | `tmp/reeval/l5/values_triage/`, `values_triage_check/` | 2026-12-19T23:42:32Z, 2026-12-20T00:01:04Z |
| **The Overtoad's rulings L5V-Q1 to Q9** (three dialogs): GARCH in line L2's `floor_m2` form, sample-variance start, tail cap 200 (Q1); the higher of two maxima after a same-function check, a flat ridge marked weakly identified (Q7); below the table's nu 2.5 its edge is read and counted (Q9); NF_h's interval by both paths (Q8); HAR on RV at every horizon, squared return at h 1 (Q2), per ticker (Q3); signals standardized per ticker (Q4); the pooled common arm a direction of the mean memory (Q5); V12 matched by a drafted, then checked, predictor table (Q6) | `validation/l5-values-rulings/` (this pull request) | 13:36:23Z, 13:51:31Z, 13:54:17Z |
| **Draft revisions**: rev (lane L5F3: L5TQ's fixes and the nine rulings), whose new points NPR-1 to 5 lane L5NQ checked (four settled from v1.5's PR-1.3, PR-2.1, PR-3.2 and the rulings; NPR-4 became **L5V-Q10: the GARCH fits run in JuniperCascor1, the compiled `floor_m2`, timed first, no limit**); rev2; its independent check (lane L5RC, which also checked pass 3's L5P-Q21/Q22 changes: 0/1/2/3) gave **L5V-Q11, checked by lane L5Q11C: q's GARCH forecast runs its recursion from the first training row through the eval rows, sums over h and adds h times the training mean squared, zero returns kept**; rev3; NPR3-1 (the train-mean variance forecast) settled by the orchestrator from PR-1.3's "train-mean proxy" and L5V-Q11's premise | `tmp/reeval/l5/prereg_v0_3_rev/`, `npr_check/`, `v0_3_rev2_check/`, `q11_check/`; `tmp/reeval/s11/` | 20:45:42Z, 22:51:37Z |
| **Line L5's draft v0.3 rev4**: sha256 `13bc2909a9113ff1a1ed213e5527ffb369dcdf6b16bba8bb7ff43552c8edb134`, 32,726 words, 0 ruling markers, Part 2's values still placeholders, not checked as a whole (lane L5RC checked rev2; rev3's 18 + 3 consequential changes and rev4's NPR3-1 sentence have had no independent check), its six values-spec paths still naming `prereg_v0_3_rev/VALUES_SPEC_v0_3_rev3.txt` and its Version line and header not recording rev4's change; beside it `VALUES_SPEC_v0_3_rev4.txt` (`34dcf366...`). Its predecessors, records and lists are in `tmp/reeval/l5/prereg_v0_3_rev/` (`CHANGES_v0_3_rev3.md`, `TRACEABILITY_v0_3_rev3.md`: one OPEN row, N20, which NPR3-1's settlement closes; `REPIN_LIST_rev3.txt`, R1 to R18) | `tmp/reeval/s11/l5_preregistration_DRAFT_v0_3_rev4.md` | 2026-12-20 |

## Remaining, in order

1. **Rev4 checked, then the values code brought to it**: first an independent check of rev3's and rev4's changes (`tmp/reeval/l5/prereg_v0_3_rev/CHANGES_v0_3_rev3.md`, `tmp/reeval/s11/npr3_1_draft.json`, `npr3_1_values_spec.json`) whose fixes also point the draft's six values-spec paths at `tmp/reeval/s11/VALUES_SPEC_v0_3_rev4.txt` and record the fourth change in its Version line and header (the file that results is the one the code pins); then a coding lane and a reviewing lane: every item of
   `tmp/reeval/l5/prereg_v0_3_rev/REPIN_LIST_rev3.txt` (R1 to R18) in `tmp/reeval/l5/values_prep/code/`, copied first
   into a new directory (lane L5VP's files stay as they are): the pins (rev4's draft and VALUES_SPEC, all three
   `ANSWERS.txt`, where R1 and R2 still name rev2's files; refuse v0.2, v0.3 pass 3 and rev to rev3, as R3 and R15 extend the refusal), `LEVEL_FREE` 999 to 21 (L5-1.10 (b), still "(proposed)"), the seed encoding, E5's 13
   predictors in `cells_v3`, the pooled reuse only where rows are equal, M2 in `floor_m2`'s form with its three fixed
   starts (L5V-Q1, NPR-5), the GARCH fits split into a JuniperCascor1 script (R17: that environment has neither arch nor
   statsmodels), the GARCH forecaster of L5V-Q11 (R18), the higher of two maxima (R11, L5V-Q7), the interval withheld alone (R11b, L5V-Q8), the below-table count (R13, L5V-Q9), `TOLERANCES.json`'s revision entry before any real input (R10), and the options each ruling fixes; the V12 table's pin (R2, R16) waits for item 2's table. Rerun L5VP's synthetic tests,
   adding tests for each changed rule. The reviewing lane runs `util/tmp_path_literal_check.py`, `util/home_path_literal_check.py`, the CodeQL prescreen, flake8 and bandit on the changed modules directly: the G-TMP and G-PATH gates pass vacuously on `tmp/` and pre-commit's linters skip `util/ad-hoc/` (lane L5VP's finding 5, which lane L5T's F5 made a duty of the values lane's brief). Also record the TRACEABILITY row N20 as closed by NPR3-1's settlement.
2. **Before the values lane** (rev4's L5-0.7 (1c), (2a), (2b)): the timing probe of the GARCH fits in JuniperCascor1,
   both paths from the three starts, its estimate recorded (no limit: L5V-Q10); the V12 predictor table, drafted by one
   lane and checked by a second (L5V-Q6). Check that the four pooled sources share one calendar (lanes L5T and L5TQ
   assumed it).
3. **The values lane** (lane L5V), as session 10's handoff item 2 describes, from the changed code, by rev4 and every
   ruling of the three archives; then v0.4 prints the values.
4. **Line L5's review round on v0.4**, then its push (session 10's handoff item 3, with the rulings of 2026-12-20 from `validation/l5-values-rulings/` added to the push's log, and the review round also attacking session 11's "(proposed)" texts).
5. **Phase 2 and the small items** (session 10's handoff items 4 and 5, unchanged). Memory: `MEMORY.md` is over its 20 KB
   target (retire entries into hubs, never strip hooks); session 11 moved its arc hook to session 11 and added session 11 to the topic file
   `project_lmu_skill_reevaluation_arc_2026-12-03.md` at its end; bring both to session 12 at its end.

## Traps met in session 11

- **Every editor pass found new points needing a choice** (rev: 5; rev2: 3; rev3: 1); each went through an independent
  check before any dialog, except NPR3-1, which the orchestrator settled alone into rev4, and four of the five first ones were settled from the documents. Expect the code lane to
  find more; settle from the documents first.
- **Dialog answers here carry recording times**: the Amp dialog tool gives none.
- **The spelling sweep takes the dictionary as its first argument**
  (`tmp/reeval/venvs/codespell/.../dictionary_en-GB_to_en-US.txt`); with one argument it exits 2.
- Still live: session 10's traps (`main` can move faster than CI: `util/safe_merge.py` refuses after three syncs, and
  a retry lands it), and the earlier sessions'.

## Verify the starting state

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor
git fetch origin main && git log -1 --oneline origin/main   # this handoff's squash or later
git ls-tree --name-only origin/main prompts/thread-handoff_automated-prompts/ | grep lmu-reeval | tail -1   # this one
git ls-tree -r --name-only origin/main reports/2026-12-03_lmu-skill-reevaluation/validation/l5-values-rulings/ | wc -l   # 8
grep -c 'ANSWER: ' reports/2026-12-03_lmu-skill-reevaluation/validation/l5-values-rulings/ANSWERS.txt   # 11
sha256sum reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md   # 837bb5de... (v1.5)
sha256sum tmp/reeval/s11/l5_preregistration_DRAFT_v0_3_rev4.md   # 13bc2909a9113ff1a1ed213e5527ffb369dcdf6b16bba8bb7ff43552c8edb134
sha256sum tmp/reeval/s11/VALUES_SPEC_v0_3_rev4.txt   # 34dcf3669f345356471216bdc72f344956c9c5c82ba8fdca6e66ffe13027c03d
grep -c '{RULING PENDING\|<RULINGS-TIME>' tmp/reeval/s11/l5_preregistration_DRAFT_v0_3_rev4.md   # 0
PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py check >/dev/null && echo pins-ok
git status --short | wc -l   # 0 after session 11's fast-forward
tail -1 tmp/reeval/RUNNING_LOG.md   # session 11's fast-forward after this handoff merged
python3 util/ad-hoc/2026-11-30_peer_session_task_scan.py --grep 'reeval|preregistration_phase1'   # none holding this arc
```

## Git status at handoff

Branch `worktree-snug-conjuring-meteor` at `2117f508` (session 10's handoff squash). Uncommitted, all landing in this
handoff's pull request: `reports/2026-12-03_lmu-skill-reevaluation/validation/l5-values-rulings/` (8 files with its
`SHA256SUMS`), its row in `reports/2026-12-03_lmu-skill-reevaluation/README.md`, and this handoff (the list:
`tmp/reeval/s11/handoff_pr_files.txt`). If the running log's last line is not the fast-forward, run
`python3 -B tmp/reeval/s7/ff_after_merge.py tmp/reeval/s11/handoff_pr_files.txt tmp/reeval/ff_backup_s11 --dry-run`,
then without `--dry-run`.

## Scratch to keep (the retention rule; `git worktree remove` deletes this worktree's `tmp/`)

Everything the predecessors listed, and from session 11: `tmp/reeval/s11/` (answers, dialog forms as asked, the rev4
draft and VALUES_SPEC, the NPR3-1 fixes, the verify log); the lanes' directories `tmp/reeval/l5/values_triage/` (L5T),
`values_triage_check/` (L5TQ), `prereg_v0_3_rev/` (L5F3: rev to rev3), `npr_check/` (L5NQ), `v0_3_rev2_check/` (L5RC),
`q11_check/` (L5Q11C), `tmp/reeval/handoff-validation-s11/`; the fast-forward backup `tmp/reeval/ff_backup_s11/` once made; the transcript of Amp thread T-01a28e4c-da26-7687-8bdf-4a87afe4a206 and its sub-agents; the briefs `COMMON_RULES_S11.md`,
`L5_VALUES_TRIAGE.md`, `L5_PREREG_V0_3_REV_L5V.md`, `L5_NPR_CHECK.md`, `L5_V0_3_REV2_CHECK.md`.
