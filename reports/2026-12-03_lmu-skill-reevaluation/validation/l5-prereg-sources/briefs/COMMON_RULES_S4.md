# Session-4 addendum to COMMON_RULES.md, COMMON_RULES_S2.md and COMMON_RULES_S3.md (2026-12-07, orchestrator session breezy-cooking-barto-d8)

Read tmp/reeval/briefs/COMMON_RULES.md, then COMMON_RULES_S2.md, then COMMON_RULES_S3.md; all three bind you, as
amended here. The worktree is still
/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/snug-conjuring-meteor (fast-forwarded to main
52b072d5 on 2026-12-07).

## What changed since COMMON_RULES_S3.md
- Landed on main: L1 part 2 (juniper-ml#2909), L2 part A with the D4 rulings, the L2 note v0.2 (#2912), and session
  3's handoff with the pre-registration log's four rows of 2026-12-05T10:01:10Z (#2913).
- **Pre-registration v1.1 is being landed by this session's pull request.** In the worktree,
  reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md is (or is about to be) v1.1, sha256
  705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d, byte-identical to
  tmp/reeval/v1_1/preregistration_phase1_v1_1_REVIEWED.md (the FINAL after its one-lane fidelity review's fixes).
  v1.0 (8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba) is frozen as
  reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v1_0.md. From this pull request every arc script
  holds and checks v1.1's sha256. COMMON_RULES_S3.md's "until v1.1 is pushed, v1.0's sha256 is the one every script
  holds" ends with it.
- **The Overtoad's rulings of 2026-12-05T10:01:10Z** (verbatim: the log's last four rows,
  reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md), all post hoc (PR-0.5), all carried by v1.1:
  - L1's eligibility items, "Adopt all five": (g) PR-2.2 widens only a headline the source chose after seeing its
    evaluation results; (h) PR-2.3 also maps an R2 computed exactly from the mean squared errors a source reports for
    the model and the historical mean on the same rows; (i) PR-5.2's S2 treats a pretrained model's training data as
    inputs (PASS only if they provably end before the evaluation period, FAIL if they reach into it, UNCLEAR if
    undisclosed); (k2) the per-claim screen reads S1 and S5 per claim, S2 per specification, S3 and S4 per source;
    (O1) an R2 against a zero forecast, where the source reports the historical mean as the worse benchmark, is a
    lower bound only.
  - Five conventions, "Adopt all five": (l) authors by ORCID, else full name; (m) reviews and surveys coded
    "discovery only"; (O2) PR-2.1's squared Sharpe ratio is the conditional one; (d) U3's threshold, theta and q on
    the noise-corrected scale; (J6) the J6 arm's result reported beside E1's share, not counted in it.
  - P1, U1's test: "Amend: forward demeaning", with the note "let's keep, evaluate, and display both of these. error
    differences over longer horizons is a signal i'm interested in evaluating." The orchestrator's reading, told to
    the Overtoad: the amended statistic decides U1; PR-1.3's statistic is computed and displayed beside it with its
    measured size; the ratio of their standard errors is evaluated and displayed at every horizon. Still open for
    L5's pre-registration: whether "evaluated" means an interval or a test, and whether "measured size" is line L2's
    synthetic figure or L5's own (v1.1 credits the figures to line L2: the fidelity review's V11-1).
  - P2, U2's null: "Forecast verdict + method beside": forecast-level verdicts (Giacomini and White's conditional
    null; Bartlett weights at 2h lags with fixed-b critical values at h 1, route R1 at h 2 to 63), the method-level
    test (Bartlett at b = 1, fixed-b critical value 3.764) reported beside every U2 verdict with its measured size.
- Spelling: as COMMON_RULES_S3.md. Collect every new or changed line into one file (for example the added lines of a
  unified diff) and check it with `python3 -B util/ad-hoc/2026-11-30_british_spelling_sweep_draft_hits.py
  tmp/reeval/venvs/codespell/lib/python3.14/site-packages/codespell_lib/data/dictionary_en-GB_to_en-US.txt FILE`
  (codespell 2.4.1's en-GB to en-US dictionary); fix every hit in your own text. Existing text is never converted.
- Name every document you cite or change by its filename, in your files and your final message.
