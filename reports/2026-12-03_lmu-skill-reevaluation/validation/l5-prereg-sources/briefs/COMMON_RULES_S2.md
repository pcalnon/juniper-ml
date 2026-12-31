# Session-2 addendum to COMMON_RULES.md (2026-12-04, orchestrator session snug-conjuring-meteor-37)

Read tmp/reeval/briefs/COMMON_RULES.md first; everything in it binds you, as amended here.

## What changed since COMMON_RULES.md was written
- Phase 1 has landed on main: LD (juniper-ml#2775), L0 (#2778), L1 part 1 (#2776), L3 (#2774), the evidence index and
  handoff (#2781). The worktree is fast-forwarded to main (2a62abbc). The plan of record is v0.6; the Phase-1
  pre-registration is still v1.0, sha256 8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba. Its PR-1.3
  (the Q6 table) is still PROPOSED: read nothing against it.
- New scripts are named util/ad-hoc/2026-12-04_lmu_reeval_<line>_*.py and carry "Created: 2026-12-04". You may edit
  this arc's own earlier util/ad-hoc/2026-12-03_lmu_reeval_*.py scripts when your brief says so; state each edit in
  your report. Still never edit a file the adjacent R1 to R5 arc owns (plan Part 4.3).

## Spelling (owner ruling; the sweep closed on 2026-12-03 with juniper-ml#2772)
- Write every NEW sentence in American spelling: behavior, analyze, -ize, catalog, license, judgment, modeling,
  canceled. Keep a British form only inside a verbatim quotation (a paper's excerpt, code itself).
- Do not convert existing British text in the arc's documents: the plan, the pre-registration and the L0 and LD notes
  are pinned by sha256 elsewhere; the L1 and L3 notes will be converted in one mechanical pass later.

## Extra pre-delivery checks (each blocked a merge on 2026-12-03; the CodeQL prescreen misses both)
- `py/unused-global-variable`: a module-level loop variable never read. Run
  `python3 -B tmp/reeval/checks/unused_module_loopvars.py <your .py files>`; it must report nothing.
- `py/unnecessary-lambda`: never write `lambda x: f(x)`; pass `f`.
- Any PNG you write is committed by the orchestrator as a Git LFS pointer; keep each under 400 KB.

## Interpreter reminders
- `/opt/miniforge3/envs/JuniperCascor1/bin/python -B` with PYTHONDONTWRITEBYTECODE=1; call activate() from
  util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py before importing the model; one BLAS thread for anything that
  reproduces a study cell; at most 4 cores in total across your processes.
- For fetched files and anything that reads them: `-I -B`.

## Your final message
As COMMON_RULES.md says (under 400 words, the same text in your line directory's AGENT_REPORT.txt). Write your files
incrementally as you go, so that an interrupted run leaves its work on disk; keep a LOG.md in your scratch directory
with one UTC-stamped line per step.
