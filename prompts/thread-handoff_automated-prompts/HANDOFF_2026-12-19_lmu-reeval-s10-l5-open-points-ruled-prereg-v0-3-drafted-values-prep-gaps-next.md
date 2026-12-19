# Handoff: LMU skill-study reevaluation, session 10 -- line L5's open points all settled or ruled (21 rulings, L5P-Q1 to L5P-Q22, archived in this handoff's pull request); L5's pre-registration draft v0.3 made and checked; next: triage lane L5VP's values-preparation gaps, then the values lane, then L5's review round

**Written**: 2026-12-19 (UTC) by session 10's third run, Amp thread T-01a28e4c-da26-7687-8bdf-4a87afe4a206, working in the
arc's worktree `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor` (scratch
`tmp/`). Session 10 ran three times: run 1 (Claude Code transcript 6d3ce360, 2026-12-13T23:01Z to 2026-12-14T14:06:50Z)
stopped at its weekly usage limit one second after its dialog 2 was answered; run 2 (Amp thread
T-01a28aa2-335f-7237-96a1-1caf8aea1b7a, 2026-12-18) recovered dialog 2's answers and asked dialog 3, then its executor
disconnected with dialog 3 unanswered; run 3 finished the question round, made v0.3 and wrote this handoff.
**Predecessor**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-13_lmu-reeval-s9-prereg-v1-5-landed-l5-prereg-drafted-questions-ruled-values-lane-next.md`
(juniper-ml#2962): its item 1 is done (below); its items 2 and 3 carry forward after a new item 1; its items 4 and 5 carry
forward with the corrections below.
**Merge approval**: granted by the Overtoad for this arc, restated for session 10 ("Merge approval granted for this work
arc").
**Plan of record**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, v0.11 (sha256
`fe7ab9bf7854b46368e4635ddb657c77de39735d6775aaa242a29c05d73287ec`), unchanged.
**Pre-registration of record**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md`, v1.5 (sha256
`837bb5de74b4d6a62e00809aaa329cbabd8370cb85501483f16d86ebbc05b645`), unchanged. Ruling L5P-Q14 A makes a v1.6 necessary
only if line LD's re-selection adds a configuration (below).
**Line L5's rulings of record**: `reports/2026-12-03_lmu-skill-reevaluation/validation/l5-prereg-rulings/` (L5D-Q1 to
Q23, 2026-12-13) and, added by this handoff's pull request,
`reports/2026-12-03_lmu-skill-reevaluation/validation/l5-open-points-rulings/` (L5P-Q1 to Q22, 2026-12-14 and
2026-12-19: `ANSWERS.txt` verbatim with each dialog's time, the questions as asked with their candidate texts, the dialog
forms, `SHA256SUMS`).
**Running log (read first)**: `tmp/reeval/RUNNING_LOG.md` in the arc's worktree (session 10's lines start "S10").
**Agent rules**: every brief extends `tmp/reeval/briefs/COMMON_RULES.md`, `COMMON_RULES_S2.md` to `COMMON_RULES_S10.md`,
`COMMON_RULES_S9_RUN2.md`, `COMMON_RULES_S9_RUN3.md` and `COMMON_RULES_S10_RUN3.md`. Write a session-11 addendum before
briefing any agent.

## Goal

Continue the reevaluation of why the LMU equities skill study (`notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`)
found no skill (lines LD, L0 to L5 and the synthesis S; explanations E0 to E7). Line L5's pre-registration now has a
draft v0.3 that carries every ruling (the 22 of 2026-12-13 and the 21 below) and no open point; its SESOI and PES values
are not yet computed. Next: settle what lane L5VP found while preparing the values lane, then run the values lane (v0.4
prints the values), then L5's review round on v0.4, then its push.

## Done in session 10

| What | Where | When (UTC) |
| --- | --- | --- |
| **v0.2's 31 open points worked** (lane L5P): 18 settled from the documents (SETTLED, FOLLOWS, STATEMENT, WORDING, MOOT), 13 drafted as questions; checked by lane L5PQ (0/14/17/5): L5P-Q5 dropped (V0 = 0 makes it moot), six questions added (L5P-Q14 to Q19; P11, P20 and P22 reclassified as questions); 56 fixes to v0.2 | `tmp/reeval/l5/open_points/`, `tmp/reeval/l5/points_check/` | 2026-12-13T23:59Z, 2026-12-14T00:43Z |
| **L5Q's unverified items checked** (lane L5U, and the orchestrator for decode_weights): BUDGET.md's arithmetic VERIFIED but its inputs differ from v0.2 (upper total about 712 CPU hours on v0.2's inputs; the ruled cap stays 763); the plan's 92.65% and 97.15% VERIFIED; the claim that line LD's re-selection needs the SEC cache re-extracted first REFUTED; V0 (the class-reading count) = 0 in two passes; T1.4's bench copy at d527ca36 and c5b8527a calls no `decode_weights` (static search) | `tmp/reeval/l5/unverified/FINDINGS.txt`, `V0.json`; `tmp/reeval/s10/DECODE_WEIGHTS_FINDING.txt` | 2026-12-13T23:41Z |
| **The values lane prepared, not run** (lane L5VP): both computation paths per value V1 to V13, `TOLERANCES.json` fixed before any real input, synthetic tests only (39/39 unit; fit tests a to f and h pass, g fails), the driver refusing real inputs without the values lane's flag; NO value of record | `tmp/reeval/l5/values_prep/` (`AGENT_REPORT.txt`, `DESIGN.md`, `FIT_INTERFACE.md`, `code/`) | 2026-12-14T02:36Z |
| **The four new points of lane L5F's first v0.3 pass** triaged: N1 moot, N3 follows from L5D-Q21 (probes for T2.1's model-side fits and T3.2's HAR and GARCH negative controls), N2 became L5P-Q20, N4 made L5P-Q19 unaskable as drafted; L5P-Q19, Q17, Q16 and Q12 re-drafted (lane L5N), checked (lane L5NC: 0/1/10/5 and an 8-fix re-check) and finished in run 3 (lane L5N2: the re-check applied, 23 findings dispositioned, the drafts corrected for dialog 3's answers) | `tmp/reeval/l5/new_points/`, `tmp/reeval/l5/new_points_finish/` | 2026-12-14T03:46Z; 2026-12-19 |
| **The Overtoad's rulings on L5P-Q1 to Q22** (six dialogs; Q5 dropped): candidate A for 20, **candidate C for L5P-Q16** ("Cap yields": T2.1 takes every Mackey-Glass seed PR-3.8's power calculation asks, past ruling L5D-Q21's 10-seed cap; the seeds cut no block; an excess past the cap meets L5P-Q17 A, stop and ask). Among the A's: the pooled design at both look-backs, 32 and 64, two pooled datasets (Q2); U3 verdicts for both input sets, twelve configurations (Q9); the cap adds every run of the design as ruled on 2026-12-13 that BUDGET.md never counted, later rulings' runs counting within 763 (Q19); a configuration line LD's re-selection adds joins every carried-row block (Q12), its factorial cells entering only by a new Phase-1 version pushed before any factorial result (Q14), its floor reported beside E4's three carried rows, K = 3 (Q20); E4's share over the two look-backs: SUPPORTED if either supports, REFUTED if one, sufficiently powered, refutes and neither supports (Q21); E5's refuting family of 26, both look-backs (Q22). Times: 2026-12-14T01:42:21Z, 14:06:49Z; 2026-12-19T12:45:03Z, 12:58:21Z, 13:32:05Z, 14:29:59Z (the 2026-12-19 times are when the orchestrator recorded the answers: Amp's dialog tool gives none) | `validation/l5-open-points-rulings/` (this handoff's pull request) | 2026-12-14; 2026-12-19 |
| **L5P-Q21 and Q22** came from the v0.3 check's MAJOR L5F2C-1 (two pooled datasets left E4's share and E5's family undefined); drafted by the orchestrator and premise-checked by lane L5QC (0/3/4/3: the drafted recommendation claimed to mirror L5P-Q7 A, which refutes at one look-back, while refuting only at both; corrected before asking) | `tmp/reeval/s10c/QUESTIONS_L5P_Q21_Q22.txt`, `tmp/reeval/l5/q21_q22_check/` | 2026-12-19T14:29:59Z |
| **Line L5's pre-registration v0.3** (lane L5F, two passes and a third): v0.2 + 56 settled fixes + the first pass's texts + the 21 rulings + N3's probes + the check's fixes; 0 open points, 0 ruling markers, 0 placeholders; Part 2's "[values lane]" placeholders untouched. Its own changes: departure L5-0.6 (5) now covers the block cuts only (the seed cap yields to PR-3.8 by L5P-Q16 C); L5-10.5 places the seeds beyond 10 after every cuttable block; L5-0.7 (6) and L5-12.1 require the new Phase-1 version before an added configuration's factorial cells; L5-12.5's disposition table names every ruling and its time. Checked, as pass 2 (`l5_preregistration_DRAFT_v0_3.md`, e598f657), by lane L5F2C (0/2/3/3; L5F2C-2, a fixed level numbering for p_h's reserved seed key, index 21 in every cell, applied as "(proposed)" for the review round); pass 3 (L5P-Q21 A and Q22 A placed, L5F2C's other fixes, 17 consequential fixes) has had no independent check. sha256 `cc1172422a9d8d11c0700bcb03a067cf627d0001de2fc2ee59453c7507b23c73`, 29,586 words; beside it `VALUES_SPEC_v0_3_pass3.txt`, `TRACEABILITY_v0_3_pass3.md` (0 OPEN), `CHANGES_v0_3_pass3.md`, `RULINGS_APPLIED_pass3.txt` | `tmp/reeval/l5/prereg_v0_3_pass2/l5_preregistration_DRAFT_v0_3_pass3.md` (the pass-2 file beside it is its predecessor) | 2026-12-19 |

## Remaining, in order

1. **Triage lane L5VP's findings against v0.3 before any value is computed** (`tmp/reeval/l5/values_prep/AGENT_REPORT.txt`,
   `DESIGN.md`; lane L5VP finished at 2026-12-14T02:36Z, after run 1's last log line, while run 1 waited on dialog 2, and no session has triaged it). Its driver requires 28 options,
   each a named choice with no default: those mapping onto open points P4, P5, P6, P7, P8 (a) to (e), P9, P14 and P15
   are now fixed by v0.3 (read each from v0.3 and `VALUES_SPEC_v0_3_pass3.txt`, and say where); its new gaps are not:
   L5VP-G1 (GARCH's start), G2 (the HAR variant and the h-1 proxy), G3 (HAR pooling), G4 (a) to (d) (signal scope,
   column scaling, the common arm, direction sharing), G7 (the seed key's integer encoding: v0.3's L5-1.10 (b), by L5F2C-2 and still "(proposed)", fixes only the level index, 21, where the prepared code's `LEVEL_FREE` is 999; the block, arm and index encodings stay open), G8 (V12's
   predictor match table, which needs a reviewed table), and five parameters and the draw count. Also: fit test g fails
   (V10's intervals under P8 (a)'s per_fold_eval_rows: 144 of 1,760 endpoints up to 35% apart between paths); the
   driver's end-to-end synthetic run disagrees on q and m_U3 for one dataset (two maxima of a short fold-0 fit), and
   L5-1.11 does not say whether the higher of two maxima may settle such a disagreement; its five-ticker pools at
   look-back 64 give 1,268 and 632 to 633 blocks where L5-1.4 prints 1,265 and 630, and (its finding 2) at look-back 64 the pooled design's folds are not its sources' folds, because the app cuts a pool's folds over all its rows in date order, not per ticker: v0.3's L5-2.4 (a) reuses the source datasets' fits for the pooled design (P8 (e)) on the premise "folds are per ticker: L5-1.4", which this finding refutes; whether a flat likelihood ridge at large nu is reported as "weakly identified" (its finding 4, beside P8); the G-TMP and G-PATH gates pass vacuously on `tmp/` and pre-commit's linters skip `util/ad-hoc/` (its finding 5: check the installed modules directly); "not prepared": E5 predictors' p_h,
   V12's match, a second d-32 memory path, fit sharding. Its CPU estimate for the real run: about 6 to 19 hours, up to
   about 195, and five- to sevenfold the bootstrap under per_fold_eval_rows (up to about 650 hours). v0.3's L5-2.4 (a) (fix P08-a) takes one fit per (dataset, ticker), b = max(2, 15, b_PW) on the daily returns and the wider of b and 2b, so fit test g's failure and the per_fold_eval_rows and max_2h_15_bpw figures apply only if the review round reopens P8 (a) or (b). Say whether the
   values lane's own CPU counts against L5's 763-hour cap (lane L5PQ's L5PQ-19 found the values lane outside
   it, and v0.3's L5-2.4 (a) says the cap "does not reach" it; no ruling says). Settle what the documents settle; put the rest to the Overtoad as sessions 9 and 10 did (drafted
   questions, an independent premise check before asking, dialogs of up to four, background work started first); then
   a v0.3 revision with the answers, checked together with pass 3's changes (`CHANGES_v0_3_pass3.md`).
2. **The values lane** (lane L5V): compute every value the values spec lists, from lane L5VP's prepared code, re-pinned first (`code/l5v_common.py` pins v0.2's draft, v0.2's `VALUES_SPEC.txt` and `OPEN_POINTS.txt` and only the 2026-12-13 `ANSWERS.txt`, so its driver accepts v0.2's inputs and refuses v0.3's), by v1.5's
   Phase-1 rules and every ruling of `validation/l5-prereg-rulings/ANSWERS.txt` and
   `validation/l5-open-points-rulings/ANSWERS.txt`, into `reports/2026-12-03_lmu-skill-reevaluation/l5/values.json`
   (planned name), each by two independent paths (the plan's Part 4.4), with a run record; V0 is taken (0); its brief
   lifts the arc's no-value rule for it alone and only for the listed values; it computes no floor, T1.2 margin, share,
   PES-against-SESOI comparison or verdict (`VALUES_SPEC_v0_3_pass3.txt`, G1). Then v0.4 prints them (T1.2's levels
   include every SESOI and every positive PES: PR-2.4).
3. **Line L5's review round on v0.4**, then its push: the plan's Part 4.5 (blind lanes, each with its own lens,
   `tmp/reeval/l5/prereg_draft/REVIEW_LENSES.txt`), told also to attack every "(proposed)" text (the probes' designs,
   L5F2C-2's level numbering, the four "(proposed)" choices of v0.2's group D) and the decode_weights finding's static
   limit; fixes; a pre-push check; the push as a signed commit to
   `reports/2026-12-03_lmu-skill-reevaluation/l5/preregistration.md`, its sha256 recorded outside it and a constant in
   every L5 script (as the Phase-1 PR-0.3), its own log carrying the rulings of 2026-12-13, -14 and -19 from the two
   archives. Before any L5 run (not before the push): the timing probes of L5-10.4 (1) (the five unmeasured items and
   N3's), and line LD's PR-4.6 re-selection; if it adds a configuration, the Phase-1 file's v1.6 is pushed before any
   factorial result (L5P-Q14 A).
4. **Phase 2** (carried): LD's PR-4.6 re-selection (about 2 CPU hours, before E0's share; lane L5U refuted the claim
   that the SEC cache must be re-extracted first: `tmp/reeval/l5/unverified/FINDINGS.txt`, U3); the LD and L0 notes,
   `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md` and
   `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-VS-VOELKER-2019-IMPLEMENTATION-AUDIT.md`, pinned by sha256, name v1.0
   as "the pre-registration", now `validation/frozen/prereg_v1_0.md`; L2 part B (its result review MEDIUM, three lanes,
   the third HIGH: the plan's Part 7); L4's C5 under L5's pre-registration; Q7 Phase C; L3's V7.
5. **Small** (carried from session 9's handoff, item 5, unchanged unless said): the parent `Juniper/AGENTS.md` conda table (the
   Overtoad's file: no `JuniperRecurrence` row; its lines 34 and 120 say juniper-recurrence has no conda environment);
   V4's deferred L3V4R-5 and the L3 note's (`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md`)
   status line at V4's next redraw (its output checks then report `prereg` as a known difference); the L1 note's
   (`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md`) line 664 and four
   present-tense "binds" labels naming v1.4 (P9-8); `reports/2026-12-03_lmu-skill-reevaluation/l0/checks_summary.md`
   line 6; the plan's header line 13 ("Adjacent arc (running concurrently)", closed); P9-9 (the docstring of
   `validation/prereg-v1_5-review/landing/readme_edits.py`). **Memory**: session 10 corrected MEMORY.md's two contradicting lines (ZOH: L0's N3
   DEFECT from d 20, N4 normwise from d 19; the linear/ridge-0 default before app 0.7.0, gcv since juniper-ml#2953) and
   moved the arc's hook to session 10 (it names the values lane as next: put item 1's triage first), and added session 10 to the topic file
   `project_lmu_skill_reevaluation_arc_2026-12-03.md`; MEMORY.md is still 24,900 bytes, over its 20 KB target (retire
   entries into hubs, never strip hooks); bring both to session 11 at its end.

## Traps met in session 10

- **A usage limit stops a session between an answer and its log line.** Run 1 stopped at 14:06:50Z, one second after
  dialog 2's answer; nothing logged it. Run 2 found it in the transcript (`tmp/reeval/s10/l5p_answers.py`). Log each
  answer the moment it arrives, verbatim, to its own file.
- **An Amp thread whose executor disconnects leaves its dialog unanswered** while the thread still shows "tool_use":
  read the thread (`read_thread`) before assuming an answer exists; ask again with the same forms.
- **Amp's dialog tool gives no answer time**: record `date -u` when the answers return and say so wherever the time is
  cited.
- **A lane dies with its session, mid-check**: lane L5N's checker wrote its re-check fixes but no verdict; lane L5N2
  finished it from the files (sha256s of the drafts confirmed first, every fix judged again).
- **Check a drafted question even when the orchestrator drafts it**: lane L5QC found that the orchestrator's own
  recommended candidate for L5P-Q21 claimed to mirror a ruling it contradicted.
- **A lane that finished after its session's last log line is not triaged**: lane L5VP finished while run 1 waited on dialog 2, and its gaps (item 1) went unread for five days.
- Still live from sessions 2 to 9 (see the predecessors' "Traps"): read every literal of a shifted helper before running
  it; never overwrite a dead run's file; check a question's premises before the Overtoad rules; the Overtoad may answer
  hours apart; a landing's date is in its texts (push before UTC midnight); warm `git worktree list` before
  `EnterWorktree(path=...)`; signed pushes of 1 MB or less (`util/open_signed_pr.py`); `util/safe_merge.py --repo
  juniper-ml`; the scripted fast-forward `tmp/reeval/s7/ff_after_merge.py LIST BACKUP [--dry-run]`; the gates
  (`tmp/reeval/s5/gates.py LIST TAG`); the pinned gitleaks with its control (26).

## Verify the starting state

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor
git fetch origin main && git log -1 --oneline origin/main   # this handoff's squash or later
git ls-tree --name-only origin/main prompts/thread-handoff_automated-prompts/ | grep lmu-reeval | tail -1   # this one
git ls-tree -r --name-only origin/main reports/2026-12-03_lmu-skill-reevaluation/validation/l5-open-points-rulings/ | wc -l   # 8
grep -c 'ANSWER: ' reports/2026-12-03_lmu-skill-reevaluation/validation/l5-open-points-rulings/ANSWERS.txt   # 21 (L5P-Q1 to Q4, Q6 to Q22)
sha256sum reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md   # 837bb5de... (v1.5)
sha256sum tmp/reeval/l5/prereg_v0_3_pass2/l5_preregistration_DRAFT_v0_3_pass3.md   # cc1172422a9d8d11c0700bcb03a067cf627d0001de2fc2ee59453c7507b23c73
grep -c '{RULING PENDING\|<RULINGS-TIME>' tmp/reeval/l5/prereg_v0_3_pass2/l5_preregistration_DRAFT_v0_3_pass3.md   # 0
PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py check >/dev/null && echo pins-ok
git status --short | wc -l   # 0 after session 10's fast-forward
tail -2 tmp/reeval/RUNNING_LOG.md   # last: session 10's fast-forward after this handoff merged
python3 util/ad-hoc/2026-11-30_peer_session_task_scan.py --grep 'reeval|preregistration_phase1'   # none holding this arc
```

## Git status at handoff

Branch `worktree-snug-conjuring-meteor` at `4b70096d` (session 9's handoff squash). Uncommitted, all landing in this
handoff's pull request: `reports/2026-12-03_lmu-skill-reevaluation/validation/l5-open-points-rulings/` (8 files with its
`SHA256SUMS`), its row in the evidence README (`reports/2026-12-03_lmu-skill-reevaluation/README.md`), and this handoff
(the list: `tmp/reeval/s10c/handoff_pr_files.txt`). Session 10 fast-forwards the worktree once that pull request merges
and logs it as the running log's last line; if that line is missing, run
`python3 -B tmp/reeval/s7/ff_after_merge.py tmp/reeval/s10c/handoff_pr_files.txt tmp/reeval/ff_backup_s10 --dry-run`,
then without `--dry-run`.

## Scratch to keep (the retention rule; `git worktree remove` deletes this worktree's `tmp/`)

Everything the predecessors listed, and from session 10: `tmp/reeval/s10/`, `s10b/`, `s10c/` (the three runs' scratch:
the answer files, the dialog forms as asked, the Q21/Q22 draft, the memory files' pre-edit copies); the lanes'
directories `tmp/reeval/l5/open_points/` (L5P), `points_check/` (L5PQ), `unverified/` (L5U), `values_prep/` (L5VP),
`prereg_v0_3/` (L5F, first pass), `new_points/` (L5N, L5NC), `new_points_finish/` (L5N2), `prereg_v0_3_pass2/` (L5F2,
passes 2 and 3: v0.3), `v0_3_check/` (L5F2C), `q21_q22_check/` (L5QC); the briefs `COMMON_RULES_S10.md`,
`COMMON_RULES_S10_RUN3.md`, `L5_OPEN_POINTS.md`, `L5_UNVERIFIED.md`, `L5_VALUES_PREP.md`, `L5_POINTS_CHECK.md`,
`L5_PREREG_V0_3_EDIT.md`, `L5_NEW_POINTS.md`, `L5_NEW_POINTS_FINISH.md`, `L5_PREREG_V0_3_EDIT_PASS2.md`,
`L5_V0_3_CHECK.md`; this handoff's validation `tmp/reeval/handoff-validation-s10/`; the fast-forward backup `tmp/reeval/ff_backup_s10/` once made; and the transcripts of the three runs and their sub-agents.
