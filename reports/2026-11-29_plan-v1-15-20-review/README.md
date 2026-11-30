# Plan v1.15.20 review archive

The independent reviews of consolidated plan v1.15.20
(`notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md`), its writer
(`util/ad-hoc/2026-11-29_consolidated_plan_v1_15_20_first_swept_release.py`), the swept-Release check
(`util/ad-hoc/2026-11-29_swept_release_sha256_check.py`), session `30dd287a`'s handoff
(`prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-30_one-artifact-sweep-plan-v1-15-20-first-swept-release-checked-fix-pass-13-next.md`)
and the worktree archive `juniper-ml/tmp/worktree-archive-2026-11-30/`, made on 2026-11-29 and 2026-11-30. Each round
was one fresh agent working from a brief. Each file here is verbatim, as the round's agent wrote it or read it. The
findings and fixes are plain text and JSON because a subagent's write of a `.md` file is refused.

| Round | Brief | Findings | Fixes | Result |
| --- | --- | --- | --- | --- |
| 1, the first draft | `round1_brief.md` | `round1_findings.txt` | `round1_fixes.json` | 1 BLOCKER, 1 MAJOR, 8 MINOR, 7 NIT |
| 2, the corrections and the new text | `round2_brief.md` | `round2_findings.txt` | `round2_fixes.json` | 0 BLOCKER, 3 MAJOR, 4 MINOR, 5 NIT |
| 3, narrow: round 2's MAJORs and the work added after it | `round3_brief.md` | `round3_findings.txt` | `round3_fixes.json` | round 2's three MAJORs CLOSED; 0 BLOCKER, 1 MAJOR, 7 MINOR, 3 NIT |

The session re-checked each finding at its source before applying it. The plan itself is regenerated from the writer, so
a fix aimed at the plan was applied through the writer's matching fix. The dispositions, and what the session changed
beyond a fix, are in the plan's Validation record (its v1.15.20 entry). Round 3's one MAJOR, R3-01, was closed by
evidence: the round's own reproduction harness, re-run against the fixed `verify_archived.py`, now refuses the case.
