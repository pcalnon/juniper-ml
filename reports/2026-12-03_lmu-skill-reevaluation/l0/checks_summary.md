# L0-N numeric checks N1 to N8: results against the pre-registered gates

**Project**: juniper-ml (LMU skill-study reevaluation arc, line L0, numeric half L0-N)
**Author**: Paul Calnon
**Created**: 2026-12-03 (UTC)
**Status**: line output, awaiting the L0 result review (plan Part 5: three lanes); not reviewed
**Pre-registration**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.0, sha256 `8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba` (every script refuses on a mismatch and every output records it)
**Scripts**: `util/ad-hoc/2026-12-03_lmu_reeval_l0_checks.py` (sha256 `375805ba5b201c2b20499b20950a9fdb751f7afd5aacd38984cb542c89249eaf`), `util/ad-hoc/2026-12-03_lmu_reeval_l0_n8_recompute.py` (sha256 `63eb05ff8435585ba06f92aef80e312d9c75e8f519214ad98994bec590e9ee52`)
**Decision rules written before any result was read**: `tmp/reeval/l0n/DECISION_RULES.md` (sha256 `9f043451efd2eddb69c60eeb823e983e80de024c6a6ec21816ba77b485879e07`; gitignored scratch, copied into the N8 output's record)

Gates (PR-6.3): normwise or signal-relative error <= 1e-12 FAITHFUL, <= 1e-6 ADEQUATE, > 1e-6 DEFECT; a column whose reference cross-window std is below 1e-8 of its feature's mean |level| is numerically constant (reported, not graded). No tolerance here is taken from the errors of the system under test.

## Results against the gates

| Check | What | Gate (PR-6.3) | Result | Output | sha256 |
| --- | --- | --- | --- | --- | --- |
| N1 | A, B against equation (2), d 1 to 64 | exact | PASS: every entry equal, both paths (FAITHFUL) | `reports/2026-12-03_lmu-skill-reevaluation/l0/n1_matrices.json` | `5223dc80777a50462fd7fa9d272b4c22291cc4bded724c611f9e4c9447056eea` |
| N2 | transfer function against the [d-1/d] Pade of exp(-theta s); theta' = 0 against 1 | exact rational, or per-coefficient relative <= 1e-12 | paper's mathematics FAITHFUL (exact, d 1 to 64; point evaluation agrees d <= 40); model decode_weights(1.0) FAITHFUL (max 6e-16 per coefficient); pre-stated exactness of the model's float decode_weights(0.0) FAILS from d 5 (POST HOC: per weight 2.3e-14, FAITHFUL) | `reports/2026-12-03_lmu-skill-reevaluation/l0/n2_transfer_function.json` | `c63e33de26b13292d750f59b540664347af0f454f76ee27c0ebb1c6bcba6f683` |
| N3 | step_matrices against mpmath expm of the augmented system | normwise relative | FAITHFUL to d 8; DEFECT from d 20 (1.3e-06); study points: d 24 0.00024, d 32 0.11 (DEFECT), d 16 5.5e-09 (ADEQUATE); 'Practical range ~4..64' fails at d 20 to 64 | `reports/2026-12-03_lmu-skill-reevaluation/l0/n3_step_matrices.json` | `640bde58507d54f34aa6a71a2e004d3c2850c95b4a26c48742a2fbe5bf1fcde9` |
| N3-c | 'Abar is a contraction' (J11) | descriptive (docstring claim) | false in the 2-norm from d 3; every eigenvalue's real part negative: True | `reports/2026-12-03_lmu-skill-reevaluation/l0/n3_contraction.json` | `1595cedf695934b406ff3859b819a2e34544885c55b6877f587ed74e6403f00a` |
| N4 | rollout_batch against an exact fixed-point reference | N3's gates, normwise and per column | normwise DEFECT from d 19; per column DEFECT from d 8; d 16: normwise 1.9e-08, per column 0.0015 (DEFECT) | `reports/2026-12-03_lmu-skill-reevaluation/l0/n4_rollout.json` | `dec0a2666f74ff813a42eb8bceb1c7fc191afa4a295abf1550247bae1efd6c1a` |
| N5 | drive timing, gather, DC group delays | exact | PASS: impulse at the readout step leaves the state exactly 0, the step before does not (every case); gather exact; group delays tabulated | `reports/2026-12-03_lmu-skill-reevaluation/l0/n5_drive_timing.json` | `1d9a6ac3664e7dc5eb89e6fd2b4b66bb2815995e1e1c779157a211ebbe14d3ac` |
| N6 | delay reconstruction, band-limited white noise | reference falls with d; model = reference within N3's gates to a reported d | falls with d: False (1 pair); model within ADEQUATE to d 16, FAITHFUL to d 4 | `reports/2026-12-03_lmu-skill-reevaluation/l0/n6_delay_reconstruction.json` | `1af36b8c91908762af90baa2eedc1a11fac611d2ef00090dc00b6130318a1a9d` |
| N7 | the study's operating points | descriptive | 97 tables (d, theta, look-back); declared time_unit 'steps', dt and theta in calendar days | `reports/2026-12-03_lmu-skill-reevaluation/l0/n7_operating_points.json` | `a1c9775396787747184aed6d1ac3e5b7091896e3975511e25d7c90bde6de16b6` |
| G1 input | cell grade per (d, theta, dataset, input set) | N4's rule on the cell's inputs | 1004 cells (4960 records): {'ADEQUATE': 495, 'DEFECT': 137, 'FAITHFUL': 372} | `reports/2026-12-03_lmu-skill-reevaluation/l0/cell_grades.json` | `1317b7fc8eff209c341dd409f3a5d410c54b7f5c79c4f351f86f0d1f4d54f4c4` |
| N8 | recompute DEFECT cells with the reference memory | PR-6.5 | {'RECOMPUTED': 674}; study statements changed: True (cells by (c): 42; trends: 4; stated comparisons: 3) | `reports/2026-12-03_lmu-skill-reevaluation/l0/n8_recompute.json` | `23f523a554b7888c0022fd1e395278bffe5f289a11cd0f475abeacb91586a40f` |

Each output JSON records the environment (activate()'s record: the pins, interpreter, BLAS threads), the pre-registration's path, sha256 and version, the script's sha256, the decision rules and its CPU seconds.

## Result review (2026-12-03)

The L0 result review (three lanes; section 13 of
`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-VS-VOELKER-2019-IMPLEMENTATION-AUDIT.md`) corrected this body where
its findings say so. The header and the table above are generated by the checks script, which is unchanged (its
sha256, recorded in every output, still holds), so three cells stand as generated and are corrected here:

- N2: the POST HOC per-weight reading is not PR-6.3's per-coefficient gate, which the theta' = 0 decoder fails too
  (orders 1 to d - 1 at 2.6e-19 where exactly 0; order d's relative error above 1e-12 from d 9), so P3 stays
  DEFECT, LOW (R-10, L0R-A-6).
- N3: "fails at d 20 to 64" holds at every tested d (20 to 32, 48 and 64; R-15).
- N6: "(1 pair)" is the one rising pair beyond 1.5x the sampling floor; there are 31 rising pairs, 30 of them within
  1.5x the floor and exempt by `DECISION_RULES.md`'s pre-stated rule. The code tests the exemption on the smaller-d
  error where the rule words it on the larger, with the same outcome here; to be aligned on any re-run (R-13).

The header's status predates the review.

## Headline numbers, each with its independent second path

- **N1** (A, B, d 1 to 64): the paper's integers from equation (2) equal the model's float entries exactly; a
  second, vectorised index-grid implementation agrees with both. `n1_matrices.json`.
- **N2** (equations (2) and (3) together): with the paper's decoder, C (xI - A)^-1 B has the Taylor moments of the
  [d-1/d] Pade approximant of exp(-x) at orders 0 to 2d+1 exactly, d 1 to 64 (the classical closed form, derived
  independently of A and B); second path: exact point evaluation at x = 1..2d agrees for d <= 40. The theta' = 0
  decoder gives 1 + O(x^d) exactly for every d (order d: -1/60 at d 3, -1/840 at d 4). The model's
  `decode_weights(1.0)` passes PR-6.3's float alternative (6.0e-16 per coefficient at worst). The pre-stated exactness
  criterion for the model's float `decode_weights(0.0)` fails from d 5 (numpy's Legendre evaluation rounds): POST
  HOC, its per-weight relative error against equation (3) is at most 2.3e-14. A float64 moment leg (reported, not
  graded) loses all accuracy by d 32: the exact leg is the gate of record. `n2_transfer_function.json`.
- **N3** (step matrices against mpmath at 36 + |log10 ||Abar|| | digits): FAITHFUL to d 8 (2.2e-13), ADEQUATE d 9
  to 19 (4.9e-7 at d 19), DEFECT from d 20 (1.3e-6), 2.2e-4 at d 24, 9.5e-2 at d 32, 33 at d 48, 0.65 at d 64, 1.3 at
  d 100 (worst over dt/theta 1e-4 to 10). At the study's own 276 (d, dt, theta) points: d 24 2.4e-4 and d 32 0.106
  (DEFECT), d 16 5.5e-9 and d 12 1.8e-11 (ADEQUATE), d <= 8 FAITHFUL. Second path: scipy.linalg.expm of the same
  augmented system agrees with the mpmath reference to <= 6.9e-13 for dt/theta <= 1 at every d to 100 (it loses
  accuracy only at dt/theta 10, as the plan predicted); the reference converged (changes < 1e-41 at +20 digits).
  cond(V) 3.4e3 (d 8), 1.1e8 (d 16), 4.0e12 (d 24), 8.5e14 (d 32); numpy's SVD condition number and
  ||V|| ||Vinv|| (the model's own inverse) agree to two digits up to d 32. The imaginary part `.real` discards
  reaches 1.3e-6 of the real part at d 20, 3e-4 at d 24 and 0.05 at d 32. The docstring's "Practical range ~4..64"
  fails at every tested d from 20 to 64 (20 to 32, 48 and 64). `n3_step_matrices.json`.
- **N4** (rollout_batch against an exact fixed-point reference, five gap patterns, float32 inputs at the study's
  scales): normwise ADEQUATE through d 18 (1.4e-7), DEFECT from d 19 (1.1e-6), 3.2e-4 at d 24, 0.21 at d 32. Per
  column: DEFECT from d 8, entirely on the constant 28.69 channel (1.4e-6 at d 8, theta 21; 1.5e-3 at d 16), whose
  columns vary across windows only through the window's elapsed time and sit just above the 1e-8 constancy
  threshold; every varying channel stays ADEQUATE at d 16 (<= 2.7e-7). The normwise maxima at d <= 6 (up to 9e-12)
  come from near-zero states of the zero-mean return channel. Second path: the float64 reference legs (row and
  column roll-out orders) are within 2.7e-13 normwise and 3.3e-8 / 1.2e-7 per column of the exact reference, and N7's
  float64 procedure reproduces the exact per-column grade in all 425 of N4's graded cases, its worst ratio within
  0.7% wherever the ratio exceeds 1e-7 (two digits, not four: R-7). `rollout` differs from `rollout_batch` by up to
  3.8e-8 at d 16 and 1.06 at d 32 (7.6e-9 and 0.19 at theta 44 on irregular gaps; R-6; consistency leg only). An interior zero gap: rollout_batch
  drops the preceding observation exactly (a perturbation of 1000 leaves the output unchanged); rollout refuses it.
  `n4_rollout.json`.
- **N5** (drive timing): an impulse at the readout step leaves the readout state exactly 0, one at the step before
  does not, with no seq_lengths, with seq_lengths and zero-gap padding, and with a readout mask (the code half of O3:
  the memory read at the readout step excludes that step's observation); the gather equals an independent
  per-window, per-feature indexing exactly. DC group delay of the theta' = theta decoder at unit gaps: theta + 0.5
  steps under the model's drive and theta - 0.5 under equation (4)'s, within 0.16 steps (theta 5) and 0.012 (theta
  91); closed form and direct summation agree within 1e-9. `n5_drive_timing.json`.
- **N6** (delay reconstruction, dt/theta 1e-3): the model equals the reference within ADEQUATE up to d 16 and
  FAITHFUL up to d 4 (worst 4.5e-6 at d 20; 0.74% to 24.6% at d 28 and 1.6% to 88.2% at d 32: R-5). The pre-stated
  "reference error falls with d" fails at one pair beyond 1.5x the sampling floor (31 rising pairs in all, 30 within
  1.5x the floor and exempt by the decision rules: R-13): theta*omega 8, theta' = theta, d 8 to 12 (0.799 to 0.823),
  where the memory does not resolve the signal at either d (reported as a failure of the pre-stated rule, not
  reinterpreted). The exact LMU's expected error falls there (0.899 to 0.814), so the rise is the single noise
  realisation's (L0R-A-7). The docstring's e_reg 0.035
  equals its grid's half-sample floor at every d from 4 to 24. `n6_delay_reconstruction.json`.
- **N3-contraction** (the docstring's "Abar is a contraction", J11): false in the 2-norm from d 3. Numerical
  abscissa of A +0.655 (d 3), +32.3 (d 16), +130.4 (d 32); max over h of ||expm(A h)||_2 1.089 (d 3), 1.154 (d 4),
  1.351 (d 8), 1.607 (d 16), 1.915 (d 32), 2.282 (d 64); every eigenvalue's real part negative (stable). Second path:
  mpmath at 40 digits agrees to four digits at every maximiser. `n3_contraction.json`.
- **N7** (operating points): 44 datasets, dt only 1, 2, 3 or 4 calendar days, no interior zero gap; 276 distinct
  (d, dt, theta) points (graded in N3: d 24 and 32 DEFECT there). The declared `time_unit` is 'steps' for the model
  the app builds (`make_model` -> `build_lmu_regressor`; no app file mentions `time_unit`), while dt and theta are
  calendar days. `n7_operating_points.json` (shape below).
- **G1 input** (cell grades, N4's rule on each cell's own inputs): 1,004 cells (4,960 records): FAITHFUL 372 (960
  records), ADEQUATE 495 (3,326), DEFECT 137 (674). d <= 6 FAITHFUL; d 8: 180 FAITHFUL, 12 ADEQUATE; d 12 ADEQUATE;
  d 16: 459 ADEQUATE, 89 DEFECT; d 24 and d 32: every cell DEFECT (normwise about 2e-4 and 0.15). The 89 d 16 DEFECTs
  are per-column only (normwise about 6e-9), on raw inputs, 87 at theta below the window span and two at the data-driven theta (one on fold 0's
  training rows, one, `aapl_2015-2022_lb256`'s `cost_basis` column at 1.3e-6, on fold 1's: R-8),
  worst columns `total_shares` (50 cells), `cost_basis` (29), `week52_low` (6), `week52_high` (4), ratios
  1.0e-6 to 0.067 (`week52_low` order 1, megacap5 2017-2024 look-back 64, theta 21, fold 0's training rows). Second path: the order-B float64 reference (column roll-out, scipy matrices) differs from order
  A by at most 2.3e-7 (signal-relative) on any graded column; the one DEFECT cell whose worst column is reference-limited is that 0.067 cell (legs 2.3e-7 apart), so its grade stands.
  All 4,960 records' theta resolutions were re-derived (fold medians) and match the stored diagnostics.
  `cell_grades.json`.
- **N8** (PR-6.5): 674 records (every record of the 137 DEFECT cells; the brief's d 24 / d 32 sweep cells among
  them), each reproduced bit for bit through the harness's sweep path (every fold r2 and every stored result key but
  `seconds`), then recomputed with the reference memory: 1.08 CPU hours (the plan estimated 7.6 from the study's
  stored timings; none was skipped under the 6-hour cap). A.6 flips: 0. Cells whose cv_r2 or pooled R2 crosses 0: 0.
  Study statements that change under PR-6.5:
  - F.2 "At d 32 AAPL drops to -0.0108 (2 of 4 datasets > 0)": the AAPL d 32 mean is +0.0019 recomputed (count 2 of
    4 unchanged; the pools +0.1068 and +0.1132 against +0.1051 and +0.1126). Counted changed here by applying rule
    (c)'s margin to a 4-dataset mean, a test PR-6.5 does not state; under PR-6.5 (b)'s count-or-direction test the
    statement holds, so two statements change, not three (R-1);
  - E.2 "clamp + const_guard + null_abstain ranges from -0.036 (d 24) to -40.65 (d 1)": the worst d row is now d 32
    at -316.7 (two `sector5_2017-2024_lb32` cells blow up in folds 3 and 4, to -1.3e4 and -6.1e3; their two reference
    legs differ by only ~3e-12, so the blow-up is the clamp readout's on the correct memory);
  - E.2 "all three together beat the pair on ... every d": 9 of 10 d rows (d 32 fails; 13 of E.2's 20 rows, every
    theta row unchanged: R-14);
  - (c) 13 of 69 affected 12-dataset means move beyond max(0.005, 0.1 |mean|), 12 of them worse on the reference
    memory: S4's two d 32 rows (-0.060 to -0.070 each), S4b's two d 32 rows (-0.095 and -0.041 to about -317), and
    9 d 16 rows: S1's theta 5 and 10 rows (-3.3e11 to -1.1e27; -4.2e11 to -4.0e13), `std_guard` at theta 5 and 10
    (-1.2e11 to -1.1e27; -4.4e11 to -4.0e13), the three multi-theta rows (-1.2e12 to -4.1e23, -6.1e12 to -4.6e24,
    -1.1e12 to -4.4e23), clamp-features (-63.6 to -96.9) and, the one that improves, E.1's `null_abstain` at theta 5
    (-3.3e11 to -0.42). Eleven are blow-up means; the nine d 16 ones had no second path and are reference-limited
    (R-9, L0R-A-12). 42 cells change (23 by (c), 19 by the blow-up rule).
  Unchanged: every d trend's argmax (C.2 d 1 best; F.2's optimum in d 2 to 8), F.2's stated decline past the optimum,
  "dm_t falls from +3.86 at d 1 to +2.67 at d 32" (+2.81 recomputed), "d 16 below the best of d 2 to 8 on 12 of 12",
  C.2's d range, E.2's guard-pair range. Second path (the model's own fit / predict, `rollout_batch` replaced by a
  column-form scipy-matrix reference, cells fixed by rule before running): d 24 and d 32 agree to 2.2e-16 in every
  fold r2; the d 16 multi-theta RFF cell differs by 4.2e-5, OUTSIDE the pre-stated tolerance (1e-8 + 1e-6 |r2|):
  its two reference legs differ by 6.4e-8 of a near-constant column's spread, which its out-of-support standardised
  columns amplify; 4.2e-5 is a hundredth of PR-6.5's smallest margin. `n8_recompute.json`.

## For the adjacent arc (R1, R3)

- R1 assumes a rounding floor near 1e-8 of a feature's scale. Normwise, the eigen route passes it at d 17 (N3
  3.7e-8; N4 1.2e-7). Per column it fails much earlier for near-constant columns that sit ABOVE the 1e-8 threshold:
  noise above 1e-6 of their spread from d 8 on synthetic inputs (N4) and in 89 of the study's d 16 cells (N7); no
  1e-8 guard sees these columns.
- R3: the read at the readout step excludes that step's observation exactly (N5); DC group delay theta + 0.5 steps
  under the model's drive against theta - 0.5 under equation (4)'s; an interior zero gap drops the preceding
  observation (N4; none occurs in the study's data); the declared time_unit is 'steps' for calendar-day dt (N7).

## Output shapes

- `n7_operating_points.json` (line L3's figure V4): `result.tables` is a list of `{d, theta, lookback,
  time_unit_declared, time_unit_of_dt_and_theta, z_per_mode: [{dt, dt_over_theta, re_z_min, re_z_max, abs_im_z_max,
  n_modes_decayed_within_step, n_modes}], rows: [{dataset, kind, input_set, cell_grade, normwise_max, normwise_grade,
  per_column_worst, per_column_grade, per_column_worst_set, n_windows_pool, n_constant_columns, constant_columns
  {feature: orders}, n_defect_columns, defect_columns {feature: orders}}]}`, one per (d, theta, look-back) the study
  used (97 tables); `result.datasets` holds each dataset's dt distribution, elapsed days and raw input scales;
  `result.time_unit_check` the declared unit. Written compact (no indentation) to stay under the repository's
  1,000 KB file limit.
- `cell_grades.json` (gate G1): `result.cells`, one per (dataset, kind, input set, d, theta as configured), with
  `grade`, the worst normwise and per-column values and where they occur, counts, N3's grade at the cell's points and
  `records` as `[results file stem, 0-based line, block]` into `reports/2026-12-01_lmu-equities-skill-study/results/`;
  `result.shape` restates this.

## Labelled post hoc, deviations and limits

- POST HOC: N2's per-weight and per-coefficient float assessment of the model's `decode_weights(0.0)` (the pre-stated
  exactness criterion's FAIL stands in `pass`).
- Decided after N1 to N6 but before any N7 or N8 number (the decision-rules addendum, timestamped): N8's (c) applied
  to every 12-dataset mean a recomputed record enters, and F.2's "past the optimum" read as a decline at every
  consecutive d beyond 8.
- N2's second path (point evaluation) covers d <= 40; above, the exact moment proof stands alone. K3's `PadeDelay` leg
  was not attempted (no supported Python; line L4's to try).
- N6's pre-stated monotonicity rule fails at one pair; not reinterpreted.
- CPU accounting: `getrusage` does not see the forkserver workers, so each output's `cpu_seconds` covers its main
  process only; the totals below sum the per-task timings of single-threaded workers.
- Provenance: every output was regenerated under the frozen final scripts (`tmp/reeval/l0n/frozen_scripts.sha256`; each output records them, hashed at module
  load). N7's full grading ran under an earlier version (snapshot `tmp/reeval/l0n/snapshots/checks_327195c31de1bbf9.py`);
  a re-run of its 48 d 24 and d 32 cells under the final script reproduced every cell result exactly (48 of 48, tmp/reeval/l0n/n7_graded_d24_32.json against n7_graded.json); N8's records ran under the N8 script and checks module recorded in each row.

## CPU

Per-task timings (single-threaded workers, at most 4 at a time): N3 0.32 h per run (three runs), N4 0.27 h per run (three runs), N7 0.97 h (+0.07 h for the final spot check), N8 1.08 h (+0.005 h for the second path), N1, N2, N5, N6, the contraction check and the budget probe a few minutes each: about 4.2 CPU hours in all. N8 stayed far under its 6-hour cap.

## Validation record

Left for the L0 result review (plan Part 5: three lanes).

