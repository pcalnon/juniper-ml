# LMU Skill-Study Reevaluation -- Phase-1 Pre-registration, Review Round 1 Record

**File reviewed**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md`
**Versions**: v0.1 (reviewed; frozen as the worktree scratch file `tmp/reeval-prereg-r1/prereg_v0_1_frozen.md`, archived
as `reports/2026-12-03_lmu-skill-reevaluation/validation/frozen/prereg_v0_1.md`, 424 lines, sha256
`bf3d7d417054398d56890745d9c3351a3cffb9e1c036d6fe5de181ebe51ff1e5`) and v0.2 (round-1 corrections applied; its sha256 and line count close this record)
**Date**: 2026-12-03 (UTC)
**Inputs** (worktree scratch under `tmp/reeval-prereg-r1/`, not committed; copied to
`reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-r1/`): each lane's `findings.txt` and `fixes.json` under
`lane-PS/`, `lane-PF/` and `lane-PT/` (as `lane-<id>_findings.txt` and `lane-<id>_fixes.json`), lane PS's `ps_checks.py`
(as `lane-PS_ps_checks.py`; its output `ps_checks_out.txt` stays in `tmp/`), and the orchestrator's decisions D1 to D10,
`DECISIONS.txt`. Context: the plan, `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`
(v0.5), and the study, `notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`.

Rule references (PR-x.y; "1.3", "1.4" for subsections) are to v0.2 of
`reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md`; "the plan" and "the study" are the two notes
above. A fix id with "#n" names that id's n-th entry in its lane's `fixes.json`, in order. D-n is a decision in
`DECISIONS.txt`; O-n is the editor's own decision (section 7).

---

## 1. Summary

| Lane | Lens | Findings | BLOCKER | MAJOR | MINOR | NIT | Lane verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PS | statistical and decision-theoretic soundness (with seeded checks, `ps_checks.py`) | 35 | 6 | 17 | 12 | 0 | yes-with-fixes |
| PF | fidelity, completeness and executability (a 36-item checklist: 21 COVERED, 13 PARTIAL, 2 MISSING) | 34 | 1 | 18 | 13 | 2 | yes-with-fixes |
| PT | factual re-probe and arithmetic (137 statements: 115 CONFIRMED, 20 WRONG, 2 UNVERIFIABLE) | 17 | 0 | 4 | 6 | 7 | yes-with-fixes |
| All | | 86 | 7 | 39 | 31 | 9 | |

The counts are the per-finding severity labels in each lane's `findings.txt`, recounted for this record. They equal the
brief's (PS 6, 17, 12; PF 1, 18, 13, 2; PT 0, 4, 6, 7) and each lane's own summary line. The lanes reviewed v0.1 blind
to one another; the verdicts are `DECISIONS.txt`'s.

**Decision** (`DECISIONS.txt`, D1): every finding accepted unless it conflicts with another lane's fix or a decision;
conflicts resolved by D2 to D8, and the rest by D9 as the editor's O-n. No finding was rejected.

**Finding verdicts** (sections 3 to 5): 61 APPLIED, 2 APPLIED in part (PF-11, PF-13), 17 MERGED into another
finding's text, 6 SUPERSEDED (PF-8, PF-14, PF-34, PT-1, PT-2, PT-12), 0 REJECTED.

---

## 2. Application

- **Dry run.** `python3 -B util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py --target
  tmp/reeval-prereg-r1/prereg_v0_1_frozen.md --out tmp/reeval-prereg-r1/dryrun_v0_2.md` with the lanes' files in the
  order PF, PS, PT (146 entries: PF 67, PS 56, PT 23). Report: `tmp/reeval-prereg-r1/dryrun_report.txt`. SUMMARY
  APPLIED=102 SKIPPED=0 NOT-FOUND=42 MULTIPLE=0 OVERLAP=2. Every PF entry applied; the 42 NOT-FOUND are 27 PS and 15 PT
  entries whose text a PF entry (or, for PT, a PS entry) had rewritten; the two OVERLAPs are PS-15#2 (inside PF-13b's
  text) and PS-17#1 (inside PF-1b's). Output: 640 lines, sha256 `feb9f40f52e447e3...`.
- **By hand.** v0.2 is the dry run with 34 editor edits, ED-01 to ED-34, each a span between two markers or an exact
  string that occurs once, built by `tmp/reeval-prereg-r1/editor/build_v0_2.py` and recorded as old-to-new pairs in
  `tmp/reeval-prereg-r1/editor/editor_fixes.json` (sha256 `7658212ede0692a9...`). Re-applied to the dry run with the
  same script and `--strict`: APPLIED=34, OVERLAP=0, output equal to v0.2 byte for byte. The edits carry every
  NOT-FOUND and OVERLAP entry and every conflict between lanes (sections 3 to 5 name each), the decisions below, the
  editor's O-1 to O-14, and rewrapping.
- **The 146 entries.** APPLIED 69 (the entry's text stands, rewrapped, renumbered or with a label, citation or example edited at
  most; the split is the editor's and is not listed per entry: a near-verbatim count, superseded entries aside and
  at least 95% of an entry's words in v0.2 in runs of four or more, also gives 69, but PF 39, PS 25 and PT 5);
  MERGED by hand 62 (its
  text combined with another lane's entry on the same point, or carried by hand where its old text had moved);
  SUPERSEDED 15 (PF-8, PF-8b, PF-8c, PF-8d, PF-11, PF-14; PT-1#1 to #6, PT-2#1, PT-12#1, PT-16#1); REJECTED 0. By
  lane: PF 37, 24, 6; PS 26, 30, 0; PT 6, 8, 9.
- **The decisions applied.**
  - D2: SESOI_U1,h = (c / (2 m_h))^2 (PS-1), PF-8's and PT-1's (c / m_h)^2 superseded; the table, the crossing
    sentence and the oracle sentence recomputed (section 6); the rationale states why the expected turnover of an
    independent sign process is used and that a larger SESOI biases verdicts toward absence.
  - D3: one LD1 rule (PS-6, PF-2, PT-5): `market_cap` tested on its implied share count `market_cap / close` (the
    row's factor divided by its `close` ratio) for the step and for the 5% test, and defective wherever its share
    count is; all six of the plan's Part 3.3 steps ruled in both columns (implied factors within 0.74% of the split
    ratios), no price move a step, distributions out.
  - D4: every contrast on theta+ = max(theta, 0) (PS-2 with PF-5); the volatility analogue theta = 1 - r0 (D7).
  - D5: the anomaly cells out of every main effect and reported by PR-4.7 (PS-4); blow-up cells by O-2.
  - D6: PF-1b's PR-3.8 lists the plan's Part 10 rules and Part 1.2's joint E4/E5 rule, ratified as written; PS-17's
    A.6 rule, also numbered PR-3.8, merged into PF-1b's PR-3.9; PS-3's, PS-8's, PS-18's and PS-22's references to it
    renumbered; PR-0.7 kept and extended.
  - D7: U3's shares in one set of units (PS-5): statistic theta = 1 - r0 (QLIKE against the per-ticker train-mean
    variance forecast), margin m_U3 = delta_3 q, floor F_U3 from the joint bootstrap; computable without T1.2 or T1.3,
    so no NOT MEASURABLE-until-L5 clause was needed.
  - D8: the pooled design's confirmation partition defined (O-4).
  - D9: O-1, O-2, O-3, O-6, O-7, O-9 and O-10 rest on it.
  - D10: the Version line as given; no rule renumbered (the new PR-0.7, PR-3.8 and PR-3.9 close Parts 0 and 3; the
    row definitions under the table are part of PR-1.3); the log (Part 10) empty.
- **Gates.** `pre-commit run --files` passes on every file written under `reports/`, vacuously: the configuration's
  global `exclude` names `reports/.*`, so every hook skips them. The hooks were therefore also run on scratch copies
  outside it: v0.2, this record and lane PS's script pass every hook (markdownlint included); the frozen v0.1 fails
  markdownlint's MD013 on its three table rows of 566 to 709 characters and is archived unaltered (its sha256 above).
  On `lane-PS_ps_checks.py`: `util/tmp_path_literal_check.py` and `util/home_path_literal_check.py` PASS (the path is
  outside their scope; a grep finds no temp-directory or home-directory literal), and the CodeQL pre-screen predicts 0
  alerts; it is archived.
- **Rule notes** (the editor). Every Python process ran with `-B` and `PYTHONDONTWRITEBYTECODE=1` except the mandated
  `/opt/miniforge3/bin/pre-commit`, a Python entry point started without either on every run, which writes to its own
  cache; no `__pycache__` or `.pyc` newer than `DECISIONS.txt` exists in the worktree. The harness refused one
  compound shell command before it ran. No git command wrote; no stack, suite or reaper ran; no LD, L0 or L1 output,
  `tmp/reeval/ld/` or `tmp/reeval/l3/` was opened. Files written: v0.2 (the working copy), the frozen archive, the eight
  `prereg-r1/` copies (a ninth, `editor_fixes.json`, was added there after this record was written), this record,
  the dry run's output and report, and scratch under `tmp/reeval-prereg-r1/editor/`.

---

## 3. Lane PS -- statistical and decision-theoretic soundness (`validation/prereg-r1/lane-PS_findings.txt`)

| Id | Severity | Finding | Verdict | Where v0.2 changed |
| --- | --- | --- | --- | --- |
| PS-1 | BLOCKER | SESOI_U1,h = sin^2(pi c / (2 m_h)) overstates the break-even R2 about 10-fold (a sign rule earns rho m_h exactly; independent signs change position on half the blocks), and "conservative" has the direction backwards | APPLIED (D2): #2 as applied; #1 and #3 to #5 merged by hand over PF-8's text; the table and sentences recomputed (section 6) | 1.3 table (U1 SESOI), rationale U1, magnitudes; PR-2.1 |
| PS-2 | BLOCKER | Delta on raw pooled R2 lets a correction that only removes variance (R2 -0.16 to -0.01) read as SUPPORTED | APPLIED (D4), PF-5 merged into it: contrasts on theta+ = max(theta, 0); a variance-only change reported as VARIANCE ONLY | PR-3.1, PR-3.3, PR-7.3, PR-7.4 |
| PS-3 | BLOCKER | SUPPORTED's A.6 branch decides a share with no use case, target, direction, size or noise allowance | APPLIED: A.6 and fit-for-purpose flips reported beside the verdict, deciding nothing; the departure listed; its example reworded by the editor (row (a)'s 9 of 12 is on the volatility target, which v0.2 does not say) | PR-3.3, PR-4.6, PR-0.7 (4) |
| PS-4 | BLOCKER | The factorial's main effect takes in the anomaly cells (a fold at r2 -3.9e13) and linear/gcv blow-ups, so one cell decides it, against PR-4.7 | APPLIED (D5): the anomaly cells crossed but in no main effect; contrasts on theta+; blow-up cells by O-2 | PR-7.2, PR-7.4 |
| PS-5 | BLOCKER | U3's share verdicts cannot be computed: no source for m_U3, F in units other than SESOI_U3's, R2 the outcome of volatility cells | APPLIED (D7): theta = 1 - r0 on QLIKE; SESOI_U3 = delta_3 q in its units; m_U3 = delta_3 q; F_U3 from the bootstrap's SE (at the Holm level: O-10); PF-14 superseded | PR-2.1, PR-3.1, PR-3.2, PR-7.3 |
| PS-6 | BLOCKER | LD1's 5% test lists, not rules, four of juniper-data#562's six market_cap steps (each carries its session's price move) | APPLIED (D3), PF-2 and PT-5 merged into one rule: market_cap tested on its implied share count for the step and the 5% test; all six steps ruled in both columns | PR-4.2 LD1 |
| PS-7 | MAJOR | m_u and F under-defined: mean or median, which signal structure, how averaged, degenerate margins near 0 | APPLIED, merged by hand with PF-15b (O-6) | PR-3.2 |
| PS-8 | MAJOR | "F (T1.2, 80% power)" never says under which test; absence and REFUTED need the applied test's power | APPLIED as a PR-2.4 bullet; its PR-3.8 (the A.6 lag rule) renumbered PR-3.9 (D6) | PR-2.4 |
| PS-9 | MAJOR | The bootstrap's block length is free, and its floor (7) captures 0.13 to 0.46 of the volatility differential's long-run variance | APPLIED: b = max(2h, 15, b_PW), the wider of the b and 2b intervals; PR-3.8's calibration block annotated (O-11) | PR-3.1, PR-3.8 |
| PS-10 | MAJOR | Newey-West lags of at least h give one-sided size 0.09 to 0.11 on h-overlapping targets | APPLIED: non-overlapping t, Bartlett lags of at least 2h with fixed-b, or the bootstrap; listed as a departure | PR-1.2e, PR-0.7 (7) |
| PS-11 | MAJOR | Demeaning by the train mean credits the eval-train drift gap (a constant long passes 8.2%); offset, aggregation, Holm family and look-back left free | APPLIED, PF-9 and PF-28b merged: eval-block demeaning, fixed offset, equal-weight book, second-smallest p-value, Holm over all eight horizons | PR-1.3 (U1 metric and threshold), rationale U1 |
| PS-12 | MAJOR | U3's QLIKE form, ratio, zero proxies, floor, absolute-return conversion and multiplicity unstated | APPLIED, PF-12 merged: Patton's normalised form, ratio of means, zero-proxy rows dropped, floor at 1% of the train-mean proxy (O-3), k g^2, Holm | PR-1.3 (U3 metric and threshold) |
| PS-13 | MAJOR | No multiplicity control over the shares judged within a use case (19% to 26% familywise with m_u near 0) | APPLIED: one Holm family per use case | PR-3.4, PR-3.3 |
| PS-14 | MAJOR | One share can receive several Deltas (factorial, paired change, LD's and N8's recomputations), chosen after reading | APPLIED, PF-19 (PR-3.1) and PF-6c (PR-6.6, O-5) merged; PR-4.6 aligned (O-14) | PR-3.1, PR-4.6, PR-6.6 |
| PS-15 | MAJOR | A dropped factor's cells enter the mean undefined, and the FAITHFUL test keeps MEMORY at d 16, halving its effect by dilution | APPLIED (#2 an OVERLAP inside PF-13b's text, read and kept): MEMORY dropped at ADEQUATE; means over the cells where the factor acts | PR-7.2, PR-7.4 |
| PS-16 | MAJOR | Dropping a raw column also removes free directions (E6) and a large-scale input (E3), so DATA and PR-4.7 credit them to E0 | APPLIED: the placebo arm; #2 merged by hand into PF-25's text | PR-7.1, PR-4.7 |
| PS-17 | MAJOR | A.6 is read in three decisive places with no fixed Newey-West lag | MERGED into PF-1b's PR-3.9 (O-1): skill at the harness's lag and at lag 15, lag 30 reported; the number PR-3.8 left to PF-1b's list (D6) | PR-3.9 |
| PS-18 | MAJOR | N8's statement-change rule fires on noise (single-dataset flips, undirected d signs) and misses zero crossings | APPLIED: (a) and (c) as written, blow-up cells excepted in (a) (O-13); (b) merged by hand with PF-26 | PR-6.5 |
| PS-19 | MAJOR | U2's null unfixed; absence needs equivalence; the pooled confirmation partition undefined; C1 and C2 cannot replicate a pooled claim | APPLIED: a test of the forecasts as made (a departure); equivalence below m_U2; the pooled routes defined per D8 (O-4) | PR-1.3 (U2 threshold), PR-0.2, PR-0.7 (8) |
| PS-20 | MAJOR | Mapped literature statistics are of fitted kind, below the population R2 SESOI is stated in; hit rates on drifting targets map to large R2 | APPLIED | PR-2.3, PR-2.4 |
| PS-21 | MAJOR | E5's presence is asymmetric (SUPPORTED needs no independence), its excluding condition is ill-formed, and fitted-kind bounds or headlines bias it | APPLIED: #1 merged by hand with PF-17d and PF-17e (O-8); #2 as applied | PR-5.4, PR-2.2 |
| PS-22 | MAJOR | E5's share is asymmetric (refuting needs no margin), uses the LMU's m_u for other predictors, and Holm eases support | APPLIED, PF-7 merged (O-9) | PR-5.5, PR-0.7 (9) |
| PS-23 | MAJOR | The Overtoad's ratification has no deadline, so thresholds could be set after L1's effect sizes are read | MERGED into PF-3's PR-0.4 | PR-0.4 |
| PS-24 | MINOR | The decisive Delta averages the development cells that selected the carried rows | APPLIED in PR-7.4; extended by the editor to PR-3.1's paired change (O-14) | PR-7.4, PR-3.1 |
| PS-25 | MINOR | "The stricter of U1's and U2's" verdicts is undefined | MERGED into PF-31, its reason kept | PR-3.4 |
| PS-26 | MINOR | "E5's presence uses both" contradicts PR-5.4 | MERGED into PF-17 ("PES is reported beside it") | PR-2.4 |
| PS-27 | MINOR | No short-borrow fee; a break-even SESOI falls below any reachable floor at long horizons | APPLIED (the paragraph restructured; the fee marked a reviewer's estimate) | 1.3 Proposed parameter values |
| PS-28 | MINOR | The joint bootstrap's frame is unspecified for cells with different date spans | APPLIED | PR-3.1 |
| PS-29 | MINOR | "Embargoed by h sessions" could shorten the study's look-back embargo | MERGED into PF-28 | PR-1.2e |
| PS-30 | MINOR | The 63-session cap narrows Q6's single-digit months without the Overtoad's ratification | MERGED into PF-3 (PF-3d proposes the cap to the Overtoad) | PR-0.4, PR-1.2a |
| PS-31 | MINOR | E6's ratio is undefined when a floor is censored | APPLIED | PR-3.6 |
| PS-32 | MINOR | A PES at or below 0 cannot be injected; publication bias makes the median an upper estimate | APPLIED; PR-2.4's injected levels became every positive PES | PR-2.2, PR-2.4 |
| PS-33 | MINOR | LD4's ex-dividend rows are undefined; read off the dividend column, an LD3 column defect would exclude a dataset | MERGED into PF-24, at PT-6's 1e-5 | PR-4.2 LD4 |
| PS-34 | MINOR | Interactions have no verdict rule; PR-3.7 could be read against PR-7.4's average | APPLIED | PR-7.5 |
| PS-35 | MINOR | SESOI_U2's assumptions are unstated | APPLIED | PR-2.1 |

---

## 4. Lane PF -- fidelity, completeness and executability (`validation/prereg-r1/lane-PF_findings.txt`)

| Id | Severity | Finding | Verdict | Where v0.2 changed |
| --- | --- | --- | --- | --- |
| PF-1 | BLOCKER | The plan's Part 10 rules and Part 1.2's E4/E5 joint and default rules are neither ratified nor deferred, so L5 could change them after LD, L0 and L1 are read | APPLIED (D6): PR-3.8 ratifies them as written; PR-0.1(a) names the ratifying rules (list completed, O-14); PR-0.7 lists the departures; its PR-3.9 merged with PS-17 (O-1) | PR-0.1, PR-0.7, PR-3.8, PR-3.9 |
| PF-2 | MAJOR | LD1 lists four market_cap split steps as ordinary steps, and PR-4.3's filing check cannot see them | MERGED into PS-6 (D3) | PR-4.2 LD1 |
| PF-3 | MAJOR | 21 against the plan's 22; who fixes the grid; Parts 0, 1.2, 1.4 and 9 unratified; the 63 cap decided here; v0.5's changes unreviewed | APPLIED, PS-23, PS-30 and PT-17 merged; PF-3d's date count replaced by PT-3's (see PF-34) | PR-0.4, 1.2 heading, PR-1.2a, PR-0.7 (1) |
| PF-4 | MAJOR | A ratification recorded in this file changes its sha256, so every script's constant breaks or goes stale | APPLIED: the log kept outside the hashed bytes; PR-8.1 aligned with the per-version constant (O-14) | PR-0.3, PR-8.1, Part 10 |
| PF-5 | MAJOR | A variance-removing correction below the train mean clears SUPPORTED | MERGED into PS-2 (D4) | PR-3.3 |
| PF-6 | MAJOR | E1's rules read only L0; REFUTED weakened; routing open; ALIGNMENT and known outcomes missing from E1's share; L2's D1 absent | APPLIED; PF-6c merged with PS-14#2 (O-5) | PR-4.1, PR-6.4, PR-6.6 |
| PF-7 | MAJOR | E5's share drops the plan's "fails to reach published, replicated skill" branch and its oracle-bound floor | MERGED into PS-22: the branch kept; the oracle-bound floor reported, not used (O-9) | PR-5.5, PR-0.7 (9) |
| PF-8 | MAJOR | U1's break-even uses Sheppard's approximation; the exact value is (c / m_h)^2 | SUPERSEDED by D2 (PS-1's (c / (2 m_h))^2: independent signs change position on half the blocks); its E5 m_h clause kept | PR-2.1, 1.3 |
| PF-9 | MAJOR | The table departs from Q6's words unflagged: metric, maximisation, priority, U2 as A.6, supervision, U5 | APPLIED: the departures listed under the table; its Holm family merged into PS-11's U1 threshold | 1.3 notes, PR-1.3 (U1 threshold) |
| PF-10 | MAJOR | The proposed values carry no reasoning or sources | APPLIED (through PF-9b) | 1.3 Reasoning for the proposed values |
| PF-11 | MAJOR | The pooled design has no confirmation partition; C3 holds two universes; A.6's lag is unfixed | APPLIED in part: (ii) and (iii) in PR-3.9, with PS-17 (O-1); (i) SUPERSEDED by D8 (O-4) | PR-1.3 (U2 threshold), PR-3.9 |
| PF-12 | MAJOR | QLIKE's form unstated (the unnormalised ratio inverts); zero proxies; per-row ratios; the floor | MERGED into PS-12 (the floor: O-3) | PR-1.3 (U3 metric and threshold) |
| PF-13 | MAJOR | Crossing INPUT and ALIGNMENT on linear/gcv rows reproduces the study's blow-ups; logrel's reason unwritten | APPLIED in part: logrel's reason; its blow-up rule (out of the mean) SUPERSEDED by D5 (O-2) | PR-7.1, PR-7.4 |
| PF-14 | MAJOR | QLIKE is undefined on the study's absolute-return cells, leaving two readings of U3's share | SUPERSEDED by D7 (PS-5: those forecasts converted to variance and judged on QLIKE; their R2 reported) | PR-3.1 |
| PF-15 | MAJOR | m_u and F unmeasured off T1.2's configurations; the signal structure and E4's configuration free | APPLIED in PR-2.4; PF-15b merged with PS-7 (O-6), its E5 oracle-bound clause not taken (O-9) | PR-2.4, PR-3.2 |
| PF-16 | MAJOR | Readout defects grade LOW at most; a gap between the grades; DEFECT overlaps UNDOCUMENTED-DEVIATION | APPLIED | PR-6.1, PR-6.2 |
| PF-17 | MAJOR | E5's SUPPORTED needs no independence; nulls unscreened; the excluding condition ill-formed; no dataset for m_h; PES contradiction; S5 uncounted | APPLIED; (i) and (iii) merged with PS-21 (O-8), (v) with PS-26 | PR-2.1, PR-2.4, PR-5.2, PR-5.4 |
| PF-18 | MAJOR | PR-0.6 makes every unflagged difference binding; Part 9 omits items the plan's Part 10 requires | APPLIED; PR-0.7 restated at (4) and extended with (7) to (9) (O-14) | PR-0.2, PR-0.6, PR-0.7, Part 9 |
| PF-19 | MAJOR | Outside the factorial a share is one correction's change from the study's baseline, against the plan's Part 1.2 | MERGED into PS-14 | PR-3.1 |
| PF-20 | MINOR | "The plausible effect size" means SESOI in the plan and PES here | APPLIED | Part 2 intro, PR-0.7 (3) |
| PF-21 | MINOR | LD's and N8's runs need not keep per-date losses | APPLIED | PR-4.4, PR-6.5 |
| PF-22 | MINOR | PR-8.2's helper and manifest are not the plan's; Q7's phases absent | APPLIED (rewrapped) | PR-8.2 |
| PF-23 | MINOR | PR-8.3 admits a line reading its own results | APPLIED | PR-8.3 |
| PF-24 | MINOR | LD4's ex-dividend rows, its 5e-6, the OHLC tolerance and LD5's calendar are not fixed | APPLIED; LD4 merged with PS-33 at PT-6's 1e-5 | PR-4.2 LD4, LD5 |
| PF-25 | MINOR | "No blow-up, by the study's definition" has no definition in the study; the z test undefined when the column drops; d unstated | APPLIED, PT-8 and PS-16#2 merged | PR-4.7, PR-7.2 |
| PF-26 | MINOR | The blow-up rule has no change criterion; (b) covers only d 24 and 32; F.2's d 32 count missing | APPLIED; (b) merged with PS-18#2 | PR-6.5 |
| PF-27 | MINOR | "Part 1.2", "Part 9" and "Part 10" ambiguous between this file and the plan | APPLIED; the editor also qualified PR-3.6's and PR-3.8's references | PR-0.2, Part 3 heading, PR-2.4, PR-3.5, PR-3.6, PR-3.8 |
| PF-28 | MINOR | "Embargoed by h" could shorten the embargo; U1's block offset free | APPLIED, PS-29 and PT-10 merged; the offset merged into PS-11's U1 metric | PR-1.2e, PR-1.3 (U1 metric) |
| PF-29 | MINOR | "C4 read once": the study read it, and four of its partitions lie inside C3's pool | APPLIED, PT-15 merged | 1.4 |
| PF-30 | MINOR | No rule assigns kinds; a third kind added unflagged; class 3 has no tolerance; the Sharpe and utility maps lack inputs | APPLIED | PR-2.2, PR-2.3, PR-0.7 (5) |
| PF-31 | MINOR | "The stricter of U1's and U2's" is undefined over four values | APPLIED, PS-25 merged | PR-3.4 |
| PF-32 | MINOR | Non-equity series shut out of RQ3, RQ6 and RQ8; books inadmissible | APPLIED | PR-5.1 |
| PF-33 | NIT | The carried rows cited without G.1; present and absent where the rows use SUPPORTED and REFUTED | APPLIED (the labels by the editor) | PR-7.2, PR-2.4, PR-3.6 |
| PF-34 | NIT | About 1,055 to 1,080 eval dates and 15 to 17 blocks at h 63 | SUPERSEDED by PT-3: 1,265 to 1,295 are the eval dates (pools of 1,522 to 1,554 windows; fold 0's 189 = 253 - 64) | PR-1.2a |

---

## 5. Lane PT -- factual re-probe and arithmetic (`validation/prereg-r1/lane-PT_findings.txt`)

| Id | Severity | Finding | Verdict | Where v0.2 changed |
| --- | --- | --- | --- | --- |
| PT-1 | MAJOR | The U1 break-even rests on Sheppard's approximation; the exact value is (c / m_h)^2 | SUPERSEDED by D2 (PS-1) | 1.3, PR-2.1 |
| PT-2 | MINOR | "A conservative SESOI": costs at least doubled, and a larger SESOI eases REFUTED and absence | SUPERSEDED by D2 (PS-1's rationale and D2's sentence carry it) | rationale U1, PR-2.1 |
| PT-3 | MINOR | 1,080 eval dates and 17 blocks are wrong: 1,265 to 1,295 eval dates, 19 to 20 blocks at h 63 | APPLIED, by hand over PF-3d's text (19 blocks after PR-1.2b's drop) | PR-1.2a, PR-1.2b |
| PT-4 | MAJOR | "The pooled design's confirmation partition" is defined nowhere | APPLIED per D8: defined as its members' held-out test partitions, read once, or C3 after 2023-12-27, the route declared in advance (O-4) | PR-1.3 (U2 threshold) |
| PT-5 | MAJOR | LD1's 5% test misses four market_cap split steps | MERGED into PS-6 (D3) | PR-4.2 LD1 |
| PT-6 | MINOR | LD3's 1e-4 cannot see ten NVDA dividends (4.7e-5 to 9.2e-5) | APPLIED (1e-5); LD4's ex-dividend rows aligned to it | PR-4.2 LD3, LD4 |
| PT-7 | MINOR | LD2 misses the zero-filled days_since_report | APPLIED | PR-4.2 LD2 |
| PT-8 | MINOR | The study defines no blow-up threshold | MERGED into PF-25 | PR-4.7 |
| PT-9 | NIT | Mechanism 2's largest z, 86, is market_cap at AAPL's split step | APPLIED (the probe's path qualified) | PR-4.7 |
| PT-10 | MINOR | An embargo of h would lower build_folds' one-look-back default | MERGED into PF-28 | PR-1.2e |
| PT-11 | NIT | The anomaly cells under-specified: d 16; F.1's two cells unnamed | APPLIED (#1 identical to PF-25b) | PR-7.2 |
| PT-12 | MAJOR | INPUT and ALIGNMENT contrasts on row (d) sit on blow-ups of -31,642 to -295,856 | SUPERSEDED by D5 (O-2): theta+ bounds every contrast; blow-up cells enter, their A.6 outcome and fold rank reported | PR-7.4 |
| PT-13 | NIT | (b) omits S1's linear/gcv d sweep | APPLIED | PR-6.5 |
| PT-14 | NIT | QLIKE and MSE are two members of Patton's robust family | APPLIED | rationale U3 |
| PT-15 | NIT | C1 to C4 were all read by the study | MERGED into PF-29 | 1.4 |
| PT-16 | NIT | REFUTED's margin and floor sit at the boundary where the plan asks for below | APPLIED through its alternative (O-7): margin e_u below m_u; floor strictly below SESOI | PR-3.3 |
| PT-17 | NIT | 21 replaces the plan's 22 unflagged | MERGED into PF-3 and PR-0.7 (1) ("its lag probe ran at h 22") | PR-1.2a, PR-0.7 |

---

## 6. The illustrative SESOI table under D2 (the arithmetic)

Daily standard deviation 1.8%, c = 0.001 (10 bp), Gaussian returns, so m_h = 0.018 sqrt(2/pi) sqrt(h) = 0.014362 sqrt(h).

- SESOI_U1,h = (c / (2 m_h))^2 = (0.001 / (0.028724 sqrt(h)))^2 = 0.0012120 / h: h 1 0.0012120, h 5 0.00024241,
  h 21 0.000057716, h 63 0.000019239; v0.2 prints 0.0012, 0.00024, 0.000058, 0.000019. v0.1's sin^2(pi c / (2 m_h))
  gave 0.011915 at h 1, 9.83 times as much; PF-8's and PT-1's (c / m_h)^2 gives 0.0048481, four times as much.
- SESOI_U2,h = (0.11 h / 252) / (1 + 0.36 h / 252): 0.00043589, 0.0021671, 0.0088997, 0.025229 (unchanged: 0.00044,
  0.0022, 0.0089, 0.025).
- The crossing: U1 above U2 at h 1 (0.0012120 against 0.00043589), below at h 2 (0.00060602 against 0.00087053);
  bisection gives h 1.668. So SESOI_U5,h is U2's at h 1 and U1's from h 2.
- The oracle sentence: 0.0012 lies below the one-ticker oracle's 80%-power R2 (about 0.006 shrunk to 0.025 full
  scale) and narrowly below the five-ticker pool's shrunk 0.0013 (the study's F.1 and I.1), and a fitted model needs
  more (its I.3 item 2). PS-1#4's "NOT MEASURABLE by construction" became "would be NOT MEASURABLE" at these
  illustrative values. PS-27's "0.00002 at h 63" holds (0.000019).

---

## 7. The editor's decisions, for the second look

- O-1 (PR-3.9): an A.6 outcome is skill only where it holds at the harness's lag and at lag 15; lag 30 is computed and
  reported, not decisive (PS-17 asked for three lags, PF-11 for two). D9: each decisive lag makes skill harder to show
  in every rule that reads A.6; lag 15 already closes the fork the study's round 1 rated a BLOCKER; lag 30 on a
  176-date held-out partition is a bandwidth of 0.17. PS-17's semantics kept: the outcome is defined across both lags
  and a flip is a change of it.
- O-2 (PR-7.4): blow-up cells enter the main effect on theta+, which makes the blow-up 0, and are not dropped; their A.6
  outcomes and fold-r2 ranks are reported (PF-13b and PT-12 kept them out of the mean). D5: dropping a cell for its
  result makes the cell set depend on the outcome, while theta+ already bounds every contrast. The anomaly cells,
  named before any run, stay out.
- O-3 (PR-1.3, U3 metric): every forecast floored at 1% of its fold's per-ticker train-mean proxy (PS-12), not at the
  smallest positive training RV_h (PF-12). D9: the smallest daily square can sit orders of magnitude below the typical
  variance, so a linear readout's near-zero forecasts would meet an unbounded QLIKE, biasing U3 toward unfit.
- O-4 (PR-1.3, U2 threshold): D8's definition (the members' held-out test partitions, read once) and PS-19's C3 rows
  after 2023-12-27 as the second route, declared in L5's file before any pooled result; the overlap facts stated.
  PF-11's C3 after 2021-12-29 not taken: C3's 2022 to 2023 rows lie inside D's 2017-2024 datasets, on which the
  carried rows were selected (the study's A.4). Absence's equivalence margin is m_U2 (PR-3.2), not PS-19's T1.2 mean
  at SESOI: one margin with Part 3 (not always the smaller: PS-19's mean fitted R2 at SESOI can be negative, where
  no absence could be shown).
- O-5 (PR-6.6): E1's share for U1 to U3 is one Delta (PS-14); PF-6c's known-outcome change (the plan's E1 row) is E1's
  share for U4, judged by L5's criteria, as PR-3.4 gives U4 the known-outcome benchmarks; PR-0.7 (4) lists it.
- O-6 (PR-3.2): where m_u is unmeasured, SESOI stands in for it, so the share is SUPPORTED or NOT MEASURABLE; PF-15b's
  "the first SUPPORTED branch cannot be met" left only NOT MEASURABLE. D9, and PS-7's own fallback for an m_u whose
  interval reaches 0.
- O-7 (PR-3.3): REFUTED's margin is e_u, the lower end of m_u's Monte Carlo 95% interval (for U3, m_U3), and its floor
  condition strictly below SESOI, as the plan's Part 1.2 asks (PT-16's alternative; D9: the boundary eases REFUTED).
  U2's absence floor and U5's keep "at or below": they are this file's rules, not Part 1.2's; E4's REFUTED keeps it
  too, though E4's presence row is the plan's Part 1.2's ("already below"), a difference only at equality.
- O-8 (PR-5.4): PS-21's fitted-kind bound "below m_u" made computable: m_u on the pooled design at h, the smallest over
  T1.2's configurations there (the strictest for a verdict that reads "unpredictable").
- O-9 (PR-5.5, PR-0.7 (9)): each standard predictor judged at its own floor and m_u (PS-22); the plan's "or its
  oracle's bound" (PF-7, PF-15b) reported, not used: it lies below every fitted model's floor and would license a null
  the predictor's own test cannot see (PS-8; D9). Listed as a departure.
- O-10 (PR-2.1): F_U3 is (z + 0.84) bootstrap standard errors at the Holm level PR-3.4 applies to the share (PS-5's
  2.49 at an unadjusted 0.05); under PS-13's family an unadjusted floor would ease REFUTED (D9). q, which carries
  delta_3 into Part 3's units, comes from the baselines alone.
- O-11 (PR-3.8): the plan's calibration block, "at least ... h for an h-day overlapping target", kept as written (D6)
  and annotated as a floor that PR-3.1's b (at least 2h) meets; PS-9 found a block of h captures about 0.73 of the
  long-run variance. Whether to bind the calibration to b is for the second look.
- O-12 (1.3): the U1 to U3 rows shortened to summaries, their metrics and thresholds moved in full to row definitions
  under the table, part of PR-1.3 and proposed like it: merged, the rows passed 512 characters (the dry run's were 783
  to 843; v0.1's 566 to 709 already failed markdownlint).
- O-13 (PR-6.5 (a)): PS-18's single-dataset margin exempts blow-up cells, which follow PF-26c's rule (they have no
  cv_r2 margin, and a flip there needs the blow-up removed).
- O-14 (consistency): PR-0.1(a)'s list completed (Parts 3 and 7, PR-4.5, PR-4.6); PR-0.7's (4) restated and (7) to (9)
  added, as PR-0.6 requires; PR-0.2 cites U2's null and PR-1.2e's rules; PR-1.2b's "its partition" defined; PR-3.1's
  paired change decided on the confirmation cells, as PS-24 decides PR-7.4; PR-4.6 given one Delta (PS-14); PR-8.1
  aligned with PF-4; Part 9 lists what the merged rules leave to L5; Part 10's log created at the push; the header
  names this record, and lane simulations are cited as "review round 1's simulation, PS-n".

---

## 8. Open items for the second look

- PT read the study's binary archive in memory (after checking its sha256) to test v0.1's LD tolerances; LD3's 1e-5
  and its stated margins (1.005e-6; 4.7e-5 to 9.2e-5) come from that reading, as do PR-1.2a's pool sizes (1,522 to 1,554
  windows: PT-3); PT also read `tmp/reeval/ld/split_scan_all.out` (the plan's Part 3.3 scan). The reading also
  settles LD4's `adj_close` leg on non-dividend rows (none exceeds 1.005e-6, under its 5e-6). Whether that is an LD
  result read before the push (PR-0.3), as the plan's own 1.0e-6 figure was a design-review reading, is open; PT-6
  is kept, and v0.2 does not disclose the reading in LD3 itself.
- The held-out partitions' end, 2021-12-29, follows the study's A.4 (the 2015-2022 datasets' window ends) and was
  not checked against the NPZs.
- PF-15's E4 rule (the lowest floor among T1.2's configurations decides) was kept as written (no lane contested it);
  where a configuration the study did not run has the lowest floor it eases E4's REFUTED.
- PS-10's sizes were simulated at 1,080 dates, v0.1's count; the eval dates are 1,265 to 1,295 (PT-3).
- The editor's `editor_fixes.json` is archived as `validation/prereg-r1/editor_fixes.json` (sha256 `7658212ede0692a9...`,
  equal to the scratch copy); its builders are scratch, not archived.
- O-1 to O-14 above.

---

**v0.2**: sha256 `53afc9c137a03bb91f923f8cb87fee9d1a15c5bc932806d4d59853a62e5ed6bf`, 774 lines.
