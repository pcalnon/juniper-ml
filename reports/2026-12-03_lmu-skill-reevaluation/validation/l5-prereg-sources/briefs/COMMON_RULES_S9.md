# Session-9 addendum to COMMON_RULES.md and COMMON_RULES_S2.md to COMMON_RULES_S8.md (2026-12-12, orchestrator session 81b9126f)

Read tmp/reeval/briefs/COMMON_RULES.md, then COMMON_RULES_S2.md to COMMON_RULES_S8.md in order; all eight bind you, as
amended here. The worktree is still
/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor, fast-forwarded to main
e9816ceb on 2026-12-12T15:27Z (session 9 moved into it from another worktree; it is the arc's worktree and holds its
scratch).

## What changed since COMMON_RULES_S8.md
- Landed on main in session 8: pre-registration v1.4 (juniper-ml#2946, squash 818773d4: v1.4's sha256
  03cfac6505d317ad080b85c3726694509e43f56f7d5bafd4e8f21ff0239414ed, v1.3 frozen as
  reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_3.md, the plan v0.10 (sha256 97bf112b...), the
  L2 note v0.6, 14 scripts moved to v1.4), line L1's catalog re-edited to the rulings of 2026-12-11T22:32:51Z in every
  part (#2949, squash dce0f7be: the L1 note v0.13), and session 8's handoff with the pre-registration log's two rows of
  2026-12-12T04:26:35Z and the candidate texts ruled on (#2951, squash 97f0249d).
- **v1.4 binds** until session 9 installs v1.5 (reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md,
  sha256 03cfac65...). The 14 arc scripts hold v1.4's literal; the dated L1 scripts of parts 4 and 5 and of the re-edit
  check it through util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py's `check_prereg`.
- **The Overtoad's rulings of 2026-12-12T04:26:35Z** (verbatim: the log's last two rows,
  reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md; the candidate texts ruled on:
  reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt, sha256 7f08de91...), all
  post hoc (PR-0.5), each CONFIRMING line L1's re-edit as applied, so the catalog does not change:
  - S1 ("Every part (Recommended)"): v1.4's sentences carrying the rulings of 2026-12-11T22:32:51Z reach every catalog
    entry they describe, whatever part of line L1 cataloged it. No text.
  - S2 and S3 ("Both as applied (Recommended)"): a median over a source's specifications enters every kind any of them
    belongs to; an index's own past is its own lagged returns or prices, or signals computed from its own prices or
    volume, and a realized variance or volatility used as a risk predictor is not.
  - S4 ("Market-wide as well (Recommended)"): a statistic pooled over individual stocks and index funds, each member's
    own past its predictor, enters own-ticker and market-wide.
  - S9 with lane K8's K8-4 ("Both class 0 (Recommended)"): Fons et al.'s and Martin and Wagner's universes are a
    large-capitalization index's full membership over time (class 0). No text.
  Pre-registration v1.5 carries the texts of S2, S3 and S4 (candidate A of each) in PR-2.2; S1 and S9 need none.
  **Naming**: these S1 to S4 and S9 are neither the rulings S1 to S10 of 2026-12-10T22:53:54Z (which v1.3 and v1.4
  carry; PR-5.6's S10 among them) nor PR-5.2's grades S1 to S5. Cite each with its time: "S2 of 2026-12-12T04:26:35Z".
- Line L1's counts as re-edited (l1/determinability.json, rulings_s8_counts_four_ways): PES_h,k determinable in 24 of 24
  cells, every one at class 2; PR-5.4 one value at h 1 and 2 (Fons et al.), one at h 3, 5 and 10 (Wolff and Echterling,
  its one-sided lower bound above 0), two from two groups at h 21 and 42, one at h 63; no PES value, no E5 verdict.
  PR-5.6 NOT MET (l1/prisma.json, stopping_rule.coverage_limit_part5). v1.5 moves no count.
- New scripts are named util/ad-hoc/<YYYY-MM-DD>_lmu_reeval_<line>_*.py with the UTC date they are created on
  (2026-12-12 now), carried as "Created:". Take every time from `date -u`, never from memory.
- The plan of record is v0.10 (sha256 97bf112b...; Part 14.9 records v1.4); its next version is v0.11 (Part 14.10). The
  L1 note is v0.13, the L2 note v0.6, the L3 note v0.3, the L4 note
  (notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md) v0.2.
- **The adjacent R1 to R5 arc has CLOSED**: its final handoff (juniper-ml#2942) merged 2026-12-12T01:37:55Z and its
  closing record (#2950) at 05:01:32Z. The a4bac6fb that COMMON_RULES_S8.md names as its session is gone. Its
  no-stacks hold is not lifted by the closing: COMMON_RULES.md's prohibitions (no experiment stacks, no suites, never
  the orphan reaper, never KILL_WORKERS, edit no file under juniper-recurrence/ or juniper-data/) still bind you.
- **Main gained juniper-ml#2948** (2026-12-12): the in-repo juniper-check-doc-links checks a link's fragment against
  the heading ids GitHub renders. It is NOT yet released (PyPI's latest juniper-doc-tools is 0.1.2, which predates it,
  and the pre-commit hook and the CI docs lanes install from PyPI), so the gates still run the old rules (corrected at
  2026-12-12T15:41Z: an earlier copy of this addendum said the hook may fail now). Write every `#anchor` so that it
  matches the target's rendered heading id under both rules.

## Traps met in session 8 (each cost a review round or nearly blocked a merge)
- **Never re-run util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_edits.py after the re-edit** without
  util/ad-hoc/2026-12-12_lmu_reeval_l1_rulings_edits.py --undo first: its backups are taken once, from whatever the
  catalog holds (validation/prereg-v1_5-rulings/RULINGS_NEEDED.txt, L8). Line L1's catalog is read-only to every lane
  unless its brief says otherwise.
- **A census of version mentions is not exhaustive by prefix alone**: present-tense statements ("holds v1.4's", "is at
  v1.4", "checks v1.4") escape every sha256 prefix finder; grep the version words, hyphenated forms (v1-4) and
  upper-case keys (V1_4_SHA256) as well.
- **A statement made stale by a ruling** ("listed for the Overtoad", "not yet run") is not a version mention: sweep the
  whole document for it, not only the lines a census lists.
- **A helper archived under reports/** carries no unused global and no constant conditional (CodeQL scans it), and no
  implicit string concatenation in a list (tmp/reeval/s7/implicit_concat_check.py).
- Still live from sessions 2 to 7: the harness preloads the memory index into every subagent as an OLDER snapshot
  (depend only on your brief and the files it names, and report anything the preloaded context told you that
  contradicts them); the arc's applier tries every fix on its --target (one target per fix, each old unique there);
  only the orchestrator re-records line L4's record; G-TMP and G-PATH pass vacuously on reports/; the SEC cache's trust
  ended 2026-12-10T13:14:52Z; never message another session.
