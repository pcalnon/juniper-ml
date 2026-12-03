# juniper-recurrence: LMU and Equities Forecasting -- Literature Review (line L1)

**Project**: juniper-ml (the reevaluation arc of juniper-recurrence's LMU equities skill study, line L1)
**Author**: Paul Calnon
**Created**: 2026-12-03 (UTC)
**Status**: v0.2 -- PART 1 of line L1's review, after its result review (two lanes, MEDIUM-HIGH; Validation record).
Part 1 completes priority 3 (the identities) and covers priority 1 (RQ4, RQ9, RQ5, RQ6) only in part: 17 kept keys (16
distinct records) were never sought, at least seven with an open raw route; Welch and Goyal's effects were not
extracted; and the result review found eligible class-0 and class-2 sources outside the catalogue (Parts 1.2, 5, 6 and
8). Priority 2 (RQ1, RQ2, RQ7, RQ3, RQ8) is covered by its roots and one snowballing round. Snowballing stopped by
budget after round 1: the pre-registration's stopping rule was NOT met (Part 1.3). "PES UNDETERMINED in every cell" and
"E5 not computable" are part 1's state, partly a gap in coverage, not a finding about the literature. Part 2 must extend
the catalogue before any E5 verdict or PES value is computed (Part 9). No E5 verdict and no binding PES are computed here.
**Plan**: `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md` (v0.6), Part 6, cited as
"the plan".
**Pre-registration**: `reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md` v1.0, sha256
`8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba`, cited as "the pre-registration"; its PR-2.2,
PR-2.3, PR-5.1 to PR-5.6 and PR-0.7 bind this line. Its PR-1.3 values are PROPOSED: nothing here is read against them.
**Study under reevaluation**: `notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md`, cited as "the
study".

Evidence (all under `reports/2026-12-03_lmu-skill-reevaluation/l1/`): `protocol.md` (eligibility, screen grades and
decision rules, written at 17:08Z before the first query), `catalogue.json` (39 sources: identifiers, raw sha256, grade,
screen, effects with their PR-2.3 mappings and setting classes, claims with excerpts and locators), `search_log.jsonl`
(25 logged queries with every hit's screening decision), `prisma.json`, `effects_tables.md`, `papers_disposition.md`,
`verify_report.txt` and `verify_results.json` (216 checks after the result review, 0 FAIL, 0 UNVERIFIED; 203 before),
`identity_check.json`, `outputs_manifest.json`. The result review's catalogue edits are made by
`util/ad-hoc/2026-12-03_lmu_reeval_l1_review_edits.py` and listed in each edited entry's `result_review` field. Scripts:
`util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py`, `util/ad-hoc/2026-12-03_lmu_reeval_l1_fetch.py`,
`util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py`, `util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py`. Raw bytes
and text extractions stay under `tmp/reeval/l1/raw/` (never committed); the only source text committed is excerpts of at
most 50 words.

Every claim below names its catalogue entry (`catalogue.json`, key in brackets, claim or effect id after the colon); the
entry holds the verbatim excerpt, its PDF page and its section, table or equation. Only claims whose excerpt the
verification script found on its stated page are used (PR-5.6); it matches after NFKC folding (ligatures, composed
accents), unified dashes and quotes and a tolerated line-break hyphen, a little wider than the plan's
"whitespace-normalised" (three excerpts need the NFKC step: ct-id2, lmu-c2, plmu-c1).

---

## 1. Search, screening and PRISMA counts

### 1.1 Protocol

Eligibility, the screen grades S1 to S5 and the setting-class rules were fixed in `protocol.md` before any search
(sha256 recorded in the line's running log). Engines: OpenAlex (search, references, citations), the arXiv API, Crossref
(metadata), NBER, publisher, repository and author pages for raw full text. The web search tool served discovery of
full-text locations only; no claim rests on it. Semantic Scholar was not used (no key; its public pool was not needed).
Three departures from `protocol.md` and the plan's Part 6, recorded by the result review: Semantic Scholar, which both
name (the protocol: "where it answers without a key"; its public endpoint answers), and the plan's Hugging Face papers
index and NBER, SSRN and RePEc searches were not used for discovery; the title-level code E-PRIORITY (74 decisions, 72
distinct records) is not in `protocol.md` but only in the fetch script, last modified after the searches; and the
protocol's "full text for every kept hit that can be fetched raw" was not kept (Part 1.2).
Every request carried the User-Agent `juniper-lit-review/1.0` and no other header but Accept. That string names the
project, which the plan's Part 6 rules out (no query carries project details), so it was not generic. The result review
changed the scripts' constant to `lit-review/1.0`; what was sent, and to which services, is in the Validation record.

### 1.2 PRISMA 2020 flow counts (`prisma.json`)

| Stage | Count |
| --- | --- |
| Records identified by database searches and citation tracking (25 queries) | 318 |
| Other methods | the 14 PDFs in `papers/` (`papers_disposition.md`); the plan's 22 named roots, 16 retrieved raw by identifier (Clark and West and French and Roll sought, not retrieved; the Goyal, Welch and Zafirov update, Rapach, Strauss and Zhou, Jegadeesh and Lehmann never sought) |
| Duplicates removed before screening | 30: records sharing identifiers, a normalised title or a kept key, which the line had screened again (its two E-DUP exclusions are among them) |
| Records screened at title level | 288 |
| Excluded at screening, by reason (distinct records) | off topic 120; not assessed by priority (setting at best class 2 or 3, or an unmappable statistic) 72; other asset class 21; publication type 15; no out-of-sample evaluation 12; horizon 2; superseded 1 (243 in all) |
| Kept for full-text assessment | 45 distinct records. The line's kept lists hold 49 keys: zhang2023, cfc2022 and xu2010 twice, and tsiakas2004 and tsiakas2008 are one OpenAlex record (W1606475423) kept under two keys. 17 keys (16 records) were never sought for retrieval (budget), so they were not assessed and not excluded on merit: han2021, becker2018, fieberg2022, tobek2019, babiak2026, daul2022, zou2022survey, bartram2021review, cz2022, jkl1994, tsiakas2008 (the catalogued tsiakas2004's record), cfc2022, ssm_survey2025, dss2022, lru2023, film2022, wang2023stock (`protocol.md` Part 4 asked for every kept hit that can be fetched raw; OpenAlex lists an open route for at least seven) |
| Reports sought for retrieval / retrieved raw / not retrieved | 62 / 56 / 6 |
| Not retrieved | French and Roll (1986), Hansen and Lunde (2005) publisher PDF (its 2001 working paper and its published abstract were retrieved instead), Clark and West (Kansas City Fed working paper: timeout), Bailey, Borwein, Lopez de Prado and Zhu (2014) (HTTP 403), Kim (2013) (host unreachable), the PRISMA 2020 statement itself (HTTP 403) |
| Reports catalogued (full text assessed) / retrieved and not catalogued | 39 / 17 (`prisma.json`, `full_text_assessment`: none excluded on merit; part 2 classifies them) |
| Sources screened by RQ9 (PR-5.2) / passing | 10 / 3 (gkx2020, kdh2017, stockgpt2024). NOT SCREENED, though each reports a return or volatility effect or null the synthesis uses: wg2008, corsi2009, hl2005, hl2005_abstract, brini2026 |
| Effects catalogued / mapped by PR-2.3 | 11 / 1 |

"Not assessed by priority" (`E-PRIORITY`) counts records left unread under the budget, not records excluded on merit.

### 1.3 Snowballing and the stopping rule

Wohlin's backward and forward snowballing ran one round from three roots: forward from the LMU paper (all 47 citers
matching "financial", and the 15 most cited of 105 matching "time series forecasting"), forward from Fischer and Krauss
(the 15 most cited of 283 matching citers) and from Gu, Kelly and Xiu (15 of 133), and backward from Fischer and Krauss
(all 56 references). Round 1 added eligible sources (the one LMU-on-equities paper, `wang2024lmu`; two daily-horizon
equity papers), so the PR-5.6 rule (two consecutive rounds adding no eligible source) is NOT met. Not reached: round 2
from round 1's additions; the unscreened citers: each forward set was a keyword-filtered subset of the
citations (283 of Fischer and Krauss's 4,063 OpenAlex citers, 133 of GKX's 3,843, 47 plus 105 of the LMU paper's 322), so
about 4,048, 3,828 and 260 citers went unscreened, not 268, 118 and 90; forward snowballing from the parallel-LMU paper and
from every finance root the plan names except GKX (Welch and Goyal's and Campbell and Thompson's citers hold the
index-level literature that PR-2.2's classes 2 and 3 need: Part 5); backward snowballing from every other root; and the
plan's named roots Jegadeesh (1990) and Lehmann (1990), dropped at title level inside the Fischer and Krauss references
(E-NOOOS and E-TOPIC; E-TOPIC does not fit a weekly-reversal study of individual stocks) and never fetched.

---

## 2. Annotated bibliography (39 sources; `catalogue.json`)

Grade: PR = peer-reviewed, PR+R = peer-reviewed and replicated, PP = preprint, D = documentation. "WP" marks a citation
whose excerpts come from the fetched working paper, not the published article.

**Single-stock and market return predictability (RQ4).** `gkx2020` Gu, Kelly and Xiu, RFS 2020 (WP: NBER w25398), PR+R:
13 models on all CRSP stocks 1957-2016, monthly and annual, R2 against a zero forecast. `fk2018` Fischer and Krauss, EJOR
2018 (WP: FAU DP 11/2017), PR: LSTM on point-in-time S&P 500 constituents, next-day direction, 1992-2015. `kdh2017`
Krauss, Do and Huck, EJOR 2017 (WP: FAU DP 03/2016), PR: trees, nets and an ensemble, same design. `gns2022` Ghosh,
Neufeld and Sahoo, FRL 2022 (arXiv), PR: intraday direction, S&P 500 constituents 1993-2018. `stockgpt2024` Mai, arXiv
2024, PP: a generative model of daily US returns, test 2001-2023. `ct2008` Campbell and Thompson, RFS 2008 (WP: NBER
w11468), PR+R: restricted predictive regressions for the US index, monthly. `wg2008` Welch and Goyal, RFS 2008 (WP: NBER
w10483), PR+R: the market-level out-of-sample null. It was not screened, and its
per-predictor monthly results (the working paper's Table 1 gives each predictor's and the prevailing mean's out-of-sample
RMSE, hence the out-of-sample R2 exactly) were not extracted (budget), so it enters no PES cell although PR-5.1 admits
index effects (the catalogue now records it as bearing on E5; its extraction and screen are part 2's: Part 9).

**Decay, multiple testing and defects (RQ9).** `mp2016` McLean and Pontiff, JF 2016 (published PDF), PR+R. `hlz2016`
Harvey, Liu and Zhu, RFS 2016 (WP: NBER w20592), PR. `hxz2020` Hou, Xue and Zhang, RFS 2020 (WP: NBER w23394), PR.
`jkp2023` Jensen, Kelly and Pedersen, JF 2023 (WP: NBER w28432), PR: the counter-evidence. `nmv2016` Novy-Marx and
Velikov, RFS 2016 (WP: NBER w20721), PR: costs. `nm2015` Novy-Marx, NBER w21329, PP: multi-signal overfitting.
`kong2026bias` Kong et al., arXiv 2026, PP: prevalence of look-ahead and survivorship bias in finance-LLM papers.

**Volatility (RQ5).** `patton2011` Patton, J. Econometrics 2011 (WP: UTS QFRC RP 175, 2006), PR: robust losses.
`corsi2009` Corsi, JFEC 2009 (published PDF), PR+R: the HAR. `hl2005` Hansen and Lunde, JAE 2005 (WP 2001) and
`hl2005_abstract` (its published abstract, EconPapers record), PR. `csv2023` Christensen, Siggaard and Veliyev, JFEC
(accepted manuscript), PR: ML against HAR on DJIA stocks. `audrino2024` Audrino and Chassot, arXiv 2024, PP: HAR not
beaten with a refined fitting scheme. `brini2026` Brini et al., arXiv 2026, PP: zero-shot foundation models against HAR.

**Irregular sampling and the clock (RQ6).** `tsiakas2004` Tsiakas, Econometric Society 2004 conference paper, PP.
`grud2018`, `latentode2019`, `mtan2021`, `seft2020`, `hawkes2017`: the seed corpus's irregular-sampling models (arXiv,
each PR).

**The LMU family, numerics and fixed-feature models (RQ1, RQ2, RQ7, RQ3).** `lmu2019` Voelker, Kaji&#263; and Eliasmith,
NeurIPS 2019, PR. `plmu2021` Chilkuri and Eliasmith, ICML 2021, PR. `hippo2020` Gu et al., NeurIPS 2020, PR. `s4_2022`
Gu, Goel and R&eacute;, ICLR 2022, PR. `rc2009` Luko&#353;evi&#269;ius and Jaeger, Computer Science Review 2009, PR.
`hmrt2022` Hastie, Montanari, Rosset and Tibshirani, Annals of Statistics 2022 (arXiv), PR. `kmz2024` Kelly, Malamud
and Zhou, JF 2024 (WP: NBER w30217), PR, contested: also an index-timing source for RQ4 (market-wide effects catalogued,
not mapped; screen FAIL on S5). `nagel2025` Nagel, NBER w34104, PP. `wang2024lmu` Wang, Li and Xu,
Data Intelligence 2024, PR: the only LMU-on-equities study found.

**Beyond sequence models (RQ8).** `m6_2023` Makridakis et al., arXiv 2023 (IJF preprint), competition report.
`zeng2023` Zeng et al., AAAI 2023 (arXiv), PR. (`gkx2020`, `kdh2017`, `csv2023`, `brini2026` above also bear on RQ8.)

**Identities (priority 3).** `ct2008` (the squared-Sharpe identity) and `xu2010` Xu, Hou, Hung and Zou, arXiv 2010, PP
(Sheppard's theorem and the Spearman-Pearson relation, read from the rendered equations).

---

## 3. Synthesis by research question

### RQ4 -- predictability of single-stock returns, by horizon

- **Daily, US large capitalisation (class 0 at h 1 and 2).** On point-in-time S&P 500 constituents, long-short
  portfolios of the ten most and least likely outperformers earned 0.46% a day before costs (LSTM, 1992-2015) [fk2018:
  fk-c1] and above 0.45% (an ensemble) [kdh2017: kdh-c1]; the LSTM classified 54.3% of its top and flop selections
  correctly [fk2018: fk-acc-k10]. Both papers report the after-cost profit gone after 2010, not the forecasts' edge: every
  learner lost 14 to 25% a year after costs in 2010-2015 [kdh2017: kdh-ens-k10-net-2010], yet "all our models still
  produce positive mean returns prior to transaction costs" there [kdh2017: kdh-c4], and the LSTM "continues realizing
  higher accuracy scores in almost all years and is able to keep capital approximately constant, after transaction
  costs" [fk2018: fk-c2], so its return before costs stayed positive. A later intraday variant reports 0.64% a day
  before costs for its three-feature LSTM [gns2022: gns-c2], against 0.41% for the single-feature LSTM over its longer
  sample [gns2022: gns-c1].
  None of these statistics maps to an R2 under PR-2.3 (a hit rate on the extreme selections, not on all forecasts; a
  portfolio return), so none enters E5 or PES.
- **Daily, all US stocks (class 1 at h 1 and 2).** A generative model reports an average daily cross-sectional R2 of
  1.2% [stockgpt2024: stockgpt-fm-d] and 0.55% for 20-day forecasts [stockgpt2024: stockgpt-fm-20d]. These are means of
  per-date adjusted R2 (in effect of IC^2), which PR-2.3 excludes. The source passes RQ9's screen, S4 its one
  UNCLEAR: the line had graded its S3 UNCLEAR for not mentioning delisting returns, which gkx2020's fetched text does
  not mention either while grading S3 PASS on the same CRSP common-stock universe; graded alike (the result review),
  StockGPT's S3 is PASS, which changes no mapping. Its statistic ranks stocks against one another on each date, so it
  is catalogued under the cross-sectional kind as well as own-ticker.
- **Monthly (class 0 and 1 at h 21 and 42).** GKX's best model (NN3) has a monthly out-of-sample R2 of 0.40% on all
  stocks and 0.70% on the top 1,000 by market equity [gkx2020: gkx-nn3-all-m, gkx-nn3-top1000-m], against a forecast of
  ZERO; benchmarked against the historical mean "the out-of-sample monthly R2 of all methods rises by roughly three
  percentage points" [gkx2020: gkx-c1], because for individual stocks the historical mean is worse than zero [gkx2020:
  gkx-c2]. PR-2.3 maps only R2 against the historical mean, so GKX's effects are catalogued, not mapped (Part 7, item 1).
  What GKX report converts to a bound, not a value: where the historical mean is the worse benchmark, R2 against it
  exceeds R2 against zero by identity, while "roughly three percentage points" is approximate, full-sample and not given
  for the top 1,000 (taken at face value it puts NN3 near 3.4% a month). The gap is the noise of per-stock historical
  means, GKX's reason for benchmarking against zero; it depends on each history's length, so it would not carry over
  unchanged to the study's per-ticker train means.
- **Market-wide (class 2 at h 21 and 42, class 3 at h 10 and 63).** Restricted predictive regressions give small
  positive monthly R2 against the historical mean (Panel D's 15 predictors range from -0.988% to 1.549%, median 0.249%)
  [ct2008: ct-panelD-median-m, ct-c2]; Welch and Goyal's working paper finds that no popular predictor would have
  helped an investor beat the historical mean [wg2008: wg-c1]. Campbell and Thompson fail S2 (the publication lag of
  the accounting predictors is not stated in the fetched text), so their effect is catalogued, not eligible.
  Random-feature timing of the market reaches an out-of-sample R2 of 0.6% a month against a zero forecast on a
  volatility-standardised target, and an information ratio of 0.31 a year against the market, before costs [kmz2024:
  kmz-nl-r2-m, kmz-nl-ir-m]; neither maps under PR-2.3 as reported, and the source fails S5 (no costs stated).
- **What is expected to win** (the plan's RQ4): in this catalogue, the edges reported at the daily single-stock horizon
  are before costs, concentrated in extreme selections, and decayed to zero or below after costs by 2010-2015 in the two
  class-0 papers, while staying positive before costs [kdh2017: kdh-c4]. The two papers share an author (Krauss), a
  design and a sample, so under PR-5.3 they are one author group's evidence, not a replication. Outside this catalogue
  (Part 6; found by the result review, not yet catalogued or verified under PR-5.6), Becker and Leschinski (2018) report
  daily sign predictability on the 1996 DJIA stocks over 2004-2017 with alphas significant after transaction costs, and
  Avramov, Cheng and Metzker (10.1287/mnsc.2022.4449) find machine-learning profits concentrated in
  difficult-to-arbitrage stocks, attenuated once microcaps and distressed stocks are excluded; at the monthly horizon,
  non-linear models on many characteristics reach R2 of order 0.4 to 0.7% against zero, and penalised or reduced linear
  models less [gkx2020: gkx-c4 for unpenalised OLS at -3.46%]. No class-0 or
  class-1 source in this catalogue reports a mappable, screened statistic at any grid horizon (Part 6).

### RQ9 -- decay, multiple testing and the screen

- Decay: 97 published cross-sectional predictors earn 26% less out of sample and 58% less after publication [mp2016:
  mp-c1]; the out-of-sample decline bounds data mining from above [mp2016: mp-c2]; decay grows with the in-sample return
  [mp2016: mp-c3]. The two class-0 daily papers, one author group, show the same pattern in time (Part 3, RQ4); an
  independent pre-registered blinded test outside the catalogue (Dehkordi et al. 2026, arXiv 2611.03985; not yet
  catalogued or verified) shows a news signal's IC with the move after the open falling from 0.054 in validation to 0.010 on S&P 500 stocks (Part 6).
- Multiple testing: a new factor needs t above 3.0 [hlz2016: hlz-c1]; with NYSE breakpoints and value weights 64% of
  447 anomalies are insignificant at 5% and 85% at t of three [hxz2020: hxz-c1], and significant ones are smaller than
  first reported [hxz2020: hxz-c2]; combining in-sample-selected signals makes "highly significant" backtests from random
  signals [nm2015: nm-c1]. Counter-evidence: most factors replicate and work out of sample across 93 countries
  [jkp2023: jkp-c1].
- Costs: few anomalies with one-sided monthly turnover above 50% survive costs [nmv2016: nmv-c1] -- the daily
  strategies above turn over far more.
- Defects in ML stock-prediction papers: in 164 recent finance-LLM conference papers 26.8% acknowledge look-ahead bias
  and 1.2% survivorship bias [kong2026bias: kong-c1]; the one LMU-on-equities paper selects its reported model "that
  performed best in multiple random initializations" [wang2024lmu: screen S1], which with its 9:1 train-test split and no
  validation split can only be the test set (its S3 and S4 are UNCLEAR as well).
- The screen's outcome (`catalogue.json`, `screen_result`): PASS for gkx2020, kdh2017 and stockgpt2024 (S4 UNCLEAR
  only; its S3 graded as gkx2020's identical CRSP universe is); FAIL for ct2008 (S2 not PASS), fk2018 (S1 UNCLEAR: its
  dropout was set "In initial experiments" on data it does not name; S4 FAIL: values tried and dropped uncounted),
  gns2022 (S1 and S3 UNCLEAR; S4 FAIL: "several LSTM architectures" tested, uncounted; its S5 is PASS, its Table 3
  reporting returns after costs), wang2024lmu (S1), kmz2024 (S5: its Sharpe and information ratios carry no costs),
  csv2023 and audrino2024 (S3: survivor universes). NOT SCREENED: wg2008, whose null RQ4 uses, and the volatility
  sources corsi2009, hl2005, hl2005_abstract and brini2026 (RQ5); patton2011 is theory.

### RQ5 -- volatility forecasting (the U3 use case)

- Losses: a loss is "robust" if it ranks forecasts the same under a conditionally unbiased proxy as under the true
  variance [patton2011: patton-c1]; of nine common losses only MSE and QLIKE meet the necessary condition
  [patton2011: patton-c2, patton-c3]; the theory covers daily squared returns [patton2011: patton-c4], a noisy proxy
  [patton2011: patton-c5]. This supports ranking by the pre-registration's U3 metric (QLIKE, MSE beside it) for RV_h
  built from daily returns, under Patton's condition that the proxy is conditionally unbiased. It does not make the
  ratio margin delta_3 proxy-invariant (proxy noise adds the same loss to every forecast and pulls a ratio of mean losses
  toward 1), and dropping the rows whose RV_h is 0 conditions on the proxy, outside that condition.
- Baselines: the HAR is an AR-type model in daily, weekly and monthly realized volatility [corsi2009: corsi-c1], the
  monthly term spanning 22 working days [corsi2009: corsi-c2], and beats short-memory models out of sample at one day,
  one week and two weeks on USD/CHF, S&P 500 futures and T-Bond futures realized volatility (RMSE, MAE and
  Mincer-Zarnowitz R2; no single stock), comparing similarly to an ARFIMA [corsi2009: corsi-c3]. GARCH(1,1): the 2001
  working paper finds the best of 330 models not significantly better [hl2005: hl-c1, hl-c2], while the published abstract finds it "clearly inferior to models that can
  accommodate a leverage effect in our analysis of IBM returns" [hl2005_abstract: hl-c3] -- the two versions disagree on
  the one equity, and the published one governs.
- ML against HAR: random forests cut one-day MSE by 9.9% against HAR on 29 DJIA stocks, 2001-2017, only with an
  expanded predictor set (its M_ALL: nine firm and macro predictors beside HAR's lags, implied volatility and VIX among
  them); on HAR's own lags (M_HAR) "the random forest is about equal in performance" [csv2023: csv-rf-mse-1d, csv-c3],
  and ML's gains grow with the horizon [csv2023: csv-c1]; with a refined rolling-window scheme, ML fails to
  beat HAR across 1,445 stocks on QLIKE and MSE when both use only realized volatility and VIX [audrino2024: audrino-c1,
  audrino-c2]; zero-shot foundation models do not beat HAR as a class at 1, 5 and 22 days on 50 assets in equities,
  currencies and futures [brini2026: brini-c1], one narrowly [brini2026: brini-c2]. csv2023 and audrino2024 fail S3
  (survivor universes), which matters less for volatility than for returns but is recorded. corsi2009, hl2005,
  hl2005_abstract and brini2026, whose volatility effects and nulls this Part also uses, were not screened (`screen_result`
  NOT SCREENED), though PR-5.2 covers every source reporting a return or volatility effect, skill or a null.
- For delta_3 (the pre-registration's proposed 2% QLIKE margin): the differences these sources report between strong
  models are of the order of several percent (9.9% in MSE in one study, none in another); no source here reports a
  QLIKE ratio between HAR and GARCH(1,1) on daily-return proxies, so delta_3 is not yet checked against one (Part 7).
  Equity comparisons of GARCH-family and HAR-family forecasts were not searched for (index-level ones were deprioritised
  in rq5_oa2); candidates at discovery level: Brownlees, Engle and Kelly (10.21314/jor.2012.237), Hansen, Huang and Shek
  (10.1002/jae.1234), Bollerslev, Patton and Quaedvlieg (10.1016/j.jeconom.2015.10.007).

### RQ6 -- irregular sampling and the trading-time clock

- Every irregular-sampling model in the seed corpus is evaluated on clinical, activity or event data, none on daily
  equity returns: GRU-D [grud2018: grud-c1], latent ODEs [latentode2019: latentode-c1], mTAN [mtan2021: mtan-c1], SeFT
  [seft2020: seft-c1]; the neural Hawkes process's only financial data are intraday buy and sell events of one stock
  [hawkes2017: hawkes-c1]. Two arXiv searches for irregular-sampling models on stock data found no applicable source
  (`search_log.jsonl`, tags rq6_ax1, rq6_ax2). So no source here shows a delta-t-aware model gaining on daily market data
  with weekend and holiday gaps.
- The clock: French and Roll (1986), the plan's named source, could not be retrieved raw (Part 1.2), so its claim that
  variance accrues mainly while exchanges are open is NOT used here. The one retrieved source on non-trading periods finds
  that information accumulated over weekends and holidays predicts the next day's volatility of global indices
  [tsiakas2004: tsiakas-c1], in a model whose daily volatility runs from open to close [tsiakas2004: tsiakas-c2]. That
  bears on J8 and on U3's calendar-span `target_dt`, but it is an index-level conference paper.

### RQ1 -- the LMU family

- The LMU's memory approximates a delay by d ODEs with Pad&eacute;-derived (A, B) [lmu2019: lmu-c1]; its authors
  initialise (Abar, Bbar) by ZOH and theta from the task, and report that they need no training on their tasks [lmu2019:
  lmu-c2]. The parallel LMU freezes (Abar, Bbar) [plmu2021: plmu-c1] and reports psMNIST 98.49% against the LMU's 97.15%
  [plmu2021: plmu-c2] and Mackey-Glass NRMSE 0.044 against 0.049 [plmu2021: plmu-c3]: the plan's E2 prior is confirmed
  from the fetched bytes. HiPPO derives the LMU from first principles [hippo2020: hippo-c1] as the translated Legendre
  measure on [t - theta, t] [hippo2020: hippo-c2].
- Juniper's configuration (fixed memory, identity per-feature drive, closed-form readout at the last step) sits between
  the parallel LMU (frozen memory, trained dense layers) and reservoir computing (random fixed recurrence, trained linear
  readout) [rc2009: rc-c1]. No source in this catalogue evaluates exactly that configuration against a trained LMU.

### RQ2 -- numerics of Legendre state matrices

- S4 shows that naive diagonalisation of the HiPPO matrix is numerically infeasible, its eigenvectors having entries
  exponentially large in the state size [s4_2022: s4-c1, s4-c2]. Its Lemma 3.2 concerns S4's equation (2), the matrix it
  calls "the HiPPO matrix" (A_nk = -(2n+1)^1/2 (2k+1)^1/2 below the diagonal, -(n+1) on it: the scaled-Legendre form,
  L1's identification), not the LMU's matrix, so it is evidence about the class, not a proof for juniper-recurrence#248; the
  LMU matrix's own conditioning is L0's to measure (the plan's Part 3.3 records the design review's probe).

### RQ7 -- fixed-feature models and random-feature ridge

- Ridgeless least squares: below the interpolation boundary the risk is pure variance and diverges as features
  approach rows [hmrt2022: hmrt-c1] -- the regime of the study's fold 0 for the capped RFF readout (P = T, the boundary
  itself); the linear readout's 242 columns against 189 rows at d 16 sit just above it (ratio 1.28), where the same page
  finds the risk "composed of both bias and variance" [hmrt2022: hmrt-c2].
- KMZ prove and report that complex timing models can profit despite negative R2 [kmz2024: kmz-c1, kmz-c2, kmz-c3]
  (their headline shrunk models' out-of-sample R2 against a zero forecast is positive, 0.6% a month [kmz2024:
  kmz-nl-r2-m]; the ridgeless and lightly shrunk fits' is negative);
  Nagel shows that when P >> T the RFF forecast is a similarity-weighted average of the training returns [nagel2025:
  nagel-c1], in short windows a volatility-timed momentum that does not learn from the data [nagel2025: nagel-c2,
  nagel-c4] and fails when returns reverse [nagel2025: nagel-c3].

### RQ3 -- LMUs, SSMs and RNNs on financial series

- Forward snowballing from the LMU paper found one LMU-on-equities study: a bidirectional LMU in a wide-and-deep model
  on CSI 300 daily data, three years (2020-2022), predicting the next 20 days' high and low prices [wang2024lmu: wang-c1,
  wang-c2]; it selects its model on the test set and fails S1. LSTMs on daily S&P 500 data: Part 3, RQ4. No SSM-on-equities
  source was reached (not searched beyond the LMU's citers: Part 1.3).

### RQ8 -- beyond sequence models

- M6: 100 assets, live, cross-sectional relative forecasts [m6_2023: m6-c1]; no clear link between forecast accuracy and
  investment performance [m6_2023: m6-c2]; 3 teams beat the benchmark's forecasts in all 12 months [m6_2023: m6-c3].
- One-layer linear models beat Transformer forecasters on all nine long-horizon benchmarks, often by 20 to 50% [zeng2023:
  zeng-c1].
- On volatility, zero-shot foundation models do not beat HAR as a class [brini2026: brini-c1]. Chronos and TimesFM were
  fetched (`chronos2024`, `timesfm2024` under `tmp/reeval/l1/raw/`) but not catalogued: no claim from them is used.

### Identities (priority 3)

| Identity (pre-registration use) | Source and exact locator | Status |
| --- | --- | --- |
| Squared-Sharpe identity, DeltaS2 = R2 (1 + S^2) / (1 - R2) (PR-2.1 U2, PR-2.3) | Campbell and Thompson, NBER w11468, Section 3, equations (4), (6), (7), (8) [ct2008: ct-id1 to ct-id4] | VERIFIED, with a precision: equation (8) is the difference in the mean-variance investor's average excess return times gamma, which equals the average CONDITIONAL squared Sharpe ratio. Read as the realised squared Sharpe ratio of the timing strategy, it holds only where both R2 and S_h^2 are small (L1's own derivation for a Gaussian predictor, not the source's): as R2 -> 0 the realised increment's ratio to the identity's tends to (1 - 3 S_h^2) / (1 + S_h^2), so the gap is set by the horizon's baseline Sharpe ratio, not by R2, and does not close at small R2; at PR-1.3's illustrative U2 values the realised increment is 0.995 (h 1), 0.976 (h 5), 0.903 (h 21) and 0.734 (h 63) of the identity's, by the closed form; a seeded Monte Carlo (`identity_check.json`, n 4,000,000, which records its delta-method standard errors and the R2 -> 0 limit beside the closed form) lies within 1.9 of its own delta-method standard errors (0.00004 to 0.00027) of the closed form at every h, so it corroborates the ratio's departure from 1 at h 21 and 63 only: at h 1 and 5 its own ratios are 1.004 and 1.035. So SESOI_U2,h read through the realised Sharpe ratio would be higher at long h: the same direction as the pre-registration's stated "lower bound" |
| Sheppard's orthant formula, P(Z1 > 0, Z2 > 0) = 1/4 (1 + (2/pi) arcsin rho), so p = 1/2 + arcsin(rho)/pi (PR-2.1's derivation, PR-2.3's hit rate) | Xu et al., arXiv 1011.2009, page 6, equation (9), "usually called Sheppard's theorem", proposed earlier by Stieltjes [xu2010: xu-id1] | VERIFIED from the rendered page; Sheppard's 1899 paper itself was not fetched |
| Rank-to-Pearson, rho = 2 sin(pi rho_s / 6) (PR-2.3) | Xu et al., page 7, Lemma 2, equations (16) and (17): E(r_S) -> (6/pi) arcsin(rho/2), attributed to Moran [xu2010: xu-id2] | VERIFIED from the rendered page (an asymptotic expectation under bivariate normality) |

The build script computes every PR-2.3 mapping twice (closed form, and bisection on the forward relation above) and
stops on a disagreement above 1e-12 (`outputs_manifest.json`).

---

## 4. Evidence matrix

Setting distance is PR-2.2's class at the grid horizon(s) where the effect can enter; "-" = no mapping.

| Method | Task | Horizon | Metric | Reported result | Setting distance | Locator | Excerpt (verbatim) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NN3 (GKX) | all CRSP stocks, 1987-2016 | 1 month | R2 vs zero | 0.40% | class 1 at h 21, 42 (not mapped) | Table 1 | "Neural networks are the best performing nonlinear method, and the best predictor overall." |
| NN3 (GKX) | top 1,000 stocks | 1 month | R2 vs zero | 0.70% | class 0 at h 21, 42 (not mapped) | Table 1 | "break out predictability for large stocks (the top 1,000 stocks by market equity each month)" |
| LSTM (FK) | S&P 500, 1992-2015 | 1 day | hit rate, k = 10 selections | 54.3% | class 0 at h 1, 2 (not mapped; screen FAIL) | Sec. 4.1.2 | "115, 000 top and flop stocks, of which 54.3 percent are correctly classified." |
| Ensemble (KDH) | S&P 500, 2010-2015 | 1 day | annualised return after costs | -14% to -25% | class 0 at h 1, 2 (not mapped; screened PASS) | Sec. 5.3 | "All base learners and the ensemble produce negative annualized returns ranging between -14 and -25 percent p.a. after transaction costs." |
| StockGPT | US stocks, 2001-2023 | 1 day | mean daily cross-sectional adjusted R2 | 1.2% | class 1 at h 1, 2 (not mapped; screened PASS) | Table 2 | "the average cross-sectional R2 is 1.2% equivalent to a 11% cross-sectional correlation" |
| Restricted regressions (CT) | US index, 1927-2003 | 1 month | R2 vs historical mean | median 0.249% (Panel D) | class 2 at h 21, 42 (mapped 0.00249; screen FAIL) | Table 1, Panel D | "the earnings-price ratio of 0.25% in Panel D of Table 1." |
| Random-feature ridge (KMZ) | US market, 1926-2020, volatility-standardised | 1 month | R2 vs zero; information ratio vs market | 0.6% (Table 1; the text says 1%); 0.31 a year, before costs | class 2 at h 21, 42 (not mapped; screen FAIL) | Table 1, Panel A | "In Panel A, the out-of-sample R2 is 1% per month, with a Sharpe ratio of 0.46 with an information ratio of 0.31 versus the market." |
| Random forest (CSV) | 29 DJIA stocks, 2001-2017, expanded predictor set (M_ALL; about equal to HAR on HAR's lags) | 1 day | MSE vs HAR | -9.9% | volatility (U3; screen FAIL) | Table 3 | "It delivers a 9.9% reduction in MSE against HAR." |
| Frozen-memory LMU (PLMU) | psMNIST; Mackey-Glass | - | accuracy; NRMSE | 98.49% vs LMU 97.15%; 0.044 vs 0.049 | not equities | Tables 2, 3 | "LSTM LMU Hybrid Our Model 0.059 0.049 0.045 0.044" |

---

## 5. The catalogue's effects by (h, kind, class), ready for PR-2.2

`effects_tables.md` lists every return effect at every grid horizon where its class is defined, with its kind(s), screen
result and mapping. PR-2.2 admits one effect per source per (h, kind). The tables carried two for gkx2020 (all stocks,
top 1,000) and two for fk2018 at the same (h, kind); the build now marks the one that counts (the `counts` column: a
mapped effect first, then the headline, then the nearest class) and lists the others, as it does kmz2024's two. In
summary:

- h 1 and 2, own-ticker and cross-sectional: class 0 (kdh-ens-k10-net-2010, screened PASS; fk-acc-k10, screen FAIL,
  which counts for fk2018, fk-net-2010-2015 listed beside it; none mapped) and class 1 (stockgpt-fm-d; screened PASS;
  NOT mapped). h 3: the same effects at class 2. h 5: none.
- h 10: class 2 (gkx-nn3-all-m and stockgpt-fm-20d; NOT mapped) and, market-wide, class 3 (ct-panelD-median-m, mapped
  0.00249, and kmz-nl-r2-m, not mapped; both screen FAIL).
- h 21 and 42: class 0 (gkx-nn3-top1000-m, which counts for gkx2020), class 1 (stockgpt-fm-20d; gkx-nn3-all-m listed),
  and market-wide class 2 (ct-panelD-median-m, mapped; kmz-nl-r2-m, not mapped); only ct-panelD-median-m is mapped,
  and it fails the screen, as kmz2024 does. h 63: class 2 and 3 entries only, none mapped and screened.
- So no (h, kind) cell holds a mapped, screened effect: by PR-2.2's rule PES_h,k is UNDETERMINED in every cell on this
  catalogue. For the market-wide kind at h 10 to 63 that is an artefact of coverage, not of PR-2.3: PR-2.2 pools outward
  to classes 2 and 3, and the line left those unassessed (72 title-level E-PRIORITY records; Welch and Goyal's effects
  not extracted; the Goyal, Welch and Zafirov update, open at the publisher, not attempted; no forward snowballing from
  Welch and Goyal or Campbell and Thompson). Index sources from at least two independent author groups report the
  out-of-sample R2 against the historical mean that PR-2.3 maps as reported: Neely, Rapach, Tu and Zhou
  (10.20955/wp.2010.008; monthly; macro and price-based technical predictors) and Ferreira and Santa-Clara
  (10.3386/w14571; 0.68% to 1.55% monthly), both open and read raw by the result review; Rapach, Ringgenberg and Zhou
  (10.1016/j.jfineco.2016.03.004), Dong, Li, Rapach and Zhou (10.1111/jofi.13099) and Kelly and Pruitt
  (10.1111/jofi.12060) at discovery level. PES_21 and PES_42 of the market-wide kind are probably determinable once they
  are catalogued and screened (S2 will decide several). This is reported, not fixed: L5's pre-registration fixes PES
  (the pre-registration's Part 9), and the catalogue is incomplete (Parts 1.3 and 9).

---

## 6. E5: the evidence PR-5.4 needs per use case and horizon

E5 concerns return targets and use cases U1 and U2; the same literature evidence serves both. Per grid horizon h
(`effects_tables.md`, second table; `prisma.json`, `e5_evidence_by_h`): eligible screened effects in classes 0 or 1 that
PR-2.3 maps -- **none at any h**; independent author groups -- 0; any 95% lower bound above 0 -- none. The SESOI_u,h
values are not ratified (pre-registration PR-0.4), so no E5 verdict is computed here; it is computed once they exist.
The rule's structure is worth stating beside the evidence: SUPPORTED and REFUTED both need at least two independent
eligible effects in classes 0 or 1 at h, so with the present catalogue every (u, h) would be UNDETERMINED whatever SESOI
is ratified, unless the catalogue grows (Parts 1.3 and 9) or PR-2.3 gains a mapping for the statistics this literature reports
(Part 7, item 1). That holds for this catalogue only. The result review (lane L1R-C) read raw two eligible class-0
sources at h 1 and 2 outside it, from independent author groups, each with a statistic PR-2.3 maps. Becker and
Leschinski (2018), Hannover Economics Discussion Paper 624 (kept at screening as `becker2018`, never sought): the 30 DJIA
stocks of 1 January 1996, delisted ones kept until their series end; variables chosen on 1996-2003; out of sample
2004-2017; a daily sign hit rate of 51.99% (logistic regression, the best of six classifiers) against 50.86% for the
always-up forecast on the same rows (Table 3, DM 2.14), which p - p0 + 1/2 maps to R2 0.0013 (fitted, own-ticker; the
six classifiers' median maps to about 0.00001). Dehkordi et al. (2026), arXiv 2611.03985: point-in-time S&P 500 news
events, a hash-frozen plan, a blinded January-July 2026 test; the primary model's mean daily Spearman IC with the move
after the open, the only target that starts after its 09:15 reading, is 0.010 (t = 0.82; Table 3), mapped to R2 0.00011
(fitted, cross-sectional; 0.00006 raw-return equivalent); its close-to-close 0.020 includes the overnight move. With
both, E5 at h 1 and 2 is no longer UNDETERMINED by construction: its verdict would turn on the ratified SESOI_u,h and
on m_u. Neither is catalogued or verified under PR-5.6 here; both must be before E5 is computed.

---

## 7. Implications

1. **For S and the pre-registration (PR-2.3).** The most-cited single-stock evidence reports an R2 against a ZERO
   forecast (GKX), means of per-date cross-sectional R2 (StockGPT), or hit rates and returns of extreme selections
   (Fischer and Krauss; Krauss, Do and Huck). PR-2.3 maps none of them, which empties classes 0 and 1. Two amendments
   would change that, both post hoc and only by a new pre-registration version (PR-0.5): a bound for R2 against zero
   (GKX report the historical-mean benchmark to inflate R2 by about three points, so an R2 against zero is a lower bound
   on the historical-mean R2 where, as they find, the mean is worse than zero), and a mapping for (mean IC)^2 recovered
   from a mean of IC^2 (it cannot be: the mean IC is not reported). The proposed text is in
   `tmp/reeval/l1/proposed_prereg_note.txt` for the orchestrator, with the result review's additions below; L1 changes
   no rule.
   Neither amendment is needed for PR-2.2 or PR-5.4 to be computable: as written they compute UNDETERMINED, and a bound
   is not a value, so the first could enter PR-5.4's REFUTED clause but not PES's median. What computability does need
   once mapped hit rates or ICs enter (Part 6) are two **amendment candidates** for the pre-registration, recorded here
   and not adopted (the result review's L1C-14): (a) a sign convention, since PR-2.3 squares the mapped correlation, so a
   specification worse than its constant forecast maps to a positive R2, against PR-2.2's "Effects at or below zero
   enter as reported"; (b) whether PR-5.4's 95% lower and upper bounds are one- or two-sided (a t between 1.65 and 1.96
   clears 0 only one-sided). Both are **post hoc**: they come after L1's results (PR-0.5), and adopting either, or either
   proposal above, would be post hoc for every effect already catalogued (PR-0.4). They are to be decided in a logged
   amendment before part 2 computes anything; this note does not change the pre-registration. Two questions go to the
   orchestrator beside them. Does an information ratio against the market enter PR-2.3's Sharpe branch as
   DeltaS^2 = IR^2? KMZ's linear z = 10^3 strategy's 0.33 would map to a monthly R2 near 0.9% while its reported
   out-of-sample R2 is -3.8%, so the branch's output is not a fitted forecast's R2, which bears on PR-2.3's FITTED label
   (the result review's L1F-10; `kmz-nl-ir-m` is not mapped meanwhile). And proxy noise pulls the U3 ratio margin
   delta_3 toward being met (RQ5, Losses; L1F-9), which bears on L5 and PR-1.3.
2. **For S (E5, E4).** The literature does not supply the "well-powered out-of-sample nulls in or near this setting"
   E5's presence needs; what it does supply, in class 0 at h 1, is economic decay to zero or below after costs by
   2010-2015 [kdh2017; fk2018], one author group's evidence (Krauss is on both), which is not the same as a
   statistical null: the screened source reports its models' returns before costs still positive there [kdh2017:
   kdh-c4], evidence against one; and a class-0 source outside the catalogue (Part 6; not yet catalogued or verified)
   reports daily sign predictability that survives transaction costs over 2004-2017.
3. **For L5 and LD (S3).** By the screen's own definition the study's universes (megacap5 and the other named sets of
   today's large companies) would grade S3 FAIL: a universe chosen on later membership. That biases a return study toward
   survivors' drift and is a property E0 and E3 should name.
4. **For L5 (T3.2, U3).** QLIKE and MSE are the robust losses for a daily-return proxy [patton2011]; the HAR's three
   components are the standard baseline [corsi2009]; GARCH(1,1) is beaten on IBM by leverage models in the published
   version [hl2005_abstract] -- an asymmetric GARCH is a candidate baseline beside GARCH(1,1). Evidence on whether ML
   beats HAR on single stocks conflicts [csv2023; audrino2024] and hinges on the information set as much as the fitting
   scheme: CSV's random-forest gain needs predictors beyond HAR's lags, and Audrino and Chassot's null holds when both
   sides use realized volatility and VIX only. Two cautions: the asymmetric-GARCH candidate rests on one unscreened
   abstract sentence about one stock [hl2005_abstract], and three fetched ML-volatility studies were never catalogued or
   assessed (Zhang et al., arXiv 2202.08962, which by the result review's reading reports neural networks beating
   HAR-type baselines out of sample on pooled US stocks; Kilic, FEDS 2025-061r1; Pollok, arXiv 2506.07928;
   `prisma.json`, `full_text_assessment`), so the balance of that evidence is not yet assessed.
5. **For L2 and L5 (E6, RQ7).** The readout regime at P near T is where ridgeless risk diverges [hmrt2022]; random-feature
   gains in return timing may be mechanical momentum [nagel2025], so an RFF readout's gain needs a momentum control.
6. **For L4 and L0 (RQ1, RQ2).** The frozen-memory result [plmu2021] supports E2's prior; S4's Lemma 3.2 concerns LegS,
   so juniper-recurrence#248 needs the LegT matrix's own measurement (L0, N3), not this citation.
7. **For L5 (RQ6).** No source shows a delta-t-aware model gaining on daily equity data; the trading-time clock rests on
   one index-level paper here, since French and Roll could not be retrieved.

---

## 8. Not reached, and known limits

- Not retrieved raw: French and Roll (1986); the Hansen and Lunde (2005) publisher PDF; Clark and West; Bailey et al.
  (2014); the PRISMA 2020 statement; Rapach, Strauss and Zhou (2010) (no open copy found); Jiang, Kelly and Xiu (2023)
  (SSRN only; not attempted); the Goyal, Welch and Zafirov 2022 update (publisher pages not attempted).
- Fetched but not catalogued (no claim used): Chronos, TimesFM, Lopez-Lira and Tang, Guijarro-Ordonez et al., Zhang et
  al. (2023), Kilic (2026), Pollok (2025), the quantum reservoir computing paper, Chan et al. (1994), the S4D, LSSL, NG-RC
  and HiPPO-training papers, the Jiang (2021) survey, Mandal (2026), arXiv 2312.09048 (`rnc2024`) and a landing page for
  French and Roll: 17 in all. None was assessed or excluded on merit, while PRISMA 2020 asks for "reports excluded, with
  reasons"; `prisma.json`'s `full_text_assessment` now lists each with what is known of it (Lopez-Lira and Tang's
  daily regressions carry firm and date fixed effects, so their adjusted R2 is not a forecast R2), and part 2 classifies
  them (Part 9).
- Excerpts come from working papers where marked "WP"; the published versions may differ (they do for Hansen and Lunde).
- Snowballing: round 1 only; the stopping rule was not met (Part 1.3).
- Kept at screening and never sought (budget): the 17 keys (16 records) listed in Part 1.2.
- Identified by the result review (lane L1R-C) and not in the catalogue; read raw by the review where so marked, otherwise
  at discovery level. RQ4: Becker and Leschinski (2018, raw) and Dehkordi et al. (2026, arXiv 2611.03985, raw), Part 6;
  Wolff and Echterling (10.1002/for.3021; weekly; S&P 500 historical constituents; a cross-sectional-median target);
  Jiang, Kelly and Xiu (10.1111/jofi.13268); Avramov, Cheng and Metzker (10.1287/mnsc.2022.4449). Index level (PES's
  market-wide kind): Part 5. RQ6: Nelson (10.2307/2938260; non-trading days in EGARCH), Barclay, Litzenberger and
  Warner (10.1093/rfs/3.2.233), Jones, Kaul and Lipson (10.1016/0304-405X(94)90032-9, kept as `jkl1994`), Tsiakas
  (10.1016/j.jbankfin.2007.03.008; not the record kept as `tsiakas2008`, which is the catalogued 2004 paper's OpenAlex
  record). RQ9: Chen and Zimmermann (10.1093/rapstu/raz011) and Jacobs
  and Mueller (10.1016/j.jfineco.2019.06.004), counter-evidence beside jkp2023; Chordia, Goyal and Saretto
  (10.1093/rfs/hhaa018); Chen and Velikov (10.1017/s0022109022000874, kept as `cz2022`); on machine-learning defects,
  Glasserman and Lin (10.3905/jfds.2023.1.143) and Arnott, Harvey and Markowitz (10.3905/jfds.2019.1.064). RQ3:
  state-space models on stock data exist (e.g. arXiv 2402.18959).
- Crossref metadata errors met: NBER w10483's first author is recorded as "Goval" (Goyal), and the Data Intelligence
  title double-escapes its ampersand; the catalogue records what Crossref holds, with a note.

---

## 9. Part 1's scope, and what part 2 must do

Part 1 (this version) holds the protocol, 25 logged queries, one snowballing round from three roots, and 39 catalogued
sources whose 216 checks pass. It completes priority 3 (the identities), covers priority 1 (RQ4, RQ9, RQ5, RQ6) in part,
as Parts 3 to 6 report, and priority 2 by its roots and one round. It does not hold the sources listed below, the 17
kept keys never sought, the 17 retrieved reports never assessed, a second snowballing round, or the stopping rule.
"PES UNDETERMINED in every cell" (Part 5) and "E5 not computable" (Part 6) are therefore part 1's state, partly a gap in
coverage (the result review's lane C), not a finding about the literature.

Part 2 must, before any E5 verdict or PES value is computed:

1. catalogue and screen (PR-5.2, PR-5.6) the sources the result review's lane C names: Becker and Leschinski (2018) and
   Dehkordi et al. (2026), class 0 at h 1 and 2 (Part 6); Neely, Rapach, Tu and Zhou, and Ferreira and Santa-Clara,
   index sources of class 2 (Part 5); Welch and Goyal's per-predictor effects; and Goyal, Welch and Zafirov;
2. seek the full texts of the 17 kept keys never sought (16 records: Part 1.2), and the plan's roots Jegadeesh (1990)
   and Lehmann (1990);
3. run snowballing round 2, and cover priority 2 (RQ1, RQ2, RQ7, RQ3, RQ8);
4. meet the stopping rule (PR-5.6: two consecutive rounds adding no eligible source).

Beside these, from the result review's other findings: screen the volatility sources corsi2009, hl2005, hl2005_abstract
and brini2026 before L5 relies on them (L1C-5); classify the 17 retrieved reports never catalogued (L1C-8; zhang2023,
kilic2026 and pollok2025 bear on RQ5: L1C-7); seek the Tsiakas (2008) article and the RQ6 and RQ9 candidates of Part 8
(L1C-9); and settle Part 7 item 1's amendment candidates in a logged amendment before computing anything (L1C-14).

---

## Validation record

### Result review, 2026-12-03 (MEDIUM-HIGH rigor, two lanes)

Both lanes' findings and fixes are archived in `reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review/`
(`lane-F_findings.txt`, `lane-F_fixes.json`, `lane-C_findings.txt`, `lane-C_fixes.json`). Their raw re-fetches and
scripts stay in `tmp/reeval-l1-review/` (gitignored); no raw paper is committed.

- **Lane F (independent raw re-fetch).** Lens: every source behind a numeric claim, plus a seeded random third of the
  rest (seed 7919), re-fetched raw from its identifier alone; in the end all 39. Re-derived: 39 of 39 titles, first
  authors and years against the arXiv API or Crossref; 37 of 39 raw copies byte-identical (fk2018 and kdh2017 differ
  only by EconStor's per-download stamp, their extractions identical); 110 excerpts, 107 on the stated page after
  whitespace normalisation and 3 after NFKC folding; Sheppard's and the rank-to-Pearson identities; Campbell and
  Thompson's equations and Table 1; `identity_check.json`'s closed form (an 80-node Gauss-Hermite quadrature agrees to
  1e-16), and its Monte Carlo bit for bit. Counts: 0 BLOCKER, 6 MAJOR, 13 MINOR, 4 NIT.
- **Lane C (coverage and selection).** Lens: what the search missed, and whether eligibility and the screen were applied
  evenly, by its own discovery queries (OpenAlex, the arXiv API, Crossref, Semantic Scholar) and five full texts it
  fetched raw. Re-derived: the kept records never sought; the three forward roots' OpenAlex citer counts; the protocol's
  timestamps against the first fetch and query; and two class-0 and two class-2 sources outside the catalogue whose
  statistics PR-2.3 maps. Counts: 0 BLOCKER, 5 MAJOR, 8 MINOR, 1 NIT.
- **How the fixes landed.** Every finding is accepted; none is rejected. Of the 43 text fixes, 39 applied as written
  (`util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py`); four of lane C's (L1C-4a, L1C-4c, L1C-6, L1C-7a), written against
  text that lane F's fixes changed, were merged by hand into lane F's entries for L1F-3, L1F-5 and L1F-4. The editor then
  aligned the status line, Parts 1.2, 2, 4, 5 and 8 and this record with the rebuilt outputs, and added Part 9. The
  catalogue-side fixes are made by `util/ad-hoc/2026-12-03_lmu_reeval_l1_review_edits.py`; each edited entry's
  `result_review` lists them. It adds four claims (kdh-c4, gns-c2, csv-c3, hmrt-c2), each located on its page before it
  was written. The build (`util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py`) now gives each PR-2.3 refusal its reason
  before looking for a value, marks the one effect per source per (h, kind) that counts, removes duplicates before
  screening, lists the plan's roots and the retrieved but uncatalogued reports in `prisma.json`, and records the Monte
  Carlo's standard errors and the ratio's R2 -> 0 limit in `identity_check.json`. Re-run over the whole catalogue, the
  verify script reports 216 checks, 0 FAIL, 0 UNVERIFIED (`verify_report.txt`).
- **Where the editor departs from a lane's figure.** L1F-19 gave 25 duplicates, 293 records screened and 46 kept, from
  the line's record identity (identifiers, else the title). Linking records that share identifiers, a normalised title
  or a kept key finds 30 duplicates: the line's two E-DUP exclusions, zhang2023's DOI and arXiv records, and two
  backward references listed twice. That leaves 288 screened and 45 kept, since tsiakas2004 and tsiakas2008 are one
  OpenAlex record kept under two keys. Lane C's 17 never-sought keys are therefore 16 records, and the Tsiakas (2008)
  article its L1C-9 names is not the record kept as tsiakas2008.

| Finding | Severity | Defect (one line) | Verdict |
| --- | --- | --- | --- |
| L1F-1 | MAJOR | The squared-Sharpe precision: as R2 -> 0 the realised ratio tends to (1 - 3 S_h^2)/(1 + S_h^2), a gap set by S_h, not by R2 | Accepted: Identities row rewritten; `identity_check.json` records the limit |
| L1F-2 | MAJOR | fk2018 graded S1 PASS, though its dropout was set "in initial experiments" on unnamed data; S4 is FAIL | Accepted: S1 UNCLEAR, S4 FAIL, screen FAIL; RQ9, Part 5 |
| L1F-3 | MAJOR | "Edge gone after 2010" read the after-cost profit as the forecasts' edge | Accepted: kdh-c4 added; RQ4, RQ9, Part 7 item 2 (merged with L1C-4) |
| L1F-4 | MAJOR | CSV's 9.9% needs the expanded set M_ALL; on HAR's lags the forest is about equal | Accepted: csv-rf-mse-1d names M_ALL, csv-c3 added; RQ5, Parts 4 and 7 |
| L1F-5 | MAJOR | stockgpt2024's S3 graded more strictly than gkx2020's on the same CRSP universe | Accepted (with L1C-6): S3 PASS, screen PASS; no mapping changes |
| L1F-6 | MAJOR | The User-Agent `juniper-lit-review/1.0` named the project and was recorded as generic | Accepted: constant now `lit-review/1.0`; disclosure below |
| L1F-7 | MINOR | gns2022: four of its five grades contradict its text | Accepted: S1 and S3 UNCLEAR, S4 FAIL, S5 PASS; screen still FAIL |
| L1F-8 | MINOR | The Monte Carlo's agreement stated without its standard error | Accepted: standard errors in `identity_check.json` and the Identities row |
| L1F-9 | MINOR | Patton's robustness does not make the ratio margin delta_3 proxy-invariant | Accepted: RQ5 scoped; the point goes to the orchestrator (Part 7 item 1) |
| L1F-10 | MINOR | kmz2024's eligibility misread (its headline R2 is positive), and an index source left unscreened | Accepted: eligibility corrected; two effects, not mapped; S5 FAIL; IR question to the orchestrator |
| L1F-11 | MINOR | 242 columns against 189 rows lie above the interpolation boundary, not below | Accepted: hmrt-c2 added; hmrt-c1 and RQ7 corrected |
| L1F-12 | MINOR | Brini et al.'s 50 assets are equities, currencies and futures, not single US stocks | Accepted: RQ5 |
| L1F-13 | MINOR | Zeng et al.'s "often" became "always" | Accepted: RQ8 |
| L1F-14 | MINOR | The 0.64% figure cited an entry (gns-c1) that does not hold it | Accepted: gns-c2 added; RQ4 |
| L1F-15 | MINOR | fk-net-2010-2015's excerpt was the random forest's sentence | Accepted: the LSTM's sentence |
| L1F-16 | MINOR | corsi-c3 carried no setting | Accepted: its series and metrics; RQ5 |
| L1F-17 | MINOR | PR-2.3 refusals with the wrong reason or none; long-short Sharpe ratios refused only implicitly | Accepted: the build gives the PR-2.3 reason; `statistics_not_mapped` in fk2018 and kdh2017 |
| L1F-18 | MINOR | StockGPT's kind assigned unlike fk2018's; its statistic is an adjusted R2 | Accepted: cross-sectional kind added; value text |
| L1F-19 | MINOR | Duplicates carried through screening and counted as outcomes | Accepted: removed before screening (30, as above); Part 1.2 |
| L1F-20 | NIT | The verifier folds NFKC, wider than "whitespace-normalised" | Accepted: the rule applied is stated |
| L1F-21 | NIT | EconStor stamps each download, so two raw sha256 values cannot be reproduced | Accepted: `fetched_version` names text_sha256 as the reproducible identity |
| L1F-22 | NIT | ct-c1's excerpt stopped mid-sentence | Accepted: the 49-word passage |
| L1F-23 | NIT | "on the test set" was an inference stated as text | Accepted: RQ9 states the inference |
| L1C-1 | MAJOR | E5's "none at any h" is coverage: two eligible class-0 sources lie outside the catalogue | Accepted: Part 6; cataloguing them is part 2's (Part 9) |
| L1C-2 | MAJOR | PES's market-wide UNDETERMINED is coverage: wg2008 unextracted, index sources missed | Accepted: Parts 2 and 5; wg2008 now bears on E5; extraction is part 2's |
| L1C-3 | MAJOR | Scope overstated: kept records never sought, forward sets keyword-filtered, roots missed | Accepted: status line, Parts 1.2, 1.3, 8 and 9 |
| L1C-4 | MAJOR | The class-0 decay rests on one author group, and counter-evidence is omitted | Accepted: merged into L1F-3's RQ4 and Part 7 texts; RQ9 |
| L1C-5 | MAJOR | The screen applied unevenly; volatility sources and wg2008 unscreened | Accepted: marked NOT SCREENED (Part 1.2, RQ5, RQ9); their screening listed for part 2 |
| L1C-6 | MINOR | gkx2020 and stockgpt2024 graded differently on one universe | Accepted: resolved with L1F-5 |
| L1C-7 | MINOR | RQ5's conflict rests on two papers; three fetched ML-volatility studies uncatalogued | Accepted: RQ5, Part 7 item 4 (merged with L1F-4) |
| L1C-8 | MINOR | 17 retrieved reports left out without a reason; no full-text stage | Accepted: `prisma.json` `full_text_assessment`; Part 8; classification is part 2's |
| L1C-9 | MINOR | RQ6 and RQ9 rest on one source each; Lehmann coded E-TOPIC | Accepted: Parts 1.3 and 8; the screen record is left as made |
| L1C-10 | MINOR | What GKX's numbers convert to, and which way the omission cuts, unstated | Accepted: RQ4 monthly bullet |
| L1C-11 | MINOR | Two effects per source at one (h, kind) | Accepted: the build marks the one that counts; Part 5 |
| L1C-12 | MINOR | Three departures from the protocol and the plan unreported | Accepted: Part 1.1 |
| L1C-13 | NIT | Duplicates screened again; the roots not counted | Accepted: with L1F-19; the roots counted in Part 1.2 and `prisma.json` |
| L1C-14 | MINOR | Computability needs a sign convention and the bounds' sidedness | Accepted: amendment candidates, post hoc, in Part 7 item 1; pre-registration unchanged |

- **Part 2** (Part 9), before any E5 verdict or PES value is computed: catalogue and screen (PR-5.2, PR-5.6) Becker and
  Leschinski (2018), Dehkordi et al. (2026), Neely, Rapach, Tu and Zhou, Ferreira and Santa-Clara, Welch and Goyal's
  effects, and Goyal, Welch and Zafirov; seek the 17 kept keys never sought (16 records) and the roots Jegadeesh and
  Lehmann; run snowballing round 2 and cover priority 2 (RQ1, RQ2, RQ7, RQ3, RQ8); meet the stopping rule. Until then
  "PES UNDETERMINED in every cell" and "E5 not computable" are part 1's state, partly a gap in coverage, not a finding
  about the literature.
- **Disclosure (L1F-6).** Until the result review, every request of the line's scripts carried the HTTP User-Agent
  `juniper-lit-review/1.0`, which names the project; the only other header was Accept, and no request carried an e-mail
  address or a name. They were: 25 search queries (OpenAlex 18, the arXiv API 7); 62 full-text fetch attempts on 21
  publisher, repository and author hosts (arXiv; NBER; EconStor; RePEc and EconPapers; the Federal Reserve Board; the
  Kansas City Fed; Wiley Online Library; the AMS; the BMJ; SciEngine; NeurIPS proceedings; the Caltech resolver; Aarhus
  University's repository; pages at UTS, WU Vienna, Toronto's Rotman School, Groningen, Houston's Bauer College,
  gwern.net and the KEA); and the verify script's identifier look-ups (the arXiv API and Crossref; 44 cached responses).
  The string is in those services' logs and cannot be withdrawn. It came from the orchestrator's brief, so the error is
  the orchestrator's. The constant is now `lit-review/1.0` (`util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py`); the raw
  records (`meta.json`) keep what was sent; the review's rebuild and verify runs made no request.
- **Verdict**: yes, with the fixes above, as part 1 of the review.
