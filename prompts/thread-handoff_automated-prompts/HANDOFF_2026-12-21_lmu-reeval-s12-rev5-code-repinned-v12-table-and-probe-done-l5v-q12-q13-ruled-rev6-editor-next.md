# Handoff: LMU skill-study reevaluation, session 12 -- line L5's draft v0.3 rev5 checked; the values code re-pinned (R1 to R18) and pinned to rev5; the values lane's three prerequisites done (calendar, timing probe, checked V12 table); two rulings L5V-Q12 (A) and L5V-Q13 (B), archived in this handoff's pull request; rev6's base composed; next: rev6's editor and check, then the code brought to rev6, its review, then the values lane

**Written**: 2026-12-21 (UTC) by session 12, Amp thread T-01a296b9-2162-7260-b8f6-732299a1da9f, in the arc's worktree
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor` (scratch `tmp/`).
**Predecessor**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-20_lmu-reeval-s11-values-triage-ruled-l5v-q1-q11-prereg-v0-3-rev4-values-lane-repin-next.md`
(juniper-ml#3039): its item 1 is done, item 2 is done, items 3 to 5 carry forward (below).
**Merge approval**: granted by the Overtoad for this arc ("merge approval granted for this work arc", 2026-12-21).
**Plan of record**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, v0.11, unchanged.
**Pre-registration of record**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md`, v1.5 (sha256
`837bb5de74b4d6a62e00809aaa329cbabd8370cb85501483f16d86ebbc05b645`), unchanged.
**Line L5's rulings of record**: `reports/2026-12-03_lmu-skill-reevaluation/validation/l5-prereg-rulings/` (L5D-Q1 to
Q23), `validation/l5-open-points-rulings/` (L5P-Q1 to Q22) and `validation/l5-values-rulings/` (L5V-Q1 to Q11 of
2026-12-20, all A; and, added by this handoff's pull request, **L5V-Q12 A of 2026-12-21T14:18:32Z and L5V-Q13 B of
2026-12-21T21:17:15Z**, recording times; 12 files with `SHA256SUMS`).
**Running log (read first)**: `tmp/reeval/RUNNING_LOG.md` (session 12's lines start "S12" or "SESSION 12").
**Agent rules**: every brief extends the files `tmp/reeval/briefs/COMMON_RULES_S12.md` names, and that file. Write a
session-13 addendum before briefing any agent (rev6 base, the two new rulings, the lane directories below read-only).

## Goal

Continue the reevaluation of why the LMU equities skill study (`notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`)
found no skill. Line L5's draft needs one more editor pass (rev6), its code one more change set, then the values lane
computes Part 2's values, v0.4 prints them, L5's review round reads v0.4, and it is pushed.

## Done in session 12

| What | Where |
| --- | --- |
| **Rev3 and rev4 checked** (lane L5R4C: 0/1/4/2; MAJOR stale VALUES_SPEC/draft paths; NPR3-1's three premises hold; no question); **rev5** made from its 20 + 3 fixes `--strict`, byte-equal to the lane's candidates | `tmp/reeval/l5/rev4_check/`; `tmp/reeval/s12/l5_preregistration_DRAFT_v0_3_rev5.md` (`ef5540d7f08fd830e7c31af1aab5f22e799ced407a0f7dd5ddf8d60edfbea601`), `VALUES_SPEC_v0_3_rev5.txt` (`0f6bcce6946cb6fa8c9e7c7f0fbf4f41f96ea937c85803dd805216a17ac16432`) |
| **The values code re-pinned** (lane L5VC): REPIN_LIST_rev3's R1 to R18 on a copy (lane L5VP's files untouched), the GARCH fits split into a JuniperCascor1 script (`l5v_fit_garch.py`), the L5V-Q11 forecaster, R11's higher-maximum rule (L5VP's end-to-end exit 3 now exit 0), then pinned to rev5 (`l5v_common.py` lines 56-57, the ONLY two constants a re-pin changes; rev4 and earlier refused); fit 12/12, unit 53/53, driver 17/17, synthetic only; R16's `v12_table` pin still open (refuses a real run); CPU estimate about 12.5 h | `tmp/reeval/l5/values_code/` (`SHA256SUMS` `6c718b96...`; `REPIN_DONE.txt`, `NEW_POINTS.txt`, `ESTIMATE.txt`) |
| **Prerequisite (2c of the old list): the four pooled sources share one calendar** (megacap5, sector5, c1, c2 2015-2022: 20 series, 1,522 train+val dates at look-back 64, 1,554 at 32, exactly lanes L5T/L5TQ's assumption; dates and codes only) | `util/ad-hoc/2026-12-21_lmu_reeval_s12_pooled_calendar_check.py` (this pull request), `tmp/reeval/s12/pooled_calendar_check.json` |
| **Prerequisite L5-0.7 (2a): the timing probe of record** (JuniperCascor1, n 1,270, 30 reps, seed 20261221; floor_m2 median 0.0712 s, path B 0.0298 s, 30/30 converged); estimate 9.4 CPU h (12.4 at maxima) for 336,000 fits a path, no threshold (L5V-Q10) | `tmp/reeval/s12/timing_probe_of_record.json` (`a2e7f408...`), `TIMING_PROBE_ESTIMATE.txt` |
| **Prerequisite L5-0.7 (2b): the V12 predictor table**, drafted (lane L5V12D) and checked (lane L5V12C: 0/2/3; two T3.1 (i) entries removed); screened matches: T3.1 (iv) 3 (two ARMA, one median-of-specs), every other row "none detectable"; U1 to U5 settled from the documents (U1: V12 prints L5-7.3's sign statement beside T3.3's lists). No effect value, sign or size read | `tmp/reeval/l5/v12_table/`, `tmp/reeval/l5/v12_table_check/TABLE_checked.json` (`d454e6cdeb76d0bb8cba97924d2647ce14c3840c887a49ac3d06acc04f6417af`) |
| **L5VC's new points triaged** (lane L5NT, checked by L5Q12C: 0/2/4): N1 FOLLOWS (T3.3's cross-sectional feature is r_t; both of L5VC's options made a zero-mean common arm scaled to sd 1: a code fix), N2 FOLLOWS (T3.4's feature builders before the values lane: L5-10.3, G6, L5-0.7 (2c)) plus **L5V-Q12**, N3 FOLLOWS no fix (ruling L5V-Q7 governs; 55 distinct fits, not 80); L5Q12C added two MAJOR points | `tmp/reeval/l5/vc_points/`, `tmp/reeval/l5/q12_check/` |
| **L5Q12C's two MAJOR points** (lane L5ES, checked by L5Q13C: 0/4/5): fit units (LMU pooled configs and T3.4 arms one coefficient set FOLLOWS; T3.1 (i) per ticker, (ii)-(iv) pooled PROPOSED); T3.4's encodings PROPOSED (arms (i)/(ii) read `returns_min`, columns cut to E6's count: L5Q13C-4); O1 (T3.1 (i)'s sign) and O2 (ridge grid) PROPOSED; **L5V-Q13** with a fourth candidate D added | `tmp/reeval/l5/e5_span/`, `tmp/reeval/l5/q13_check/` |
| **T3.3's forecast sign and L5V-Q12 A's per-fold scaling** (lane L5TS): sign FOLLOWS (reversal, -r_t; its T1.2 direction PROPOSED with no drawn sign; no p_h moves); per-fold scaling FOLLOWS (fold k applies the one direction to columns standardized on fold k's training rows; a sentence beside the ruled text); question-text fixes to L5V-Q13 | `tmp/reeval/l5/t33_sign/` |
| **The Overtoad's rulings**: L5V-Q12 **A** (T3.4 arms (iii)/(iv) standardize columns on training rows; (i)/(ii) raw), L5V-Q13 **B** (the idiosyncratic arm: one direction shared by the 20 tickers, on each ticker's columns minus the date's cross-sectional mean) | `tmp/reeval/s12/ANSWERS_L5V_dialog6.txt`, `dialog7.txt`; archived (this pull request) |
| **Rev6's base composed**: rev5 plus, in order, L5Q12C's checked settled fixes (draft; VALUES_SPEC with its U1 fix), ruled L5V-Q12 A, L5Q13C's checked fixes and O1/O2, L5TS's fixes, ruled L5V-Q13 B (recording times substituted): 12 steps `--strict`, no overlap, 0 markers | `tmp/reeval/s12/rev6/` (the steps and ruled fix files), `tmp/reeval/s12/l5_preregistration_DRAFT_v0_3_rev6_base.md` (`a23a1ce53e29865c480b5a3648a9929db3a37a43a645f5b0056d3ac415ab6170`), `VALUES_SPEC_v0_3_rev6_base.txt` (`3d946fa20d50b93ae53c6bbdd2a0928cfc243ecfdac439439838bc1a33fc0865`) |

## Remaining, in order

1. **Rev6**: an editor lane on the rev6 base for the consequential edits (the Version line and header with dialogs 6
   and 7 and session 12's lanes; L5-12.5's rulings list with L5V-Q12 and Q13; L5-0.7 (1c)/(2c); the five references to
   `VALUES_SPEC_v0_3_rev5.txt` and VALUES_SPEC's to the rev5 draft pointed at rev6's files under `tmp/reeval/s13/`;
   L5V-Q13 B's consequences throughout, e.g. L5-7.7, L5-7.9 (c), L5-4.4 (b), L5-9.4 (b), VALUES_SPEC V3/V6/V13), a
   CHANGES record and TRACEABILITY row per source; then an independent check of everything since rev5 (lanes L5NT,
   L5Q12C, L5ES, L5Q13C, L5TS's fixes and the two ruled texts, which no single lane has yet checked together). Settle
   new points from the documents first; only an unsettled one becomes L5V-Q14, ..., checked before any dialog.
2. **The code brought to rev6** (lane L5VC's copy, continued, or a new copy): L5NT's N1 code fix
   (`tmp/reeval/l5/q12_check/` corrected code fixes; `vc_points/settled_fixes_code.txt`), L5V-Q12 A's column scaling
   and L5TS's per-fold rule, L5V-Q13 B's shared demeaned direction, T3.3's and T3.1 (i)'s fixed signs, T3.4's feature
   builders with L5ES-2's encodings as L5Q13C corrected them (the 224 cells L5VC-N2 left unprepared; CODE_IMPACT.txt in
   `e5_span/` and `t33_sign/`), the V12 table pinned (R16: `TABLE_checked.json`), then the re-pin to rev6; synthetic
   tests for each. Then the **reviewing lane** on the changed modules: `util/tmp_path_literal_check.py`,
   `util/home_path_literal_check.py`, the CodeQL prescreen, flake8 and bandit run directly (G-TMP, G-PATH and pre-commit
   are vacuous on `tmp/` and `util/ad-hoc/`: lane L5VP's finding 5).
3. **The values lane** (lane L5V) from the changed code, by rev6 and every ruling of the three archives; then v0.4
   prints the values.
4. **Line L5's review round on v0.4**, then its push (session 10's handoff item 3; the push's log gains the rulings of
   2026-12-20 and 2026-12-21 from `validation/l5-values-rulings/`; the round also attacks the "(proposed)" texts of
   sessions 11 and 12: T3.4's encodings, the fit units, the fixed signs, the ridge grid).
5. **Phase 2 and the small items** (session 10's handoff items 4 and 5, unchanged). Memory: `MEMORY.md` (25 KB) is over
   its 20 KB target (retire entries into hubs, never strip hooks); session 12 moved its arc hook and added session 12 to
   the topic file `project_lmu_skill_reevaluation_arc_2026-12-03.md`; bring both to session 13 at its end.

## Traps met in session 12

- **Every check lane found a new MAJOR point** (L5Q12C two, L5Q13C four, one of them a missing candidate): keep the
  draft, check, then dialog order; never ask a question its check calls premature (L5V-Q13 was held until L5TS settled
  T3.3's sign).
- **Candidate fix files carry `<RULINGS-TIME>`**: substitute the recording time before applying (done in
  `tmp/reeval/s12/rev6/ruled_*.json`).
- **A drafting lane wrote a stray file beside its own directory** (deleted at once); say "write nothing outside your
  directory" in every brief.
- **The dialog form's option order is not the candidate order** (L5V-Q13: option 1 = B, 2 = A, 3 = D, 4 = C); record
  the mapping with the answer.
- Still live: session 11's (`main` can move faster than CI: `util/safe_merge.py` refuses after three syncs and a retry
  lands it; the spelling sweep takes the dictionary first) and earlier sessions'.

## Verify the starting state

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor
git fetch origin main && git log -1 --oneline origin/main   # this handoff's squash or later
git ls-tree --name-only origin/main prompts/thread-handoff_automated-prompts/ | grep lmu-reeval | tail -1   # this one
git ls-tree -r --name-only origin/main reports/2026-12-03_lmu-skill-reevaluation/validation/l5-values-rulings/ | wc -l   # 12
grep -c 'ANSWER: ' reports/2026-12-03_lmu-skill-reevaluation/validation/l5-values-rulings/ANSWERS.txt   # 13
sha256sum reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md   # 837bb5de... (v1.5)
sha256sum tmp/reeval/s12/l5_preregistration_DRAFT_v0_3_rev6_base.md tmp/reeval/s12/VALUES_SPEC_v0_3_rev6_base.txt   # a23a1ce5..., 3d946fa2...
grep -c '{RULING PENDING\|<RULINGS-TIME>' tmp/reeval/s12/l5_preregistration_DRAFT_v0_3_rev6_base.md   # 0
(cd tmp/reeval/l5/values_code && sha256sum -c --quiet SHA256SUMS && echo code-ok)
PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py check >/dev/null && echo pins-ok
git status --short | wc -l   # 0 after session 12's fast-forward
tail -1 tmp/reeval/RUNNING_LOG.md   # session 12's fast-forward after this handoff merged
python3 util/ad-hoc/2026-11-30_peer_session_task_scan.py --grep 'reeval|preregistration_phase1'   # none holding this arc
```

## Git status at handoff

Branch `worktree-snug-conjuring-meteor` at `486a6436` (session 11's handoff squash). Uncommitted, all landing in this
handoff's pull request: `reports/2026-12-03_lmu-skill-reevaluation/validation/l5-values-rulings/` (`ANSWERS.txt`
extended, `QUESTIONS_L5V_Q12.txt`, `QUESTIONS_L5V_Q13.txt`, `DIALOG_Q12.txt`, `DIALOG_Q13.txt` added, `SHA256SUMS`
regenerated), its row in `reports/2026-12-03_lmu-skill-reevaluation/README.md`,
`util/ad-hoc/2026-12-21_lmu_reeval_s12_pooled_calendar_check.py`, and this handoff (the list:
`tmp/reeval/s12/handoff_pr_files.txt`). If the running log's last line is not the fast-forward, run
`python3 -B tmp/reeval/s7/ff_after_merge.py tmp/reeval/s12/handoff_pr_files.txt tmp/reeval/ff_backup_s12 --dry-run`,
then without `--dry-run`.

## Scratch to keep (the retention rule; `git worktree remove` deletes this worktree's `tmp/`)

Everything the predecessors listed, and from session 12: `tmp/reeval/s12/` (rev5, the rev6 base and its steps, the
answers, forms as asked, the probe, the calendar check); the lanes' directories under `tmp/reeval/l5/`: `rev4_check/`
(L5R4C), `values_code/` (L5VC), `v12_table/` (L5V12D), `v12_table_check/` (L5V12C), `vc_points/` (L5NT), `q12_check/`
(L5Q12C), `e5_span/` (L5ES), `q13_check/` (L5Q13C), `t33_sign/` (L5TS); the briefs `COMMON_RULES_S12.md`,
`L5_REV4_CHECK.md`, `L5_VALUES_CODE.md`, `L5_V12_TABLE_DRAFT.md`, `L5_V12_TABLE_CHECK.md`, `L5_VC_POINTS_TRIAGE.md`,
`L5_Q12_CHECK.md`, `L5_E5_SPAN_POINTS.md`, `L5_Q13_CHECK.md`, `L5_T33_SIGN_AND_Q12_SCALING.md`; the transcript of Amp
thread T-01a296b9-2162-7260-b8f6-732299a1da9f and its sub-agents.
