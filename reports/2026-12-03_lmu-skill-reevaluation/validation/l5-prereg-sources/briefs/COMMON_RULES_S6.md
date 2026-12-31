# Session-6 addendum to COMMON_RULES.md and COMMON_RULES_S2.md to COMMON_RULES_S5.md (2026-12-09, orchestrator session snug-conjuring-meteor-1d)

Read tmp/reeval/briefs/COMMON_RULES.md, then COMMON_RULES_S2.md, COMMON_RULES_S3.md, COMMON_RULES_S4.md and
COMMON_RULES_S5.md; all five bind you, as amended here. The worktree is still
/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor, fast-forwarded to main
fff52c24 on 2026-12-09.

## What changed since COMMON_RULES_S5.md
- Landed on main in session 5: line L4's comparisons C1 to C4 and C6 with K5 (juniper-ml#2923), L1 part 3 (#2924, the
  L1 note v0.8), and session 5's handoff with the pre-registration log's four rows of 2026-12-08T04:30:09Z (#2925).
- **The Overtoad's rulings of 2026-12-08T04:30:09Z** (verbatim: the log's last four rows,
  reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md; the candidate texts ruled on:
  reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_2-rulings/RULINGS_NEEDED.txt, sha256 7c92da9b...), all
  post hoc (PR-0.5): R1 to R12 each adopted as its candidate A ("Adopt all six A" for R1 to R6, "Confirm all four" for
  R7 to R10, "A for both" for R11 and R12), and PR-5.6's stopping rule scoped ("Scope rule, part 4 first": it counts
  only additions that bear on E5 or PES, with a round complete within its stated keyword filters; line L1's part 4
  snowballs under it; L5's pre-registration waits for it).
- **Pre-registration v1.2 is INSTALLED in the worktree** (2026-12-09, uncommitted; its pull request lands it on main):
  reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md is v1.2, sha256
  0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7, after a one-lane fidelity review; v1.1
  (705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d) is frozen as
  reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_1.md. Every arc script in the worktree holds
  and checks v1.2's sha256 (util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py among them), so every output written from
  now on records v1.2; outputs computed earlier keep the version they record. Cite v1.2's rule numbers; quote the log
  only for a ruling's words.
- New scripts are named util/ad-hoc/<YYYY-MM-DD>_lmu_reeval_<line>_*.py with the UTC date they are created on, and
  carry it as "Created:" (2026-12-10 for a script created today; the session paused at a usage limit overnight and
  resumed on 2026-12-10). Take every time from `date -u`, never from memory.
- The plan of record is v0.7; the L1 note is v0.8, the L2 note v0.3, the L4 note v0.2.

## Traps met in session 5 (each cost a review round or nearly blocked a merge)
- **The harness preloads the memory index into every subagent's context.** If your brief makes you independent of
  something (a model, a result, a reading), say in your report what the preloaded context told you about it.
- **pre-commit's doc-link hook checks markdown under reports/, and the doc-link checker reads .txt files too**: a
  relative link written in markdown syntax inside a .txt or .md file under reports/ must resolve. Every other hook skips
  reports/ and prompts/ (the configuration's global exclude), so check those files directly as COMMON_RULES.md says.
- **`fetch refs` drops ids silently** (util/ad-hoc/2026-12-03_lmu_reeval_l1_fetch.py): its OpenAlex batch lookup omitted 9
  of 302 references in part 3. Any backward round must compare the ids it asked for with the ids returned.
- **The SEC cache's trust ends 2026-12-10T13:14:52Z** (reports/2026-12-03_lmu-skill-reevaluation/infra/setup_record.json):
  no run that rebuilds data through juniper-data after it without the orchestrator's re-extraction.
