# Session-15 addendum to COMMON_RULES.md, COMMON_RULES_S2.md to COMMON_RULES_S14.md, COMMON_RULES_S9_RUN2.md, COMMON_RULES_S9_RUN3.md and COMMON_RULES_S10_RUN3.md (2026-12-29, Amp thread T-01a2bf82-c22a-700c-b86d-4727518776fc)

Read the files named above in the order COMMON_RULES_S14.md gives, then COMMON_RULES_S14.md, then this one: all bind
you, as amended here. The worktree is still
/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor.

## What changed since COMMON_RULES_S14.md
- **Session 14 is recorded** in the handoff
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-29_lmu-reeval-s14-values-run-clean-v0-4-printed-checked-npv4-1-decision-next.md`
  (in the primary checkout, /home/pcalnon/Development/python/Juniper/juniper-ml/) and tmp/reeval/RUNNING_LOG.md.
- **Rulings since**: L5V-Q15 A, Q16 A, Q17 A, Q18 A (session 14; tmp/reeval/s14/ANSWERS_L5V_dialog8.txt to dialog11.txt;
  archived on main by juniper-ml#3091, #3097, #3139, #3157) and **L5V-Q19 A** (session 15, recorded
  2026-12-29T02:07:18Z; tmp/reeval/s14/ANSWERS_L5V_dialog12.txt; archive pull request juniper-ml#3188, whose ANSWERS.txt
  has sha256 e88054f877e56cd536d82ce4ef86f06a9d0ac2435d4a6ee4444164c74e511617).
- **The values of record**: tmp/reeval/l5/values_run2/out/values.json (sha256
  26a49db335676e7253eb78adcc4696a79d99a12c848a67ea8ba60737cd4fc1c6), from the values code of record
  tmp/reeval/l5/values_code_rev6b/ (SHA256SUMS 8bd67b39...), pinned to rev8 (tmp/reeval/s14/l5_preregistration_DRAFT_v0_3_rev8.md
  f7a2b491..., tmp/reeval/s14/VALUES_SPEC_v0_3_rev8.txt bc645e29...). No lane of session 15 computes a value of record
  or edits that code. **Never open tmp/reeval/l5/values_run/out/** (the first, failed run): it is reported by status and
  counts only.
- **The value rule of session 15.** v0.4 prints the values, so a lane whose brief says so may read v0.4 and the values
  of record. Every lane's final message and AGENT_REPORT.txt carry **no value**: counts, booleans, signs only where a
  point turns on a sign, key and section names, sha256. The orchestrator reads no value.
- Session 15's orchestrator scratch is tmp/reeval/s15/. Take every time from `date -u`. A script created on a date is
  named for that UTC date and carries "Created: <that date>".
- Unchanged: at most two sub-agents of your own unless your brief forbids them; log after every step; no experiment
  stacks, suites, orphan reaper or KILL_WORKERS; no test of a process-killing helper; no git writes; never write under
  /tmp or /var/tmp; no network unless your brief allows it; never overwrite a file you did not create; write nothing
  outside your own directory except what your brief grants; ruled texts stay as printed; settle from the documents
  first; American spelling, checked with the sweep command of COMMON_RULES_S14.md (exit 0 = clean).
