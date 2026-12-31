# Session-12 addendum to COMMON_RULES.md, COMMON_RULES_S2.md to COMMON_RULES_S11.md, COMMON_RULES_S9_RUN2.md, COMMON_RULES_S9_RUN3.md and COMMON_RULES_S10_RUN3.md (2026-12-21, Amp thread T-01a296b9-2162-7260-b8f6-732299a1da9f)

Read the files named above in this order: COMMON_RULES.md, COMMON_RULES_S2.md to COMMON_RULES_S9.md, COMMON_RULES_S9_RUN2.md,
COMMON_RULES_S9_RUN3.md (with its Correction paragraph), COMMON_RULES_S10.md, COMMON_RULES_S10_RUN3.md, COMMON_RULES_S11.md,
then this one: all bind you, as amended here. The worktree is still
/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor.

## What changed since COMMON_RULES_S11.md
- **Landed**: session 11's handoff, juniper-ml#3039 (squash 486a6436, merged 2026-12-21T00:28:45Z), with
  reports/2026-12-03_lmu-skill-reevaluation/validation/l5-values-rulings/ (ANSWERS.txt: the Overtoad's 11 answers
  L5V-Q1 to Q11, candidate A for all; SHA256SUMS). The worktree is at 486a6436, clean. v1.5 (837bb5de...) still binds.
- **Line L5's draft v0.3 rev4** (not binding): tmp/reeval/s11/l5_preregistration_DRAFT_v0_3_rev4.md, sha256
  13bc2909a9113ff1a1ed213e5527ffb369dcdf6b16bba8bb7ff43552c8edb134, and tmp/reeval/s11/VALUES_SPEC_v0_3_rev4.txt,
  sha256 34dcf3669f345356471216bdc72f344956c9c5c82ba8fdca6e66ffe13027c03d. Rev4 is rev3
  (tmp/reeval/l5/prereg_v0_3_rev/, lane L5F3) plus one sentence (NPR3-1, settled by session 11's orchestrator:
  tmp/reeval/s11/npr3_1_draft.json and npr3_1_values_spec.json). The file session 12 lands from rev4's check is
  rev5, under tmp/reeval/s12/; the values code pins rev5.
- **Cite** session 11's rulings as "the Overtoad's ruling L5V-Qn of <time>", with the time in
  reports/2026-12-03_lmu-skill-reevaluation/validation/l5-values-rulings/ANSWERS.txt (recording times). New questions
  for the Overtoad in session 12, if any, are labeled L5V-Q12, L5V-Q13, ...
- **Every session-11 and earlier lane directory is read-only** to session-12 lanes, lane L5VP's
  tmp/reeval/l5/values_prep/ included: the coding lane works on a copy.
- **The no-value rule stands unchanged** (COMMON_RULES_S10.md). The values lane has not run. No session-12 lane
  except the values lane (L5V), when briefed, computes a value of record; no lane passes the driver's real-input flag
  unless its brief says so.
- Session 12's orchestrator scratch is tmp/reeval/s12/. The UTC date is 2026-12-21 until 23:59:59Z; take every time
  from `date -u`. A script created today is named for 2026-12-21 and carries "Created: 2026-12-21".
- **Settle from the documents first** (session 11's trap: every editor pass found new points). A point that the draft,
  v1.5, the plan or a ruling settles is fixed with its source cited; only a point none of them settles becomes a
  drafted question, and it goes through an independent check before any dialog.
- Unchanged: at most two sub-agents of your own; log after every step; no experiment stacks, suites, orphan reaper or
  KILL_WORKERS; no test of a process-killing helper; no git writes; never write under /tmp or /var/tmp; no network
  unless your brief allows it; never overwrite a file you did not create; American spelling, checked with
  `python3 -B util/ad-hoc/2026-11-30_british_spelling_sweep_draft_hits.py tmp/reeval/venvs/codespell/lib/python3.14/site-packages/codespell_lib/data/dictionary_en-GB_to_en-US.txt <file>`
  (exit 0 = clean; it takes the dictionary as its first argument).
