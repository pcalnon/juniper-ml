# Session-8 addendum to COMMON_RULES.md and COMMON_RULES_S2.md to COMMON_RULES_S7.md (2026-12-12, orchestrator session d2290f3f)

Read tmp/reeval/briefs/COMMON_RULES.md, then COMMON_RULES_S2.md to COMMON_RULES_S7.md in order; all seven bind you, as
amended here. The worktree is still
/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor, at main cea85bc7 since
2026-12-11T23:28Z (session 8 moved into it from another worktree; it is the arc's worktree and holds its scratch).

## What changed since COMMON_RULES_S7.md
- Landed on main in session 7: pre-registration v1.3 (juniper-ml#2934, squash 811fa5d7: v1.3's sha256
  05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b, v1.2 frozen as
  reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_2.md, the plan v0.9, the L2 note v0.5, 14
  scripts moved to v1.3), line L1's bounded part 5 with its two-lane result review and editor (#2936, squash 7a0eeec5:
  the L1 note v0.12), and session 7's handoff with the pre-registration log's three rows of 2026-12-11T22:32:51Z and the
  candidate texts ruled on (#2940, squash cea85bc7).
- **v1.3 binds** until session 8 installs v1.4 (reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md,
  sha256 05304d7e...). The 14 arc scripts hold v1.3's literal; part 4's and part 5's dated scripts check it through
  util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py's `check_prereg`.
- **The Overtoad's rulings of 2026-12-11T22:32:51Z** (verbatim: the log's last three rows,
  reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md; the candidate texts ruled on:
  reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_4-rulings/RULINGS_NEEDED.txt, sha256 ddd307fd..., and
  part 5's own texts beside it, proposed_prereg_note_part5.txt, sha256 ce04d7bd...), all post hoc (PR-0.5):
  - R1 and R2 ("Both B (as delivered)"): a ticker's own past predicting its return is own-ticker whatever the
    instrument (a stock, an index, a fund), and an index's own past is market-wide as well; the membership of the
    cross-section a predictor is computed from is not an estimate under R7 (ii) (Babiak et al. and Almeida et al. keep
    S2 PASS). Both REVERSE the part-5 review's edits (C5-1 with F5-14; F5-5).
  - R3 and R4 ("R3 A, R4 B"): where the source shows neither the training data's mean sign nor its majority class, no
    constant forecast's hit rate is p0 and the hit rate is not mapped (as edited, C5-6); class 0 is a
    large-capitalization index's full membership over time or the broad universe's large-capitalization segment, a
    chosen subset of them being individual stocks of any universe (class 2), like entries coded alike. R4 differs from
    the review's edit (F5-2 kept class 0); it is a NEW coding, not an undo.
  - A1 to A5 ("Adopt all recommended"): the stopping rule's accounting (A1: a later metadata query's count of all
    citers counts, both times recorded, the outside count an approximation; A2: a rule whose parameters the source
    does not state is not shown fixed before the evaluation data; A3: a recursive path of stated length is a stated
    horizon; A4: titles coded by keyword rules unread are not screened and count in the limit; A5: part 5's other
    readings stand).
  **Naming**: these R1 to R4 are neither v1.2's rule items R1 to R12 (the pre-registration's own R-numbered readings,
  e.g. R7 (ii), R8) nor the adjacent R1 to R5 arc's items. Cite each with its time: "R4 of 2026-12-11T22:32:51Z".
- New scripts are named util/ad-hoc/<YYYY-MM-DD>_lmu_reeval_<line>_*.py with the UTC date they are created on
  (2026-12-12 now; the UTC date passed midnight at the start of session 8), carried as "Created:". Take every time from
  `date -u`, never from memory.
- The plan of record is v0.9 (sha256 c96f244e...; Part 14.8 records v1.3); its next version is v0.10 (Part 14.9). The
  L1 note is v0.12, the L2 note v0.5, the L3 note v0.3, the L4 note
  (notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md) v0.2.

## Session-8 findings every lane must know (counts only; no PES value was computed)
Probes: tmp/reeval/s8/r1_scope_probe.py (.json) and tmp/reeval/s8/r1_r4_scope_probe2.py (.out), read-only, using the
build's own functions through util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_scenarios.py.
- **At part 5's scope** (C5-1 and F5-5 undone, R4's B on Kwiatkowski and Chudziak and pgc-sp-ic-1d), the rulings give
  exactly the counts the chosen options stated: 24 of 24 cells determinable, own-ticker as part 5 delivered it,
  market-wide as RULINGS_NEEDED.txt's R2 B states (h 21 (19, 17), h 42 (20, 18), h 63 (11, 10)), PR-5.4 one value at
  h 1 and 2 (Fons et al.). The differences from part 5's delivered cells are the review's edits that stand (CoSTER
  F5-7 and F5-8, Iyke and Ho F5-6, and the rest) plus R4's B.
- **R1's B text reaches parts 3 and 4**: eight effects predict an index's (a portfolio's) return from its own past and
  are coded market-wide only (chen2026lookahead chen-chrtiny-r2hm-1m and -3m; fang2026csihf fang-xgb-ic-1d;
  oaw3003243649 lee-dnn-tech-dropout-m; oaw7222072057 jb-janbar-hitp0-231d; oaw7224317465 zw-csi300-hitp0-1d;
  wang2026sector wang-lasso-r2zero-1d and -22d, whose own-ticker kind part 3's integration removed). Re-coded alike,
  they join the own-ticker cells at h 1, 21, 42 and 63; no cell's state and no PR-5.4 row moves. The C5-1 edit's own
  reason names parts 2 to 4's like entries (nrtz2014, oaw3003243649, bs2012, oaw4415174377). Valuation ratios,
  sentiment, option-implied bounds, tail risk and short interest are not an index's own past (as part 5's integration
  mapped firm ratios on stocks to cross-sectional).
- **R4's count-relevant class-0 values** are Fons et al., Kwiatkowski and Chudziak, Wolff and Echterling (we2023) and
  Martin and Wagner (mw2019): R4's B moves the same counts at part 5's scope and at every entry's only if Fons et al.,
  Wolff and Echterling and Martin and Wagner are a large-capitalization index's full membership over time (verify from
  the sources, with excerpts).
- **R3's like entries outside part 5**: mo-hyb-hitp0-30d, -90d and -252d (oaw7213012948) and jb-janbar-hitp0-231d use
  an always-up p0 on the evaluation rows; kh-hit-combined-d, pal-med4-hitp0-1d, agg-tsla-hitp0-1d, agg-spy-hitp0-1d,
  bl-logit-hr-d and bl-median6-hr-d record no p0 basis; zw-csi300-hitp0-1d shows the training set's majority class.

## Traps met in session 7 (each cost a review round or nearly blocked a merge)
- **The CodeQL prescreen is blind to py/implicit-string-concatenation-in-list**, and CodeQL scans archived .py files
  under reports/ too: run `tmp/reeval/s7/implicit_concat_check.py FILE...` on every .py a pull request adds (token
  level; a list element made of adjacent string literals blocks the merge).
- **A line started under an installed, unpushed pre-registration must not edit the files its landing carries** (part 5
  waited on tmp/reeval/s7/V13_MERGED.txt before editing the L1 note). Session 8's marker files are under
  tmp/reeval/s8/; your brief names the ones you wait on.
- **Never message another session.** The adjacent R1 to R5 arc's session is now a4bac6fb (worktree
  golden-kindling-starfish), not the 2c314b0d COMMON_RULES_S7.md names: a finding bearing on that arc goes into your
  report first, and the orchestrator relays it.
- Still live: the harness preloads the memory index into every subagent as an OLDER snapshot (depend only on your
  brief and the files it names); the arc's applier tries every fix on its --target (one target per fix, each old
  unique there); only the orchestrator re-records line L4's record; G-TMP and G-PATH pass vacuously on reports/ (check
  archived .py files there by hand); present-tense version statements ("holds v1.3's", "checks v1.3") escape prefix
  finders (grep the version words as well as the hashes); the SEC cache's trust ended 2026-12-10T13:14:52Z.
