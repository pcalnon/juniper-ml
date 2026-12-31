# Session-11 addendum to COMMON_RULES.md, COMMON_RULES_S2.md to COMMON_RULES_S10.md, COMMON_RULES_S9_RUN2.md, COMMON_RULES_S9_RUN3.md and COMMON_RULES_S10_RUN3.md (2026-12-19, Amp thread T-01a28e4c-da26-7687-8bdf-4a87afe4a206)

Read the files named above in this order: COMMON_RULES.md, COMMON_RULES_S2.md to COMMON_RULES_S9.md, COMMON_RULES_S9_RUN2.md,
COMMON_RULES_S9_RUN3.md (with its Correction paragraph), COMMON_RULES_S10.md, COMMON_RULES_S10_RUN3.md, then this one:
all bind you, as amended here. The worktree is still
/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor.

## What changed since COMMON_RULES_S10_RUN3.md
- **Landed**: session 10's handoff, juniper-ml#3019 (squash 2117f508, merged 2026-12-19T16:20:46Z), with
  reports/2026-12-03_lmu-skill-reevaluation/validation/l5-open-points-rulings/ (ANSWERS.txt: the Overtoad's 21 answers
  L5P-Q1 to Q4 and Q6 to Q22, candidate A for 20, candidate C for L5P-Q16). The worktree is at 2117f508, clean.
- **Line L5's draft v0.3** (not binding): tmp/reeval/l5/prereg_v0_3_pass2/l5_preregistration_DRAFT_v0_3_pass3.md, sha256
  cc1172422a9d8d11c0700bcb03a067cf627d0001de2fc2ee59453c7507b23c73; beside it VALUES_SPEC_v0_3_pass3.txt,
  TRACEABILITY_v0_3_pass3.md, CHANGES_v0_3_pass3.md, RULINGS_APPLIED_pass3.txt. Every session-10 lane directory under
  tmp/reeval/l5/ is read-only to session-11 lanes.
- **Cite** session 10's rulings as "the Overtoad's ruling L5P-Qn of <time>" with the time in that ANSWERS.txt. Session
  11's questions for the Overtoad are labeled L5V-Q1, L5V-Q2, ... (V for the values triage): never L5P-Qn or L5D-Qn.
- **The no-value rule stands unchanged** (COMMON_RULES_S10.md). The values lane has not run.
- Session 11's orchestrator scratch is tmp/reeval/s11/. The UTC date is 2026-12-19 until 23:59:59Z; take every time
  from `date -u`.
- Unchanged: at most two sub-agents of your own; log after every step; no experiment stacks, suites, orphan reaper or
  KILL_WORKERS; no test of a process-killing helper; no git writes; never write under /tmp or /var/tmp; no network
  unless your brief allows it; never overwrite a file you did not create; American spelling, checked with
  `python3 -B util/ad-hoc/2026-11-30_british_spelling_sweep_draft_hits.py tmp/reeval/venvs/codespell/lib/python3.14/site-packages/codespell_lib/data/dictionary_en-GB_to_en-US.txt <file>`
  (exit 0 = clean; it takes the dictionary as its first argument).
