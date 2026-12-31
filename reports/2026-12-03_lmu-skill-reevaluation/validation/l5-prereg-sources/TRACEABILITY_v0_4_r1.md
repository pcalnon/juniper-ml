# Traceability: line L5's pre-registration v0.4, against every requirement it inherits and every source since v0.3

Lane L5RT2, session 15, review round 1's triage, 2026-12-29 (UTC). This file brings the traceability table to v0.4 in one file (review round 1 on v0.4, lane T's finding T-9). It is built by `2026-12-29_l5rt2_traceability.py` beside it from two tables, every row of each kept:

- the third revision's table, `tmp/reeval/l5/prereg_v0_3_rev/TRACEABILITY_v0_3_rev3.md` (sha256 `36d5f63a926fdf04d1d59b8d293c64566a8cf5ef39fa7cc6ed1a6ff1420070d7`), its sections A to S below as they stand there, with three cells corrected;
- lane L5F6's table for rev6, `tmp/reeval/l5/rev6_edit/TRACEABILITY_v0_3_rev6.md` (sha256 `675d2d62cd9eeb993badebe25c6b763f48c6da851c5a04f8ea949163fe79822c`), its 14 rows below as section T, numbered T01 to T14, with one cell corrected.

Section U is new: one row for each of the 18 sources after rev6 that no table had a row for, 12 of them the sources lane T's finding T-9 lists (rulings L5V-Q15 to L5V-Q19, the settlement of NPV4Q19-1 and the settlements of NPV4-2 to NPV4-7) and six more that L5-12.5 of v0.4 names (L5Q15C-1, NPR7-1, NPR8F-1, L5VC6-N1, the drafted L5V-Q14 and the values' entry). "Where v0.4 carries it" was read from the frozen v0.4 (`tmp/reeval-l5-prereg-r1/l5_prereg_v0_4_frozen.md`, sha256 `15d988e5...`) and its VALUES_SPEC (sha256 `c304b885...`) by a search for each source's id.

Corrected cells (each says so in the cell):

- A17, the draft-rule cell: v0.4 prints the values where the cell read "placeholders for the values lane".
- N20, the status cell: the new point NPR3-1 was settled from the documents in v0.3's fourth change; the cell read OPEN.
- The second row numbered D12 (section D's last row) is renumbered D21, and its status, which predated the count V0, is brought in line with row D16.
- T06 (rev6's row 6), the status cell: the builders' code was written before the values lane's run of record; the cell read "code not yet written". This one is lane L5RT2's own finding, beyond the three of T-9.

Status words: COVERED (v0.4 carries it), NOT APPLICABLE (no text), OPEN. Rule labels in sections A to T are those their tables gave; lane T found no rule label of the third revision's table missing from v0.4's 107 rules (its findings, "WHAT WAS RE-DERIVED AND MATCHED"). Review round 1's own findings and what each changed are in the round's record, not in this table.

## A. The plan's Part 10, every clause

| # | Requirement | Source | Draft rule | Status |
| --- | --- | --- | --- | --- |
| A01 | Question: where the answer is known, does the model reach it; the smallest effect it detects through the study's protocol | plan Part 10, "Question" | Parts 3 to 7 | COVERED |
| A02 | A pre-registration at `reports/2026-12-03_lmu-skill-reevaluation/l5/preregistration.md` before any run, fixing what the plan leaves to it | plan Part 10, "Pre-registration" | L5-0.1, L5-0.3 | COVERED |
| A03 | Per benchmark: the dataset and its generator | plan Part 10 | L5-3.1, L5-4.1, L5-5.1, L5-5.6, L5-6.1, L5-6.6, L5-7.1 to L5-7.5, L5-7.9 | COVERED |
| A04 | Per benchmark: configurations fixed in advance or chosen on a named validation split, never on test data | plan Part 10 | L5-1.14, L5-3.2, L5-4.2, L5-6.1 (c), L5-7.1 to L5-7.5 | COVERED (rulings L5D-Q2, L5D-Q4, L5D-Q18, L5D-Q20: L5-4.2 (d), (e), L5-4.7 G, L5-6.4 (b), L5-7.9 (b)) |
| A05 | Per benchmark: the metric | plan Part 10 | L5-3.4, L5-4.6, L5-5.3, L5-5.7, L5-6.1 (d), L5-6.6, L5-7.x | COVERED |
| A06 | Per benchmark: expected outcome, tolerance and source | plan Part 10 | L5-3.3, L5-3.4, L5-4.9, L5-5.2, L5-5.3, L5-5.7, L5-6.2, L5-6.6, L5-7.1 to L5-7.5, L5-2.7 | COVERED (ruling L5D-Q16: L5-3.4, L5-5.7, L5-6.2) |
| A07 | Per benchmark: the test, its alpha, its Newey-West lag rule (several lags with the verdict at the most conservative, or a stationary block bootstrap; U2's routes by PR-1.3, PR-0.7 (20)) | plan Part 10 | L5-1.5, L5-1.6 | COVERED (ruling L5D-Q15: L5-1.5 (e), L5-7.3, L5-7.5) |
| A08 | Multiplicity control across the primary comparisons (Holm) | plan Part 10 | Part 8 | COVERED (ruling L5D-Q22: L5-8.2; U2's and U3's look-backs: open point P12, fix P12; the pooled design's family size follows ruling L5P-Q2) |
| A09 | Overlapping development datasets analyzed jointly, never tallied as k of 12 (the study's A.4) | plan Part 10 | L5-1.15, L5-8.1 | COVERED |
| A10 | An equivalence margin for every parity claim | plan Part 10 | L5-1.13 | COVERED (rulings L5D-Q11, L5D-Q12 (B), L5D-Q13: L5-1.13) |
| A11 | Each comparison's minimum detectable difference | plan Part 10 | L5-1.12 | COVERED |
| A12 | A negative control through the full pipeline (block bootstrap of the target within folds, never a permutation), pass rate at most the test's size | plan Part 10 | L5-1.9, L5-4.5, L5-5.2 (iii), L5-6.2 | COVERED |
| A13 | The Newey-West machinery calibrated separately on a centered, block-bootstrapped loss differential, block length at least its dependence length, rejection within Monte Carlo error of nominal | plan Part 10; P1F PR-3.8 | L5-1.7 | COVERED |
| A14 | Monte Carlo repetitions, seeds and a stopping rule (nothing added after a result is read except a logged deviation) | plan Part 10 | L5-1.10 | COVERED |
| A15 | The duplication rule for Monte Carlo and trained-network numbers | plan Parts 10 and 4.4 | L5-1.11 | COVERED |
| A16 | The decision rule mapping L5's outcomes to the two verdicts of E2, E3, E4, E6 and E7, including what is inconclusive | plan Part 10 | Part 9 | COVERED: rulings L5P-Q7 A of 2026-12-19T12:45:03Z, L5P-Q10 A of 2026-12-19T12:45:03Z, L5P-Q15 A of 2026-12-19T12:45:03Z, L5P-Q16 C of 2026-12-19T13:32:05Z (open points P2, P24, P22 (d); T2.1's seed cap; P22 (b), (c) by fixes P22-a, P22-b; the other parameters ruled: L5D-Q11 to L5D-Q14) |
| A17 | Records the SESOI values per use case and horizon | plan Part 10 | L5-2.1, L5-2.2 (the values printed in v0.4 from the values lane's run of record, L5-11.1; corrected in review round 1, the cell read "placeholders for the values lane") | COVERED |
| A18 | A commitment to report every run, with a deviation log | plan Part 10 | L5-0.4, L5-11.1, L5-11.2 | COVERED |
| A19 | Its own review round (Part 4.5) | plan Part 10 | L5-0.3 (a), L5-0.7; `REVIEW_LENSES.txt` | COVERED |
| A20 | Pushed as a signed commit before the first run; sha256 in the L5 note and a constant the scripts check; outputs record it; refusal on mismatch | plan Part 10 | L5-0.3 (b) to (e) | COVERED |
| A21 | T1.1: fitted linear readout against the analytic decoder, N6's setup and C4's calibration, under the model's drive, at G1-open (d, theta), within a pre-registered factor | plan T1.1 row | L5-3.1 to L5-3.6 | COVERED (rulings L5D-Q1, L5D-Q16) |
| A22 | T1.2: levels 0 to at least 0.2, extended until power > 0.9 or floor above top level | plan T1.2 row | L5-4.3 | COVERED |
| A23 | T1.2: R2 scaled per ticker, pooled value reported | plan T1.2 row | L5-4.3, L5-4.11 | COVERED |
| A24 | T1.2: noise the real returns plus a block-bootstrap null arm for the size | plan T1.2 row | L5-4.5 | COVERED |
| A25 | T1.2: structures i.i.d., in span (over columns LD has not found defective), non-linear, each with its autocorrelation | plan T1.2 row | L5-4.4 (a) to (c) | COVERED |
| A26 | T1.2: an O3 arm and raw against scale-free inputs | plan T1.2 row | L5-4.4 (d), (e); L5-4.7 E, F | COVERED |
| A27 | T1.2: configurations (carried rows, `returns_min` at linear ridge 1,000, the volatility control's readout) | plan T1.2 row | L5-4.2 | COVERED: rulings L5P-Q12 A of 2026-12-19T13:32:05Z, L5P-Q14 A of 2026-12-19T12:58:21Z (open points P28, P20: an added configuration's blocks and factorial cells; its values: open point P13, fixes P13, P13-b; ruling L5D-Q2) |
| A28 | T1.2: 200 repetitions per level; a probit in sqrt(R2) for the 50% and 80% points with a bootstrap interval | plan T1.2 row | L5-1.10 (a), L5-4.8 | COVERED (ruling L5D-Q14) |
| A29 | T1.2: the budget recomputed before the first run | plan T1.2 row; Part 4.8 | L5-10.5; `BUDGET.md` | COVERED (ruling L5D-Q21: 763 CPU hours plus each unmeasured item's probe projection) |
| A30 | T1.2: known outcomes (fitted power at most the shrunk oracle's; null rate at most nominal + 3 MC SE; the oracle arm reproduces `s04_power.json` on its seed) | plan T1.2 row; P1F PR-3.8 | L5-4.9 | COVERED |
| A31 | T1.2: measured R2 at 50% and 80% per configuration, universe size and structure, and the shrunk oracle's (E6's ratio) | plan T1.2 row | L5-4.8, L5-4.10, L5-4.11 | COVERED |
| A32 | T1.3: GARCH(1,1)-t, QMLE per ticker plus a grid, 200+ series per setting, cells enumerated with expected outcomes, ratio of means with a paired series bootstrap, never a mean of ratios; negative control | plan T1.3 row | L5-5.1 to L5-5.5 | COVERED |
| A33 | T1.4: June's evaluation on the pinned model, bench copy, isolated juniper-data, matching by `n_windows` and `theta`, `lmu_var_d32` on N3's reference memory or dropped, tolerance stated before the run | plan T1.4 row | L5-5.6 to L5-5.9 | COVERED (ruling L5D-Q16: L5-5.7) |
| A34 | T2.1: the forward task, K1's two configurations, the model at d 40 on N3's reference memory under both alignments, configurations on a validation split, at least three seeds, same targets, NRMSE; reproduction tolerances; TOST seed count | plan T2.1 row | L5-6.1 to L5-6.3, L5-6.7 | COVERED: ruling L5P-Q16 C of 2026-12-19T13:32:05Z (T2.1's seed cap against PR-3.8: L5-6.1 (e)); otherwise COVERED (rulings L5D-Q12 (B), L5D-Q16, L5D-Q21; departures L5-0.6 (4) and (5); open points P3 and P23: fixes P03-a, P03-b, P23-a, P23-b) |
| A35 | T2.2: run only as ruled (Q2), known outcomes 92.65%, 98.49%, 97.15% | plan T2.2 row; Part 13 Q2 | L5-6.6 | COVERED (ruling L5D-Q12 (B): 1 percentage point) |
| A36 | T3.1: four standard predictors against the train mean, on the study's datasets and the pooled design, each floor stated, rolling window (E7's share), Cochran's Q (E7's presence); nested-model test with L2 | plan T3.1 row | L5-7.1, L5-9.5 | COVERED: rulings L5P-Q4 A of 2026-12-14T01:42:21Z, L5P-Q7 A of 2026-12-19T12:45:03Z (open points P17 and P2: L5-7.1 (iii), L5-9.5 (a)); otherwise COVERED (ruling L5D-Q11) |
| A37 | T3.2: the volatility 2 x 2 (HAR full and lagged, LMU previous and current at d 4, 8, 16), GARCH and the per-ticker mean, Patton-robust losses, O3's difference of differences | plan T3.2 row | L5-7.2 | COVERED |
| A38 | T3.3: per-ticker autocorrelation and cross-sectional reversal, power, units and SE in own metric | plan T3.3 row | L5-7.3 | COVERED (ruling L5D-Q15) |
| A39 | T3.4: arms (i) to (iv), hyperparameters inside training folds, each arm's floor, arm-by-arm reading | plan T3.4 row | L5-7.4 | COVERED |
| A40 | T3.5: cross-sectionally demeaned targets, the grid's horizons, overlap-aware tests, each against T1.2's floor at its own size; hit rate with its own test | plan T3.5 row | L5-7.5 | COVERED (rulings L5D-Q4, L5D-Q15) |
| A41 | The pooled design: 20 tickers, idiosyncratic and common arms, SESOI of its own kind, per-ticker benchmark beside, scale-free inputs, per-date `dm_t`, T1.2 arms on as-run and ruled columns, phases | plan Part 10, pooled design | L5-7.9, L5-4.4 (f), (g) | COVERED: rulings L5P-Q2 A of 2026-12-14T01:42:21Z, L5P-Q13 A of 2026-12-19T12:58:21Z (open points P7 and P30: L5-7.9 (a), (d)); its arms at h > 1: open point P6, fixes P06-a to P06-c; otherwise COVERED (rulings L5D-Q18, L5D-Q19) |
| A42 | Method: real calendar; in process; pins; rehomed extraction; harness blocks and model API; synthetic NPZ contract; duplication; capped threads | plan Part 10, "Method" | L5-1.1 to L5-1.3, L5-1.11 | COVERED |
| A43 | Method: heavy runs announced to the adjacent session | plan Part 10, "Method"; Part 12 | L5-0.6 (1) | NOT APPLICABLE (the arc closed: juniper-ml#2942, #2950; a numbered departure) |
| A44 | Deliverable: the pre-registration, the L5 note with Part 11's factorial, scripts, outputs | plan Part 10, "Deliverable" | L5-11.3 | COVERED |
| A45 | Result review: HIGH, three lanes (re-derive, duplicate, attack the inference) | plan Part 10 | L5-11.4 | COVERED |

## B. The Phase-1 file's Part 9 (every item, the v1.1 and v1.2 additions included)

| # | Requirement | Source | Draft rule | Status |
| --- | --- | --- | --- | --- |
| B01 | SESOI_u,h values from the ratified parameters | P1F Part 9; PR-2.1 | L5-2.1, L5-2.2 | COVERED (values lane) |
| B02 | PES_h,k values from L1's catalog | P1F Part 9; PR-2.2 | L5-2.1, L5-2.3 | COVERED (values lane) |
| B03 | Each comparison's test within U2's null and routes, and its lag set within PR-1.2e after L2's D4 | P1F Part 9 | L5-1.5 | COVERED (ruling L5D-Q15) |
| B04 | U1's declared look-back | P1F Part 9; PR-1.3 | L5-7.8 | COVERED (ruling L5D-Q3: both look-backs) |
| B05 | The pooled design's replication route | P1F Part 9; PR-1.3 | L5-7.9 (d) | COVERED (ruling L5D-Q19: route (ii)) |
| B06 | T1.2's and T1.3's Monte Carlo design (levels with every SESOI and positive PES, repetitions, seeds, stopping rule, budget) | P1F Part 9 | L5-4.3 to L5-4.8, L5-5.1 to L5-5.5, L5-1.10, L5-10.5 | COVERED: rulings L5P-Q1 A of 2026-12-14T01:42:21Z, L5P-Q10 A of 2026-12-19T12:45:03Z, L5P-Q17 A of 2026-12-19T13:32:05Z, L5P-Q19 A of 2026-12-19T13:32:05Z (open points P5, P24, P11; the runs BUDGET.md omits); otherwise COVERED (ruling L5D-Q21) |
| B07 | T1.2 extended to every configuration whose share is judged and to E5's predictors | P1F Part 9; PR-3.2; PR-5.5 | L5-4.2 (d), L5-7.7 | COVERED: ruling L5P-Q12 A of 2026-12-19T13:32:05Z (open point P28: a re-selected configuration's blocks); E5's predictors' cells: open point P6, fixes P06-a to P06-c; ruling L5D-Q18 |
| B08 | Any signal structure other than in-span a cause is judged on | P1F Part 9; PR-3.2 | L5-12.1 (none named) | COVERED |
| B09 | The margins of E2, E3 and E7 | P1F Part 9; PR-3.8 | L5-6.3, L5-6.5, L5-9.3, L5-9.5 | COVERED (rulings L5D-Q11, L5D-Q12 (B), L5D-Q13) |
| B10 | E7's alpha and drift size | P1F Part 9; PR-3.8 | L5-9.5 | COVERED (ruling L5D-Q11: alpha 0.05, drift 0.3 standardized) |
| B11 | Known outcomes and tolerances of tiers 1 and 2 | P1F Part 9 | Parts 3, 5, 6 | COVERED (ruling L5D-Q16) |
| B12 | Multiplicity (Holm) across the primary comparisons | P1F Part 9 | Part 8 | COVERED (ruling L5D-Q22; open point P12, fix P12; the pooled design's family size follows ruling L5P-Q2) |
| B13 | The negative controls | P1F Part 9 | L5-1.9 | COVERED |
| B14 | Decision rules for E2, E3, E4, E6 and E7 within Parts 2 and 3 | P1F Part 9 | Part 9 | COVERED: rulings L5P-Q7 A of 2026-12-19T12:45:03Z, L5P-Q10 A of 2026-12-19T12:45:03Z, L5P-Q15 A of 2026-12-19T12:45:03Z, L5P-Q16 C of 2026-12-19T13:32:05Z (as A16) |
| B15 | (v1.1) NF_h's estimator and values per ticker before any U3 result | P1F Part 9; PR-2.1 | L5-2.4 | COVERED (L5-2.4 (b): L5D-Q10 not asked, lane L5Q's L5Q-8; NF_h's details: open point P8, fixes P08-a, P08-b) |
| B16 | (v1.1) The J6 arm, post hoc, beside E1's share, not counted | P1F Part 9; PR-0.7 (19) | L5-9.9 | COVERED |
| B17 | (v1.1) E1's and E3's shares under both readings of P4, the ledger's primary | P1F Part 9 | L5-9.8 | COVERED |
| B18 | (v1.2) C3-16: an own-ticker median of a cross-sectionally demeaned R2, as mapped or times the idiosyncratic share | P1F Part 9 | L5-2.6 | COVERED (ruling L5D-Q9: the multiplied value, own-ticker and market-wide; the share's estimator: open point P4, fix P04; its dates follow ruling L5P-Q2) |
| B19 | (v1.2) T1.1's read at each delay's sample center | P1F Part 9 | L5-3.3 | COVERED |

## C. The L2 note's D4.8, items 1 to 14

| # | Requirement | Source | Draft rule | Status |
| --- | --- | --- | --- | --- |
| C01 | Each Holm family's membership, U1's look-back, the pooled route | L2 D4.8 item 1 | Part 8, L5-7.8, L5-7.9 (d) | COVERED (rulings L5D-Q22, L5D-Q3, L5D-Q19) |
| C02 | PR-3.8's calibration on L5's own configurations and the fallback ("as U1's is" read after P1) | L2 D4.8 item 2 | L5-1.7, L5-1.8 | COVERED (ruling L5D-Q5) |
| C03 | T1.2 under the ruled test; its Monte Carlo design | L2 D4.8 item 3 | L5-4.6, L5-4.3 to L5-4.8 | COVERED |
| C04 | U3 on the corrected scale; NF_h's per-ticker estimates and intervals before any U3 result | L2 D4.8 item 4 | L5-1.5 (c), L5-2.4 | COVERED (L5-2.4 (b): L5D-Q10 not asked, L5Q-8; open point P8, fixes P08-a, P08-b) |
| C05 | E7: predictor, alpha, drift, Q's reference distribution by simulation | L2 D4.8 item 5 | L5-9.5 | COVERED: rulings L5P-Q7 A of 2026-12-19T12:45:03Z, L5P-Q15 A of 2026-12-19T12:45:03Z (open points P2 and P22 (d)); Q's reference distribution and drift: fixes P22-a, P22-b; ruling L5D-Q11 |
| C06 | E6's interval method with its coverage check | L2 D4.8 item 6 | L5-4.8 | COVERED (ruling L5D-Q14) |
| C07 | T3.3's and T3.5's statistics with their calibration | L2 D4.8 item 7 | L5-7.3, L5-7.5 | COVERED (ruling L5D-Q15) |
| C08 | The model confidence set's sets (h 1 and 2 only) | L2 D4.8 item 8; D4-R4 | L5-1.5 (g) | COVERED |
| C09 | U2's reading (P2) and the method-level test's measured size | L2 D4.8 item 9 | L5-1.5 (a) | COVERED (ruling L5D-Q7) |
| C10 | U1's statistic (P1): "evaluated" and the measured size | L2 D4.8 item 10 | L5-1.5 (b) | COVERED: rulings L5P-Q6 A of 2026-12-14T14:06:49Z, L5P-Q18 A of 2026-12-14T14:06:49Z (open point P1 (b), (c); the measured size gross or net); P1 (a), (d): fix P01-a; rulings L5D-Q6 (B), L5D-Q7 |
| C11 | In-fold blocks for R1 and U1 | L2 D4.8 item 11 | L5-1.4 | COVERED |
| C12 | SESOI values among T1.2's levels; T1.3's Monte Carlo design and stopping rule | L2 D4.8 item 12 | L5-2.5 (a), L5-4.3, L5-5.1, L5-1.10 (c) | COVERED |
| C13 | The negative control against the ruled route's measured residual size | L2 D4.8 item 13 | L5-1.9 | COVERED |
| C14 | PR-3.1's bootstrap needs a later ruling | L2 D4.8 item 14 | L5-1.16 | COVERED (ruling L5D-Q8) |

## D. The open points of section 6 of the five records

| # | Requirement | Source | Draft rule | Status |
| --- | --- | --- | --- | --- |
| D01 | "Evaluated" (P1): an interval or a test | R1.1 to R1.4 s.6 | L5-12.3 (a), L5-1.5 (b) | COVERED: ruling L5P-Q6 A of 2026-12-14T14:06:49Z (open point P1 (b), (c)); ruling L5D-Q6 (B): a test; P1 (a), (d): fix P01-a |
| D02 | "Measured size": line L2's synthetic figure or L5's own (V11-1) | R1.1 to R1.4 s.6 | L5-12.3 (b) | COVERED (ruling L5D-Q7) |
| D03 | PR-3.1's bootstrap oversized at the forecast level too | R1.1 to R1.4 s.6 | L5-1.16 | COVERED (ruling L5D-Q8) |
| D04 | The plan's N01 (stale status sentence) | R1.1 s.6 | L5-12.3 (d) | NOT APPLICABLE (neither the plan's v0.10 nor its v0.11 carries it; checked 2026-12-13) |
| D05 | V12-1: disclosure of round 3's counts with v1.2's landing | R1.2 s.6 | L5-12.3 (e) | NOT APPLICABLE (a landing disclosure; no state moved) |
| D06 | p3-d's and p3-h's own answers for the counts beside the stopping rule | R1.2 to R1.4 s.6 | L5-12.3 (f) | NOT APPLICABLE (line L1's per-round accounting; L5 carries prisma.json's limit, L5-9.7) |
| D07 | C3-16 (carried) | R1.2 to R1.4 s.6 | L5-2.6 | COVERED (ruling L5D-Q9; open point P4, fix P04) |
| D08 | T1.1's sample-center read (carried) | R1.2 to R1.4 s.6 | L5-3.3 | COVERED |
| D09 | Who reports the coverage limit | R1.3, R1.4 s.6 | L5-9.7, L5-12.3 (i) | COVERED |
| D10 | Line L1's catalog re-edit (lane E8) | R1.4 s.6 | L5-2.1 (catalog as re-edited and confirmed) | NOT APPLICABLE (done: juniper-ml#2949, confirmed 2026-12-12T04:26:35Z) |
| D11 | Left to the re-edit: prisma label, `part5_moves` docstring, six stale L1-note statements | R1.4 s.6 | L5-12.3 (j) | NOT APPLICABLE (line L1's and v1.5's landing; moves no count) |
| D12 | The catalog re-edit, and what v1.4's section 6 left to it | R1.5 s.6 | L5-12.3 (j), (l) | NOT APPLICABLE (done: juniper-ml#2949, confirmed at 2026-12-12T04:26:35Z; nothing for L5) |
| D13 | Line L5's pre-registration: its questions ruled before any value; then the values lane and the review round | R1.5 s.6 | L5-0.3 (a), L5-0.7, L5-12.3 (l) | COVERED (the rulings of 2026-12-13; the open points of v0.2: L5-12.5; the record's order superseded by L5-0.7's: v0.4 prints the values, the review round reads v0.4) |
| D14 | The carry items of Part 9: C3-16 in own-ticker and market-wide medians; T1.1's read at each delay's sample center | R1.5 s.6 | L5-2.6, L5-3.3, L5-12.3 (g), (h) | COVERED (ruling L5D-Q9) |
| D15 | The coverage limit's reporter | R1.5 s.6 | L5-9.7, L5-12.3 (i) | COVERED |
| D16 | A chosen subset of non-US developed-market large-capitalization stocks | R1.5 s.6 | L5-12.3 (k) | COVERED (MOOT: V0 = 0, fix P19; lane L5U's V0.json) |
| D17 | The items open in v1.1's and v1.2's records | R1.5 s.6 | L5-12.3 (a), (b), (c), (f) | COVERED (rulings L5D-Q6 (B), L5D-Q7, L5D-Q8; (f) as D06) |
| D18 | The drafter's ambiguities the review did not take up; PR-2.3's "(kind k cross-sectional)" | R1.5 s.6 | L5-2.1, L5-12.4, L5-12.3 (l) | COVERED (readings the catalog as confirmed applies, or limit L9) |
| D19 | The limits L1 to L9 | R1.5 s.6 | L5-12.4 | COVERED |
| D20 | Three stale statements of older events | R1.5 s.6 | L5-12.3 (l), L5-0.6 (1) | NOT APPLICABLE (none bears on an L5 rule; the third met by L5-0.6 (1)) |
| D21 | A chosen subset of non-US developed-market large caps (class 1 or 2) | R1.4 s.6 | L5-12.3 (k) | COVERED (MOOT: the count check found V0 = 0, fix P19, lane L5U's V0.json, as row D16; corrected in review round 1, the row was a second D12 and its status read "a count check by the values lane before any PES value; a ruling only if any entry depends on it") |

## E. The limits L1 to L9 of RULINGS_NEEDED.txt

| # | Requirement | Source | Draft rule | Status |
| --- | --- | --- | --- | --- |
| E01 | L1, the January barometer's p0 (no count moves) | RN L1 | L5-12.4, L5-2.3 | COVERED (carried beside PES) |
| E02 | L2, Becker and Leschinski's p0 | RN L2 | L5-12.4 | COVERED |
| E03 | L3, Kharitonov and Algazinov | RN L3 | L5-12.4 | COVERED |
| E04 | L4, one graph model's relations | RN L4 | L5-12.4 | COVERED |
| E05 | L5, two universes read as chosen subsets | RN L5 | L5-12.4 | COVERED |
| E06 | L6, R1 undecidable (liu2026etf, oaw7133227832) | RN L6 | L5-12.4 | COVERED |
| E07 | L7, grades R2 left on other grounds | RN L7 | L5-12.4 | COVERED |
| E08 | L8, the re-edit's order (line L1's scripts) | RN L8 | L5-12.4 | NOT APPLICABLE (L5 runs no line-L1 script and edits no catalog; carried as that prohibition) |
| E09 | L9, R1's reach to portfolios neither an index nor a fund | RN L9 | L5-12.4 | COVERED |

## F. The gate conditions of the plan's Part 4.2 that touch L5

| # | Requirement | Source | Draft rule | Status |
| --- | --- | --- | --- | --- |
| F01 | G1: N1, N2 and N5 pass | plan Part 4.2 | L5-10.1 (a), L5-0.6 (2) | COVERED (ruling L5D-Q1: departure L5-0.6 (2)) |
| F02 | G1: N3 and N4 grade every (d, theta) | plan Part 4.2 | L5-10.1 (b) | COVERED |
| F03 | G1: runs read for E2 to E7 on ADEQUATE cells or N3's reference memory; the stated exemptions | plan Part 4.2 | L5-10.1 (c), L5-4.2, L5-3.2 | COVERED |
| F04 | G1: T2.1's d 40 and T2.2's d 468 on N3's reference memory | plan Part 4.2 | L5-6.1 (c), L5-6.6 | COVERED |
| F05 | G1: L5's pre-registration reviewed and pushed | plan Part 4.2 | L5-0.3 | COVERED |
| F06 | G2: the parts of L4's C3 and C5 that use the study's data on LD-ruled datasets and columns | plan Part 4.2 | L5-6.4 (b), L5-10.2 | COVERED (ruling L5D-Q20) |
| F07 | G2: T1.2's arms read for E3 or as corrected floors on LD's ruled columns; as-run arms read for nothing else | plan Part 4.2 | L5-4.4 (f), L5-4.7 C, D | COVERED |
| F08 | G2: tier 3 and the pooled design on LD-ruled datasets and columns | plan Part 4.2 | L5-7.9 (a), L5-10.2 | COVERED |
| F09 | Tiers 2 and 3 after L4's C1 to C4 | plan Part 4.2 | L5-10.2 | COVERED |
| F10 | L2's test rulings before L5's pre-registration is frozen; the test, alpha and lag rule of every tier fixed before tier 1 | plan Part 4.2 | L5-1.5, L5-10.2 | COVERED (ruling L5D-Q15) |
| F11 | T1.2's floor measured under the test tiers 2 and 3 use | plan Part 4.2 | L5-4.6 | COVERED |
| F12 | C5 (i) and T2.1 one set, made once under L5's pre-registration | plan Part 4.2 | L5-0.1, L5-6.4 (a) | COVERED |
| F13 | Phases: tier 1 in Phase 2 (G1; G2 for T1.2's study data); tiers 2, 3 and the pooled design in Phase 3 | plan Part 4.2 | L5-10.4, L5-6.8 | COVERED |
| F14 | Q7's Phase B before Phase 2's L5 baselines | plan Part 4.2; Part 4.4 | L5-1.1 (c) | COVERED (the environment exists: COMMON_RULES_S3.md) |
| F15 | LD's PR-4.6 re-selection, owed (the log's LD-landing row; session 8's handoff item 3) | P1F log; PR-4.6 | L5-4.2 (e), L5-10.2 | COVERED (ruling L5D-Q2) |

## G. New in v0.2 (the rulings' consequences and the points they leave)

| # | Requirement | Source | Draft rule | Status |
| --- | --- | --- | --- | --- |
| G01 | U1's sign-change rate p_h at h > 1: the sign of which forecast | L5Q-22; L5D-Q23 | L5-2.2 (a) | COVERED (ruling L5D-Q23: the block's summed signal) |
| G02 | Departure (3): the training configurations timed after the push, not before Phase 2 is scheduled | plan Part 4.8; L5Q-21 | L5-0.6 (3), L5-6.7, L5-10.4 (1) | COVERED (kept by ruling L5D-Q21) |
| G03 | Departure (4): K1 trained in float64 throughout | L5D-Q12 (B); plan T2.1 row | L5-0.6 (4), L5-6.1 (b) | COVERED (listed; whether it departs: open point P3, WORDING, fixes P03-a, P03-b) |
| G04 | Q10's statement: the values lane computes NF_h and q before the push | L5Q-8 | L5-2.4 (b) | COVERED |
| G05 | The SE-ratio test's direction, bootstrap parameters and statistic | L5D-Q6 (B) | L5-1.5 (b), L5-8.7 | COVERED: ruling L5P-Q6 A of 2026-12-14T14:06:49Z (open point P1; its direction, unit and calibration: fix P01-a) |
| G06 | E7's aggregation across datasets for REFUTED and NOT MEASURABLE | L5D-Q11; L5Q-9 | L5-9.5 | COVERED: ruling L5P-Q7 A of 2026-12-19T12:45:03Z (open point P2) |
| G07 | The idiosyncratic share's estimator (C3-16's multiplier) | L5D-Q9; PR-2.3 | L5-2.6; VALUES_SPEC V7 | COVERED (open point P4, fix P04: L5-2.6; VALUES_SPEC_v0_3.txt V7) |
| G08 | Which 200 draws p_h averages over | L5D-Q23; L5-1.10 (b) | L5-2.2 (a); VALUES_SPEC V3 | COVERED: ruling L5P-Q1 A of 2026-12-14T01:42:21Z (open point P5) |
| G09 | The pooled design's arms at h > 1; E5's predictors' T1.2 cells and horizons | L5D-Q4; PR-5.5 | L5-4.7 G, P; L5-7.1 | COVERED (open point P6, fixes P06-a, P06-b, P06-c: L5-4.7 G and P, L5-7.7) |
| G10 | The pooled design's look-back | plan's pooled-design paragraph | L5-7.9 (a) | COVERED: ruling L5P-Q2 A of 2026-12-14T01:42:21Z (open point P7) |
| G11 | NF_h's fit unit, interval and table reading; a per-ticker NF_h in a pooled q | PR-2.1; L2 D4-R3 | L5-2.4; VALUES_SPEC V10, V11 | COVERED (open point P8, fixes P08-a, P08-b: L5-2.4 (a), (b)) |
| G12 | PES's median for an even count | PR-2.2 | L5-2.3; VALUES_SPEC V8 | COVERED (open point P9, fix P09: L5-2.3) |
| G13 | L5-2.1's 'no margin' against m_U3 = 0.02 q in Part 2's table | L5-2.1 | L5-2.1, L5-2.4 (b) | COVERED (open point P10, WORDING, fix P10: L5-2.1) |
| G14 | m_h's unit at h > 1: per scored block or per eval row | PR-2.1 | L5-2.2 (a); VALUES_SPEC V2 | COVERED: ruling L5P-Q3 A of 2026-12-14T01:42:21Z (open point P14) |
| G15 | Whether a mean cross-sectional R2 belongs to C3-16's set | PR-2.3; v1.5 Part 9 | L5-2.6; VALUES_SPEC V9 | COVERED (open point P15, MOOT, fix P15: L5-2.6) |
| G16 | U2's and U3's Holm families at both look-backs | L5D-Q22; L5D-Q3 | L5-8.2, L5-1.5 (c) | COVERED (open point P12, fix P12: L5-8.2) |
| G17 | The values of a configuration PR-4.6's re-selection adds | L5D-Q2; PR-2.1 | L5-4.2 (e), L5-10.3 | COVERED (open point P13, STATEMENT, fixes P13, P13-b: L5-4.2 (e)) |
| G18 | The cap's starting figure against Q9's widened levels; L5Q-19's proposed sentence | L5D-Q21; L5Q-7; L5Q-19 | L5-10.5 | COVERED: rulings L5P-Q17 A of 2026-12-19T13:32:05Z, L5P-Q19 A of 2026-12-19T13:32:05Z (open point P11: the figure by fix P11; past the cap: L5P-Q17; the runs BUDGET.md omits: L5P-Q19) |
| G19 | The values lane's exact list: rules, inputs, formulas, output, duplication | brief item 5; L5-2.1 | VALUES_SPEC.txt | COVERED: rulings L5P-Q1 A of 2026-12-14T01:42:21Z, L5P-Q2 A of 2026-12-14T01:42:21Z, L5P-Q3 A of 2026-12-14T01:42:21Z, L5P-Q4 A of 2026-12-14T01:42:21Z, L5P-Q12 A of 2026-12-19T13:32:05Z (the list corrected: tmp/reeval/l5/prereg_v0_3/VALUES_SPEC_v0_3.txt, its {RULING} marks; its other details settled: open points P4, P6, P8, P9, P10, P15, P19) |
| G20 | The header: version, values pending, documents of record, the rulings' record | brief item 4 | header | COVERED |
| G21 | Departure (5): T2.1's seed cap and the cut order of G, B, F and E, each when it binds | L5D-Q21; plan T1.2, T2.1, T3.5 rows; checker C-1 | L5-0.6 (5), L5-6.1 (e), L5-10.5 | COVERED (listed) |
| G22 | Adding a re-selected configuration to PR-7.2's factorial cells | L5D-Q2; PR-3.1, PR-3.2, PR-7.2; checker C-12 | L5-4.2 (e) | COVERED: ruling L5P-Q14 A of 2026-12-19T12:58:21Z (open point P20) |
| G23 | The probes that measure the cap's unmeasured items | L5D-Q21; checker C-13 | L5-10.4 (1), L5-10.5 | COVERED (open point P21, fixes P21-a, P21-b: L5-10.4 (1), L5-5.9) |
| G24 | E7's drift injection, simulation sizes, and whether h 1 decides its share | L5D-Q11; checker O-2 | L5-9.5 | COVERED: ruling L5P-Q15 A of 2026-12-19T12:45:03Z (open point P22 (d); (b), (c): fixes P22-a, P22-b) |
| G25 | e_E2's printed forms; T2.2's comparison against a published constant | L5D-Q12 (B); checker O-3 | L5-6.3, L5-6.6 | COVERED (open point P23, fixes P23-a, P23-b) |
| G26 | The coverage check's criterion and the intervals' level | L5D-Q14; checker O-4 | L5-4.8 | COVERED: ruling L5P-Q10 A of 2026-12-19T12:45:03Z (open point P24; its level and the floors' coverage: fix P24-a) |
| G27 | The lag set's critical values at lags 7 and 15; calibration per lag or per rule | L5D-Q15; checker O-5 | L5-1.5 (e) | COVERED: ruling L5P-Q11 A of 2026-12-14T14:06:49Z (open point P25; its calibration: fix P25-a) |
| G28 | The null arm at h > 1; whether it scores Clark-West and L_A | L5D-Q7; checker O-7, C-3 | L5-1.5 (a), L5-4.6 (g) | COVERED (open point P26, fixes P26-a, P26-b) |
| G29 | The fallback's 'b near 0.5'; the route order for T1.3 | L5D-Q5; checker O-6 | L5-1.8 | COVERED (open point P27, fixes P27-a, P27-b) |
| G30 | An added configuration's blocks, Holm counts, timing and CPU | L5D-Q2; checker O-8 | L5-4.2 (e), L5-10.3, L5-10.4 | COVERED: ruling L5P-Q12 A of 2026-12-19T13:32:05Z (open point P28; its families, CPU and the re-selection's place: fix P28-a) |
| G31 | K1 in float64 in the cap's arithmetic; T2.2's conditional projection | L5D-Q21; checker O-9 | L5-10.5 | COVERED (open point P29, fix P29) |
| G32 | Route (ii)'s replication mechanics | L5D-Q19; checker O-11 | L5-7.9 (d) | COVERED: ruling L5P-Q13 A of 2026-12-19T12:58:21Z (open point P30; both universes and no floor: fix P30-a; its look-back: L5P-Q2) |
| G33 | T3.5's demeaned target on D's pools at h > 1; U5's floor on volatility targets | L5D-Q4; checker O-12, C-7 | L5-7.5, L5-9.10 | COVERED (open point P31, fixes P31-a, P31-b) |

## H. Lane L5Q's draft fixes (`tmp/reeval/l5/questions_check/draft_fixes.json`; each applied once, in order: CHANGES.md)

| # | Rule | What it changes | Status |
| --- | --- | --- | --- |
| L5Q-21#1 | L5-0.6 | findings bearing on R1 to R4 go to the orchestrator, noted under departure (1) | APPLIED |
| L5Q-21#2 | L5-0.6 | departure (3) added: the training configurations timed after the push | APPLIED |
| L5Q-5#1 | L5-1.5 | Q7's candidate A text printed: L5's own size from T1.2's null arm | APPLIED |
| L5Q-5#2 | L5-1.5 | Q7's text for v1.0's U1 statistic ("as in (a)") | APPLIED |
| L5Q-12#1 | L5-1.5 | Q6's candidate A text printed (then replaced by the ruling, candidate B) | APPLIED |
| L5Q-25#1 | L5-1.3 | the LD note's Part 7 cited for the unaffected inputs | APPLIED |
| L5Q-22#1 | L5-2.2 | Q23's marker and candidate A's text for p_h | APPLIED |
| L5Q-7#1 | L5-2.3 | market-wide cells named in PES's record of C3-16 | APPLIED |
| L5Q-8#1 | L5-2.4 | Q10's marker removed; candidate A's text kept as the statement | APPLIED |
| L5Q-7#2 | L5-2.6 | C3-16 widened to market-wide cells (Feng et al.'s three; S4) | APPLIED |
| L5Q-7#3 | L5-2.6 | Q9's candidate A text widened to market-wide medians | APPLIED |
| L5Q-1#1 | L5-4.2 | PR-4.6's own role stated; an added configuration is the rule's execution | APPLIED |
| L5Q-7#4 | L5-4.3 | at most seven value levels per cell and structure | APPLIED |
| L5Q-5#3 | L5-4.6 | the null arm also scores v1.0's U1 statistic and the method-level test (L5-4.6 (g)) | APPLIED |
| L5Q-16#1 | L5-7.3 | T3.3's test on L5-1.5 (e)'s route | APPLIED |
| L5Q-16#2 | L5-7.5 | T3.5's hit-rate test on L5-1.5 (e)'s route | APPLIED |
| L5Q-18#1 | L5-7.9 | the Phase-1 file's Part 1.4, not a rule PR-1.4 | APPLIED |
| L5Q-25#2 | L5-7.9 | the LD note's Part 7 cited for the pooled configurations | APPLIED |
| L5Q-24#1 | L5-8.4 | E5's refuting family counted thirteen | APPLIED |
| L5Q-12#2 | L5-9.3 | Q13's candidate A text printed | APPLIED |
| L5Q-12#3 | L5-9.5 | Q11's candidate A text printed | APPLIED |
| L5Q-19#1 | L5-10.5 | the cap's figure: 763 CPU hours plus each unmeasured item's probe projection | APPLIED |
| L5Q-19#2 | L5-10.5 | past the cap after G, B, F and E are cut, the Overtoad rules (proposed) | APPLIED |
| L5Q-8#2 | L5-12.1 | Q10's marker removed from L5-12.1 | APPLIED |

## I. New in v0.3

| # | Requirement | Source | Draft rule | Status |
| --- | --- | --- | --- | --- |
| I01 | v0.2's open points P1 to P31, each settled or put to the Overtoad, with its disposition | brief step 3; OPEN_POINTS.txt | L5-12.5, L5-0.7 (1b) | COVERED (the table; its QUESTION rows read the Overtoad's ruling L5P-Qn of its dialog's time) |
| I02 | The version plan: v0.3 settles; the values lane after v0.3; v0.4 prints the values; the review round reads v0.4 | brief step 3; POINTS.txt X2 | header, L5-0.3 (a), L5-0.7, Part 2's lead, L5-2.1, L5-2.4 (b), L5-2.7, L5-10.3 | COVERED (fixes X2-a to X2-n; S3-version-a, S3-order-1b) |
| I03 | Section 6 of the v1.5 record carried | brief step 3; POINTS.txt X1 | L5-12.3 (l) | COVERED (fixes X1-a, X1-b, X1-c; checked against the record by lane L5F: rows D12 to D20) |
| I04 | The decode_weights finding cited where L5-0.6 (2) and L5-10.1 (a) rest on it | brief step 3; tmp/reeval/s10/DECODE_WEIGHTS_FINDING.txt | L5-0.6 (2), L5-10.1 (a) | COVERED (fix DW-a; S3-L5-10.1a) |
| I05 | Lane L5U's results where v0.2 stated otherwise | brief step 3; tmp/reeval/l5/unverified/FINDINGS.txt | L5-12.3 (k), L5-4.2 (e), L5-10.5, L5-6.6 | COVERED (fixes P19, P13-b, P11, P23-b) |
| I06 | The negative controls reach the factorial's and T3.2's deciding comparisons | findings.txt L5PQ-29 | L5-1.9 | COVERED (fix NC-a) |
| I07 | E5's predictors' floors on the pooled design's two arms | findings.txt L5PQ-9 | L5-7.7 | COVERED (fix P06-c) |
| I08 | Open point P16: the level at which a known-outcome cell FAILs | OPEN_POINTS.txt P16 | L5-8.6 | COVERED: ruling L5P-Q8 A of 2026-12-14T14:06:49Z |
| I09 | Open point P17: the short-term reversal predictor's look-back | OPEN_POINTS.txt P17 | L5-7.1 (iii) | COVERED: ruling L5P-Q4 A of 2026-12-14T01:42:21Z |
| I10 | Open point P18: which input set's configurations get U3's verdicts | OPEN_POINTS.txt P18 | L5-7.2 | COVERED: ruling L5P-Q9 A of 2026-12-19T12:45:03Z |
| I11 | Open point P19: a chosen subset of non-US developed-market large caps | OPEN_POINTS.txt P19 | L5-12.3 (k) | COVERED (MOOT: V0 = 0, fix P19; L5P-Q5 not asked) |
| I12 | T2.1's ten-seed cap against PR-3.8 | findings.txt L5PQ-3 | L5-6.1 (e) | COVERED: ruling L5P-Q16 C of 2026-12-19T13:32:05Z |
| I13 | The measured size beside U1's verdict, gross or net of cost | findings.txt L5PQ-12 | L5-4.6 (g) | COVERED: ruling L5P-Q18 A of 2026-12-14T14:06:49Z |
| I14 | The runs BUDGET.md omits, against the cap | findings.txt L5PQ-11 | L5-10.5 | COVERED: ruling L5P-Q19 A of 2026-12-19T13:32:05Z |
| I15 | Under L5P-Q1 B, the levels' dependence and the floors' interval | NEW_POINTS.txt N1 | L5-4.8 | NOT APPLICABLE (new point N1: moot, ruling L5P-Q1 A of 2026-12-14T01:42:21Z) |
| I16 | A re-selected configuration and E4's lowest floor and K | NEW_POINTS.txt N2; PR-2.4 | L5-8.5, L5-9.4 (a) | COVERED: ruling L5P-Q20 A of 2026-12-19T12:58:21Z (lane L5F's N2 drafted as L5P-Q20 by lane L5N: reported beside, K staying 3, L5-8.5) |
| I17 | A probe for T2.1's model-side fits | NEW_POINTS.txt N3 | L5-10.4 (1), L5-10.5 | COVERED (L5-10.4 (1), (1b): lane L5N2's `fixes_n3.json`, N3-a and N3-b, following from ruling L5D-Q21) |
| I18 | Which omitted runs L5P-Q19's candidate A adds at their projections | NEW_POINTS.txt N4 | L5-10.5 | COVERED: ruling L5P-Q19 A of 2026-12-19T13:32:05Z (L5P-Q19 re-drafted by lane L5N, so that its A names every run it adds: L5-10.5) |
| I19 | Departure (5) after the seed cap yields (L5P-Q16 C against ruling L5D-Q21) | brief step 2 | L5-0.6 (5) | COVERED (fix F2-D5) |
| I20 | The seeds beyond 10 against the cut order and the stop past the cap (L5P-Q16 C, L5P-Q17 A, L5P-Q19 A) | brief step 2 | L5-10.5 | COVERED (fix F2-C1) |
| I21 | An added configuration's factorial cells after a new Phase-1 version, in the order of work and the carried items (L5P-Q14 A) | brief step 2 | L5-0.7 (6), L5-12.1 | COVERED (fixes F2-O7, F2-P12a) |
| I22 | U3's twelve configurations in Part 8's counts (L5P-Q9 A); E4's K in Part 12 (L5P-Q20 A) | brief step 2 | L5-8.2, L5-12.1 | COVERED (fixes F2-M1, F2-P12b) |
| I23 | The rulings' times, L5P-Q20 in the question lists, and every question row of L5-12.5 with its ruling and time | brief steps 1 and 3; lane L5N2's note 2 | header, L5-12.5 | COVERED (fixes F2-H1, F2-T1; time_fixes.json) |
| I24 | p_h's reserved level index, defined before any value level | lane L5F2C's L5F2C-2 | L5-1.10 (b), L5-2.2 (a); VALUES_SPEC V3 | COVERED (fix L5F2C-2, proposed for the review round) |
| I25 | E4's share over the pooled design's two look-backs | lane L5F2C's L5F2C-1; L5P-Q2 A | L5-9.4 (b), L5-7.9 (d) | COVERED: ruling L5P-Q21 A of 2026-12-19T14:29:59Z |
| I26 | E5's refuting family and both of PR-5.5's branches over the two look-backs | lane L5F2C's L5F2C-1; PR-5.5 | L5-8.4 | COVERED: ruling L5P-Q22 A of 2026-12-19T14:29:59Z |
| I27 | L5P-Q13 A's look-back, L5D-Q21's stop set aside, the stopping rule, Part 12's places, L5-2.6's one value | lane L5F2C's L5F2C-3 to L5F2C-8 | L5-7.9 (d), L5-0.6 (5), L5-1.10 (c), L5-12.1, L5-12.5, L5-2.6 | COVERED (fixes L5F2C-3a to L5F2C-8) |

## J. The settled fixes (`tmp/reeval/l5/points_check/v0_3_fixes_checked.json`, in `base_settled.md`)

| # | Rule | Lane L5PQ's action | Status |
| --- | --- | --- | --- |
| X2-a | header | CHANGED | APPLIED |
| X1-a | header | KEPT | APPLIED |
| X2-n | header | KEPT | APPLIED |
| DW-a | L5-0.6 (2) | ADDED | APPLIED |
| X2-m | header | KEPT | APPLIED |
| X2-b | header | CHANGED | APPLIED |
| X2-c1 | header | KEPT | APPLIED |
| X2-c2 | header | KEPT | APPLIED |
| X2-d1 | L5-0.3 (a) | KEPT | APPLIED |
| X2-d2 | L5-0.3 (a) | KEPT | APPLIED |
| P03-a | L5-0.6 (4) | KEPT | APPLIED |
| X2-e | L5-0.7 | CHANGED | APPLIED |
| P26-b | L5-1.5 (a) | KEPT | APPLIED |
| P01-a | L5-1.5 (b) | CHANGED | APPLIED |
| P25-a | L5-1.5 (e) | KEPT | APPLIED |
| P27-a | L5-1.8 | KEPT | APPLIED |
| P27-b | L5-1.8 | CHANGED | APPLIED |
| NC-a | L5-1.9 | ADDED | APPLIED |
| X2-f | Part 2 lead | KEPT | APPLIED |
| X2-g1 | L5-2.1 | KEPT | APPLIED |
| P10 | L5-2.1 | CHANGED | APPLIED |
| X2-g2 | L5-2.1 | KEPT | APPLIED |
| P09 | L5-2.3 | KEPT | APPLIED |
| P08-a | L5-2.4 (a) | CHANGED | APPLIED |
| P08-b | L5-2.4 (b) | KEPT | APPLIED |
| X2-h | L5-2.4 (b) | KEPT | APPLIED |
| P04 | L5-2.6 | KEPT | APPLIED |
| P15 | L5-2.6 | KEPT | APPLIED |
| X2-i | L5-2.7 | KEPT | APPLIED |
| P13 | L5-4.2 (e) | KEPT | APPLIED |
| P13-b | L5-4.2 (e) | ADDED | APPLIED |
| P26-a | L5-4.6 | KEPT | APPLIED |
| P06-a | L5-4.7 | KEPT | APPLIED |
| P06-b | L5-4.7 | KEPT | APPLIED |
| P24-a | L5-4.8 | CHANGED | APPLIED |
| P21-b | L5-5.9 | KEPT | APPLIED |
| P03-b | L5-6.2 | KEPT | APPLIED |
| P23-a | L5-6.3 | KEPT | APPLIED |
| P23-b | L5-6.6 | CHANGED | APPLIED |
| P31-a | L5-7.5 | KEPT | APPLIED |
| P30-a | L5-7.9 (d) | KEPT | APPLIED |
| P12 | L5-8.2 | KEPT | APPLIED |
| P22-a | L5-9.5 (a) | CHANGED | APPLIED |
| P22-b | L5-9.5 (a) | KEPT | APPLIED |
| P31-b | L5-9.10 | KEPT | APPLIED |
| P06-c | L5-7.7 | ADDED | APPLIED |
| X2-j | L5-10.3 | KEPT | APPLIED |
| P21-a | L5-10.4 (1) | CHANGED | APPLIED |
| P28-a | L5-10.4 (2) | CHANGED | APPLIED |
| P29 | L5-10.5 | KEPT | APPLIED |
| P11 | L5-10.5 | CHANGED | APPLIED |
| X2-k | Part 12 lead | KEPT | APPLIED |
| X1-b | L5-12.3 | KEPT | APPLIED |
| X2-l | L5-12.3 (a) | KEPT | APPLIED |
| X1-c | L5-12.4 | KEPT | APPLIED |
| P19 | L5-12.3 (k) | ADDED | APPLIED |

## K. This lane's fixes and the candidates

| # | Rule | What | Status |
| --- | --- | --- | --- |
| S3-version-a | header | brief step 3: the Version line (v0.3: the open points settled, by the documents and by the rulings) | APPLIED |
| S3-version-b | header | brief step 4: VALUES_SPEC_v0_3.txt, the corrected copy beside the draft | APPLIED |
| S3-version-c | header | brief step 4: CHANGES_v0_3.md | APPLIED |
| S3-order-1b | L5-0.7 | brief step 3: the disposition table | APPLIED |
| S3-order-2 | L5-0.7 | brief step 4: VALUES_SPEC_v0_3.txt | APPLIED |
| S3-part2-lead | Part 2 lead | brief step 4: VALUES_SPEC_v0_3.txt | APPLIED |
| S3-L5-2.1 | L5-2.1 | brief step 4: VALUES_SPEC_v0_3.txt | APPLIED |
| S3-L5-10.1a | L5-10.1 (a) | brief step 3: the orchestrator's decode_weights finding cited where L5-10.1 (a) rests on it | APPLIED |
| S3-part12-lead | Part 12 lead | brief step 4: TRACEABILITY_v0_3.md; step 3: the disposition table | APPLIED |
| S3-P12-1 | L5-12.1 | brief step 2 (Part 12's carried items): the cross-reference to the rulings of 2026-12-14 and 2026-12-19, the same under every candidate | APPLIED |
| S3-P12-2 | L5-12.1 | brief step 2 (Part 12's carried items): the cross-reference to the rulings of 2026-12-14 and 2026-12-19, the same under every candidate | APPLIED |
| S3-P12-3 | L5-12.1 | brief step 2 (Part 12's carried items): the cross-reference to the rulings of 2026-12-14 and 2026-12-19, the same under every candidate | APPLIED |
| S3-P12-4 | L5-12.1 | brief step 2 (Part 12's carried items): the cross-reference to the rulings of 2026-12-14 and 2026-12-19, the same under every candidate | APPLIED |
| S3-P12-5 | L5-12.1 | brief step 2 (Part 12's carried items): the cross-reference to the rulings of 2026-12-14 and 2026-12-19, the same under every candidate | APPLIED |
| S3-P12-6 | L5-12.1 | brief step 2 (Part 12's carried items): the cross-reference to the rulings of 2026-12-14 and 2026-12-19, the same under every candidate | APPLIED |
| S3-P12-7 | L5-12.1 | brief step 2 (Part 12's carried items): the cross-reference to the rulings of 2026-12-14 and 2026-12-19, the same under every candidate | APPLIED |
| S3-P12-8 | L5-12.1 | brief step 2 (Part 12's carried items): the cross-reference to the rulings of 2026-12-14 and 2026-12-19, the same under every candidate | APPLIED |
| S3-P12-9 | L5-12.2 | brief step 2 (Part 12's carried items): the cross-reference to the rulings of 2026-12-14 and 2026-12-19, the same under every candidate | APPLIED |
| S3-P12-10 | L5-12.2 | brief step 2 (Part 12's carried items): the cross-reference to the rulings of 2026-12-14 and 2026-12-19, the same under every candidate | APPLIED |
| S3-P12-11 | L5-12.2 | brief step 2 (Part 12's carried items): the cross-reference to the rulings of 2026-12-14 and 2026-12-19, the same under every candidate | APPLIED |
| S3-P12-12 | L5-12.2 | brief step 2 (Part 12's carried items): the cross-reference to the rulings of 2026-12-14 and 2026-12-19, the same under every candidate | APPLIED |
| S3-P12-13 | L5-12.2 | brief step 2 (Part 12's carried items): the cross-reference to the rulings of 2026-12-14 and 2026-12-19, the same under every candidate | APPLIED |
| S3-L5-12.5 | L5-12.5 (new, after L5-12.4) | brief step 3: the disposition table of the 31 open points (a new rule of Part 12) | APPLIED |
| M-Q1 | L5-2.2 (a) | L5-2.2 (a) | APPLIED (removed by markers_off.json in the second pass) |
| M-Q1-c | L5-4.8 | L5-4.8 | APPLIED (removed by markers_off.json in the second pass) |
| M-Q2 | L5-7.9 (a) | L5-7.9 (a) | APPLIED (removed by markers_off.json in the second pass) |
| M-Q2-c1 | L5-7.8 | L5-7.8 | APPLIED (removed by markers_off.json in the second pass) |
| M-Q2-c2 | L5-8.2 | L5-8.2 | APPLIED (removed by markers_off.json in the second pass) |
| M-Q2-c3 | L5-4.7 | L5-4.7 G | APPLIED (removed by markers_off.json in the second pass) |
| M-Q2-c4 | L5-4.7 | L5-4.7 P | APPLIED (removed by markers_off.json in the second pass) |
| M-Q2-c5 | L5-10.5 | L5-10.5 | APPLIED (removed by markers_off.json in the second pass) |
| M-Q3 | L5-2.2 (a) | L5-2.2 (a) | APPLIED (removed by markers_off.json in the second pass) |
| M-Q4 | L5-7.1 | L5-7.1 (iii) | APPLIED (removed by markers_off.json in the second pass) |
| M-Q6 | L5-1.5 (b) | L5-1.5 (b) | APPLIED (removed by markers_off.json in the second pass) |
| M-Q6-c1 | L5-4.6 | L5-4.6 (g) | APPLIED (removed by markers_off.json in the second pass) |
| M-Q6-c2 | L5-10.5 | L5-10.5 | APPLIED (removed by markers_off.json in the second pass) |
| M-Q7 | L5-9.5 (a) | L5-9.5 (a) | APPLIED (removed by markers_off.json in the second pass) |
| M-Q8 | L5-8.6 | L5-8.6 | APPLIED (removed by markers_off.json in the second pass) |
| M-Q9 | L5-7.2 | L5-7.2 | APPLIED (removed by markers_off.json in the second pass) |
| M-Q10 | L5-4.8 | L5-4.8 | APPLIED (removed by markers_off.json in the second pass) |
| M-Q10-c1 | L5-1.10 (a) | L5-1.10 (a) | APPLIED (removed by markers_off.json in the second pass) |
| M-Q10-c2 | L5-9.11 | L5-9.11 | APPLIED (removed by markers_off.json in the second pass) |
| M-Q11 | L5-1.5 (e) | L5-1.5 (e) | APPLIED (removed by markers_off.json in the second pass) |
| M-Q12 | L5-4.2 (e) | L5-4.2 (e) | APPLIED (removed by markers_off.json in the second pass) |
| M-Q12-c | L5-4.7 | L5-4.7 | APPLIED (removed by markers_off.json in the second pass) |
| M-Q13 | L5-7.9 (d) | L5-7.9 (d) | APPLIED (removed by markers_off.json in the second pass) |
| M-Q14 | L5-4.2 (e) | L5-4.2 (e) | APPLIED (removed by markers_off.json in the second pass) |
| M-Q14-c | L5-10.4 (3) | L5-10.4 (3) | APPLIED (removed by markers_off.json in the second pass) |
| M-Q15 | L5-9.5 (b) | L5-9.5 (b) | APPLIED (removed by markers_off.json in the second pass) |
| M-Q15-c | L5-9.1 | L5-9.1 | APPLIED (removed by markers_off.json in the second pass) |
| M-Q16 | L5-6.1 (e) | L5-6.1 (e) | APPLIED (removed by markers_off.json in the second pass) |
| M-Q16-c1 | L5-0.6 (5) | L5-0.6 (5) | APPLIED (removed by markers_off.json in the second pass) |
| M-Q16-c2 | L5-6.6 | L5-6.6 | APPLIED (removed by markers_off.json in the second pass) |
| M-Q16-c3 | L5-10.4 (3) | L5-10.4 (3) | APPLIED (removed by markers_off.json in the second pass) |
| M-Q16-c4 | L5-10.5 | L5-10.5 | APPLIED (removed by markers_off.json in the second pass) |
| M-Q17 | L5-10.5 | L5-10.5 | APPLIED (removed by markers_off.json in the second pass) |
| M-Q18 | L5-4.6 | L5-4.6 (g) | APPLIED (removed by markers_off.json in the second pass) |
| M-Q19 | L5-10.5 | L5-10.5 | APPLIED (removed by markers_off.json in the second pass) |
| L5P-Q1 | L5-1.10 (b), L5-2.2 (a), L5-4.8 | candidates A, B, C: 5 fixes in candidate_fixes.json | APPLIED: candidate A (2026-12-14T01:42:21Z): L5P-Q1-A-t1 (candidate_fixes.json) |
| L5P-Q2 | L5-10.5, L5-2.6, L5-4.7, L5-7.8, L5-7.9 (a), L5-8.2 | candidates A, B, C: 14 fixes in candidate_fixes.json | APPLIED: candidate A (2026-12-14T01:42:21Z): L5P-Q2-A-t1 (candidate_fixes.json), L5P-Q2-A-c1 (candidate_fixes.json), L5P-Q2-A-c2 (candidate_fixes.json), L5P-Q2-A-c3 (candidate_fixes.json), L5P-Q2-A-c4 (candidate_fixes.json), L5P-Q2-A-c5 (candidate_fixes.json) |
| L5P-Q3 | L5-2.2 (a) | candidates A, B: 2 fixes in candidate_fixes.json | APPLIED: candidate A (2026-12-14T01:42:21Z): L5P-Q3-A-t1 (candidate_fixes.json) |
| L5P-Q4 | L5-7.1 | candidates A, B: 2 fixes in candidate_fixes.json | APPLIED: candidate A (2026-12-14T01:42:21Z): L5P-Q4-A-t1 (candidate_fixes.json) |
| L5P-Q6 | L5-1.5 (b), L5-10.5, L5-4.6 | candidates A, B, C: 5 fixes in candidate_fixes.json | APPLIED: candidate A (2026-12-14T14:06:49Z): L5P-Q6-A-t1 (candidate_fixes.json) |
| L5P-Q7 | L5-9.5 (a) | candidates A, B: 2 fixes in candidate_fixes.json | APPLIED: candidate A (2026-12-19T12:45:03Z): L5P-Q7-A-t1 (candidate_fixes.json) |
| L5P-Q8 | L5-8.6 | candidates A, B, C: 5 fixes in candidate_fixes.json | APPLIED: candidate A (2026-12-14T14:06:49Z): L5P-Q8-A-t1 (candidate_fixes.json), L5P-Q8-A-t2 (candidate_fixes.json) |
| L5P-Q9 | L5-7.2 | candidates A, B, C: 3 fixes in candidate_fixes.json | APPLIED: candidate A (2026-12-19T12:45:03Z): L5P-Q9-A-t1 (candidate_fixes.json) |
| L5P-Q10 | L5-1.10 (a), L5-4.8, L5-9.11 | candidates A, B, C: 9 fixes in candidate_fixes.json | APPLIED: candidate A (2026-12-19T12:45:03Z): L5P-Q10-A-t1 (candidate_fixes.json), L5P-Q10-A-c1 (candidate_fixes.json), L5P-Q10-A-c2 (candidate_fixes.json) |
| L5P-Q11 | L5-1.5 (e) | candidates A, B, C: 3 fixes in candidate_fixes.json | APPLIED: candidate A (2026-12-14T14:06:49Z): L5P-Q11-A-t1 (candidate_fixes.json) |
| L5P-Q12 | L5-4.2 (e), L5-4.7 | candidates A, B: 4 fixes in candidate_fixes.json | APPLIED: candidate A (2026-12-19T13:32:05Z): L5P-Q12-A-t1 (candidate_fixes_update.json), L5P-Q12-A-c1 (candidate_fixes_update.json) |
| L5P-Q13 | L5-7.9 (d) | candidates A, B, C: 3 fixes in candidate_fixes.json | APPLIED: candidate A (2026-12-19T12:58:21Z): L5P-Q13-A-t1 (candidate_fixes.json) |
| L5P-Q14 | L5-10.4 (3), L5-4.2 (e) | candidates A, B: 3 fixes in candidate_fixes.json | APPLIED: candidate A (2026-12-19T12:58:21Z): L5P-Q14-A-t1 (candidate_fixes.json), L5P-Q14-A-c1 (candidate_fixes.json) |
| L5P-Q15 | L5-9.1, L5-9.5 (b) | candidates A, B: 3 fixes in candidate_fixes.json | APPLIED: candidate A (2026-12-19T12:45:03Z): L5P-Q15-A-t1 (candidate_fixes.json) |
| L5P-Q16 | L5-0.6 (5), L5-10.4 (3), L5-10.5, L5-6.1 (e), L5-6.6 | candidates A, B, C: 10 fixes in candidate_fixes.json | APPLIED: candidate C (2026-12-19T13:32:05Z): L5P-Q16-C-t1 (candidate_fixes_update.json), L5P-Q16-C-c1 (candidate_fixes_update.json), L5P-Q16-C-c2 (candidate_fixes_update.json), L5P-Q16-C-c3 (candidate_fixes_update.json), L5P-Q16-C-c4 (candidate_fixes_update.json) |
| L5P-Q17 | L5-10.5 | candidates A, B: 2 fixes in candidate_fixes.json | APPLIED: candidate A (2026-12-19T13:32:05Z): L5P-Q17-A-t1 (candidate_fixes_update.json) |
| L5P-Q18 | L5-4.6 | candidates A, B: 2 fixes in candidate_fixes.json | APPLIED: candidate A (2026-12-14T14:06:49Z): L5P-Q18-A-t1 (candidate_fixes.json) |
| L5P-Q19 | L5-10.5 | candidates A, B: 2 fixes in candidate_fixes.json | APPLIED: candidate A (2026-12-19T13:32:05Z): L5P-Q19-A-t1 (candidate_fixes_update.json), L5P-Q19-A-c1 (candidate_fixes_update.json) |

## L. The second pass's fixes

| # | Rule | What | Status |
| --- | --- | --- | --- |
| L5P-Q1-A-t1 | ruled text | L5P-Q1 A (candidate_fixes.json) | APPLIED |
| L5P-Q2-A-t1 | ruled text | L5P-Q2 A (candidate_fixes.json) | APPLIED |
| L5P-Q2-A-c1 | ruled text | L5P-Q2 A (candidate_fixes.json) | APPLIED |
| L5P-Q2-A-c2 | ruled text | L5P-Q2 A (candidate_fixes.json) | APPLIED |
| L5P-Q2-A-c3 | ruled text | L5P-Q2 A (candidate_fixes.json) | APPLIED |
| L5P-Q2-A-c4 | ruled text | L5P-Q2 A (candidate_fixes.json) | APPLIED |
| L5P-Q2-A-c5 | ruled text | L5P-Q2 A (candidate_fixes.json) | APPLIED |
| L5P-Q3-A-t1 | ruled text | L5P-Q3 A (candidate_fixes.json) | APPLIED |
| L5P-Q4-A-t1 | ruled text | L5P-Q4 A (candidate_fixes.json) | APPLIED |
| L5P-Q6-A-t1 | ruled text | L5P-Q6 A (candidate_fixes.json) | APPLIED |
| L5P-Q7-A-t1 | ruled text | L5P-Q7 A (candidate_fixes.json) | APPLIED |
| L5P-Q8-A-t1 | ruled text | L5P-Q8 A (candidate_fixes.json) | APPLIED |
| L5P-Q8-A-t2 | ruled text | L5P-Q8 A (candidate_fixes.json) | APPLIED |
| L5P-Q9-A-t1 | ruled text | L5P-Q9 A (candidate_fixes.json) | APPLIED |
| L5P-Q10-A-t1 | ruled text | L5P-Q10 A (candidate_fixes.json) | APPLIED |
| L5P-Q10-A-c1 | ruled text | L5P-Q10 A (candidate_fixes.json) | APPLIED |
| L5P-Q10-A-c2 | ruled text | L5P-Q10 A (candidate_fixes.json) | APPLIED |
| L5P-Q11-A-t1 | ruled text | L5P-Q11 A (candidate_fixes.json) | APPLIED |
| L5P-Q12-A-t1 | ruled text | L5P-Q12 A (candidate_fixes_update.json) | APPLIED |
| L5P-Q12-A-c1 | ruled text | L5P-Q12 A (candidate_fixes_update.json) | APPLIED |
| L5P-Q13-A-t1 | ruled text | L5P-Q13 A (candidate_fixes.json) | APPLIED |
| L5P-Q14-A-t1 | ruled text | L5P-Q14 A (candidate_fixes.json) | APPLIED |
| L5P-Q14-A-c1 | ruled text | L5P-Q14 A (candidate_fixes.json) | APPLIED |
| L5P-Q15-A-t1 | ruled text | L5P-Q15 A (candidate_fixes.json) | APPLIED |
| L5P-Q16-C-t1 | ruled text | L5P-Q16 C (candidate_fixes_update.json) | APPLIED |
| L5P-Q16-C-c1 | ruled text | L5P-Q16 C (candidate_fixes_update.json) | APPLIED |
| L5P-Q16-C-c2 | ruled text | L5P-Q16 C (candidate_fixes_update.json) | APPLIED |
| L5P-Q16-C-c3 | ruled text | L5P-Q16 C (candidate_fixes_update.json) | APPLIED |
| L5P-Q16-C-c4 | ruled text | L5P-Q16 C (candidate_fixes_update.json) | APPLIED |
| L5P-Q17-A-t1 | ruled text | L5P-Q17 A (candidate_fixes_update.json) | APPLIED |
| L5P-Q18-A-t1 | ruled text | L5P-Q18 A (candidate_fixes.json) | APPLIED |
| L5P-Q19-A-t1 | ruled text | L5P-Q19 A (candidate_fixes_update.json) | APPLIED |
| L5P-Q19-A-c1 | ruled text | L5P-Q19 A (candidate_fixes_update.json) | APPLIED |
| L5P-Q20-A-t1 | ruled text | L5P-Q20 A (candidate_fixes_update.json) | APPLIED |
| N3-a | ruled text | N3 - (fixes_n3.json) | APPLIED |
| N3-b | ruled text | N3 - (fixes_n3.json) | APPLIED |
| F2-V1 | step 2 or 3 | Version line (brief step 3) | APPLIED |
| F2-V2 | step 2 or 3 | Version line (brief step 3) | APPLIED |
| F2-H1 | step 2 or 3 | Header (brief step 1 and lane L5N2's note 2) | APPLIED |
| F2-D5 | step 2 or 3 | Step 2, L5P-Q16 C against ruling L5D-Q21 | APPLIED |
| F2-C1 | step 2 or 3 | Step 2, L5P-Q16 C against L5-10.5's cut order and L5P-Q17 A | APPLIED |
| F2-O7 | step 2 or 3 | Step 2, L5P-Q14 A (brief) | APPLIED |
| F2-P12a | step 2 or 3 | Step 2, L5P-Q14 A (brief) | APPLIED |
| F2-P12b | step 2 or 3 | Step 2 and lane L5N2's note 2 | APPLIED |
| F2-M1 | step 2 or 3 | Step 2, L5P-Q9 A against Part 8's counts (brief) | APPLIED |
| F2-T1 | step 2 or 3 | Brief step 3 and lane L5N2's note 2 | APPLIED |
| F2-S1 | step 2 or 3 | Brief step 4 | APPLIED |
| F2-VS1 | step 2 or 3 | Brief step 4 | APPLIED |
| F2-VS2 | step 2 or 3 | Brief step 4 | APPLIED |
| F2-VS3 | step 2 or 3 | Brief step 4 | APPLIED |
| F2-VS4 | step 2 or 3 | Brief step 4 | APPLIED |
| TIME-1 to TIME-44 | every rule citing L5P-Qn | the rulings' times (`time_fixes.json`) | APPLIED |

## M. The third pass's fixes

| # | Rule | What | Status |
| --- | --- | --- | --- |
| L5F2C-1a | lane L5F2C | REJECTED: superseded by the Overtoad's ruling L5P-Q21 A of 2026-12-19T14:29:59Z (the proposed REFUTED-at-both reading was the question's candidate B, not ruled); its anchor carries L5P-Q21 A's Text instead. | NOT APPLIED |
| L5F2C-1b | lane L5F2C | REJECTED: superseded by the Overtoad's ruling L5P-Q22 A of 2026-12-19T14:29:59Z, whose Text extends the proposed one with PR-5.5's second refuting branch and carries no "(proposed)". | NOT APPLIED |
| L5F2C-2 | lane L5F2C | ACCEPTED as written, "(proposed)" for the review round (the orchestrator's acceptance); VALUES_SPEC V3 cites it. | APPLIED |
| L5F2C-3a | lane L5F2C | ACCEPTED as written. | APPLIED |
| L5F2C-3b | lane L5F2C | ACCEPTED as written. | APPLIED |
| L5F2C-4 | lane L5F2C | ACCEPTED as written. | APPLIED |
| L5F2C-5 | lane L5F2C | ACCEPTED as written (the count is set once; L5-10.5's stop past the cap, ruling L5P-Q17, still governs whether the further seeds run). | APPLIED |
| L5F2C-6 | lane L5F2C | ACCEPTED as written. | APPLIED |
| L5F2C-7 | lane L5F2C | ACCEPTED as written. | APPLIED |
| L5F2C-8 | lane L5F2C | ACCEPTED as written. | APPLIED |
| L5P-Q21-A-t1 | ruled text | the Overtoad's ruling of 2026-12-19T14:29:59Z | APPLIED |
| L5P-Q22-A-t1 | ruled text | the Overtoad's ruling of 2026-12-19T14:29:59Z | APPLIED |
| F3-H1 | consequential | Header: L5P-Q21 and L5P-Q22 (dialog 6) added to the count of questions and dialogs. | APPLIED |
| F3-H2 | consequential | Header: dialog 6's questions, their source and their recorded time. | APPLIED |
| F3-H3 | consequential | Header: a fourth recorded time of 2026-12-19 (dialog 6). | APPLIED |
| F3-H4 | consequential | Header: dialog 6's answers file among the records. | APPLIED |
| F3-V1 | consequential | Version line: the third pass, its sources and the changes record of this pass. | APPLIED |
| F3-S1 | consequential | Part 12's lead: the third pass's traceability copy. | APPLIED |
| F3-79d | consequential | L5-7.9 (d), consequential of L5P-Q21 A: each pooled dataset's claim is read against its own look-back. | APPLIED |
| F3-P12a | consequential | L5-12.1, the multiplicity control: L5P-Q22 A (L5-8.4). | APPLIED |
| F3-P12b | consequential | L5-12.1, the decision rules: L5P-Q21 A (L5-9.4 (b)) and L5P-Q22 A (L5-8.4, PR-5.5's branches). | APPLIED |
| F3-P12c | consequential | L5-12.2 (1), each Holm family's membership: L5P-Q22 A. | APPLIED |
| F3-T1 | consequential | L5-12.5: L5P-Q21 and L5P-Q22 settle no open point. | APPLIED |
| F3-T2 | consequential | L5-12.5: the list continues with L5P-Q21 and L5P-Q22. | APPLIED |
| F3-T3 | consequential | L5-12.5: every question named with its ruling and time; L5P-Q21 and L5P-Q22 (no open point, no table row). | APPLIED |
| F3-VS1 | consequential | The third pass's VALUES_SPEC copy (L5F2C-2's citation in V3; the questions' list). | APPLIED |
| F3-VS2 | consequential | The third pass's VALUES_SPEC copy (L5F2C-2's citation in V3; the questions' list). | APPLIED |
| F3-VS3 | consequential | The third pass's VALUES_SPEC copy (L5F2C-2's citation in V3; the questions' list). | APPLIED |
| F3-VS4 | consequential | The third pass's VALUES_SPEC copy (L5F2C-2's citation in V3; the questions' list). | APPLIED |

## N. Requirements raised by the values preparation (this revision)

| Row | Requirement | Where the revised draft meets it | Status |
| --- | --- | --- | --- |
| N1 | M2's likelihood (gap L5VP-G1; QUESTIONS_L5V_checked.txt L5V-Q1) | L5-2.4 (a); VALUES_SPEC V10 | COVERED: ruling L5V-Q1 A |
| N2 | two maximum-likelihood fits that disagree (lane L5VP's finding 4) | L5-1.11; VALUES_SPEC G2, V10 | COVERED: ruling L5V-Q7 A |
| N3 | the table read below its smallest nu, 2.5 (L5TQ-2) | L5-2.4 (a); VALUES_SPEC V10 | COVERED: ruling L5V-Q9 A |
| N4 | whether NF_h's interval is duplicated (L5TQ-1; L5PQ-19) | L5-2.4 (a); VALUES_SPEC V10, counts | COVERED: ruling L5V-Q8 A |
| N5 | HAR's target at h 1 (gap L5VP-G2) | L5-2.4 (b), L5-7.2; VALUES_SPEC V11 | COVERED: ruling L5V-Q2 A |
| N6 | HAR per ticker or pooled (gap L5VP-G3) | L5-7.2, L5-2.4 (b); VALUES_SPEC V11 | COVERED: ruling L5V-Q3 A |
| N7 | the in-span signal's standardization (gap L5VP-G4 (a)) | L5-4.4 (b); VALUES_SPEC V3 | COVERED: ruling L5V-Q4 A |
| N8 | the pooled design's common signal (gap L5VP-G4 (c)) | L5-7.9 (c), L5-4.4 (b); VALUES_SPEC V3 | COVERED: ruling L5V-Q5 A |
| N9 | matching catalog effects to T3.1's predictors and T3.3's statistics (gap L5VP-G8) | L5-2.7, L5-7.1, L5-0.7 (2b); VALUES_SPEC V12, G6 | COVERED: ruling L5V-Q6 A |
| N10 | floor_m2's CPU in JuniperRecurrence, no numba (L5TQ-3): a timing probe before the values lane | L5-0.7 (2a), L5-2.4 (a), L5-1.1 (c), L5-10.3, L5-2.1; VALUES_SPEC G3, G6 | COVERED: ruling L5V-Q1 A's consequence |
| N11 | the values lane's CPU against L5-10.5's 763-hour cap (TRIAGE.txt item F7) | L5-0.7 (2a), L5-2.4 (a); VALUES_SPEC G6 | COVERED: FOLLOWS (ruling L5D-Q21; L5-0.3 (e)) |
| N12 | T3.2's GARCH(1,1) baseline's likelihood (NEW_POINTS_REV.txt NPR-1) | L5-7.2, L5-1.1 (c) | COVERED: lane L5NQ's NPR-1 settlement (fixes L5NQ-NPR1a, L5NQ-NPR1b; PR-1.3's U3 row and PR-2.1 name one GARCH(1,1)): L5-7.2, L5-1.1 (c) |
| N13 | E5's standard predictors' common arm (NPR-2) | L5-7.9 (c), L5-7.1, L5-7.7; VALUES_SPEC V3 | COVERED: lane L5NQ's NPR-2 settlement (fixes L5NQ-NPR2a, L5NQ-NPR2b; PR-3.2's "own" structure): L5-7.7, VALUES_SPEC V3 |
| N14 | the common series' standardization where calendars differ (NPR-3) | L5-7.9 (c), L5-4.4 (b) | COVERED: lane L5NQ's NPR-3 settlement (fixes L5NQ-NPR3a, L5NQ-NPR3b; ruling L5V-Q5 A's consequence): L5-4.4 (b), VALUES_SPEC V3 |
| N15 | what follows the timing probe (NPR-4) | L5-0.7 (2a); VALUES_SPEC G3, G6 | COVERED: ruling L5V-Q10 A of 2026-12-20T20:45:42Z (the fits in JuniperCascor1, the probe's estimate recorded, no threshold): L5-0.7 (2a), L5-1.1 (c), L5-2.4 (a), (b); VALUES_SPEC G3, G6 |
| N16 | the bootstrap refits' starts (NPR-5) | L5-2.4 (a); VALUES_SPEC V10 | COVERED: lane L5NQ's NPR-5 settlement (fixes L5NQ-NPR5a, L5NQ-NPR5b; the ruled L5-2.4 (a)'s three fixed starts): L5-2.4 (a), VALUES_SPEC V10 |

## O. The fixes of this revision

| Fix | Kind | Source | Status |
| --- | --- | --- | --- |
| L5T-F1 | lane L5T's fix, draft | WORDING (findings 1 and 2 of lane L5VP, verified by lane L5T in the pinned code): the folds are not cut per ticker. | APPLIED |
| L5T-F2 | lane L5T's fix, draft | WORDING (finding 1): L5-1.4's counts are a one-ticker pool's at look-back 64. | APPLIED |
| L5T-F3 | lane L5T's fix, draft | WORDING (finding 1), consequential on L5T-F2. | APPLIED |
| L5T-F4 | lane L5T's fix, draft | FOLLOWS (finding 2 refutes the premise 'folds are per ticker'; L5-2.4 (a)'s own clause 'on the daily returns of the rows whose losses it corrects' decides). | APPLIED |
| L5T-F5 | lane L5T's fix, draft | FOLLOWS (L5T-F4's own fits). Checked by lane L5TQ (L5TQ-1): the duplication of the interval is left to L5V-Q8. | APPLIED |
| L5T-F6 | lane L5T's fix, draft | WORDING (new point of lane L5T, from finding 2): the pooled pool's ticker order moves its look-back-64 folds and no document fixes it. | APPLIED |
| L5T-F7 | lane L5T's fix, draft | FOLLOWS (gap L5VP-G2, its HAR variant): PR-1.3's U3 row names one HAR, of the 1-, 5- and 22-session averages. | APPLIED |
| L5T-F8 | lane L5T's fix, draft | FOLLOWS (gap L5VP-G2, consequential on L5T-F7). | APPLIED |
| L5T-F9 | lane L5T's fix, draft | WORDING (gap L5VP-G7): T1.2's code and the values lane must share one encoding; any is fair, none is a choice of substance. | APPLIED |
| L5T-F10 | lane L5T's fix, draft | FOLLOWS (gap L5VP-G4 (b)). Checked by lane L5TQ (L5TQ-10): the plan's row presumes raw coordinates; it does not state the draw's coordinates. | APPLIED |
| L5T-F11 | lane L5T's fix, draft | FOLLOWS (gap L5VP-G4 (d)): 'one direction per repetition' (L5-4.4 (b)); 'independent across tickers' (L5-7.9 (c)). | APPLIED |
| L5T-S1 | lane L5T's fix, VALUES_SPEC | WORDING, as L5T-F1. | APPLIED |
| L5T-S2 | lane L5T's fix, VALUES_SPEC | FOLLOWS, as L5T-F5. Checked by lane L5TQ (L5TQ-1): the conditional of VALUES_SPEC v0.3 kept for L5V-Q8. | APPLIED |
| L5T-S3 | lane L5T's fix, VALUES_SPEC | FOLLOWS, as L5T-F4. | APPLIED |
| L5T-S4 | lane L5T's fix, VALUES_SPEC | FOLLOWS, as L5T-F4. | APPLIED |
| L5T-S5 | lane L5T's fix, VALUES_SPEC | FOLLOWS, as L5T-F7. | APPLIED |
| L5V-Q1-A-t1 | ruled text | the Overtoad's ruling L5V-Q1 of 2026-12-20T13:36:23Z | APPLIED |
| L5V-Q7-A-t1 | ruled text | the Overtoad's ruling L5V-Q7 of 2026-12-20T13:36:23Z | APPLIED |
| L5V-Q2-A-t1 | ruled text | the Overtoad's ruling L5V-Q2 of 2026-12-20T13:51:31Z | APPLIED |
| L5V-Q3-A-t1 | ruled text | the Overtoad's ruling L5V-Q3 of 2026-12-20T13:51:31Z | APPLIED |
| L5V-Q9-A-t1 | ruled text | the Overtoad's ruling L5V-Q9 of 2026-12-20T13:36:23Z | APPLIED |
| L5V-Q8-A-t1 | ruled text | the Overtoad's ruling L5V-Q8 of 2026-12-20T13:36:23Z | APPLIED |
| L5V-Q4-A-t1 | ruled text | the Overtoad's ruling L5V-Q4 of 2026-12-20T13:54:17Z | APPLIED |
| L5V-Q5-A-t1 | ruled text | the Overtoad's ruling L5V-Q5 of 2026-12-20T13:54:17Z | APPLIED |
| L5V-Q6-A-t1 | ruled text | the Overtoad's ruling L5V-Q6 of 2026-12-20T13:54:17Z | APPLIED |
| L5V-Q1-A-t2 | ruled text, VALUES_SPEC | the Overtoad's ruling L5V-Q1 of 2026-12-20T13:36:23Z | APPLIED |
| L5V-Q8-A-t2 | ruled text, VALUES_SPEC | the Overtoad's ruling L5V-Q8 of 2026-12-20T13:36:23Z | APPLIED |
| L5F3-D1 | consequential | Version line: the rulings of 2026-12-20 are applied and VALUES_SPEC is revised beside this draft. | APPLIED |
| L5F3-D2 | consequential | Version line: the revision's provenance (which lane, which fixes, which rulings). | APPLIED |
| L5F3-D3 | consequential | Header's list of rulings carried. | APPLIED |
| L5F3-D4 | consequential | Header: the questions L5V-Q1 to L5V-Q9, their dialogs and times (said once to be the orchestrator's recording times), their record and the citation form. | APPLIED |
| L5F3-D5 | consequential | Preamble: the settlement of the values preparation's choices. | APPLIED |
| L5F3-D6 | consequential | Preamble: stale list of ruled questions. | APPLIED |
| L5F3-D7 | consequential | L5-0.3 (a): the integrity condition met by the rulings of 2026-12-20 as well. | APPLIED |
| L5F3-D8 | consequential | L5-0.7: the new step (1c) and the revised VALUES_SPEC's path. | APPLIED |
| L5F3-D9 | consequential | L5-0.7 (2a), (2b): ruling L5V-Q1 needs a timing probe of floor_m2 in JuniperRecurrence (no numba) before the values lane (L5TQ-3), the values lane's CPU outside the 763-hour cap (TRIAGE F7); ruling L5V-Q6 adds two review steps (a drafted, then checked, predictor table) before V12. | APPLIED |
| L5F3-D10 | consequential | Part 2's preamble: stale list of rulings. | APPLIED |
| L5F3-D11 | consequential | Part 2's preamble: VALUES_SPEC's revised path. | APPLIED |
| L5F3-D12 | consequential | L5-2.1: the values lane's brief follows the two steps of rulings L5V-Q1 and L5V-Q6; VALUES_SPEC's revised path. | APPLIED |
| L5F3-D13 | consequential | L5-2.4 (a): where ruling L5V-Q1's timing probe is placed (lane L5TQ's L5TQ-3). | APPLIED |
| L5F3-D14 | consequential | L5-2.4 (b): ruling L5V-Q1 reaches q's GARCH(1,1) baseline (its question's 'What it moves' and candidate A's code consequence); the draft did not say which GARCH form q uses. | APPLIED |
| L5F3-D15 | consequential | L5-2.4 (b): ruling L5V-Q3's text in L5-7.2 says 'as q's are (L5-2.4 (b))', which L5-2.4 (b) did not state; the question asked for q and U3's threshold both. | APPLIED |
| L5F3-D16 | consequential | L5-7.2: ruling L5V-Q2's HAR is the HAR U3's threshold reads at h 1 (its text in L5-2.4 (b)); T3.2's outcomes cross-reference it. | APPLIED |
| L5F3-D17 | consequential | L5-4.4 (b): ruling L5V-Q5 makes the common arm a direction of the mean memory, not a direction of each ticker's own columns. | APPLIED |
| L5F3-D18 | consequential | L5-1.1 (c): the environment of ruling L5V-Q1's fits and why it is probed first. | APPLIED |
| L5F3-D19 | consequential | L5-10.3: the two steps rulings L5V-Q1 and L5V-Q6 add before the values lane. | APPLIED |
| L5F3-D20 | consequential | Part 12's preamble: the revised traceability file. | APPLIED |
| L5F3-D21 | consequential | L5-12.1 cross-reference: rulings L5V-Q4 and L5V-Q5 shape p_h and so SESOI_U1,h. | APPLIED |
| L5F3-D22 | consequential | L5-12.1 cross-reference: the rulings on NF_h and q. | APPLIED |
| L5F3-D23 | consequential | L5-12.1 cross-reference: ruling L5V-Q7. | APPLIED |
| L5F3-D24 | consequential | L5-12.2 (4) cross-reference: the rulings on NF_h and q. | APPLIED |
| L5F3-D25 | consequential | L5-12.3 (l): stale list of rulings. | APPLIED |
| L5F3-D26 | consequential | L5-12.5's table: the row whose text the rulings L5V-Q1, Q8 and Q9 refine. | APPLIED |
| L5F3-D27 | consequential | L5-12.5: the rulings of 2026-12-20 settle no open point of v0.2; listed beside the six that settle none, with lane L5T's fixes. | APPLIED |
| L5F3-D28 | consequential | L5-7.1: after ruling L5V-Q6 the match is on the predictor as well; the sentence named universe, horizon and metric only. | APPLIED |
| L5F3-S1 | consequential, VALUES_SPEC | Header: the revision's provenance and the rulings it carries. | APPLIED |
| L5F3-S2 | consequential, VALUES_SPEC | Header: the steps rulings L5V-Q1 and L5V-Q6 put before the values lane. | APPLIED |
| L5F3-S3 | consequential, VALUES_SPEC | FOR AND AGAINST WHAT: the draft this file now belongs to. | APPLIED |
| L5F3-S4 | consequential, VALUES_SPEC | FOR AND AGAINST WHAT: the draft's rules the rulings of 2026-12-20 bring to the values lane. | APPLIED |
| L5F3-S5 | consequential, VALUES_SPEC | The rulings that shape the values: those of 2026-12-20 added. | APPLIED |
| L5F3-S6 | consequential, VALUES_SPEC | G2: ruling L5V-Q7's text is in L5-1.11, which G2 cites; the values lane reads it here. | APPLIED |
| L5F3-S7 | consequential, VALUES_SPEC | G3: lane L5TQ's L5TQ-3, carried by ruling L5V-Q1's candidate A. | APPLIED |
| L5F3-S8 | consequential, VALUES_SPEC | G6: the two steps rulings L5V-Q1 and L5V-Q6 put before the values lane. | APPLIED |
| L5F3-S9 | consequential, VALUES_SPEC | V3: rulings L5V-Q4 and L5V-Q5 shape the signals p_h counts. | APPLIED |
| L5F3-S10 | consequential, VALUES_SPEC | V10's tag: ruling L5V-Q1 replaces arch's fit by floor_m2's. | APPLIED |
| L5F3-S11 | consequential, VALUES_SPEC | V10's formula: ruling L5V-Q1's likelihood. | APPLIED |
| L5F3-S12 | consequential, VALUES_SPEC | V10's formula: ruling L5V-Q9's table read. | APPLIED |
| L5F3-S13 | consequential, VALUES_SPEC | V10: after ruling L5V-Q8's text the pooled tickers' refits are made by both paths too; the trailing citation reworded (the ruled words untouched). | APPLIED |
| L5F3-S14 | consequential, VALUES_SPEC | V10's duplicate: rulings L5V-Q8 and L5V-Q7. | APPLIED |
| L5F3-S15 | consequential, VALUES_SPEC | V11's formula: rulings L5V-Q2, L5V-Q3 and L5V-Q1's reach to GARCH as V10. | APPLIED |
| L5F3-S16 | consequential, VALUES_SPEC | V12: ruling L5V-Q6. | APPLIED |
| L5F3-S17 | consequential, VALUES_SPEC | COUNTS BY KIND: ruling L5V-Q8 doubles the refits. | APPLIED |

## P. New points of the second pass

| Row | Requirement | Where the revised draft meets it | Status |
| --- | --- | --- | --- |
| N17 | how the fold-trained GARCH(1,1) of M2's form forecasts RV_h on the eval rows (lane L5NQ's L5NQ-O1; NEW_POINTS_REV2.txt NPR2-1) | L5-2.4 (b), L5-7.2; VALUES_SPEC V11 | COVERED: ruling L5V-Q11 A of 2026-12-20T22:51:37Z (the recursion at the fold's parameters from the ticker's first training row, zero returns kept, the h analytic forecasts summed, h times the training mean squared added): L5-2.4 (b); VALUES_SPEC V11 |
| N18 | where T3.2's own GARCH(1,1) refits (negative controls, L5-10.4 (1b)'s probe) run (NPR2-2) | L5-1.1 (c), L5-1.9, L5-10.4 (1b) | COVERED: lane L5RC's NPR2-2 settlement (fixes L5RC-2a, L5RC-2b; L5-1.1 (c) and L5-7.2): T3.2's GARCH(1,1) fits, refits and probe in JuniperCascor1: L5-1.1 (c), L5-10.4 (1b) |
| N19 | VALUES_SPEC G3's "recorded by both" with three processes (NPR2-3) | VALUES_SPEC G3 | COVERED: lane L5RC's NPR2-3 settlement (fix L5RC-4, wording): VALUES_SPEC G3 |

## Q. The fixes of the second pass

| Fix | Kind | Source | Status |
| --- | --- | --- | --- |
| L5NQ-NPR1a | lane L5NQ's settlement, draft | NPR-1 settled: PR-1.3's U3 row (v1.5 line 192) names one GARCH(1,1) 'on the same folds (T3.2)' and PR-2.1 (line 414) reads q from 'the stronger baseline's (HAR's or GARCH(1,1)'s)'; ruling L5V-Q1 A's consequence moves 'the GARCH baseline fit' to floor_m2's likelihood. 'QMLE' was v0.3's arch-era wording. | APPLIED |
| L5NQ-NPR1b | lane L5NQ's settlement, draft | NPR-1 settled (as L5NQ-NPR1a); added after the ruled L5V-Q3 text, which is left verbatim. | APPLIED |
| L5NQ-NPR2a | lane L5NQ's settlement, draft | NPR-2 settled: v1.5 PR-3.2 (line 587) 'and for E5 each standard predictor's own (PR-5.5)' excludes candidate B (the LMU's mean memory); L5-7.1 and VALUES_SPEC V3 already give each predictor 'its own in-span structure'; ruling L5V-Q5 A fixes the common construction (mean of the columns, standardized, one series). | APPLIED |
| L5NQ-NPR3a | lane L5NQ's settlement, draft | NPR-3 settled: the ruled candidate L5V-Q5 A carries this consequence (QUESTIONS_L5V_checked.txt), and its dialog option said 'what was built and tested. No code change.' (s11/ANSWERS_L5V_dialog3.txt), i.e. l5v_signals.py's per-ticker standardization after _xs_mean_memory. | APPLIED |
| L5NQ-NPR5a | lane L5NQ's settlement, draft | NPR-5 settled: the ruled L5-2.4 (a) defines M2 as line L2's form 'from its three fixed starts', computed by floor_m2 (which takes no start) and by an independent maximization of the same likelihood; a refit of M2 is that estimator. Lane L5VP's own_start refits (l5v_fit_recurrence.py lines 700, 1183) are re-pinned to it. | APPLIED |
| L5NQ-NPR2b | lane L5NQ's settlement, VALUES_SPEC | NPR-2 settled (as L5NQ-NPR2a). | APPLIED |
| L5NQ-NPR3b | lane L5NQ's settlement, VALUES_SPEC | NPR-3 settled (as L5NQ-NPR3a). | APPLIED |
| L5NQ-NPR5b | lane L5NQ's settlement, VALUES_SPEC | NPR-5 settled (as L5NQ-NPR5a). | APPLIED |
| L5V-Q10-A-t1 | ruled text | the Overtoad's ruling L5V-Q10 of 2026-12-20T20:45:42Z | APPLIED |
| L5V-Q10-A-t2 | ruled text | the Overtoad's ruling L5V-Q10 of 2026-12-20T20:45:42Z | APPLIED |
| L5V-Q10-A-t3 | ruled text | the Overtoad's ruling L5V-Q10 of 2026-12-20T20:45:42Z | APPLIED |
| L5F3R2-D1 | consequential | Version line: the second pass. | APPLIED |
| L5F3R2-D2 | consequential | Version line: VALUES_SPEC's second-pass path. | APPLIED |
| L5F3R2-D3 | consequential | Version line: the second pass's provenance (lane L5NQ's settlements and ruling L5V-Q10). | APPLIED |
| L5F3R2-D4 | consequential | Header: the fourth dialog's question and its record. | APPLIED |
| L5F3R2-D5 | consequential | Header: the dialog list and times (dialog 4). | APPLIED |
| L5F3R2-D6 | consequential | Header: dialog 4's answer record. | APPLIED |
| L5F3R2-D7 | consequential | L5-0.7 (1c): the new points of the revision settled by lane L5NQ and ruling L5V-Q10. | APPLIED |
| L5F3R2-D8 | consequential | L5-0.7 (2): VALUES_SPEC's second-pass path. | APPLIED |
| L5F3R2-D9 | consequential | L5-0.7 (2a): the probe now times the fits in JuniperCascor1, by both paths and from the three starts lane L5NQ's NPR-5 settlement fixes, and records the estimate with no threshold (ruling L5V-Q10). | APPLIED |
| L5F3R2-D10 | consequential | L5-0.7 (2b): VALUES_SPEC's second-pass path. | APPLIED |
| L5F3R2-D11 | consequential | L5-1.1 (c): lane L5NQ's NPR-1 sentence and ruling L5V-Q10's text met in one parenthesis and read as one garbled list; the NPR-1 sentence moves after the ruled text (L5F3R2-D12), unchanged in substance. | APPLIED |
| L5F3R2-D12 | consequential | L5-1.1 (c): lane L5NQ's NPR-1 sentence, moved here from inside the list (L5F3R2-D11); where T3.2's own GARCH fits run is left to NEW_POINTS_REV2.txt (NPR2-2). | APPLIED |
| L5F3R2-D13 | consequential | Part 2's preamble: VALUES_SPEC's second-pass path. | APPLIED |
| L5F3R2-D14 | consequential | L5-2.1: VALUES_SPEC's second-pass path. | APPLIED |
| L5F3R2-D15 | consequential | L5-2.4 (b): VALUES_SPEC's second-pass path. | APPLIED |
| L5F3R2-D16 | consequential | Part 12's preamble: the second pass's traceability file. | APPLIED |
| L5F3R2-D17 | consequential | L5-12.1 cross-reference: ruling L5V-Q10. | APPLIED |
| L5F3R2-D18 | consequential | L5-12.2 (4) cross-reference: ruling L5V-Q10 and the NPR-5 settlement. | APPLIED |
| L5F3R2-D19 | consequential | L5-12.5's table, open point P8's row: ruling L5V-Q10 and the NPR-5 settlement refine its text. | APPLIED |
| L5F3R2-D20 | consequential | L5-12.5: ruling L5V-Q10 added. | APPLIED |
| L5F3R2-D21 | consequential | L5-12.5: ruling L5V-Q10 and lane L5NQ's four settlements, none an open point of v0.2. | APPLIED |
| L5F3R2-D22 | consequential | L5-2.4 (b): q's GARCH(1,1) fits no longer run in JuniperRecurrence (ruling L5V-Q10). | APPLIED |
| L5F3R2-S1 | consequential, VALUES_SPEC | Header: the second pass's provenance. | APPLIED |
| L5F3R2-S2 | consequential, VALUES_SPEC | FOR AND AGAINST WHAT: the second-pass draft. | APPLIED |
| L5F3R2-S3 | consequential, VALUES_SPEC | The rulings that shape the values: L5V-Q10 added. | APPLIED |
| L5F3R2-S4 | consequential, VALUES_SPEC | G3: the GARCH fits' environment moves to JuniperCascor1 (ruling L5V-Q10 A); arch no longer used by the values lane. | APPLIED |
| L5F3R2-S5 | consequential, VALUES_SPEC | G6: the probe times the fits in JuniperCascor1 and records the estimate with no threshold (ruling L5V-Q10 A). | APPLIED |
| L5F3R2-S6 | consequential, VALUES_SPEC | V10's tag: the environment (ruling L5V-Q10 A). | APPLIED |
| L5F3R2-S7 | consequential, VALUES_SPEC | V11's tag: the GARCH fits' environment (ruling L5V-Q10 A). | APPLIED |
| L5F3R2-S8 | consequential, VALUES_SPEC | COUNTS BY KIND: the fits' environments. | APPLIED |
| L5F3R2-S9 | consequential, VALUES_SPEC | G3: 'the first to the second' named the two environments; the GARCH fits now run in a separate JuniperCascor1 process (ruling L5V-Q10 A), which needs the same file. | APPLIED |

## R. New points of the third pass

| Row | Requirement | Where the revised draft meets it | Status |
| --- | --- | --- | --- |
| N20 | what the per-ticker train-mean variance forecast, q's denominator baseline, is (lane L5Q11C's follow-up to L5Q11C-4; NEW_POINTS_REV3.txt NPR3-1) | L5-2.4 (b), L5-7.2; VALUES_SPEC V11 | COVERED: NPR3-1 settled from the documents by session 11's orchestrator, one sentence in L5-2.4 (b) and its twin in VALUES_SPEC V11 (`tmp/reeval/s11/npr3_1_draft.json`); corrected in review round 1, the cell read "OPEN: new point NPR3-1" |

## S. The fixes of the third pass

| Fix | Kind | Source | Status |
| --- | --- | --- | --- |
| L5RC-2a | lane L5RC's fix, draft | NPR2-2, settled: L5-1.1 (c) sends to JuniperRecurrence only what needs a package JuniperCascor1 lacks; L5-7.2 makes T3.2's GARCH(1,1) q's; ruling L5V-Q10 places q's in JuniperCascor1. | APPLIED |
| L5RC-2b | lane L5RC's fix, draft | NPR2-2, settled: the probe runs where the fits it times run. | APPLIED |
| L5RC-3a | lane L5RC's fix, draft | L5RC-3: the values lane's fits of q are T3.2's baselines (L5-2.4 (b), L5-7.2) and lie outside the cap (L5-0.7 (2a)). | APPLIED |
| L5RC-3b | lane L5RC's fix, draft | L5RC-3: the same qualification where L5-10.5 lists what BUDGET.md omits. | APPLIED |
| L5RC-4 | lane L5RC's fix, VALUES_SPEC | NPR2-3, settled as wording: three processes after ruling L5V-Q10. | APPLIED |
| L5RC-5 | lane L5RC's fix, VALUES_SPEC | L5RC-5: ruling L5V-Q7 A reads 'where the maxima agree within it and the estimates differ'. | APPLIED |
| L5RC-6 | lane L5RC's fix, VALUES_SPEC | L5RC-6: QUESTIONS_L5V_checked.txt's header: lane L5TQ added L5V-Q8 and L5V-Q9. | APPLIED |
| L5V-Q11-A-draft-t1 | ruled text | the Overtoad's ruling L5V-Q11 of 2026-12-20T22:51:37Z | APPLIED |
| L5V-Q11-A-spec-t1 | ruled text | the Overtoad's ruling L5V-Q11 of 2026-12-20T22:51:37Z | APPLIED |
| L5F3R3-D1 | consequential | Version line: the third pass. | APPLIED |
| L5F3R3-D2 | consequential | Version line: the third pass's provenance (lane L5RC's fixes and ruling L5V-Q11). | APPLIED |
| L5F3R3-D3 | consequential | Header: the fifth dialog's question and its record. | APPLIED |
| L5F3R3-D4 | consequential | Header: the dialog list and times (dialog 5). | APPLIED |
| L5F3R3-D5 | consequential | Header: dialog 5's answer record. | APPLIED |
| L5F3R3-D6 | consequential | L5-0.7 (1c): the second pass's new points settled by lane L5RC and ruling L5V-Q11. | APPLIED |
| L5F3R3-D7 | consequential | Part 12's preamble: the third pass's traceability file. | APPLIED |
| L5F3R3-D8 | consequential | L5-12.1 cross-reference: ruling L5V-Q11. | APPLIED |
| L5F3R3-D9 | consequential | L5-12.2 (4) cross-reference: ruling L5V-Q11. | APPLIED |
| L5F3R3-D10 | consequential | L5-12.5's table, open point P8's row (q): ruling L5V-Q11 refines L5-2.4 (b). | APPLIED |
| L5F3R3-D11 | consequential | L5-12.5: ruling L5V-Q11 added. | APPLIED |
| L5F3R3-D12 | consequential | L5-12.5: ruling L5V-Q11 and lane L5RC's settlements, none an open point of v0.2. | APPLIED |
| L5F3R3-D13 | consequential | Version line: VALUES_SPEC's third-pass path. | APPLIED |
| L5F3R3-D14 | consequential | L5-0.7 (2): VALUES_SPEC's third-pass path. | APPLIED |
| L5F3R3-D15 | consequential | L5-0.7 (2b): VALUES_SPEC's third-pass path. | APPLIED |
| L5F3R3-D16 | consequential | Part 2's preamble: VALUES_SPEC's third-pass path. | APPLIED |
| L5F3R3-D17 | consequential | L5-2.1: VALUES_SPEC's third-pass path. | APPLIED |
| L5F3R3-D18 | consequential | L5-2.4 (b): VALUES_SPEC's third-pass path. | APPLIED |
| L5F3R3-S1 | consequential, VALUES_SPEC | Header: the third pass's provenance. | APPLIED |
| L5F3R3-S2 | consequential, VALUES_SPEC | FOR AND AGAINST WHAT: the third-pass draft. | APPLIED |
| L5F3R3-S3 | consequential, VALUES_SPEC | The rulings that shape the values: L5V-Q11 added. | APPLIED |

## T. The sources of rev6 (lane L5F6's table, its rows kept)

| # | Source | What it settles | Where rev6 carries it | Status |
| --- | --- | --- | --- | --- |
| T01 | Lane L5VC, `tmp/reeval/l5/values_code/NEW_POINTS.txt` (L5VC-N1 to N3) | the choices the values code left open | through rows 2 to 4; header (L5F6-D06), L5-0.7 (1c) (D10), L5-12.5 (D25) | COVERED |
| T02 | Lane L5NT, `tmp/reeval/l5/vc_points/TRIAGE.txt`, as lane L5Q12C corrected it (`q12_check/settled_fixes_draft_checked.json`, `settled_fixes_values_spec_checked.json`) | L5VC-N1: T3.3's feature r_t; L5VC-N2: the builders before the values lane, step (2c); L5VC-N3: no change | L5-7.7, L5-10.3, L5-0.7 (2c) (draft step 1); VALUES_SPEC V3, G6 (VS step 1); L5-2.1 (D16), VS header (V01), G6 (V13) | COVERED |
| T03 | Lane L5Q12C, `tmp/reeval/l5/q12_check/findings.txt` | the corrections above; L5Q12C-1 and L5Q12C-2 raised (rows 5, 6); L5V-Q12 checked | draft steps 1, 2; VS steps 1 to 3 | COVERED |
| T04 | Lane L5V12C, `tmp/reeval/l5/v12_table_check/` (U1 fix as L5Q12C corrected it; `TABLE_checked.json`, d454e6cd...) | V12's statement of T3.3's outcome; the checked table | VS step 2 (V12); L5-0.7 (2b) done (D13), L5-2.7 (D18), L5-10.3 (D24); G6 (V12), V12 (V14) | COVERED |
| T05 | Lane L5ES, `tmp/reeval/l5/e5_span/POINTS.txt`, as lane L5Q13C corrected it (`q13_check/fixes_draft_checked.json`, `fixes_values_spec_checked.json`) | the fit units (L5ES-1a to 1c); T3.4's columns and fits (L5ES-2); L5V-Q13 drafted | L5-7.1, L5-7.4, L5-7.9 (b), L5-9.6 (b) (draft step 3); V3 (VS step 4); L5-12.5 (D25) | COVERED |
| T06 | Lane L5ES `CODE_IMPACT.txt`; lane L5TS `CODE_IMPACT.txt` | the code changes the builders need | L5-0.7 (2c) names both (D14); G6 (V13) | COVERED (the builders were made by lane L5VC6 before the values lane's run of record: L5-0.7 (2c) in v0.4; corrected in review round 1, the cell read "code not yet written") |
| T07 | Lane L5Q13C, `tmp/reeval/l5/q13_check/findings.txt`; `fixes_O1_O2_draft_checked.json` | O1 (T3.1 (i) draws no sign), O2 (T3.1 (iv) penalty split); L5V-Q13's fourth candidate and its stated consequences (L5Q13C-2) | L5-7.7, L5-1.14 (draft step 4); consequences in L5-7.9 (c) (D22), L5-9.4 (b) (D23); L5-7.9 (c) wording (D21, from L5Q13C-7 (b)) | COVERED |
| T08 | Lane L5TS, `tmp/reeval/l5/t33_sign/POINTS.txt`; `fixes_draft.json`, `fixes_values_spec.json` | T3.3's forecast sign; ruling L5V-Q12 per fold | L5-7.7, L5-7.4 (draft step 5); V3 (VS step 5); L5-12.5 (D25) | COVERED |
| T09 | The Overtoad's ruling L5V-Q12 of 2026-12-21T14:18:32Z (`tmp/reeval/s12/ANSWERS_L5V_dialog6.txt`, A) | T3.4's arms' in-span coordinates | L5-7.4 (draft step 2); V3 (VS step 3); header (D01, D02, D05, D06), L5-0.3 (a) (D09), L5-12.5 (D25); VS rulings list (V06), V4, V6, V13 depends (V09 to V11) | COVERED |
| T10 | The Overtoad's ruling L5V-Q13 of 2026-12-21T21:17:15Z (`tmp/reeval/s12/ANSWERS_L5V_dialog7.txt`, B; text `tmp/reeval/s12/QUESTIONS_L5V_Q13_asked.txt`) | the pooled design's idiosyncratic arm | L5-7.7, L5-4.4 (b), L5-7.9 (c) (draft step 6); L5-4.4 (b) wording (D19); per-ticker consequence L5-7.7 (D20); L5-7.9 (c) (D21, D22); L5-9.4 (b) (D23); V3 (VS step 6; V07, V08); V4, V6, V13 (V09 to V11) | COVERED; one point OPEN (L5V-Q14 in `NEW_POINTS_REV6.txt`) |
| T11 | `tmp/reeval/s12/pooled_calendar_check.json` | the pooled tickers share one calendar at both look-backs | L5-0.7 (2a) done (D12) | COVERED |
| T12 | `tmp/reeval/s12/timing_probe_of_record.json`, `TIMING_PROBE_ESTIMATE.txt` | the timing probe of record, its estimate | L5-0.7 (2a) done (D12), L5-10.3 (D24), G6 (V12); no figure quoted | COVERED |
| T13 | `COMMON_RULES_S13.md` (rev6's paths; the citation form; juniper-ml#3061) | paths of rev6; how the rulings are cited | every VALUES_SPEC reference (D03, D11, D13, D15 to D17); header (D04, D06); VS (V02, V03) | COVERED |
| T14 | This lane's own record (`TRACEABILITY_v0_3_rev6.md`) | Part 12's list of traceability records | Part 12's opening (D26) | COVERED |

## U. The sources after rev6: rev7, rev8, rev8f, v0.4 and its pass for ruling L5V-Q19 (added in review round 1)

| # | Source | What it settles | Where v0.4 carries it | Status |
| --- | --- | --- | --- | --- |
| U01 | the Overtoad's ruling L5V-Q15 of 2026-12-24T00:54:06Z (A; post hoc, PR-0.5); `tmp/reeval/l5/q15_check/candidate_fixes_checked_v2_A_draft.json` and its VALUES_SPEC twin | which noise floor q reads | L5-2.4 (b); VALUES_SPEC V11, G2; header; L5-12.5 | COVERED |
| U02 | lane L5Q15C's settlement L5Q15C-1 (`tmp/reeval/l5/q15_check/settled_fixes_draft_checked.json`) | the noise floor q reads is NF_h as its own comparison decided it; a q that reads a withheld NF_h is withheld | L5-2.4 (b); VALUES_SPEC V11 | COVERED |
| U03 | lane L5R7C's settlement of lane L5F7's new point NPR7-1 (`tmp/reeval/l5/rev7_check/fixes_draft_checked.json`) | the point NF_h's own comparison prints where its two fits agree | L5-2.4 (b); VALUES_SPEC V10, V11; L5-12.5 | COVERED |
| U04 | the Overtoad's ruling L5V-Q16 of 2026-12-24T10:25:30Z (A; post hoc, PR-0.5); `tmp/reeval/l5/q16_check/candidate_fixes_checked_A_draft.json` and its VALUES_SPEC twin | q's duplicate judged by its parts | L5-1.11; VALUES_SPEC G2, V11; header; L5-12.5 | COVERED |
| U05 | the Overtoad's ruling L5V-Q17 of 2026-12-26T14:12:44Z (A; post hoc, PR-0.5), on lane L5F8's new point NPR8-1; `tmp/reeval/l5/q17_check/candidate_fixes_Q17_checked_A_draft.json` and its VALUES_SPEC twin | which of q's two values, and m_U3's, is printed | L5-1.11; VALUES_SPEC V11; header; L5-12.5 | COVERED |
| U06 | lane L5R8FC's settlement of lane L5F8F's new point NPR8F-1 (`tmp/reeval/l5/rev8f_check/fixes_npr8f1_draft.json`) | the implementation whose result every other duplicated value prints, its remainder left proposed | L5-1.11; VALUES_SPEC G2; L5-12.5 | COVERED (the remainder: the next row) |
| U07 | the Overtoad's ruling L5V-Q18 of 2026-12-27T01:13:23Z (A; post hoc, PR-0.5); `tmp/reeval/l5/q18_check/candidate_fixes_Q18_checked_A_draft.json` and its VALUES_SPEC twin | the implementation whose result V1, V3 to V7, V9, V12 and V13 print; a later stage reads the printed value | L5-1.11; VALUES_SPEC G2; header; L5-12.5 | COVERED (the archived question names two files for candidate A; the checked one is the record: review round 1, lane T's T-8) |
| U08 | lane L5N6's settlement of lane L5VC6's new point L5VC6-N1 (`tmp/reeval/l5/vc6_points/fixes_draft.json`) | V12's metric match, moot at the checked table | L5-2.7; VALUES_SPEC V12; L5-12.5 | COVERED |
| U09 | lane L5R6C's settlement of the drafted question L5V-Q14 (not asked) | T3.1's (i) and T3.3's lag-1 autocorrelation read per ticker | L5-7.7; header; L5-12.5 | COVERED |
| U10 | the values lane's run of record, 2026-12-26 to 2026-12-27 (`tmp/reeval/l5/values_run2/`; `values.json`, sha256 26a49db3...), entered by lane L5F9 (`tmp/reeval/l5/v0_4_edit/CHANGES_v0_4.md`, `VALUE_MAP.json`) | Part 2's values, printed | the sentence before L5-2.1; L5-2.1 to L5-2.7; L5-0.7 (2), (3); L5-11.1 | COVERED |
| U11 | the Overtoad's ruling L5V-Q19 of 2026-12-29T02:07:18Z (A; post hoc, PR-0.5, after the values were printed), on lane L5F9's new point NPV4-1 as lane L5V4C's L5V4C-1 widened it; `tmp/reeval/l5/q19_check/candidate_fixes_Q19_checked_A_draft.json` | how the verdicts read a unit where q and m_U3 are at or below 0 | L5-6.5; L5-2.4 (b), the paragraph after its table; header; L5-12.5 | COVERED |
| U12 | lane L5V4C's settlement of lane L5F9's new point NPV4-2 (`tmp/reeval/l5/v0_4_check/findings.txt`, section 5) | q above 1 in one unit: no rule bounds q | L5-2.4 (b), the paragraph after its table; L5-12.5 | COVERED (the conclusion; its printed reason, "no verdict reads m_U3", is corrected by review round 1: lane T's T-1 and the findings merged with it, lane L5RT1's disposition) |
| U13 | lane L5V4C's settlement of NPV4-3 (the same file) | p_h, and so SESOI_U1,h and SESOI_U5,h, equal to 0 in two cells | the sentence after L5-2.2's table; L5-12.5 | COVERED (settled without the Overtoad: review round 1, lane T's T-10, lane L5RT1's disposition) |
| U14 | lane L5V4C's settlement of NPV4-4 (the same file) | the printed endpoints that are weakly identified, named | L5-2.4 (b), the paragraph after its table; L5-1.11; L5-12.5 | COVERED |
| U15 | lane L5V4C's settlement of NPV4-5 (the same file) | a value with no row of Part 2 is in the reviewed text through `values.json`'s sha256 | L5-0.3 (a); L5-12.5; no text of its own | NOT APPLICABLE (a reading of L5-0.3 (a); no text) |
| U16 | lane L5V4C's settlement of NPV4-6 (the same file) | `values.json` records the revision it was computed from, v0.3 rev8 | L5-2.1; VALUES_SPEC OUTPUT; L5-12.5 | COVERED |
| U17 | lane L5V4C's settlement of NPV4-7 (the same file) | `values.json`'s bytes are installed unchanged | L5-0.3 (a); L5-12.5; no text of its own | NOT APPLICABLE (a landing matter; no text; review round 1, lane B's M8 and B-11) |
| U18 | lane L5F10C's settlement of lane L5F10's new point NPV4Q19-1 (`tmp/reeval/l5/v0_4_q19_check/SETTLEMENT_NPV4Q19_1.txt`) | E3's presence at a unit where q is at or below 0 | L5-9.3 (a); L5-2.4 (b), the paragraph after its table; L5-6.5; L5-12.5 | COVERED |

## Counts

Requirement rows (sections A to I, N, P and R): 203; COVERED 193, NOT APPLICABLE 10, OPEN 0. The third revision's table counted 203 rows with one OPEN (row N20), now COVERED. Row ids repeated in those sections: 0.
Source rows (sections T and U): 32 (14 of rev6, 18 added); COVERED 30, NOT APPLICABLE 2, OPEN 0.
Sections J to M, O, Q and S list the fixes of each pass as their tables gave them and are not requirement rows.
Tallied from the rows above by `2026-12-29_l5rt2_traceability.py`.
