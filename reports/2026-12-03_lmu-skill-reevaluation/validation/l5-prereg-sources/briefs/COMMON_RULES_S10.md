# Session-10 addendum to COMMON_RULES.md, COMMON_RULES_S2.md to COMMON_RULES_S9.md, COMMON_RULES_S9_RUN2.md and COMMON_RULES_S9_RUN3.md (2026-12-13, orchestrator session 6d3ce360)

Read tmp/reeval/briefs/COMMON_RULES.md, then COMMON_RULES_S2.md to COMMON_RULES_S9.md in order, then
COMMON_RULES_S9_RUN2.md and COMMON_RULES_S9_RUN3.md (with its Correction paragraph), then this file: all twelve bind
you, as amended here. The worktree is still
/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor (session 10 was launched in
another worktree, merry-baking-wolf, at 2026-12-13T23:00:58Z and moved into this one by EnterWorktree(path): it is the
arc's worktree and holds its scratch).

## What changed since COMMON_RULES_S9_RUN3.md
- **Landed on main in session 9**: pre-registration v1.5 (juniper-ml#2959, squash 8472487a, merged
  2026-12-13T21:20:53Z): reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md, sha256
  837bb5de74b4d6a62e00809aaa329cbabd8370cb85501483f16d86ebbc05b645, its record validation/prereg_v1_5_record.md, its
  log row "2026-12-13 (push)"; v1.4 frozen as validation/frozen/prereg_v1_4.md; the plan v0.11 (sha256
  fe7ab9bf7854b46368e4635ddb657c77de39735d6775aaa242a29c05d73287ec; its Part 14.10 records v1.5; its next version is
  v0.12); the L1 note v0.14; the L2 note v0.7; the L3 note v0.3 and the L4 note v0.2 unchanged in version; 14 arc
  scripts moved to v1.5 (each accepts v1.5 and refuses v1.4). Then session 9's handoff (juniper-ml#2962, squash
  4b70096d, merged 2026-12-13T22:45:44Z), which added the archive of line L5's question round:
  reports/2026-12-03_lmu-skill-reevaluation/validation/l5-prereg-rulings/ (ANSWERS.txt, the Overtoad's 22 answers
  verbatim; QUESTIONS_FOR_THE_OVERTOAD.txt, the candidate texts as asked; DIALOG.txt; lane-L5Q/; SHA256SUMS).
  The worktree is at main 4b70096d, clean.
- **v1.5 binds.** Every arc script holds v1.5's sha256 literal.
- **The Overtoad's rulings of 2026-12-13** on lane L5D's questions L5D-Q1 to L5D-Q9 and L5D-Q11 to L5D-Q23 (L5D-Q10 was
  not asked: lane L5Q found it settled): candidate A for 20 of them; candidate B for L5D-Q6 ("A test against 1") and
  L5D-Q12 ("Round margins, float64"). They are rulings for line L5's pre-registration; they change no text of v1.5.
  Cite each as "L5D-Qn of 2026-12-13" with its answer time from ANSWERS.txt. A ruled candidate's "Text:" in
  QUESTIONS_FOR_THE_OVERTOAD.txt is the text the ruling adopted.
- **Line L5's draft v0.2** (not binding): tmp/reeval/l5/prereg_v0_2/l5_preregistration_DRAFT_v0_2.md, sha256
  f722a0494b01f676f086cdcae15526612dca9c3032bbc318a6e1b55b44278461, made by lane L5E; beside it OPEN_POINTS.txt (31
  points, P1 to P31, in groups A to E), VALUES_SPEC.txt (what the values lane computes: V0 to V13, rules G1 to G7),
  CHANGES.md, TRACEABILITY_v0_2.md and its checker's check/findings.txt and check/TRIAGE.txt (checker L5E-C, findings
  O-n and C-n). The files of lanes L5D (tmp/reeval/l5/prereg_draft/), L5Q (tmp/reeval/l5/questions_check/) and L5E
  (tmp/reeval/l5/prereg_v0_2/) are read-only to every session-10 lane.
- **Naming.** Cite an open point as "open point Pn" (never a bare "P1" or "P2": the L2 note's Validation record names
  the Overtoad's rulings of 2026-12-05 P1 and P2, and those stay "P1 of 2026-12-05" and "P2 of 2026-12-05"). Session
  10's questions for the Overtoad are labeled L5P-Q1, L5P-Q2, ...: neither L5D-Qn, nor the plan's Part 13 questions Q1
  to Q7, nor any earlier ruling's labels.
- **The no-value rule stands**: no session-10 lane computes a SESOI, PES, median across sources, share, floor, margin
  or verdict, except the values lane (L5V), whose brief lifts the rule for it alone and only for the values
  VALUES_SPEC.txt lists. V0 (the class-reading count) is a count, not a value: a lane whose brief names it may take it.
  Reading line L1's catalog for coded fields (kind, class, universe, horizon, metric name, cell membership) is allowed;
  print no effect value from it in any file.
- **The UTC date** is 2026-12-13 until 23:59:59Z and 2026-12-14 after. A script is named
  util/ad-hoc/<the UTC date it is created on>_lmu_reeval_<line>_*.py and carries that date as "Created:". Take every
  time from `date -u` at the moment you use it.
- **Peers on the host** (2026-12-13T23:01Z): session e2244c3d (flood-4, worktree hidden-scribbling-toast) and session
  41adecf7 (the LMU follow-ups arc, worktree peaceful-meandering-charm, idle). Neither holds this arc. Session 9's
  orchestrator 671f83d8 has ended. Never message another session.
- **The preloaded memory index** is an older snapshot, and two of its lines contradict the records (lane L5D's report,
  tmp/reeval/l5/prereg_draft/AGENT_REPORT.txt): "ZOH wrong from d17" (line L0's records: N3 DEFECT from d 20, N4
  normwise from d 19) and "service-default linear/ridge-0" (juniper-ml#2953: gcv from app 0.7.0). Use nothing from it
  as evidence; report anything it told you that contradicts your sources.
- Unchanged from COMMON_RULES_S9_RUN3.md: at most two sub-agents of your own at a time; load one large file at a time
  (line L1's catalogue.json is 7.8 MB) and free it before the next; log after every step and write each deliverable to
  disk as soon as it is complete; never overwrite a file you did not create in this run (check that a path does not
  exist before any Write; if it does, write beside it under a new name and say so in your log); no experiment stacks,
  suites, orphan reaper or KILL_WORKERS; never run a test of a process-killing helper; edit no file under
  juniper-recurrence/ or juniper-data/; no git writes; read-only git inside this worktree only; never write under /tmp
  or /var/tmp; no network unless your brief allows it.

## Traps met in session 9 (each cost a review round or nearly did)
- **Check a premise before anyone rules on it**: lane L5Q found 8 MAJOR defects in 22 drafted questions (a missing
  candidate, a line's recommendation put on the wrong candidate, a "ratified" factor that was a line's own decision
  rule, a missing question; and a question the documents already settle).
- **A text written while a dialog is open** must be extended with every answer that arrives before it lands (lane
  P9's MAJOR P9-1: the log row and the record still called line L5's questions open).
- **A helper copied from an earlier session hides literals** built from path parts (an output path that would have
  overwritten session 8's file): read every literal of a copied helper before running it.
- **American spelling**: write it, and check each draft with
  `python3 -B util/ad-hoc/2026-11-30_british_spelling_sweep_draft_hits.py <files>` (exit 0 = clean): no sweep follows.
