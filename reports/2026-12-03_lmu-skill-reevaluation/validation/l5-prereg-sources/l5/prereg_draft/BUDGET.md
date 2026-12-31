# Budget for line L5's design as drafted in v0.1 (T1.2 and T1.3 recomputed; the rest where a figure is on record)

Lane L5D, session 9, third run, 2026-12-13 (UTC). The design: `tmp/reeval/l5/prereg_draft/l5_preregistration_DRAFT_v0_1.md` (L5-4.7's blocks, L5-5.1, L5-6.7, L5-10.5). Every figure is CPU time at one BLAS thread; wall time is CPU / 4 at the four-process cap (L5-1.2). No timing probe was run for this file: every per-unit figure below is on record, and every extrapolation is this draft's, labeled, for L5-10.4's timing probes to replace before the first heavy run.

## 1. Figures on record

| Figure | Value | Source |
| --- | --- | --- |
| One cross-validation with cached memory blocks (one readout fit per fold), one ticker, one BLAS thread | 0.014 to 0.16 s (linear readouts at the low end, RFF at the high end) | lane D-B's probe, as the plan quotes it (`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md`, Part 10, T1.2 row) |
| RFF on a five-ticker pool | about 0.6 s per cross-validation | the same row (lane D-B's estimate) |
| Lane D-B's smaller design | 20 to 40 CPU hours for about 300,000 cross-validations (12 datasets x 12 levels x 200 repetitions x 5 configurations x 2 structures plus the null arm) | the plan's Part 10 (T1.2 row) and Part 4.8 |
| A full harness cross-validation (memory built) on the sweep path | 0.7 to 8 s | the plan's Part 4.8 (N8's and LD's recomputations) |
| A full cross-validation, LD's recomputations | 2.8 CPU-s (241 worker CPU-s for 85) | the LD note (`notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md`) |
| A study record recomputed on N3's reference memory (d 16 to 32) | about 5.8 s (674 records in 1.08 CPU hours) | `reports/2026-12-03_lmu-skill-reevaluation/l0/checks_summary.md` (N8); this draft's division |
| N3's reference step matrices, per point (mean of `points[].seconds`) | 0.26 s at d 16, 0.83 s at d 24, 1.9 s at d 32, 17 s at d 64, 67 s at d 100 (medians 0.25, 0.66, 1.55, 11.6 and 48.9 s) | `reports/2026-12-03_lmu-skill-reevaluation/l0/n3_step_matrices.json`, computed from the file by this lane |
| Mackey-Glass training | 5.35 to 6.01 s per epoch on CPU; 45 to 50 minutes per 500-epoch run (unmeasured for TensorFlow 2.19 in float64, likely slower); the shared T2.1 and C5 (i) set (two K1 configurations and rungs (4) to (7), three seeds each) of the order of 15 CPU hours before any configuration search | the plan's Part 4.8 |
| Line L2's size simulations | about 3.7 CPU hours, and 1.7 for its review's revision | the L2 note's D4.7 |

Extrapolations (this draft's, each to be replaced by a timing probe): a linear readout's fit on a five-ticker pool costs five times a single ticker's (0.07 s; linear in rows), on the 20-ticker pooled design four times a pool's (0.28 s); a readout fit at d 32 costs twice its d 16 cost (twice the memory columns); E5's non-tree predictors cost at most a linear LMU readout's fit (they have at most 21 features against 240), an upper bound.

## 2. T1.2 (L5-4.7's blocks)

Repetitions per (configuration, dataset, structure or arm): the upper count U = 5,800 cross-validations = 19 non-zero levels x 200 (11 base, 2 extension, at most 6 value levels: L5-4.3) + 1,600 for the duplicate run (2 bracketing levels and at most 6 value levels, x 200: L5-1.11) + 400 for the null arm and its duplicate (L5-4.5); the lower count L = 3,400 = 13 levels x 200 (11 base, 2 value levels, no extension) + 400 duplicate + 400 null. Block B carries no null arm of its own (U - 400, L - 400). The level-0 run (one per cell) and the oracle arms (no fit) are negligible.

| Block | Cells | Upper (U), CPU h | Lower (L), CPU h |
| --- | --- | --- | --- |
| A | 5 configurations (2 RFF, 3 linear) x 20 datasets (4 single-ticker, 16 pools), in span, h 1 | 38.7 | 22.7 |
| B | 5 configurations x D's 12 (4 single, 8 pools) x 2 structures (i.i.d., non-linear) | 38.2 | 21.2 |
| C | rows (a), (c) RFF and (d) linear x 12 datasets with ruled columns (4 single, 8 pools) | 18.5 | 10.9 |
| D | rows (a), (c), (d) at d 32 on N3's reference memory x 20 datasets, plus 12 on ruled columns (fits at 2x) | 106.8 | 62.6 |
| E | O3 arm: rows (a), (c) RFF, (d) and `returns_min` linear x D's 12 x 2 alignments | 39.0 | 22.9 |
| F | representation arm: rows (a), (c), (d) x D's 12 x 2 input levels | 37.0 | 21.7 |
| G | h 2 to 63 (Q4 candidate A): block A's 5 configurations x 8 confirmation pools x 7 horizons, plus the pooled design's 2 linear configurations x 7 horizons x 2 arms | 139.8 | 82.0 |
| P | the pooled design at h 1 (2 linear configurations x 2 arms), E5's 10 non-tree predictors x 2 arms x 8 horizons on the pooled design, T3.1's 4 predictors x 8 confirmation pools x 8 horizons | 102.9 | 60.3 |
| **T1.2** | | **521.0** | **304.2** |

Arithmetic, block A at U for example: RFF single 2 x 4 x 5,800 x 0.16 s = 7,424 s; linear single 3 x 4 x 5,800 x 0.014 s = 974 s; RFF pools 2 x 16 x 5,800 x 0.6 s = 111,360 s; linear pools 3 x 16 x 5,800 x 0.07 s = 19,488 s; total 139,246 s = 38.7 CPU hours. Every block was computed the same way (`LOG.md`, step R3-30, holds the arithmetic as run). Under Q4's candidate B (block G on all twenty datasets) block G is 283.4 CPU hours at U, 2.03 times candidate A's. Wall time at four processes: 130 hours (U) or 76 (L). Lane D-B's 20 to 40 hours counted about 300,000 cross-validations; this design's block A alone at U is 5 x 20 x 5,800 = 580,000.

## 3. T1.3 (L5-5.1 to L5-5.5)

24 settings x 200 series, duplicated on the second seed (L5-1.11): 9,600 series. Per series, 8 memory builds (2 input sets x 2 d x 2 alignments), each with its first readout as one full cross-validation (0.7 to 8 s: the plan's Part 4.8), and 9 further readout fits on cached memories (0.014 to 0.16 s): 5.7 s to 65.4 s per series. **T1.3: 15.3 to 174.5 CPU hours.** The QMLE fits (20 tickers plus 4 grid settings) take seconds.

## 4. The rest, where a figure is on record

| Item | CPU hours | Basis |
| --- | --- | --- |
| T1.1 | under 0.5 (unmeasured; minutes) | 4 theta omega x 8 d x 128 sequences of 4,000 steps; N3's points at 0.26 to 1.9 s each (`n3_step_matrices.json`) |
| T2.1 with C5 (i) | 15 to 50 | the plan's 15 hours for 6 configurations x 3 seeds; up to 10 seeds (L5-6.1 (e)): 15 x 10 / 3 = 50; float64 training, if Q12 chooses it, slower by an unmeasured factor |
| The factorial (PR-7.2's cells, both d levels, every factor combination, placebo arms, duplicated) | 1.1 to 12.4 | about 2,800 cross-validations x 2 at 0.7 to 8 s (the plan's Part 4.8; N8's 5.8 s at d 32 lies inside) |
| T3.2's LMU runs | 0.4 to 4.3 | 3 d x 2 alignments x 2 input sets x 20 datasets x 8 horizons = 1,920 cross-validations at 0.7 to 8 s |
| Calibrations (L5-1.7), negative controls of tier 3's closed-form predictors, MCS | small | no refit (calibrations), or closed-form fits; not separately estimated |
| T1.4, C5 (ii), T2.2, T3.4's tree arms and their T1.2 runs, K1 in float64 | **unmeasured** | no figure on record; the plan says C5 (ii) is "possibly larger than T1.2" and T2.2 "hours"; L5-10.4's timing probes measure each before it runs |

## 5. Total

**Measured or extrapolated items: about 337 to 763 CPU hours** (T1.2 304.2 to 521.0; T1.3 15.3 to 174.5; T2.1 with C5 (i) 15 to 50; the factorial 1.1 to 12.4; T3.2 0.4 to 4.3; T1.1 at most 0.5), at one BLAS thread; **84 to 191 hours of wall time** at four processes. Not included: T1.4, C5 (ii), T2.2, the tree arms and K1's float64 factor, each unmeasured. The largest single blocks are T1.2's G (h > 1), D (d 32 on the reference memory) and P (the pooled design and E5's predictors). Q21 of `QUESTIONS_FOR_THE_OVERTOAD.txt` asks for the cap and the order of cuts.
