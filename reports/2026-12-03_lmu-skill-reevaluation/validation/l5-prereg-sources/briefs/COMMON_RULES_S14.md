# Session-14 addendum to COMMON_RULES.md, COMMON_RULES_S2.md to COMMON_RULES_S13.md, COMMON_RULES_S9_RUN2.md, COMMON_RULES_S9_RUN3.md and COMMON_RULES_S10_RUN3.md (2026-12-22, Amp thread T-01a29fb2-c472-7022-9168-b34ce20f2686)

Read the files named above in this order: COMMON_RULES.md, COMMON_RULES_S2.md to COMMON_RULES_S9.md, COMMON_RULES_S9_RUN2.md,
COMMON_RULES_S9_RUN3.md (with its Correction paragraph), COMMON_RULES_S10.md, COMMON_RULES_S10_RUN3.md, COMMON_RULES_S11.md,
COMMON_RULES_S12.md, COMMON_RULES_S13.md, then this one: all bind you, as amended here. The worktree is still
/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor.

## What changed since COMMON_RULES_S13.md
- **Landed**: session 13's handoff, juniper-ml#3068 (squash d8ad35f3, merged 2026-12-22T16:52:30Z by the running
  log), which adds `util/ad-hoc/2026-12-22_lmu_reeval_s13_target_dt_integrality_check.py` and the handoff
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-22_lmu-reeval-s13-rev6-landed-checked-values-code-at-rev6-reviewed-values-lane-next.md`.
  The worktree is at d8ad35f3, clean. v1.5 (837bb5de...) still binds. No ruling was added in session 13; the three
  rulings archives are unchanged (L5D-Q1 to Q23, L5P-Q1 to Q22, L5V-Q1 to Q13).
- **Line L5's draft v0.3 rev6** (not binding), as landed by session 13:
  tmp/reeval/s13/l5_preregistration_DRAFT_v0_3_rev6.md (db2313ace7821b138e04e9b4340bfe10fdd6131fc6fc62d2e815dcfa3014fb24)
  and tmp/reeval/s13/VALUES_SPEC_v0_3_rev6.txt (9fe3962023f84b4bc575b70861c5d6546a53c68bf5fa3dc182bc2001436a1d95).
  L5V-Q14 is settled from the documents as candidate A (lane L5R6C's fix L5R6C-5 in L5-7.7); lane L5N6's two text
  fixes are HELD for v0.4's editor (tmp/reeval/l5/vc6_points/fixes_*.json).
- **The values code of record** is tmp/reeval/l5/values_code_rev6/ (lane L5VC6, reviewed by lane L5VR6, review fixes
  applied): its SHA256SUMS has sha256 1e9cfef77a837f171b35d3cc610a4191aaeecf574f6caecee3216c0b9513a08b, and every
  file it lists must check before the code is used. It is read-only to every session-14 lane, the values lane
  included: a lane that finds a defect in it reports the defect and stops; it does not edit the code.
- **The values lane (L5V) runs in session 14.** It alone computes values of record and passes the driver's real-input
  flag, `--real-inputs-values-lane-l5v`; its brief says so and lifts the no-value rule for it alone, for the values
  VALUES_SPEC_v0_3_rev6.txt lists. For every other lane and for the orchestrator the no-value rule
  (COMMON_RULES_S10.md) stands unchanged: they read the run's liveness, its stage boundaries and its exit status, never
  a value. A file the values lane writes for others to read (STATUS, progress) carries no value.
- **Detached runs and the orphan reaper** (AGENTS.md Hazards). A run that outlives its lane starts under a bash
  wrapper (not a Python candidate of the reaper), the Python processes are the wrapper's children, and the wrapper
  records its own pid and the driver's in `*.pid` files under one run directory
  `~/.local/state/juniper-experiments/<RUN_ID>/` (protection key P1; the reaper reads that root to depth 3). That run
  directory is the one write location outside tmp/ a brief may grant; it holds pid files and a pointer to the run's
  output directory, nothing else. The reaper itself is still never run.
- Session 14's orchestrator scratch is tmp/reeval/s14/. The UTC date is 2026-12-22 until 23:59:59Z and 2026-12-23
  after; take every time from `date -u`. A script created on a date is named for that UTC date and carries
  "Created: <that date>".
- Unchanged: at most two sub-agents of your own; log after every step; no experiment stacks, suites, orphan reaper or
  KILL_WORKERS; no test of a process-killing helper; no git writes; never write under /tmp or /var/tmp; no network
  unless your brief allows it; never overwrite a file you did not create; write nothing outside your own directory
  except what your brief grants; ruled texts stay as printed; settle from the documents first; American spelling,
  checked with
  `python3 -B util/ad-hoc/2026-11-30_british_spelling_sweep_draft_hits.py tmp/reeval/venvs/codespell/lib/python3.14/site-packages/codespell_lib/data/dictionary_en-GB_to_en-US.txt <file>`
  (exit 0 = clean).
