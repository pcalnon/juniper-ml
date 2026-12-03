# Line L1 -- search and appraisal protocol (written before any search)

**Project**: juniper-ml (LMU skill-study reevaluation arc, line L1)
**Author**: Paul Calnon
**Created**: 2026-12-03 (UTC), written at 2026-12-03T17:08Z, before the first search query of the line
**Status**: fixed before searching (plan Part 6: "Eligibility is fixed before searching"); a change after a search
result was read is labelled post hoc in `search_log.jsonl` and in the literature review note
**Binds**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.0, sha256
`8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba` (PR-2.2, PR-2.3, PR-5.1 to PR-5.6, PR-0.7); the
plan `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` Part 6. This file only
operationalises them; where it seems to differ, the pre-registration governs.

## 1. Eligibility (PR-5.1, applied as written)

- Admitted types: peer-reviewed articles, preprints (arXiv, SSRN, NBER), documentation, competition reports; books only
  for L2's textbook consensus (never E5 or PES). Blogs and vendor material: discovery only, never cited.
- Bearing on E5 or PES: only equity sources (stocks, portfolios, indexes) with an out-of-sample evaluation. Other asset
  classes are catalogued for RQ3 and RQ5 to RQ8 only.
- Setting class of an effect at grid horizon h (PR-2.2; h in sessions, from {1, 2, 3, 5, 10, 21, 42, 63}; H the
  effect's own horizon in sessions, a day 1, a week 5, a month 21, a quarter 63, a year 252; r = max(H/h, h/H)):
  class 0 if individual US large-capitalisation stocks, r <= 2 and a sample overlapping 2005 to 2026; class 1 if
  individual stocks of a broader universe (all US stocks, or developed-market large capitalisation stocks) and r <= 2;
  class 2 if portfolios or indexes with r <= 2, or individual stocks (any universe, including US large capitalisation
  stocks whose sample misses 2005 to 2026) with r <= 4; class 3 for any other equity effect that maps, with r <= 4;
  r > 4: catalogued, not used.
- Signal kind (PR-2.2): own-ticker time series (a stock's own past predicting its return), cross-sectional
  (characteristics ranking stocks against one another on a date), market-wide (predictors of the market's or an
  index's return); a specification enters every kind its predictors belong to, with the reason recorded.

## 2. RQ9's screen (PR-5.2), grade definitions

Each of S1 to S5 is graded PASS, FAIL, UNCLEAR or NOT APPLICABLE (S5 only, for a statistical claim), each with a reason
and, where the source states it, an excerpt. A source passes when S1 and S2 are PASS, no grade is FAIL and at most one is
UNCLEAR.

- S1 PASS: the evaluation period follows the estimation and selection period (walk-forward, expanding or rolling
  re-estimation, or a held-out period), and the text states hyperparameters were chosen without the evaluation period
  (a validation split, or fixed in advance). FAIL: tuning, model choice or variable selection on the reported test
  period. UNCLEAR: not stated.
- S2 PASS: inputs dated so each value was available at forecast time (stated lags for accounting data; prices up to t
  for a forecast of t+1). FAIL: a stated input not available at the forecast date. UNCLEAR: not stated.
- S3 PASS: a universe fixed ex ante from information available at each date (point-in-time constituents), or delisted
  stocks included (CRSP-style with delisting returns). FAIL: today's constituents or survivors used back in time.
  UNCLEAR: not stated. For index or portfolio returns built by a third party with delistings (an index, CRSP
  portfolios), PASS with that reason.
- S4 PASS: the number of specifications, models or predictors tried is reported or bounded (a stated grid, a list of
  all models with all results). FAIL: the text says specifications were tried and dropped without a count. UNCLEAR:
  not stated.
- S5 (economic claims only: a return, Sharpe ratio or utility gain of a strategy): PASS if transaction costs are
  included or the claim is reported net of a stated cost; FAIL if the economic claim is made before costs only;
  NOT APPLICABLE for a purely statistical claim (an R2, IC, hit rate, loss).

## 3. Mappings (PR-2.3), as identities

Computed by `util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py` by two independent paths (the closed form, and the numerical
inversion of the forward relation by bisection), compared to 1e-12: out-of-sample R2 against the historical mean, as
reported; Pearson IC rho -> rho^2 (cross-sectional: (mean IC)^2, and that times the idiosyncratic share 0.56 beside it);
rank IC rho_s -> (2 sin(pi rho_s / 6))^2; hit rate p on a zero-mean target -> (sin(pi (p - 1/2)))^2 (p - p0 + 1/2 where
the constant forecast's p0 on the same rows is reported; not mapped otherwise); Sharpe-ratio increment with the baseline
S at the effect's horizon -> R2 = DeltaS2 / (1 + S^2 + DeltaS2); certainty-equivalent increment only with a stated
gamma, through Delta(S^2) = 2 gamma Delta(CER). Anything else (an R2 against a zero forecast, a decile spread, a
Fama-MacBeth slope, a loss ratio): catalogued, not mapped. Kind: FITTED for every statistic of a fitted model's forecasts
(PR-2.3).

## 4. Search plan

- Engines: arXiv API, OpenAlex (search, references, citations), Crossref (metadata), Semantic Scholar (search, where it
  answers without a key), NBER and other publisher or author pages for raw full text; WebSearch/WebFetch only for
  discovery, never for a citation.
- Roots for snowballing (Wohlin, 10.1145/2601248.2601268): the LMU paper, the parallel-LMU paper, and the finance entry
  points the plan names (Part 6), each fetched and verified before use.
- Order (the brief's priorities): (1) RQ4, RQ9, RQ5, RQ6; (2) RQ1, RQ2, RQ7, then RQ3, RQ8; (3) the identities
  (Sheppard's orthant formula; the Campbell-Thompson squared-Sharpe identity; the rank-to-Pearson conversion).
- Screening: title (and abstract where the engine returns it) for every hit; full text for every kept hit that can be
  fetched raw. Every exclusion carries a reason code (`util/ad-hoc/2026-12-03_lmu_reeval_l1_fetch.py`, REASONS).
- Stopping rule (PR-5.6): snowballing stops when two consecutive rounds add no eligible source. A budget stop is
  recorded as a budget stop, with the rounds run, never as the rule met.

## 5. Claim discipline (PR-5.6)

A source is cited only after a raw fetch (its bytes, sha256 and text extraction under `tmp/reeval/l1/raw/`). Every claim
carries a verbatim excerpt of at most 50 words with its page (the PDF page index of the fetched file) and section, table
or equation. `util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py` resolves every arXiv id and DOI and checks
title, first author and year exactly, the raw bytes' sha256, the extraction, and every excerpt's occurrence
(whitespace-normalised) in the extraction, on its stated page. A claim that fails is UNVERIFIED and stays out of the
synthesis. A survey only finds primary sources. A numeric claim carries its setting (data, universe, period, horizon,
metric).

## 6. Decision rules for the line's own outputs (before any result is read)

- E5 (PR-5.4): L1 reports, per use case u in {U1, U2} and grid horizon h, the eligible screened effects in classes 0
  and 1 at h (value, kind, bounds where reported or derivable from a standard error or t of the same statistic,
  author group), the count of independent author groups and whether any has a 95% lower bound above 0. L1 computes no
  E5 verdict: SESOI_u,h needs the ratified Q6 values (PR-0.4), so the verdict is computed once they exist.
- PES (PR-2.2): L1 lists the mapped effects by (h, kind, class) and the median rule's inputs; it computes the median
  only as an illustration of the rule's mechanics, labelled as not binding, since L5's pre-registration fixes PES.
- One effect per source per (h, kind): the source's headline out-of-sample specification, or the median over its
  reported specifications where it names no headline (PR-2.2); the choice is recorded with the excerpt that names the
  headline.
