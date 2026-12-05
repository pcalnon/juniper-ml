# L2 part A -- decision rules for the D4 size checks (written before any simulation ran)

Written 2026-12-04 by line L2 part A, before any size simulation of this line had run and before any source text had
been read for a ruling. Its sha256 is logged in tmp/reeval/l2/LOG.md at the time of writing. Binding documents:
reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md (v1.0, sha256 8f161232...e44ba), its log
reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md (owner rulings of 2026-12-04T01:35:00Z), and
the plan notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md (v0.6). D4 chooses only
among what PR-1.2e, PR-1.3 and Part 3 admit.

## Routes admitted by PR-1.2e (overlapping targets) and the candidates simulated

- R1 non-overlapping samples: one eval row in h, the blocks starting at each fold's first eval row; Student t
  critical values on the number of blocks B (t with B - 1 degrees of freedom).
- R2 Bartlett (Newey-West) weights 1 - j/(L + 1), L >= 2h, fixed-b critical values at b = (L + 1)/T (Kiefer and
  Vogelsang's kernel convention, M = L + 1). Candidates: L_A = max(2h, ceil(1.3 sqrt(T))), L_B = max(4h,
  ceil(1.3 sqrt(T))), and L_2h = 2h (the minimum admitted).
- R3 PR-3.1's stationary block bootstrap: mean block b = max(2h, 15, b_PW), b_PW Politis and White's automatic choice
  with the 2009 correction on the per-date series, B = 2,000 replicates, percentile bounds, the wider of the bounds
  at b and at 2b (one-sided: the more conservative bound).
- Comparators, reported and never ruled (not admitted at h > 1 by PR-1.2e, or the study's own): Bartlett at the
  harness's rule floor(4 (T/100)^(2/9)) (7 at the study's T), at lag 15 and at lag h, each with normal critical values;
  Bartlett at L_A with normal critical values; Harvey, Leybourne and Newbold's modified statistic (rectangular
  weights to lag h - 1, their factor, t with T - 1 degrees of freedom), with its negative-variance count.

## Null designs (synthetic data only; no study data is read)

- Return target (U2, the nested-model test, A.6 at h > 1, the model confidence set): GARCH(1,1) returns with
  standardized Student-t(5) innovations, the study's fold geometry (a pool of N windows, six equal blocks, five
  expanding folds, embargo max(look-back, h), PR-1.2b's end-of-pool drop), a ridge readout on own-return memory
  features fitted per fold, the fold train mean as the benchmark, per-date sums over tickers on pools. Designs: one
  ticker at N 1,522 (look-back 64) and N 1,554 (look-back 32); five tickers (pairwise innovation correlation 0.5) and
  twenty tickers (0.44, the plan's Part 10 figure) at N 1,522.
- Primary null for U2 (Diebold-Mariano and Giacomini-White's reading, which treats the per-date loss differential as
  the stationary random series): the differential centered by its expectation at each fold position, estimated
  across all replications. Reported beside: the noise-only series (the forecasts held as made). The Clark-West
  adjusted differential is tested uncentered under the population null (no signal).
- Volatility target (U3): the same returns; RV_h; two variance forecasts equal to the conditional expectation of RV_h
  times independent persistent log errors, scaled so that the noise-corrected ratio of mean QLIKE losses is exactly
  1 + delta_3 (delta_3 0.02); the statistic in the linear (Fieller) form L_model - (1 + delta_3) L_baseline + delta_3 F,
  F the proxy's noise floor, tested with the true F and with the floor estimated from daily returns alone.
- U1: the same returns, a persistent sign rule with no skill, gross of costs (the null boundary), block returns
  demeaned by each fold's own block mean, an equal-weight book on the five-ticker design.

## Decision rules

- DR-1 Size acceptable (SIZE-OK) at a (class, design, h): the rejection rate under the null at one-sided 5%, pooled
  over the two seeds' runs (N repetitions in all), is at most 0.05 + 2 sqrt(0.05 x 0.95 / N). The two seeds' rates
  must agree within 3 sqrt(2 p (1 - p) / n) (plan Part 4.4), p their mean and n one seed's repetitions; a cell that
  does not is reported NOT DUPLICATED and decides nothing.
- DR-2 Route per h, return targets (U2's threshold, the nested-model test reported beside it): among the admitted
  routes SIZE-OK on every design at that h, the one with the highest smallest-over-designs power at a local
  alternative (the centered differential shifted by 2.487 times its across-replication standard deviation, where an
  oracle z test has power 0.80); differences within two Monte Carlo standard errors are ties, broken in the order
  R2 at L_A, R2 at L_B, R1, R3.
- DR-3 No admitted route SIZE-OK at some h: the ruling takes the admitted route with the smallest largest-over-designs
  size and states that size as a residual distortion L5 must carry (PR-3.8's calibration on its own configurations).
- DR-4 U3: the test is PR-3.1's bootstrap (fixed by PR-1.3); D4 rules the statistic's form and the floor estimator.
  The size check reads DR-1; a failure is reported as a residual distortion, never answered by changing the route.
- DR-5 U1: the one-sided t test on the block returns with t on B - 1 degrees of freedom (R1 by construction); DR-1.
- DR-6 Model confidence set: reported beside, deciding nothing; its size check is the probability that the set at
  its level excludes a model when all models have equal expected loss, read by DR-1 at that level.
- DR-7 E7's Cochran's Q: the per-fold variance route among White's heteroskedasticity-consistent (HC1) and Bartlett at
  L = ceil(1.3 sqrt(n_k)), read by DR-1 against chi-square with K - 1 degrees of freedom; both SIZE-OK, HC1 at h 1
  (simplest, and consistent for a martingale-difference score); neither, the sizes are reported and the reference
  distribution stays L5's to calibrate.
- DR-8 Anything decided after a result is read is labeled post hoc in the note, with what was read.
- DR-9 (added 2026-12-04, still before any simulation ran) The proxy's noise floor estimator for U3: between M1 (the
  autocovariances of log squared daily returns under a log-volatility AR(1) structure, the Student-t family mapping
  Var(ln z^2) to its degrees of freedom) and M2 (a GARCH(1,1) with standardized Student-t innovations fitted by
  maximum likelihood), the one with the smaller largest-over-DGPs root mean squared error of F_1 against the true
  floor at the per-ticker size, over a GARCH(1,1)-t and a log-normal stochastic-volatility-t design; the other is
  reported beside. h > 1 floors come from the chosen estimator's innovation distribution with equal within-block
  weights; the bias that approximation leaves is measured and reported.
- DR-10 (added 2026-12-04 while runs A and B were running and before any of their outputs existed or was read) The
  return designs run two readout variants, both introduced in the code before any run: "light" (ridge 0.05 per
  training row on the eight standardized memory features, a noisy readout with leverage-point blow-ups, like the
  study's low-penalty linear readouts) and "heavy" (ridge 20 per row, a smooth readout). DR-1 to DR-3 read a route as
  SIZE-OK at h only when it is SIZE-OK and duplicated on every design under both readouts; power is the smallest over
  designs and readouts. The noise-only series (forecasts held as made) is reported beside and decides nothing.
