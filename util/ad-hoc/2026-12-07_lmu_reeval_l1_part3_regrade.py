#!/usr/bin/env python3
"""
Line L1, part 3, item 1: regrade the existing catalog under the pre-registration's v1.1 (its rulings of 2026-12-04 and
2026-12-05T10:01:10Z), as reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part3.md (P3-1 to P3-7) applies them.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-07
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1 part 3: PR-2.2, PR-2.3, PR-5.1 to PR-5.3)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py; util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py;
         util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py; tmp/reeval/briefs/L1_PART3.md;
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md

Run with ``python -I -B`` (it reads the fetched extractions, which are untrusted data). Idempotent: each catalog file it
changes is backed up once to tmp/reeval/l1/part3/backup_cat/ and every run rebuilds the part-3 fields from that backup,
so a second run writes the same bytes. Per existing entry (part 1's and part 2's; the entries part 3's forks add are
graded by them, under the same protocol), it:

- moves part 2's per-source grades from ``screen`` to ``screen_part2_per_source`` (superseded; P3-1) and keeps part
  2's per-claim grades in ``screen_per_claim`` (a record);
- writes ``screen_v11``: S1, S2 and S5 per unit (a counted specification and the claim its effect rests on), S3 and S4
  once per source (ruling (k2), P3-1), with ruling (i)'s criterion for a pretrained model's training data (P3-5);
- adds to effects the fields of rulings (g) (``g_chosen_after_results``, ``g_basis``, ``bonferroni_k``: P3-2), (h)
  (``h_arithmetic``, the losses an R2 is computed from: P3-3) and (O1) (``o1_lower_bound``, ``o1_basis``: P3-4);
- codes reviews and surveys discovery only (ruling (m), P3-7);
- records each author's full name and ORCID with its basis (ruling (l), P3-6), from Crossref and OpenAlex records
  fetched once (generic User-Agent; cached under tmp/reeval/l1/part3/P3-A/authors/) and checked against the source's
  first pages;
- appends a ``part3_edits`` list ({by, utc, change, ruling, rule}) to each edited entry;
- writes tmp/reeval/l1/part3/regrade_edits.json (every change, with the ruling and part 2's value beside), which the
  build copies into the committed regrade record.

Every excerpt it adds is located in the source's own extraction before it is written (the run stops otherwise). It
computes no PES value and no E5 verdict, and compares nothing with any SESOI.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import re
import sys
import unicodedata
import urllib.parse
from pathlib import Path
from typing import Any

_HERE = Path(__file__).resolve()


def _load(name: str, file_name: str) -> Any:
    """Load a sibling ad-hoc script by path (the ad-hoc directory is not a package)."""
    spec = importlib.util.spec_from_file_location(name, _HERE.with_name(file_name))
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {file_name}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


C = _load("lmu_reeval_l1_common", "2026-12-03_lmu_reeval_l1_common.py")
V = _load("lmu_reeval_l1_verify", "2026-12-03_lmu_reeval_l1_verify_citations.py")
BY = "P3-A"
CAT = C.L1_TMP / "cat"
DRAFT = C.L1_TMP / "draft"
PART3 = C.L1_TMP / "part3"
BACKUP = PART3 / "backup_cat"
AUTH_CACHE = PART3 / "P3-A" / "authors"
PROTOCOL = C.OUT / "protocol_part3.md"
PROTOCOL_SHA256 = "0f2ed806675932c21e64a9f089ea5cbe9f133dc94a9f64cf3f302fdebe06eee9"
RULE_K2 = "(k2) 2026-12-05T10:01:10Z, with (k) 2026-12-04T07:21:04Z: S1 and S5 per claim, S2 per specification, S3 and S4 per source (v1.1 PR-5.2)"
RULE_G = "(g) 2026-12-05T10:01:10Z: PR-2.2 widens only a headline chosen after the evaluation results were seen (v1.1 PR-2.2)"
RULE_H = "(h) 2026-12-05T10:01:10Z: PR-2.3 maps an R2 computed exactly from reported MSEs on the same rows (v1.1 PR-2.3)"
RULE_O1 = "(O1) 2026-12-05T10:01:10Z: an R2 against a zero forecast, the mean reported worse on the same rows, is a lower bound only (v1.1 PR-2.3)"
RULE_I = "(i) 2026-12-05T10:01:10Z: a pretrained model's training data are inputs under S2 (v1.1 PR-5.2)"
RULE_L = "(l) 2026-12-05T10:01:10Z: authors by ORCID, else full name (v1.1 PR-5.3)"
RULE_M = "(m) 2026-12-05T10:01:10Z: reviews and surveys admitted and coded discovery only (v1.1 PR-5.1)"
SAME = "same"  # copy part 2's per-source grade for this criterion
NA_STAT = {"grade": "NOT APPLICABLE", "reason": "P3-1: the counted effect is a statistical claim, so S5 does not apply to it (v1.1 PR-5.2), whatever the source's separate economic claims"}


def g(grade: str, reason: str, excerpt: str | None = None) -> dict[str, Any]:
    out: dict[str, Any] = {"grade": grade, "reason": reason}
    if excerpt:
        out["excerpt"] = excerpt
    return out


def unit(uid: str, what: str, effects: list[str], claims: list[str], s1: Any = SAME, s2: Any = SAME, s5: Any = SAME) -> dict[str, Any]:
    return {"id": uid, "what": what, "effects": effects, "claims": claims, "S1": s1, "S2": s2, "S5": s5}


# The v1.1 grades per existing screened entry (file stem -> units; S3 and S4 stay part 2's per-source grades unless an
# override is given). Decided entry by entry from the catalog's text and the sources' extractions, under P3-1 to P3-5.
GW_LAG = "the publication lags of the accounting inputs (earnings, dividends, book values) are not stated in the fetched text"
UNITS: dict[str, list[dict[str, Any]]] = {
    "ct2008": [unit("u1", "the median over Panel D's 15 restricted predictive regressions (monthly R2 against the historical mean)", ["ct-panelD-median-m"], ["ct-c1", "ct-c2"],
                    s2=g("UNCLEAR", "P3-1: the counted effect is the median over Panel D's 15 predictors, so its counted specification is those 15; " + GW_LAG + " for the accounting predictors among them (the median itself is the earnings-price ratio's), so the worst grade among them is UNCLEAR. Part 2's per-claim PASS graded the price-based predictors only while the counted effect stayed the median over all 15"),
                    s5=NA_STAT)],
    "rq4_wg2008": [unit("u1", "the median over Table 1 Panel A's 15 monthly specifications (R2 against the prevailing mean, computed from the reported RMSEs)", ["wg-median15-m"], ["wg-c1", "wg-c2"],
                        s2=g("UNCLEAR", "P3-1: the counted effect is the median over Panel A's 15 specifications; e/p, d/e, the kitchen sink and the model-selection forecast use S&P 500 earnings with no stated publication lag (claim wg-c6), so the worst grade among the 15 is UNCLEAR. Part 2's per-claim PASS took the 11 specifications that state or need no lag while the counted effect stayed the median over all 15"),
                        s5=NA_STAT)],
    "rq4_rrz2016": [unit("u1", "the short-interest index (SII) alone in a predictive regression, monthly and quarterly", ["rrz-sii-m", "rrz-sii-q"], ["rrz-c1", "rrz-c2", "rrz-c3"],
                         s2=g("PASS", "P3-1: the counted specification is the univariate regression on SII, whose inputs were public at each forecast date (claim rrz-c3) and whose trend is estimated on data through month t; the 14 Goyal-Welch comparison predictors are other specifications, not inputs of this one", "claim:rrz-c3"),
                         s5=NA_STAT)],
    "rq4_nrtz2014": [unit("u1", "PC-ALL, the headline (principal components of all 14 macroeconomic and 14 technical predictors)", ["nrtz-pcall-m"], ["nrtz-c1"],
                          s2=g("UNCLEAR", "P3-1: PC-ALL uses all 14 macroeconomic variables, and " + GW_LAG + " (inflation's one-month delay is stated)", "same:S2"), s5=NA_STAT),
                     unit("u2", "the median over the 31 reported specifications (PR-2.2's alternative reading, recorded beside)", ["nrtz-median31-m"], [],
                          s2=g("UNCLEAR", "P3-1: the median's counted specification is the 31 specifications, which include the 14 macroeconomic regressions, PC-ECON and PC-ALL with unstated accounting lags: worst grade UNCLEAR"), s5=NA_STAT)],
    "rq4_fsc2011": [unit("u1", "the median over the 16 predictors of the sum-of-the-parts method with the multiple-growth regression", ["fsc-sop-median16-m"], ["fsc-c1", "fsc-c3b"],
                         s2=g("UNCLEAR", "P3-1: the sum-of-the-parts forecasts use earnings growth and the 16 predictors include accounting ratios; " + GW_LAG + " (inflation's lag is stated)", "same:S2"), s5=NA_STAT)],
    "rq4_kp2013": [unit("u1", "partial least squares on the 100 size and value portfolios' book-to-market ratios (the headline)", ["kp-pls100-m"], ["kp-c1", "kp-c3"],
                        s2=g("UNCLEAR", "P3-1: the inputs are portfolio book-to-market ratios from Kenneth French's website; the book values' publication lag at each monthly forecast date is not stated in the fetched text", "same:S2"), s5=NA_STAT),
                   unit("u2", "the median over the three predictor sets (recorded beside)", ["kp-median3-m"], [],
                        s2=g("UNCLEAR", "P3-1: all three predictor sets are book-to-market ratios with unstated lags"), s5=NA_STAT)],
    "rq4_babiak2026": [unit("u1", "the LSTM on the twelve Welch and Goyal predictors (the headline)", ["babiak-lstm-r2q-m"], ["babiak-c2", "babiak-c4"],
                            s2=g("UNCLEAR", "P3-1: the LSTM's inputs are the twelve Welch and Goyal predictors from Goyal's website, whose accounting-based series carry no stated publication lag in the fetched text", "same:S2"), s5=NA_STAT)],
    "kmz2024": [unit("u1", "the 'Nonlinear' random-feature ridge timing model (c = 1000, z = 10^3, T = 12): its out-of-sample R2", ["kmz-nl-r2-m"], ["kmz-c2", "kmz-c4"],
                     s1=g("PASS", "P3-1: every model is re-estimated on a rolling training window of 12, 60 or 120 months before each forecast (claim kmz-c4) and the whole grid of complexity and shrinkage is reported (Figures 7 to 9), so nothing is tuned on the evaluation period", "claim:kmz-c4"),
                     s2=g("UNCLEAR", "P3-1: the inputs are the 15 Goyal and Welch (2008) predictors, whose accounting-based series carry no stated publication lag in the fetched text (graded as ct2008's S2)", "The data inputs to our models are 15 standard predictor variables from the finance literature compiled by Goyal and Welch (2008)."),
                     s5=NA_STAT),
                unit("u2", "the same model's information ratio against the market (an economic claim)", ["kmz-nl-ir-m"], ["kmz-c2"],
                     s1=g("PASS", "as u1"), s2=g("UNCLEAR", "as u1"), s5=g("FAIL", "P3-1: the counted effect is an economic claim (an information ratio of a timing strategy) made before transaction costs", None))],
    "gkx2020": [unit("u1", "NN3, the headline neural network, on all stocks and on the top 1,000 (pooled monthly R2 against a zero forecast)", ["gkx-nn3-all-m", "gkx-nn3-top1000-m"], ["gkx-c1", "gkx-c2"],
                     s2=g("UNCLEAR", "P3-1: NN3's inputs are the 94 characteristics, whose publication lags are stated (one, four and six months), interacted with eight Welch and Goyal (2008) macroeconomic predictors from Goyal's website, among them the earnings-price and book-to-market ratios, whose publication lags are not stated: UNCLEAR, graded as every other source built on the Goyal-Welch data (Campbell and Thompson; Welch and Goyal; Kelly, Malamud and Zhou; Babiak and Barunik). Corrected on re-examination: the regrade's first run had copied part 2's PASS, which rested on the characteristics' lags alone", "We also construct eight macroeconomic predictors following the variable definitions detailed in Welch and Goyal (2008), including dividend-price ratio (dp), earnings-price ratio (ep)"),
                     s5=NA_STAT)],
    "rq4_becker2018": [unit("u1", "the logistic regression's daily sign hit rate (the headline, best of six classifiers)", ["bl-logit-hr-d"], ["bl-c2", "bl-c3", "bl-c4"],
                            s1=g("PASS", "P3-1: variables chosen by forward selection with cross-validation and tuning parameters by grid search on 1996-2003; out-of-sample forecasts 2004-2017 from a rolling 1,000-day re-estimation; every classifier's result is reported. The prominence given to the logistic regression after the 2004-2017 hit rates were read is P3-2's matter (PR-2.2's widening, k 6), not an S1 failure of its statistic", "claim:bl-c2"),
                            s5=NA_STAT),
                       unit("u2", "the median of the six classifiers' hit rates (PR-2.2's alternative reading, recorded beside)", ["bl-median6-hr-d"], [],
                            s1=g("PASS", "as u1: every classifier is selected and tuned on 1996-2003 only"), s5=NA_STAT)],
    "rq4_mandal2026": [unit("u1", "the median of five fitted specifications' R2 against the historical mean, pooled over both stocks (computed from Table 2's MSEs)", ["mandal-r2hm-pooled-d"], ["mandal-c1"],
                            s2=g("PASS", "P3-1 and P3-5: price features up to day t and news sentiment after a one-day publication lag; the sentiment model is VADER, a rule-based lexicon published in 2014, before the 2019-2020 evaluation (a model released before the evaluation period: PASS under ruling (i))", "Hutto, C. J., & Gilbert, E. (2014). VADER: A parsimonious rule-based model for sentiment"),
                            s5=NA_STAT)],
    "rq4_we2023": [unit("u1", "the median over nine models' weekly accuracy against the cross-sectional median", ["we-acc-median-w"], ["we-c2", "we-c3"], s5=NA_STAT)],
    "sb2_mw2019": [unit("u1", "formula (17)'s option-implied expected returns (no free parameter), against each stock's own and the market's historical mean", ["mw-r2-rx-1m", "mw-r2-rx-3m", "mw-r2-mkt-1m", "mw-r2-mkt-3m"], ["mw-c1"], s5=NA_STAT)],
    "rq4_dehkordi2026": [unit("u1", "the pre-registered primary instrument (Laya-Fin): mean daily rank IC with the move after the open", ["dk-layafin-ic-id"], ["dk-c2", "dk-c3", "dk-c4"],
                              s2=g("UNCLEAR", "P3-5 (ruling (i)): the news states are point in time, but the primary instrument's base model was released after the January-July 2026 test ended and its training data are undisclosed (claim dk-c6): a cut-off no fetched source states, so UNCLEAR; part 2 graded the same evidence UNCLEAR", "same:S2"),
                              s5=NA_STAT)],
    "rq4_fieberg2022": [unit("u1", "the eight models' monthly panel R2 against a zero forecast, full cross-section", ["fieberg-r2zero-all-m"], ["fieberg-c1", "fieberg-c2"], s5=NA_STAT)],
    "sb2_rahimikia2025": [unit("u1", "CatBoost, the strongest conventional benchmark (trained by the authors on past returns): R2 against a zero forecast", ["rahimikia-catboost-r2-d"], ["rahimikia-c1"],
                               s2=g("PASS", "P3-1: CatBoost is trained by the authors on each stock's past daily excess returns; no pretrained model enters this specification", None), s5=NA_STAT),
                          unit("u2", "zero-shot Chronos (Large), a public pretrained checkpoint", ["rahimikia-chronos-r2-d"], ["rahimikia-c1"],
                               s2=g("UNCLEAR", "P3-5 (ruling (i)): the public checkpoint's pretraining cut-off is not stated in the fetched sources, and the source says its corpora may overlap the 2001-2023 evaluation period", "Public pre-training corpora may overlap with the evaluation period; this potential source of look-ahead bias remains"),
                               s5=NA_STAT)],
    "stockgpt2024": [unit("u1", "StockGPT's daily and monthly Fama-MacBeth tests (mean cross-sectional R2)", ["stockgpt-fm-d", "stockgpt-fm-20d"], [], s5=NA_STAT)],
    "fk2018": [unit("u1", "the LSTM's hit rate on the k = 10 top and flop selections (a statistical claim)", ["fk-acc-k10"], [], s5=NA_STAT),
               unit("u2", "the LSTM's returns after costs, 2010-2015 (an economic claim)", ["fk-net-2010-2015"], ["fk-c2"])],
    "kdh2017": [unit("u1", "the ensemble's returns after costs, 2010-2015 (an economic claim)", ["kdh-ens-k10-net-2010"], ["kdh-c4"])],
    "rq4_gns2022": [unit("u1", "the LSTM's daily long-short returns before and after costs (gns-c1, gns-c2): no effect record", [], ["gns-c1", "gns-c2"])],
    "rq4_jkx2023": [unit("u1", "the image-based CNN's long-short Sharpe ratios, gross and net (economic claims)", [], ["jkx-c1", "jkx-c2"]),
                    unit("u2", "the out-of-sample McFadden R2 (a statistical claim)", [], ["jkx-c5"], s5=NA_STAT)],
    "rq4_gpz2025": [unit("u1", "the headline arbitrage model's portfolio Sharpe ratio, before and after costs", ["gpz-sharpe-d"], [],
                         s2=g("PASS", "P3-1: the counted specification is the deep-learning model on principal-component factors estimated from past returns, so its inputs are returns up to the previous day; the 46 characteristics, whose lags the fetched text leaves to Chen et al. (2022), enter only the IPCA specifications, which are not counted", "estimated principal component factors perform very well with out-of-sample Sharpe ratios above 3.2 for our deep learning model."))],
    "rq4_llt2026": [unit("u1", "GPT-4 long-short on overnight news: 34 bp a day before costs (the counted effect is this economic claim)", ["llt-gpt4-ls-d"], [],
                         s1=g("PASS", "P3-1: the language models' scores are not fitted on the October 2021 to May 2024 sample; their training window is graded under S2 (ruling (i))", None),
                         s2=g("PASS", "P3-5 (ruling (i)): the language models' training data end in September 2021, before the October 2021 to May 2024 evaluation, as the source states; headlines are timed to the next open", "same:S1"),
                         s5=g("FAIL", "P3-1: the counted effect is the long-short strategy's return, an economic claim made before transaction costs (part 2's per-claim NOT APPLICABLE read the effect as statistical; the cataloged effect is this return)", "same:S5"))],
    "rq4_lehmann1990": [unit("u1", "the weekly contrarian rule's profit (the headline; net of costs reported)", ["leh-pA-1wk-w"], ["leh-c1", "leh-c2"])],
    "rq3_wang2024lmu": [unit("u1", "the bidirectional LMU's next-20-day high and low forecasts (statistical claims)", [], ["wang-c1", "wang-c2"], s5=NA_STAT)],
    "sb2_finmamba2026": [unit("u1", "the Mamba stock model's top-k portfolio metrics (economic claims before costs)", [], ["finmamba-c1", "finmamba-c2"])],
    "sb2_fjellstrom2022": [unit("u1", "the LSTM ensemble's accuracies (statistical claims)", [], ["fjell-c1", "fjell-c2"], s5=NA_STAT)],
    "rq9_chenzimm2020": [unit("u1", "the replicated predictors' bias-adjusted and post-publication returns (statistical claims)", [], ["chenzimm-c1", "chenzimm-c2", "chenzimm-c3", "chenzimm-c4"], s5=NA_STAT)],
    "rq9_gl2023": [unit("u1", "GPT-3.5's news-based strategies inside and after its training window (the look-ahead measured)", [], ["gl-c3"],
                        s1=g("PASS", "P3-1: GPT-3.5 is used zero-shot at temperature 0 with a fixed prompt; nothing is fitted on the out-of-sample period; its training window is graded under S2 (ruling (i))", None),
                        s2=g("PASS", "P3-5 (ruling (i)): GPT-3.5's training data end in September 2021, before the October 2021 out-of-sample period, as the source states; each headline is traded after its time stamp", "same:S1"))],
    "rq7_qrc2026": [unit("u1", "the simulated quantum reservoir's monthly realized-volatility forecasts (statistical claims)", [], ["qrc-c1"], s5=NA_STAT)],
    "rq8_brini": [unit("u1", "zero-shot foundation models against HAR on realized volatility (brini-c1, brini-c2)", [], ["brini-c1", "brini-c2"],
                       s1=g("PASS", "P3-1: the econometric models are re-estimated at every origin of a rolling 1,000-day window and the foundation models are zero-shot with a 1,000-day context fixed in advance; the pretraining window is graded under S2 (ruling (i))", None),
                       s2=g("UNCLEAR", "P3-5 (ruling (i)): the foundation models were released in 2024 and 2025, during the 2015-2026 evaluation, and the source states that exact pretraining cut-offs are not published for most of them: a cut-off undisclosed (part 2 graded this concern UNCLEAR under S1)", "Exact pretraining data cutoffs are not published for most of these models."),
                       s5=NA_STAT)],
    "sb2_goel2025rv": [unit("u1", "a fine-tuned TimesFM against HAR-type baselines on 21 equity indexes' realized volatility (goel-c1)", [], ["goel-c1"],
                            s2=g("FAIL", "P3-5 (ruling (i)): the pre-trained TimesFM's corpus spans Google Trends 2007-2022 and Wikipedia pageviews from January 2012 to November 2023 (timesfm2024: claims timesfm-p3-c1, timesfm-p3-c2), which reaches into the test blocks of this January 2000 to December 2021 sample (the fine-tuning starts on its first half)", "The dataset spans from January 2000 to December 2021 for most indices"),
                            s5=NA_STAT)],
    "rq5_kilic2026": [unit("u1", "the best ML model against HAR by QLIKE at one day (a statistical claim)", ["kilic-bestml-vs-har-qlike-1d"], ["kilic-c1", "kilic-c2"], s5=NA_STAT)],
    "rq5_pollok2025": [unit("u1", "the LASSO against HAR by QLIKE at one day (a statistical claim)", ["pollok-lasso-vs-har-qlike-1d"], ["pollok-c2"], s5=NA_STAT)],
    "rq5_zhang2023": [unit("u1", "the pooled LSTM against the per-stock HAR by QLIKE at one day (a statistical claim)", ["zhang-qlike-1d"], ["zhang-c1", "zhang-c2"], s5=NA_STAT)],
    "sb2_abdl2003": [unit("u1", "the realized-volatility VAR against daily ARCH-type benchmarks (statistical claims)", [], ["abdl-c1"], s5=NA_STAT)],
    "vol_audrino2024": [unit("u1", "ML against HAR under a refined rolling scheme (statistical claims)", [], ["audrino-c1", "audrino-c2"], s5=NA_STAT)],
    "vol_corsi2009": [unit("u1", "the HAR's out-of-sample comparison with the AR models (corsi-c3's first part)", [], ["corsi-c1", "corsi-c3"],
                           s1=g("PASS", "P3-1: the HAR(3) and the AR benchmarks are re-estimated daily on a moving window of 1,000 observations, and the HAR's daily, weekly and monthly components are fixed by design, not tuned on the evaluation period", None), s5=NA_STAT),
                      unit("u2", "the comparison with the ARFIMA (corsi-c3's last clause), whose d is estimated on the whole sample", [], ["corsi-c3"], s5=NA_STAT)],
    "vol_csv2023": [unit("u1", "the random forest against HAR by MSE at one day (a statistical claim)", ["csv-rf-mse-1d"], ["csv-c1", "csv-c3"], s5=NA_STAT)],
    "vol_hl2005": [unit("u1", "the 330 volatility models against GARCH(1,1) (the 2001 working paper; statistical claims)", [], ["hl-c1", "hl-c2"], s5=NA_STAT)],
    "vol_hl2005_repec": [unit("u1", "the published abstract's comparison (a statistical claim)", [], ["hl-c3"], s5=NA_STAT)],
    # Item 5 (the L1 note's Part 9, item 5): the three sources the synthesis read unscreened, graded under v1.1 directly.
    "sb2_wan2026collapse": [unit("u1", "off-the-shelf time-series foundation models (TimesFM, Chronos and others) on hourly returns of 1,000 US equities: forecasts collapse toward flat and rank stocks poorly (a return-forecasting null)", [], ["wan-c1"],
                                 s1=g("PASS", "P3-1: a chronological split, the test set after the training set; the foundation models are applied off the shelf and the controlled sweeps are stated not to select the headline result", "The split is chronological: the first 19,957 steps, ending in late 2022, form the training set, and the following 8,553 form the test set."),
                                 s2=g("FAIL", "P3-5 (ruling (i)): the claim rests on pretrained foundation models, among them TimesFM, whose pretraining corpus runs to November 2023 (timesfm2024: claim timesfm-p3-c2), into this test period, which starts in late 2022 and runs to early 2026; Chronos's cut-off is not stated in any fetched source (UNCLEAR); the worst grade among the claim's models is FAIL", "Finance1K contains hourly observations for 1,000 US equities over 28,510 steps running from 2015 to early 2026."),
                                 s5=NA_STAT)],
    "sb2_huang2026pretrained": [unit("u1", "pretrained TimeGPT and TimesFM against ARIMA, XGBoost and LSTM across more than 10,000 assets, rolling one step ahead (accuracy gains modest and conditional)", [], ["huang-c1"],
                                     s1=g("PASS", "P3-1: a rolling three-year estimation window re-estimated at each step, one-step-ahead forecasts, default configurations with hyperparameters fixed across assets", "used default configurations, with hyperparameters fixed across assets to avoid data snooping."),
                                     s2=g("UNCLEAR", "P3-5 (ruling (i)): TimeGPT and TimesFM are applied zero-shot; the fetched text does not state its evaluation period, so whether their pretraining data reach into it cannot be judged (a cut-off not compared with any stated period)", "large pretrained models (TimeGPT and TimesFM) are applied in zero-shot settings without task-specific retraining"),
                                     s5=NA_STAT)],
    "rq8_roots": [unit("u1", "the live competition's forecasting accuracy (ranked probability scores of quintile ranks against the benchmark)", [], ["m6-c1", "m6-c3"],
                       s1=g("PASS", "P3-1: live evaluation: every forecast was submitted before its four-week period and scored once the data became available", "where participants were asked to provide their submissions and were evaluated once the actual data became available"),
                       s2=g("PASS", "P3-1: live submissions can use only data available before each submission deadline; any pretrained model a team used was released before the period it forecast", "The submission deadline for each point was on 18:00 GMT the Sunday before the start of the corresponding investment period."),
                       s5=NA_STAT),
                  unit("u2", "the teams' investment decisions and their relation to forecast accuracy (information ratios: economic claims)", [], ["m6-c2"],
                       s1=g("PASS", "as u1 (live evaluation)"), s2=g("PASS", "as u1 (live submissions)"),
                       s5=g("FAIL", "P3-1: the investment performance is a portfolio's return over its daily standard deviation, and the fetched text states no transaction cost: an economic claim before costs", "IR, defined as the ratio of the portfolio return, ret, to the standard deviation of the portfolio return, sdp."))],
}
# S3 or S4 overrides (none needed: every per-source S3 and S4 grade of part 2 stands under P3-1; kept for the record).
SOURCE_OVERRIDES: dict[str, dict[str, dict[str, Any]]] = {
    "kmz2024": {"S3": g("PASS", "P3-1: the target is the CRSP value-weighted market return (volatility-standardized): an index built by a third party (protocol.md Part 2)"),
                "S4": g("PASS", "P3-1: the whole grid of complexity c and shrinkage z is reported (Figures 7 to 9) at three training windows")},
    "wan2026collapse": {"S3": g("UNCLEAR", "P3-1: how the 1,000 US equities of Finance1K were selected, and whether stocks that left the market before early 2026 are kept, is not stated in the fetched text"),
                        "S4": g("PASS", "P3-1: the foundation models surveyed are listed and the controlled sweeps are reported, stated not to select the headline", "The sweep is post hoc and does not select the headline test result.")},
    "huang2026pretrained": {"S3": g("FAIL", "P3-1: no survivorship correction: the assets are those Yahoo Finance serves, which the source says may carry survivorship bias", "No survivorship bias correction is applied, as our objective is to evaluate predictive performance across observed assets rather than construct investable portfolios."),
                            "S4": g("PASS", "P3-1: five models, each with default configurations, all reported", "we compared ARIMA, XGBoost, LSTM, TimeGPT, and TimesFM under a rolling out-of-sample framework")},
    "m6_2023": {"S3": g("PASS", "P3-1: a universe fixed ex ante: the organizers chose 100 assets (50 stocks and 50 ETFs) before the competition and shared their identifiers", "a set of 100 publicly tradable assets (50 stocks and 50 ETFs) were chosen and their unique identifiers were shared with the participants"),
                "S4": g("PASS", "P3-1: every team's submissions are scored at all 12 submission points and the counts of teams and submissions are reported")},
}
# Item 5's sources: their eligibility text predates the screen; part 3 records that it now screens them.
ELIGIBILITY_NOTES = {
    "sb2_wan2026collapse": " Part 3 (item 5) screens its return-forecasting null under PR-5.2 (screen_v11); its statistics stay beyond every grid horizon's factor 4.",
    "sb2_huang2026pretrained": " Part 3 (item 5) screens its claim under PR-5.2 (screen_v11).",
    "rq8_roots": " Part 3 (item 5) screens its forecasting and investment claims under PR-5.2 (screen_v11); its metrics stay unmapped.",
}

# Rulings (g), (h) and (O1) on effects (P3-2, P3-3, P3-4). Keys are effect ids.
EFFECT_FIELDS: dict[str, dict[str, Any]] = {
    "bl-logit-hr-d": {"g_chosen_after_results": True, "bonferroni_k": 6, "g_basis": "P3-2: the source names the logistic regression its best performer by the 2004-2017 out-of-sample hit rate among six fully reported classifiers and carries only it to its trading section (claim bl-c6); not shown fixed before the test"},
    "dk-layafin-ic-id": {"g_chosen_after_results": False, "bonferroni_k": 1, "g_basis": "P3-2: the pre-registered primary instrument, selected on validation data before the blinded test was unblinded (claim dk-c4): a primary specification fixed before its test"},
    "gkx-nn3-all-m": {"g_chosen_after_results": True, "bonferroni_k": 13, "g_basis": "P3-2: NN3 is named 'the best performing nonlinear method, and the best predictor overall' among 13 models on the test period, not shown fixed before it",
                      "o1_lower_bound": True, "o1_basis": "P3-4: claim gkx-c1: against historical mean stock returns 'the out-of-sample monthly R2 of all methods rises by roughly three percentage points' on the paper's own sample (all stocks), so the mean is the worse benchmark on these rows"},
    "gkx-nn3-top1000-m": {"g_chosen_after_results": True, "bonferroni_k": 13, "g_basis": "as gkx-nn3-all-m",
                          "o1_lower_bound": False, "o1_basis": "P3-4: claim gkx-c1's statement concerns the full sample's R2 ('all methods'), not the Top 1000 rows, and no figure is given for them; large stocks' longer histories make the historical mean less noisy, so the statement does not cover this subsample: not mapped"},
    "kmz-nl-r2-m": {"g_chosen_after_results": False, "bonferroni_k": 1, "g_basis": "P3-2: one point of a fully reported grid of complexity and shrinkage, shown in the comparison table at the paper's main window; the R2 is not the best of the grid",
                    "o1_lower_bound": False, "o1_basis": "P3-4: the fetched text does not report the historical mean's squared error or R2 on the same rows"},
    "fieberg-r2zero-all-m": {"o1_lower_bound": False, "o1_basis": "P3-4: claim fieberg-c1 states why the zero benchmark is used (the historical mean inflates a panel R2, citing GKX's argument), not a measurement of the historical mean on its own rows",
                             "part3_note": "the recorded value is the best of the eight models (the neural network, 0.67%), not the median PR-2.2 asks for where no headline is named; the median of the eight in value_text is 0.425% (L1's arithmetic). Not mapped, so no count moves"},
    "rahimikia-catboost-r2-d": {"g_chosen_after_results": True, "bonferroni_k": None, "g_basis": "P3-2: CatBoost is named the strongest of the conventional benchmarks after their evaluation, and the value is its best input window; the number of specifications is not countable from the cataloged text (S4 UNCLEAR); a class-2 effect, which PR-5.4 never reads",
                                "o1_lower_bound": False, "o1_basis": "P3-4: the source says only that a zero-return benchmark avoids estimating historical means, which can be noisy for individual stocks; it reports no historical-mean loss on the same rows"},
    "rahimikia-chronos-r2-d": {"o1_lower_bound": False, "o1_basis": "as rahimikia-catboost-r2-d"},
    "nrtz-pcall-m": {"g_chosen_after_results": True, "bonferroni_k": 31, "g_basis": "P3-2: PC-ALL is named 'the best-to-date out-of-sample forecast' (claim nrtz-c1) and is the best of the 31 reported specifications on the evaluation period, one of the source's three principal-component variants; not shown fixed before the test"},
    "rrz-sii-m": {"g_chosen_after_results": False, "bonferroni_k": 1, "g_basis": "P3-2: SII is the source's one proposed predictor, its subject from the title on (claim rrz-c1); the 14 Goyal-Welch predictors are the literature's benchmarks reported beside it, not alternatives it was chosen among"},
    "rrz-sii-q": {"g_chosen_after_results": False, "bonferroni_k": 1, "g_basis": "as rrz-sii-m"},
    "kp-pls100-m": {"g_chosen_after_results": True, "bonferroni_k": 3, "g_basis": "P3-2: the 100-portfolio set is the best of the three reported predictor sets and the paper's headline figure; not shown fixed before the test"},
    "babiak-lstm-r2q-m": {"g_chosen_after_results": True, "bonferroni_k": 8, "g_basis": "P3-2: the source names the LSTM its best-performing specification (claim babiak-c1) among eight reported, after their evaluation"},
    "mw-r2-rx-1m": {"g_chosen_after_results": False, "bonferroni_k": 1, "g_basis": "P3-2: one formula with no free parameter; the benchmarks are not specifications of the forecast"},
    "mw-r2-rx-3m": {"g_chosen_after_results": False, "bonferroni_k": 1, "g_basis": "as mw-r2-rx-1m"},
    "fk-acc-k10": {"g_chosen_after_results": False, "bonferroni_k": 1, "g_basis": "P3-2: the LSTM is the paper's subject, introduced as its method before the results; k = 10 is its stated main portfolio size"},
    "gpz-sharpe-d": {"g_chosen_after_results": False, "bonferroni_k": 1, "g_basis": "P3-2: the paper's proposed arbitrage model, introduced as its method; not mapped, so no count reads it"},
    "llt-gpt4-ls-d": {"g_chosen_after_results": False, "bonferroni_k": 1, "g_basis": "P3-2: the paper's subject model (GPT-4) on its stated main strategy; not mapped, so no count reads it"},
    "leh-pA-1wk-w": {"g_chosen_after_results": False, "bonferroni_k": 1, "g_basis": "P3-2: the a priori rule the source states ('one plausible set of a priori choices'); not mapped"},
    "stockgpt-fm-d": {"g_chosen_after_results": False, "bonferroni_k": 1, "g_basis": "P3-2: the paper's one model; not mapped"},
    "stockgpt-fm-20d": {"g_chosen_after_results": False, "bonferroni_k": 1, "g_basis": "P3-2: the paper's one model; not mapped"},
}
# Ruling (h): the losses each computed R2 rests on (P3-3); the build recomputes the R2 twice from them.
H_ARITHMETIC: dict[str, dict[str, Any]] = {
    "mandal-r2hm-pooled-d": {"loss": "MSE", "scale": "x 10^4 (Table 2)", "mean": 11.370, "models": {"AR(1)": 11.329, "ridge (technical)": 11.327, "ridge (technical + sentiment)": 11.322, "LightGBM (technical)": 11.555, "LightGBM (technical + sentiment)": 11.577},
                             "statistic": "median", "rows": "Table 2's pooled rows: every forecast is scored on the same 476 out-of-sample days of both stocks", "locator": "Table 2 (pooled MSEs)"},
    "wg-median15-m": {"loss": "RMSE", "from": "per_specification (oos_rmse; the prevailing mean's RMSE is oos_rmse + delta_rmse)", "statistic": "median",
                      "rows": "each regression and the prevailing mean are scored on the same forecast months of Table 1 Panel A", "locator": "Table 1, Panel A"},
}
REVIEWS = {
    "rq9_kong2026": "a tally of look-ahead and survivorship-bias acknowledgments in 164 finance language-model papers: a systematic review of published studies with no out-of-sample evaluation of its own (P3-7)",
    "sb2_buczynski2021": "a structured review of 27 published experiments (its own description; P3-7)",
    "rq7_rc_ridge": "a survey of reservoir computing approaches to recurrent network training (Computer Science Review; P3-7)",
}
# A claim added to an existing entry (located before it is written): the evidence ruling (i) needs for goel2025rv.
NEW_CLAIMS = {
    "rq8_timesfm2024": [
        {"id": "timesfm-p3-c1", "rq": "RQ8", "text": "TimesFM's pretraining corpus includes Google Trends series of head queries over 2007 to 2022 (ruling (i)'s evidence for sources built on it).", "excerpt": "We choose around 22k head queries based on their search interest over 15 years from 2007 to 2022.", "locator": "Section on the pretraining data (Google Trends)"},
        {"id": "timesfm-p3-c2", "rq": "RQ8", "text": "TimesFM's pretraining corpus includes Wikipedia pageviews from January 2012 to November 2023.", "excerpt": "We download all pageview data from Jan. 2012 to Nov. 2023", "locator": "Section on the pretraining data (Wiki Pageviews)"},
    ],
}
# Corrections made on re-examination after the first run, each with its own UTC (P3-9: changes listed with their
# time). The first run (regrade_first_utc.txt) had copied part 2's S2 PASS for Gu, Kelly and Xiu; the trial build had
# been read (it showed their (O1) bound counted apart), so the correction is recorded with its time, not as part of the
# first run. It applies P3-1's S2 definition as it was applied to every other source built on the Goyal-Welch data.
CORRECTIONS = {
    "gkx2020": [("2026-12-07T23:51:00Z", "S2 corrected PASS -> UNCLEAR on re-examination: NN3's eight Welch-Goyal macroeconomic predictors (ep, bm) carry no stated publication lag, graded as every other Goyal-Welch-data source; the unit now fails, so its (O1) lower bound is not eligible", "P3-1")],
    "rq4_gpz2025": [("2026-12-07T23:51:00Z", "S2 reason made precise on re-examination (grade unchanged, PASS): the counted specification uses principal-component factors of past returns; the characteristics enter only the uncounted IPCA specifications", "P3-1")],
}
# Sources whose authors are recorded (P3-6): every existing entry with an effect record. A source with no DOI or arXiv
# id gives its first page's names (basis "paper").
FIRST_PAGE_NAMES = {"becker2018": [("Janis", "Becker"), ("Christian", "Leschinski")]}


def _fold(text: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFKD", text) if not unicodedata.combining(ch)).lower()


def _locate(raw_key: str, excerpt: str) -> int:
    hits, _ = V.find_pages(V.pages_of(raw_key), excerpt)
    if not hits:
        raise SystemExit(f"{raw_key}: excerpt not found: {excerpt[:90]}")
    if C.word_count(excerpt) > 50:
        raise SystemExit(f"{raw_key}: excerpt over 50 words: {excerpt[:90]}")
    return hits[0]


def _resolve_grade(entry: dict[str, Any], old: dict[str, Any], crit: str, spec: Any) -> dict[str, Any]:
    """A unit's grade: part 2's per-source grade (SAME), or a new one whose excerpt is located (or copied)."""
    if spec == SAME:
        base = copy.deepcopy(old.get(crit) or {"grade": "UNCLEAR", "reason": "not graded by part 2"})
        base["reason"] = "as part 2 graded it (P3-1 keeps it for this unit): " + base.get("reason", "")
        return base
    out = copy.deepcopy(spec)
    excerpt = out.get("excerpt")
    if excerpt and excerpt.startswith("same:"):
        src = old.get(excerpt[5:]) or {}
        out.pop("excerpt")
        if src.get("excerpt"):
            out["excerpt"], out["page"] = src["excerpt"], src.get("page")
    elif excerpt and excerpt.startswith("claim:"):
        claim = next(c for c in entry.get("claims", []) if c["id"] == excerpt[6:])
        out["excerpt"], out["page"] = claim["excerpt"], claim["page"]
    elif excerpt:
        out["page"] = _locate(entry["raw_key"], excerpt)
    return out


def _cached_json(name: str, url: str) -> dict[str, Any] | None:
    path = AUTH_CACHE / name
    if not path.exists():
        result = C.http_get(url)
        if result["status"] != 200:
            return None
        AUTH_CACHE.mkdir(parents=True, exist_ok=True)
        path.write_bytes(result["body"])
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def _registry_doi(entry: dict[str, Any]) -> str | None:
    dois = [i["value"] for i in entry.get("identifiers", []) if i["type"] == "doi"]
    published = [i["value"] for i in entry.get("identifiers", []) if i["type"] == "doi" and "published" in (i.get("role") or "")]
    if published:
        return published[0]
    if dois:
        return dois[0]
    arxiv = [i["value"] for i in entry.get("identifiers", []) if i["type"] == "arxiv"]
    return f"10.48550/arxiv.{arxiv[0]}" if arxiv else None


def authors_of(entry: dict[str, Any]) -> list[dict[str, Any]]:
    """P3-6: full names and ORCIDs with their basis, from Crossref (DOIs other than arXiv's) and OpenAlex, checked
    against the first two pages of the source's extraction."""
    pages = V.pages_of(entry["raw_key"])
    front = _fold(" ".join(pages[:2]))
    if entry["key"] in FIRST_PAGE_NAMES:
        return [{"given": gn, "family": fn, "name": f"{gn} {fn}", "name_basis": "paper", "orcid": None, "orcid_basis": "none found (no DOI or arXiv id; no ORCID printed)"} for gn, fn in FIRST_PAGE_NAMES[entry["key"]]]
    doi = _registry_doi(entry)
    if doi is None:
        return []
    safe = re.sub(r"[^A-Za-z0-9]+", "_", doi)
    crossref = None if doi.startswith("10.48550/") else _cached_json(f"crossref_{safe}.json", "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/:"))
    openalex = _cached_json(f"openalex_{safe}.json", "https://api.openalex.org/works/doi:" + urllib.parse.quote(doi, safe="/:"))
    cr_authors = ((crossref or {}).get("message") or {}).get("author") or []
    oa_authors = (openalex or {}).get("authorships") or []
    out = []
    count = max(len(cr_authors), len(oa_authors))
    for i in range(count):
        cr = cr_authors[i] if i < len(cr_authors) else {}
        oa = oa_authors[i] if i < len(oa_authors) else {}
        oa_name = ((oa.get("author") or {}).get("display_name") or oa.get("raw_author_name") or "").strip()
        given, family = (cr.get("given") or "").strip(), (cr.get("family") or "").strip()
        basis = "crossref"
        if not family or len(given.replace(".", "").replace(" ", "")) <= 2:
            parts = oa_name.split()
            if parts:
                given, family, basis = " ".join(parts[:-1]), parts[-1], "openalex"
        name = f"{given} {family}".strip()
        if name and _fold(name) in front:
            basis = f"paper (first pages; agrees with {basis})"
        elif family and _fold(family) in front and given and _fold(given.split()[0]) in front:
            basis = f"paper (given and family names on the first pages; registry form from {basis})"
        orcid, orcid_basis = None, "none found"
        cr_orcid = (cr.get("ORCID") or "").rsplit("/", 1)[-1]
        oa_orcid = ((oa.get("author") or {}).get("orcid") or "").rsplit("/", 1)[-1]
        if cr_orcid:
            orcid, orcid_basis = cr_orcid, "crossref-authenticated" if cr.get("authenticated-orcid") else "crossref"
        elif oa_orcid:
            orcid, orcid_basis = oa_orcid, "openalex"
        if orcid and orcid in " ".join(pages[:3]):
            orcid_basis = "paper"
        ambiguous = len(given.replace(".", "").replace(" ", "")) <= 2
        rec = {"given": given, "family": family, "name": name, "name_basis": basis, "orcid": orcid, "orcid_basis": orcid_basis}
        if ambiguous:
            rec["ambiguous"] = "initials only in every record consulted: the same person as any author with this family name and compatible initials (P3-6)"
        out.append(rec)
    return out


def _edit(entry: dict[str, Any], change: str, ruling: str, rule: str, utc: str) -> None:
    entry.setdefault("part3_edits", []).append({"by": BY, "utc": utc, "change": change, "ruling": ruling, "rule": rule})


def regrade(stem: str, utc: str, record: list[dict[str, Any]]) -> None:
    backup = BACKUP / f"{stem}.json"
    if not backup.exists():
        BACKUP.mkdir(parents=True, exist_ok=True)
        backup.write_bytes((CAT / f"{stem}.json").read_bytes())
    with open(backup, encoding="utf-8") as handle:
        entry = json.load(handle)
    if entry.get("part") == 3:
        return
    old = entry.pop("screen", None) or {}
    if old:
        entry["screen_part2_per_source"] = old
        _edit(entry, "part 2's per-source grades moved to screen_part2_per_source (superseded by screen_v11)", RULE_K2, "P3-1", utc)
    if stem in UNITS:
        units = []
        for spec in UNITS[stem]:
            u = {"id": spec["id"], "what": spec["what"], "effects": spec["effects"], "claims": spec["claims"]}
            for crit in ("S1", "S2", "S5"):
                u[crit] = _resolve_grade(entry, old, crit, spec[crit])
            units.append(u)
        screen = {"rule": "P3-1 (protocol_part3.md): S1, S2 and S5 per unit; S3 and S4 once per source", "S3": None, "S4": None, "units": units}
        for crit in ("S3", "S4"):
            over = SOURCE_OVERRIDES.get(entry["key"], {}).get(crit)
            screen[crit] = _resolve_grade(entry, old, crit, over if over else SAME)
        covered = {e for u in units for e in u["effects"]}
        missing = {e["id"] for e in entry.get("effects", [])} - covered
        if missing:
            raise SystemExit(f"{stem}: effects in no unit: {sorted(missing)}")
        entry["screen_v11"] = screen
        _edit(entry, f"screen_v11 written: {len(units)} unit(s); " + "; ".join(f"{u['id']} S1 {u['S1']['grade']}, S2 {u['S2']['grade']}, S5 {u['S5']['grade']}" for u in units) + f"; S3 {screen['S3']['grade']}, S4 {screen['S4']['grade']}", RULE_K2 + ("; " + RULE_I if "ruling (i)" in json.dumps(units) else ""), "P3-1" + (", P3-5" if "ruling (i)" in json.dumps(units) else ""), utc)
        for u in units:
            for crit in ("S1", "S2", "S5"):
                before = (old.get(crit) or {}).get("grade")
                if before != u[crit]["grade"]:
                    record.append({"source": entry["key"], "unit": u["id"], "effects": u["effects"], "criterion": crit, "part2_per_source": before, "part2_per_claim": ((entry.get("screen_per_claim") or {}).get("grades") or {}).get(crit, {}).get("grade", before), "v1_1": u[crit]["grade"], "rule": "P3-5" if "ruling (i)" in u[crit]["reason"] else "P3-1", "reason": u[crit]["reason"][:400]})
    for when, change, rule in CORRECTIONS.get(entry["key"], []):
        _edit(entry, change, RULE_K2, rule, when)
        record.append({"source": entry["key"], "correction_utc": when, "change": change, "rule": rule})
    if stem in ELIGIBILITY_NOTES:
        entry["eligibility"]["reason"] = entry["eligibility"]["reason"] + ELIGIBILITY_NOTES[stem]
        _edit(entry, "screened for the first time (the L1 note's Part 9, item 5)", RULE_K2 + "; " + RULE_I, "P3-1, P3-5", utc)
    for effect in entry.get("effects", []):
        fields = dict(EFFECT_FIELDS.get(effect["id"], {}))
        if effect["id"] in H_ARITHMETIC:
            fields["h_arithmetic"] = H_ARITHMETIC[effect["id"]]
        for name, value in fields.items():
            effect[name] = value
        if fields:
            rules = [r for r, keys in (("P3-2", ("g_chosen_after_results",)), ("P3-3", ("h_arithmetic",)), ("P3-4", ("o1_lower_bound",))) if any(k in fields for k in keys)]
            rulings = [x for x, keys in ((RULE_G, ("g_chosen_after_results",)), (RULE_H, ("h_arithmetic",)), (RULE_O1, ("o1_lower_bound",))) if any(k in fields for k in keys)]
            _edit(entry, f"effect {effect['id']}: " + ", ".join(f"{k} {v if not isinstance(v, (dict, str)) else '(recorded)'}" for k, v in fields.items()), "; ".join(rulings) or "-", ", ".join(rules) or "-", utc)
            record.append({"source": entry["key"], "effect": effect["id"], "fields": {k: v for k, v in fields.items() if k not in ("h_arithmetic",)}, "rule": ", ".join(rules)})
    if stem in REVIEWS:
        entry["discovery_only"] = True
        entry["discovery_only_reason"] = REVIEWS[stem]
        _edit(entry, "coded discovery only (a review or survey): no effect or screen of it counts; its claims are what the review reports", RULE_M, "P3-7", utc)
        record.append({"source": entry["key"], "change": "discovery only", "rule": "P3-7"})
    for claim in NEW_CLAIMS.get(stem, []):
        new = dict(claim, page=_locate(entry["raw_key"], claim["excerpt"]), added_by=BY, added_utc=utc)
        entry["claims"] = [c for c in entry.get("claims", []) if c["id"] != claim["id"]] + [new]
        _edit(entry, f"claim {claim['id']} added (evidence for ruling (i))", RULE_I, "P3-5", utc)
    if entry.get("effects"):
        names = authors_of(entry)
        if names:
            entry["authors"] = names
            _edit(entry, "authors recorded: " + "; ".join(f"{a['name']} ({a['name_basis']}; ORCID {a['orcid'] or '-'}, {a['orcid_basis']})" for a in names), RULE_L, "P3-6", utc)
            record.append({"source": entry["key"], "authors": [{k: a[k] for k in ("name", "orcid", "orcid_basis") if k in a} for a in names], "rule": "P3-6"})
    text = json.dumps(entry, indent=2, ensure_ascii=False) + "\n"
    (CAT / f"{stem}.json").write_text(text, encoding="utf-8")
    if (DRAFT / f"{stem}.json").exists():
        (DRAFT / f"{stem}.json").write_text(text, encoding="utf-8")


def precheck() -> None:
    """Every unit's effect and claim ids exist in its entry, and every entry part 2 screened has units."""
    problems = []
    for stem, units in UNITS.items():
        path = BACKUP / f"{stem}.json" if (BACKUP / f"{stem}.json").exists() else CAT / f"{stem}.json"
        with open(path, encoding="utf-8") as handle:
            entry = json.load(handle)
        claims = {c["id"] for c in entry.get("claims", [])}
        effects = {e["id"] for e in entry.get("effects", [])}
        for u in units:
            problems += [f"{stem} {u['id']}: no claim {c}" for c in u["claims"] if c not in claims]
            problems += [f"{stem} {u['id']}: no effect {e}" for e in u["effects"] if e not in effects]
    for path in sorted(BACKUP.glob("*.json")) + sorted(CAT.glob("*.json")):
        with open(path, encoding="utf-8") as handle:
            entry = json.load(handle)
        if entry.get("screen") and path.stem not in UNITS and entry.get("part") != 3:
            problems.append(f"{path.stem}: screened by part 2 but has no v1.1 units here")
    if problems:
        raise SystemExit("precheck failed:\n" + "\n".join(problems))


def main() -> int:
    prereg = C.check_prereg()
    if C.sha256_file(PROTOCOL) != PROTOCOL_SHA256:
        raise SystemExit(f"{C.rel(PROTOCOL)} changed since it was recorded ({PROTOCOL_SHA256}): refusing")
    precheck()
    # The first run's UTC is kept, so a re-run writes the same bytes (idempotent).
    utc_file = PART3 / "regrade_first_utc.txt"
    if not utc_file.exists():
        utc_file.write_text(C.utc_now() + "\n", encoding="utf-8")
    utc = utc_file.read_text(encoding="utf-8").strip()
    record: list[dict[str, Any]] = []
    stems = sorted({p.stem for p in BACKUP.glob("*.json")} | {p.stem for p in CAT.glob("*.json")})
    done = 0
    for stem in stems:
        with open((BACKUP / f"{stem}.json") if (BACKUP / f"{stem}.json").exists() else (CAT / f"{stem}.json"), encoding="utf-8") as handle:
            entry = json.load(handle)
        if entry.get("part") == 3:
            continue
        if stem in UNITS or entry.get("screen") or stem in REVIEWS or stem in NEW_CLAIMS or entry.get("effects"):
            regrade(stem, utc, record)
            done += 1
    out = {"prereg": prereg, "protocol": {"path": C.rel(PROTOCOL), "sha256": PROTOCOL_SHA256}, "by": BY, "utc": utc, "entries_edited": done, "changes": record}
    digest = C.write_json(PART3 / "regrade_edits.json", out)
    print(f"regraded {done} entries; {len(record)} change records -> tmp/reeval/l1/part3/regrade_edits.json ({digest[:16]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
