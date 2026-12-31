# Session-13 addendum to COMMON_RULES.md, COMMON_RULES_S2.md to COMMON_RULES_S12.md, COMMON_RULES_S9_RUN2.md, COMMON_RULES_S9_RUN3.md and COMMON_RULES_S10_RUN3.md (2026-12-22, Amp thread T-01a29dce-eca8-7458-a536-b6c2b447ac4a)

Read the files named above in this order: COMMON_RULES.md, COMMON_RULES_S2.md to COMMON_RULES_S9.md, COMMON_RULES_S9_RUN2.md,
COMMON_RULES_S9_RUN3.md (with its Correction paragraph), COMMON_RULES_S10.md, COMMON_RULES_S10_RUN3.md, COMMON_RULES_S11.md,
COMMON_RULES_S12.md, then this one: all bind you, as amended here. The worktree is still
/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor.

## What changed since COMMON_RULES_S12.md
- **Landed**: session 12's handoff, juniper-ml#3061 (squash c9c8fc3e, merged 2026-12-22T12:58:07Z), with
  reports/2026-12-03_lmu-skill-reevaluation/validation/l5-values-rulings/ now 12 files (ANSWERS.txt: L5V-Q1 to Q11 A of
  2026-12-20, **L5V-Q12 A of 2026-12-21T14:18:32Z** and **L5V-Q13 B of 2026-12-21T21:17:15Z**, recording times;
  QUESTIONS_L5V_Q12.txt, QUESTIONS_L5V_Q13.txt, DIALOG_Q12.txt, DIALOG_Q13.txt; SHA256SUMS). The worktree is at
  c9c8fc3e, clean. v1.5 (837bb5de...) still binds.
- **Line L5's draft v0.3 rev5** (not binding): tmp/reeval/s12/l5_preregistration_DRAFT_v0_3_rev5.md (ef5540d7...) and
  tmp/reeval/s12/VALUES_SPEC_v0_3_rev5.txt (0f6bcce6...). **Rev6's base**: tmp/reeval/s12/l5_preregistration_DRAFT_v0_3_rev6_base.md
  (a23a1ce53e29865c480b5a3648a9929db3a37a43a645f5b0056d3ac415ab6170) and tmp/reeval/s12/VALUES_SPEC_v0_3_rev6_base.txt
  (3d946fa20d50b93ae53c6bbdd2a0928cfc243ecfdac439439838bc1a33fc0865): rev5 plus 12 steps (tmp/reeval/s12/rev6/), in
  order: L5Q12C's checked settled fixes (draft; VALUES_SPEC with its U1 fix), ruled L5V-Q12 A, L5Q13C's checked fixes
  and O1/O2, L5TS's fixes, ruled L5V-Q13 B. **Rev6** (the file session 13 lands) goes to
  tmp/reeval/s13/l5_preregistration_DRAFT_v0_3_rev6.md and tmp/reeval/s13/VALUES_SPEC_v0_3_rev6.txt; the values code
  pins rev6.
- **Cite** the new rulings as "the Overtoad's ruling L5V-Q12 of 2026-12-21T14:18:32Z" and "... L5V-Q13 of
  2026-12-21T21:17:15Z". New questions for the Overtoad in session 13, if any, are labeled L5V-Q14, L5V-Q15, ...
- **Every session-12 and earlier lane directory is read-only** to session-13 lanes, tmp/reeval/s12/ and
  tmp/reeval/l5/values_code/ (lane L5VC) included: a coding lane works on a copy.
- **The no-value rule stands unchanged** (COMMON_RULES_S10.md). The values lane has not run. No session-13 lane except
  the values lane (L5V), when briefed, computes a value of record; no lane passes the driver's real-input flag unless its
  brief says so.
- Session 13's orchestrator scratch is tmp/reeval/s13/. Take every time from `date -u`. A script created today is named
  for its UTC date and carries "Created: <that date>".
- **Write nothing outside your own directory** (session 12's trap: a lane wrote a stray file beside its directory).
- **Settle from the documents first**; only a point none of the draft, v1.5, the plan or a ruling settles becomes a
  drafted question (L5V-Q14, ...), and it goes through an independent check before any dialog. A question that a check
  calls premature waits.
- **Candidate fix files carry `<RULINGS-TIME>`**: a fix file meant for application carries the recording time instead.
- Unchanged: at most two sub-agents of your own; log after every step; no experiment stacks, suites, orphan reaper or
  KILL_WORKERS; no test of a process-killing helper; no git writes; never write under /tmp or /var/tmp; no network
  unless your brief allows it; never overwrite a file you did not create; American spelling, checked with
  `python3 -B util/ad-hoc/2026-11-30_british_spelling_sweep_draft_hits.py tmp/reeval/venvs/codespell/lib/python3.14/site-packages/codespell_lib/data/dictionary_en-GB_to_en-US.txt <file>`
  (exit 0 = clean); fixes applied with `util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py --strict`.
