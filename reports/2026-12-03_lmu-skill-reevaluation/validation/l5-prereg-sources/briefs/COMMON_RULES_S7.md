# Session-7 addendum to COMMON_RULES.md and COMMON_RULES_S2.md to COMMON_RULES_S6.md (2026-12-11, orchestrator session 87ec5181)

Read tmp/reeval/briefs/COMMON_RULES.md, then COMMON_RULES_S2.md, COMMON_RULES_S3.md, COMMON_RULES_S4.md,
COMMON_RULES_S5.md and COMMON_RULES_S6.md; all six bind you, as amended here. The worktree is still
/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor, fast-forwarded to main
f4e51b58 on 2026-12-11 (session 7 moved into it from another worktree; it is the arc's worktree and holds its scratch).

## What changed since COMMON_RULES_S6.md
- Landed on main in session 6: pre-registration v1.2 (juniper-ml#2927, squash 3797755c: v1.2's sha256
  0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7, v1.1 frozen as
  reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_1.md, the plan v0.8, the L2 note v0.4, 14
  scripts moved to v1.2), line L1's part 4 with its two-lane result review and editor (#2928, squash 18dd2202: the L1
  note v0.10), and session 6's handoff with the pre-registration log's four rows of 2026-12-10T22:53:54Z and the
  candidate texts ruled on (#2930, squash 34cacc0c).
- **v1.2 binds** (reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md, sha256 0058f770...). The 14 arc
  scripts that held v1.1's sha256 hold v1.2's literal; part 4's five 2026-12-10 scripts hold none and check it through
  util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py's `check_prereg`. Cite v1.2's rule numbers; quote the log only for a
  ruling's words.
- **The Overtoad's rulings of 2026-12-10T22:53:54Z** (verbatim: the log's last four rows,
  reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md; the candidate texts ruled on:
  reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_3-rulings/RULINGS_NEEDED.txt, sha256 db50143d..., and,
  for S1 to S10, part 4's texts archived beside it as proposed_prereg_note_part4.txt), all post hoc (PR-0.5):
  - Q1 and Q2 ("Adopt both A"): a cross-section mixing individual stocks with portfolios, funds or indexes takes the
    farthest class any member would take; a hit rate's p0 is the hit rate of the constant a no-skill model fitted to
    the training data forecasts (a printed class share of the evaluation rows is that hit rate).
  - Q3 to Q6 ("Confirm all four"): a headline specification is a headline at every horizon it reports (R4's same
    standing); R5 matters only for an even-count median of a statistic PR-2.3 does not map to itself; the review's
    regrades stand (Liu, Scholz, Cakmakli and van Dijk S2 UNCLEAR under R7; Stockformer S1 FAIL and S2 UNCLEAR; Fons et
    al. and Lin et al. also own-ticker), with R7's clarification of revised values and sample-wide filters; class 1's
    "all US stocks" is the broad universe itself.
  - S1 to S10 ("Adopt all recommended"): the stopping rule's accounting (S1 = p4-i, a fixed rule is out of sample; S2 =
    p4-j, an unstated horizon does not bear; S3 to S8 = p4-a to p4-e and p4-h; S9 = the build's post hoc corrections
    and the review's C4-5; S10 = C4-6, a keyword-filtered set needs its count of all citers logged).
  - The next step ("Bounded part 5, then L5"): one more budgeted part of line L1 (about 4 hours; round 5's seeds and
    the kept records that can bear on E5 or PES first); then L5's pre-registration proceeds whatever PR-5.6's state,
    with the coverage reported as a limit. It amends the ruling of 2026-12-08T04:30:09Z that L5's pre-registration
    waits for the scoped snowballing.
  So line L1's catalog AS EDITED by part 4's result review binds; part 4's counts as delivered stay a record. The text
  changes in pre-registration v1.3, drafted and reviewed in session 7.
- New scripts are named util/ad-hoc/<YYYY-MM-DD>_lmu_reeval_<line>_*.py with the UTC date they are created on
  (2026-12-11 today), carried as "Created:". Take every time from `date -u`, never from memory.
- The plan of record is v0.8 (sha256 ff7c4174...); the L1 note is v0.10, the L2 note v0.4, the L3 note v0.3, the L4
  note (notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md) v0.2.

## Traps met in session 6 (each cost a review round or nearly blocked a merge)
- **A present-tense version statement with no sha256** ("holds v1.1's", "is at v1.1", "checks v1.1") escapes every
  prefix finder: grep the version words as well as the hashes.
- **The harness preloads the memory index into every subagent, as an older snapshot**: a memory edit made mid-session
  does not reach that session's later subagents. Depend only on what your brief and the files it names say; report
  anything the preloaded context told you that contradicts them.
- **The arc's applier (util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py) tries every fix on its --target**: give fixes
  one target each, and keep each fix's "old" unique within its own target.
- **util/ad-hoc/2026-12-04_lmu_reeval_l4_envs.py --build record captures sys.flags and PYTHONDONTWRITEBYTECODE**: only
  the orchestrator re-records line L4's record, last, as `PYTHONDONTWRITEBYTECODE=1
  /opt/miniforge3/envs/JuniperCascor1/bin/python -I -B`.
- **G-TMP and G-PATH pass vacuously on reports/** ("the named files: 0 files"): check archived .py files there by hand.
- **The SEC cache's trust ENDED 2026-12-10T13:14:52Z** (reports/2026-12-03_lmu-skill-reevaluation/infra/setup_record.json):
  no run that rebuilds data through juniper-data without the orchestrator's re-extraction.
- **A finding that bears on R1 to R4** (the adjacent R1 to R5 arc's items; plan Part 4.3) goes into your report first;
  the orchestrator relays it to that arc's session (2c314b0d, worktree flickering-crunching-brooks). Never message it.
