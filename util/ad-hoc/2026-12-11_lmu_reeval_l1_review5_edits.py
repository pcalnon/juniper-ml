#!/usr/bin/env python3
"""
Line L1, part 5's result review: the editor's catalog edits (lanes F5 and C5), every change labeled post hoc (PR-0.5:
made at the review, after the counts were read).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-11
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1 part 5's result review: pre-registration v1.3,
        PR-2.2, PR-2.3, PR-5.2 and PR-5.6; reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part5.md)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py; util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py (its
         page finder is reused); util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py;
         util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_edits.py (part 4's, its model);
         util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_scenarios.py; tmp/reeval/briefs/L1P5_EDITOR.md;
         reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p5/ (the lanes' findings);
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md

Run with ``python -I -B`` (it reads the fetched extractions, which are untrusted data), then run the build. Idempotent:
every catalog file it changes (tmp/reeval/l1/cat/, and the draft copy under tmp/reeval/l1/draft/ where one exists) is
backed up once to tmp/reeval/l1/editor_p5/backup/cat/ (and draft/); every run starts from that backup and keeps its
first run's UTC, so a second run writes the same bytes. Before it changes a field it checks the value part 5 left
there, and every excerpt it adds is located on its page in the source's own extraction (the run stops otherwise). It
makes no network request.

What it does (the lanes' findings, archived in reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p5/):
- C5-1 with F5-14: an index's own past is the market-wide kind, not own-ticker (protocol.md section 1: own-ticker is "a
  stock's own past", market-wide "predictors of the market's or an index's return"; protocol_part3.md P3-9 keeps
  protocol.md's kinds; parts 2 to 4 coded like effects so). Every part-5 effect on an index, index fund, industry group
  or other portfolio coded own-ticker becomes market-wide only, except a set that mixes individual stocks with indexes
  (own-ticker kept, market-wide added). A reading listed for the Overtoad, with the counts both ways.
- F5-1: Ito et al.'s S3 UNCLEAR (R8: a set drawn from a stated source without a stated rule, its members not named).
- C5-6: the nine hit rates whose p0 is an always-up constant the source does not show to be the training data's
  no-skill constant are not mapped (v1.3 PR-2.3, Q2: "otherwise it is not mapped"); Ito et al.'s among them.
- F5-2: Kwiatkowski and Chudziak's class 0 kept (v1.3's class 0 words; protocol_part5.md P5-1's large-cap sentence,
  narrower than them, yields to v1.3 by P5-1's own precedence clause): no coding change, the decision recorded; the
  reading is genuinely open and listed for the Overtoad.
- F5-3, F5-5, F5-6: S2 UNCLEAR under R7 and Q5 (Lee and Chun: a revised series without its vintage; Babiak et al. and
  Almeida et al.: the predictor's cross-section not shown chosen point in time; Iyke and Ho: Eq. (1)'s same-period term).
- F5-4 (not adopted): Avino et al.'s S2 stays PASS; its reason now cites Table 5's note, which estimates the
  linearization constant recursively (the whole-sample value is the in-sample construction's).
- F5-7, F5-8: CoSTER own-ticker and cross-sectional; its counted value the ten-seed mean of its registered H1.
- F5-9: Hidaka et al. count the UK row, the source's headline predictor (the median of its fifteen targets, as sil17).
- F5-10: eight arXiv ids recorded as arXiv identifiers (full title, arXiv's first author, the first version's year).
- F5-11: oaw4413866808 states its horizon (recursive multistep forecasts over about five years of daily data): part
  4's FT-HORIZON is restored (its step-1 catalog file is removed from cat/, kept in the backup; a full-text line in
  tmp/reeval/l1/editor_p5/fulltext_decisions_review5.jsonl, which the build reads after part 5's).
- F5-12: Kellard et al.'s computed R2 carries the range its printed RMSEs' rounding allows. F5-13: the printed first
  authors of two DOIs whose Crossref records carry none.
- C5-2: P5-S's title-level decisions made by its keyword rules without reading the title are re-coded "not_screened"
  (an overlay, tmp/reeval/l1/editor_p5/rescreen_review5.jsonl, read by the build after part 5's): every P5-S decision on
  a record that carries an unread rule decision, is kept by no screen and is decided by no other process.
- C5-7: the momentum-trend grid does not bear (protocol_part5.md P5-2, S1: its parameters are withheld, so the rule is
  not shown fixed before the evaluation data). C5-10: the Q6 record's time corrected.

Each edited entry gains a ``review5_edits`` list ({finding, utc, by, change, post_hoc, rule}). It computes no PES value
and no E5 verdict, and compares nothing with any SESOI.
"""

from __future__ import annotations

import csv
import importlib.util
import json
import math
import sys
from pathlib import Path
from typing import Any, Callable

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
BY = "L1P5-editor"
CAT = C.L1_TMP / "cat"
DRAFT = C.L1_TMP / "draft"
EDITOR = C.L1_TMP / "editor_p5"
BACKUP = EDITOR / "backup"
FIRST_UTC = EDITOR / "review5_first_utc.txt"
REPORT = EDITOR / "review5_edits_report.json"
UNREAD_OVERLAY = EDITOR / "rescreen_review5.jsonl"
FT_REVIEW5 = EDITOR / "fulltext_decisions_review5.jsonl"
Q6_RECORD = C.L1_TMP / "part5" / "P5-A" / "q6_us_all_stocks.json"
RULE_DECISIONS = C.L1_TMP / "part5" / "P5-S" / "rule_decisions.tsv"
PROTOCOL = C.OUT / "protocol_part5.md"
PROTOCOL_SHA256 = "b99631053ea4144beadbc53ff33a31a2380e048f4be4beb8f49701e25445233f"
RULE_POST_HOC = "post hoc (PR-0.5): made at the part-5 result review, after the counts were read"
REVIEW = "the result review of part 5"
TOL = 1e-12
INDEX_UNIVERSES = ("us_index", "index", "portfolio")
# C5-1: the two part-5 effects whose evaluated set mixes individual stocks with indexes (own-ticker kept, market-wide added).
MIXED_SETS = ("caporale-overreact-us-1d", "wsz-idx-price-1d")
# F5-10: the arXiv ids part 5 recorded only as URLs, with the arXiv API's title, first author and first version's year
# (lane F5's resolution, export.arxiv.org; the verify run resolves each again).
ARXIV_IDS = {
    "p5j_oaw3175739105": ("2012.10215", "Trader-Company Method: A Metaheuristic for Interpretable Stock Price Prediction", "Ito", 2020),
    "p5j_oaw4414809832": ("2510.00960", "A Neuro-Fuzzy System for Interpretable Long-Term Stock Market Forecasting", "Ožbot", 2025),
    "p5j_oaw4416232539": ("2409.09684", "Return Prediction for Mean-Variance Portfolio Selection: How Decision-Focused Learning Shapes Forecasting Models", "Lee", 2024),
    "p5j_oaw4417115566": ("2506.06345", "Explainable-AI powered stock price prediction using time series transformers: A Case Study on BIST100", "Calik", 2025),
    "p5j_oaw7103882313": ("2505.16019", "Quantile Predictions for Equity Premium using Penalized Quantile Regression with Consistent Variable Selection across Multiple Quantiles", "Li", 2025),
    "p5j_oaw7162025944": ("2605.20636", "Continuous Timing Signals for Growth-Defensive Style Allocation: Factor Attribution, Risk Matching, and Out-of-Sample Evidence", "Xiong", 2026),
    "p5j_oaw7167892079": ("2607.08500", "Estimating the Stochastic Discount Factor from Option Prices and Predicting the Equity Premium", "Shiraya", 2026),
    "p5s_oaw3034493169": ("2006.04992", "Deep Stock Predictions", "Doshi", 2020),
}
# C5-6: the hit rates mapped against an always-up p0 the source does not show to be the training data's constant.
Q2_UNMAPPED = {
    "p5j_oaw3175739105": ("ito21-tc-hit-1d",),
    "p5k_oaw3194570300": ("zh-ens-hitp0-w", "zh-idx-hitp0-w"),
    "p5k_oaw4287589027": ("djo-sp-hitp0-21d",),
    "p5k_oaw7204606549": ("chs-spy-hitp0-1d",),
    "p5k_oaw7241577656": ("yk-sel-hitp0-w",),
    "p5s_oaw3145838940": ("zha21-facnn-hcsi-hit-1d", "zha21-facnn-fbsi-hit-1d", "zha21-facnn-resi-hit-1d"),
}
F5_11_STEM = "p5a_oaw4413866808"


def _locate(raw_key: str, excerpt: str) -> int:
    """The first page of the source's extraction holding the excerpt (as the verify script reads it); the run stops if
    it is absent or over 50 words."""
    hits, _ = V.find_pages(V.pages_of(raw_key), excerpt)
    if not hits:
        raise SystemExit(f"{raw_key}: excerpt not found: {excerpt[:90]}")
    if C.word_count(excerpt) > 50:
        raise SystemExit(f"{raw_key}: excerpt over 50 words: {excerpt[:90]}")
    return hits[0]


def _expect(actual: Any, expected: Any, what: str) -> None:
    if actual != expected:
        raise SystemExit(f"unexpected state, {what}: {actual!r} (expected {expected!r})")


def _unit(entry: dict[str, Any], uid: str) -> dict[str, Any]:
    return next(u for u in entry["screen_v11"]["units"] if u["id"] == uid)


def _effect(entry: dict[str, Any], eid: str) -> dict[str, Any]:
    return next(e for e in entry["effects"] if e["id"] == eid)


def _grade(entry: dict[str, Any], grade: str, reason: str, excerpt: str) -> dict[str, Any]:
    return {"grade": grade, "reason": reason, "excerpt": excerpt, "page": _locate(entry["raw_key"], excerpt)}


def _on_first_page(raw_key: str, text: str) -> bool:
    pages = V.pages_of(raw_key)
    return bool(pages) and C.normalise(text).casefold() in C.normalise(pages[0]).casefold()


def _signed_square(x: float) -> float:
    return math.copysign(x * x, x)


def rank_ic_r2(rho_s: float) -> tuple[float, float]:
    """PR-2.3: a rank IC through rho = 2 sin(pi rho_s / 6), squared with its sign; closed form and bisection of the
    forward relation rho_s = (6/pi) arcsin(rho/2), which must agree to TOL."""
    closed = _signed_square(2.0 * math.sin(math.pi * rho_s / 6.0))
    low, high = -1.0, 1.0
    for _ in range(200):
        mid = 0.5 * (low + high)
        if (6.0 / math.pi) * math.asin(mid / 2.0) < rho_s:
            low = mid
        else:
            high = mid
    bisected = _signed_square(0.5 * (low + high))
    if abs(closed - bisected) > TOL:
        raise SystemExit(f"rank IC mapping paths disagree: {closed} vs {bisected}")
    return closed, bisected


# ---------------------------------------------------------------------------------------------------------------------
# C5-1 with F5-14: an index's own past is market-wide (protocol.md section 1; P3-9; parts 2 to 4).
def kinds_reason(mixed: bool) -> str:
    if mixed:
        return ("; the evaluated set mixes individual stocks with indexes, so the stocks' own past is own-ticker and the indexes' own past market-wide, "
                "and the specification enters both kinds (PR-2.2: a specification enters every kind its predictors belong to; protocol.md section 1) "
                f"({REVIEW}, C5-1; post hoc: PR-0.5)")
    return ("; an index's (an index fund's, an industry group's) own past predicting its return is the market-wide kind, not own-ticker: protocol.md "
            "section 1 defines own-ticker as 'a stock's own past predicting its return' and market-wide as 'predictors of the market's or an index's "
            "return' (protocol_part3.md P3-9 keeps protocol.md's kinds; parts 2 to 4 coded like effects so: nrtz2014, oaw3003243649, bs2012, "
            f"oaw4415174377) ({REVIEW}, C5-1 and F5-14; post hoc: PR-0.5; a reading listed for the Overtoad)")


def edit_index_kinds(entry: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for e in entry.get("effects", []):
        if "own-ticker" not in (e.get("kinds") or []) or e.get("universe_type") not in INDEX_UNIVERSES:
            continue
        before = list(e["kinds"])
        mixed = e["id"] in MIXED_SETS
        new = list(before) if mixed else [k for k in before if k != "own-ticker"]
        if "market-wide" not in new:
            new.append("market-wide")
        e["kinds_before_review5"] = before
        e["kinds"] = new
        e["kind_reason"] = (e.get("kind_reason") or "") + kinds_reason(mixed)
        out.append({"finding": "C5-1", "change": f"{e['id']}: kinds {before} -> {new}" + (" (a set mixing stocks with indexes)" if mixed else " (an index's own past: market-wide)")})
    return out


# ---------------------------------------------------------------------------------------------------------------------
# F5-1 and C5-6: Ito et al. (Trader-Company method).
def edit_ito(entry: dict[str, Any]) -> list[dict[str, Any]]:
    s3 = entry["screen_v11"]["S3"]
    _expect(s3["grade"], "FAIL", "Ito S3 before F5-1")
    entry["screen_v11"]["S3"] = _grade(
        entry, "UNCLEAR",
        "R8 (v1.3 PR-5.2): the 500 S&P 500 stocks of a vendor's free feed (Dukascopy), their members not named and the date of the snapshot not "
        "stated (the source does not say the end of the sample), are a set drawn from a stated source without a stated rule, its members not named: "
        f"UNCLEAR, as Kwiatkowski and Chudziak's 110 S&P 500 stocks are graded ({REVIEW}, F5-1; post hoc: PR-0.5)",
        "For the S&P 500 data, we used daily data for all the 500 stocks listed S&P 500 Stock Index in the period from May 19, 2000 to May 19, 2020.")
    return [{"finding": "F5-1", "change": "S3 FAIL -> UNCLEAR (R8: an unnamed set drawn from a stated source without a stated rule); the unit's other grades PASS, so it passes PR-5.2; its hit rate is not mapped (C5-6)"}]


def edit_q2(entry: dict[str, Any], eids: tuple[str, ...]) -> list[dict[str, Any]]:
    out = []
    for eid in eids:
        e = _effect(entry, eid)
        _expect(e["metric"], "hit_rate_with_p0", f"{eid} metric before C5-6")
        e["metric_as_cataloged"] = "hit_rate_with_p0"
        e["metric"] = "other_unmapped"
        e["unmapped_reason"] = (
            "p0 not derivable (Q2): v1.3 PR-2.3 maps a hit rate against its constant forecast's hit rate only where the constant is the one a no-skill "
            "model fitted to the training data forecasts (the training mean's sign, or the majority class) and its hit rate is on the evaluation rows; "
            "the source shows neither the training data's mean sign nor its majority class (p0_basis, kept as a record), so 'otherwise it is not "
            f"mapped' (protocol_part5.md P5-1's first sentences, as v1.3 words them) ({REVIEW}, C5-6; post hoc: PR-0.5)"
        )
        out.append({"finding": "C5-6", "change": f"{eid}: hit_rate_with_p0 (p0 {e.get('p0')}) -> other_unmapped (Q2: the training data's constant not shown)"})
    return out


def edit_ito_all(entry: dict[str, Any]) -> list[dict[str, Any]]:
    return edit_ito(entry) + edit_q2(entry, Q2_UNMAPPED["p5j_oaw3175739105"]) + edit_arxiv("p5j_oaw3175739105", entry)


# ---------------------------------------------------------------------------------------------------------------------
# F5-2: Kwiatkowski and Chudziak's class (no coding change; the decision recorded).
def edit_kc(entry: dict[str, Any]) -> list[dict[str, Any]]:
    e = _effect(entry, "kc-median8-rankic-1d")
    _expect(e["universe_type"], "us_large_cap_stocks", "kc universe_type before F5-2")
    e["universe_type_decision"] = (
        "us_large_cap_stocks kept (class 0 at h 1 and 2): v1.3 PR-2.2's class 0 is 'individual US large-capitalisation stocks', and its Q6 sentence "
        "('a chosen subset is individual stocks of any universe') is worded for class 1's 'all US stocks'; protocol_part5.md P5-1's large-cap sentence "
        "(us_large_cap_stocks only for a large-capitalization index's full membership over time) is narrower than v1.3's words, and P5-1 says v1.3 "
        "governs where it seems to differ. The catalog codes like subsets of US large caps (parts 1 to 4, and part 5's P5-J, P5-K and P5-S entries) "
        "class 0; P5-R coded its like (unmapped) effects by P5-1. The reading is genuinely open and listed for the Overtoad with the counts both ways "
        f"(PR-5.4 at h 1 and 2: two values from two groups under v1.3's words, one under P5-1's) ({REVIEW}, F5-2; post hoc: PR-0.5)"
    )
    return [{"finding": "F5-2", "change": "no coding change: us_large_cap_stocks kept by v1.3's class-0 words (P5-1's narrower large-cap sentence yields to v1.3 by its own precedence clause); the decision recorded in universe_type_decision; listed for the Overtoad"}]


# ---------------------------------------------------------------------------------------------------------------------
# R7 and Q5 regrades (v1.3 PR-5.2; protocol_part5.md P5-1, Q5).
def edit_lee_chun(entry: dict[str, Any]) -> list[dict[str, Any]]:
    unit = _unit(entry, "u1")
    _expect(unit["S2"]["grade"], "PASS", "Lee and Chun u1 S2 before F5-3")
    unit["S2"] = _grade(
        entry, "UNCLEAR",
        "Q5 and R7, the worst grade over the 32 specifications the median is taken over (R1): IPGR is the growth of the industrial production index, "
        "a revised series, taken at its current vintage (the data availability statement gives the access date, 11 February 2025) with no vintage "
        "shown, so it is not shown available at forecast time; the two-month lag addresses publication, not revision; EP's lagged earnings and BM's "
        "aggregate book value carry no release time (a stated lag alone shows neither condition). As bm16-econ, ua22-macro, bf16-med14 and mpvv19 are "
        f"graded ({REVIEW}, F5-3; post hoc: PR-0.5)",
        "Considering publication lags of the CPI and the industrial production index, INFL and IPGR are computed using two-month lags")
    return [{"finding": "F5-3", "change": "u1 S2 PASS -> UNCLEAR (Q5: industrial production at its current vintage, no vintage shown; R7: lagged earnings and book value without release times); the unit fails PR-5.2"}]


def edit_avino(entry: dict[str, Any]) -> list[dict[str, Any]]:
    unit = _unit(entry, "u1")
    _expect(unit["S2"]["grade"], "PASS", "Avino u1 S2 before F5-4")
    unit["S2"] = _grade(
        entry, "PASS",
        "R7 and Q5: the option-implied dividend growth and the dividend-price ratio are observed at the forecast date (index options and the index's "
        "own dividends); the corrected ratio's parameters, the linearization constant rho-bar among them, are estimated recursively for the "
        "out-of-sample test: Table 5's note (page 48) reads 'We use an expanding training window to recursively estimate the parameters phi1, rho-bar, "
        "delta1, and phi2. We use these parameters to compute the relevant forecasting variables.' The whole-sample rho-bar of page 19 (0.98) builds the "
        f"in-sample series of Figure 1, not the counted forecasts ({REVIEW}: lane F5's F5-4 read the page-19 value as the forecasts'; not adopted, the "
        "grade stands and its reason now cites Table 5's note; post hoc: PR-0.5)",
        "We use an expanding training window to recursively estimate the parameters")
    return [{"finding": "F5-4", "change": "not adopted: u1 S2 stays PASS; its reason now cites Table 5's note (page 48), which estimates rho-bar recursively with the other parameters for the out-of-sample forecasts; page 19's whole-sample rho-bar is the in-sample construction's"}]


def edit_babiak(entry: dict[str, Any]) -> list[dict[str, Any]]:
    unit = _unit(entry, "u1")
    _expect(unit["S2"]["grade"], "PASS", "Babiak u1 S2 before F5-5")
    unit["S2"] = _grade(
        entry, "UNCLEAR",
        "R7 (ii) and Q5: the skewness dispersion of month t is an estimate over a cross-section of stocks, so the cross-section's membership is part "
        "of the estimate the input depends on; the sample is the 6,770 stocks with Kibot intraday prices that are also in CRSP, and the source does "
        "not state whether stocks delisted before the end of its sample are included (a membership fixed on later data would put later information "
        "into every month's estimate): not shown to use only data before each forecast date, so UNCLEAR (a universe screen is an estimate the input "
        f"depends on: protocol_part5.md P5-1, Q5) ({REVIEW}, F5-5; post hoc: PR-0.5)",
        "The sample includes 6770 stocks listed on the New York Stock Exchange, the American Stock Exchange, and NASDAQ, which are also available in the Center for Research in Security Prices dataset.")
    return [{"finding": "F5-5", "change": "u1 S2 PASS -> UNCLEAR (R7 (ii), Q5: the 6,770-stock cross-section's membership not shown point in time); the unit fails PR-5.2"}]


def edit_almeida(entry: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for uid in ("u1", "u2"):
        unit = _unit(entry, uid)
        _expect(unit["S2"]["grade"], "PASS", f"Almeida {uid} S2 before F5-5")
        unit["S2"] = _grade(
            entry, "UNCLEAR",
            "R7 (ii) and Q5: the tail measure of day t is the Hill estimator over the pooled intraday returns of the panel's stocks that day, so the "
            "panel's membership is part of the estimate the input depends on; the panel is 'an unbalanced panel of 875 stocks' from Refinitiv Tick "
            "History, whose selection rule the source never states (only a robustness filter on small illiquid stocks): not shown to use only data "
            f"before each forecast date, so UNCLEAR (protocol_part5.md P5-1, Q5) ({REVIEW}, F5-5; post hoc: PR-0.5)",
            "Our sample consists of 5-minute returns for an unbalanced panel of 875 stocks between January 1996 and December 2022.")
        out.append({"finding": "F5-5", "change": f"{uid} S2 PASS -> UNCLEAR (R7 (ii), Q5: the 875-stock panel's selection rule not stated); the unit fails PR-5.2"})
    return out


def edit_iyke(entry: dict[str, Any]) -> list[dict[str, Any]]:
    unit = _unit(entry, "u1")
    _expect(unit["S2"]["grade"], "PASS", "Iyke and Ho u1 S2 before F5-6")
    unit["S2"] = _grade(
        entry, "UNCLEAR",
        "R7: the model is Eq. (1), ER_t = alpha + beta CR_t-1 + delta dCR_t + e_t, whose first difference dCR_t holds the same-period commodity return, "
        "and the out-of-sample R2 is stated for 'the predictive accuracy of Eq. (1) relative to Eq. (3)' (section 3.3); that the forecasts leave dCR_t "
        "out is not shown, so the inputs are not shown available at forecast time: UNCLEAR (were dCR_t shown in the forecasts, FAIL; either grade fails "
        f"the unit) ({REVIEW}, F5-6; post hoc: PR-0.5)",
        "deals with persistency by including the first difference of CR")
    return [{"finding": "F5-6", "change": "u1 S2 PASS -> UNCLEAR (R7: Eq. (1)'s same-period term dCR_t not shown left out of the forecasts); the unit fails PR-5.2"}]


# ---------------------------------------------------------------------------------------------------------------------
# F5-7 and F5-8: CoSTER (Liu, Rao and Dong 2026).
COSTER_SEED0 = 0.07502
COSTER_MEAN = 0.06908


def edit_coster(entry: dict[str, Any]) -> list[dict[str, Any]]:
    e = _effect(entry, "cos-csi300-ric-4d")
    _expect((e["kinds"], e["value"]), (["own-ticker"], COSTER_SEED0), "cos-csi300-ric-4d before F5-7 and F5-8")
    before_r2, _ = rank_ic_r2(COSTER_SEED0)
    closed, bisected = rank_ic_r2(COSTER_MEAN)
    e["kinds_before_review5"] = ["own-ticker"]
    e["kinds"] = ["own-ticker", "cross-sectional"]
    e["kind_reason"] = ("each stock's own Alpha158 features and market features rank its forward return across stocks (RankIC): own-ticker and "
                        "cross-sectional, as the catalog codes like sources (kc-median8-rankic-1d; part 4's review, C4-2) "
                        f"({REVIEW}, F5-7; post hoc: PR-0.5)")
    e["value_seed0_as_cataloged"] = COSTER_SEED0
    e["value"] = COSTER_MEAN
    e["value_text"] = (f"CoSTER's mean test RankIC on CSI 300 over ten paired training seeds, 0.06908 +/- 0.00349 (Table 4), the statistic of the "
                       f"source's registered hypothesis H1 and of its abstract; its seed-0 value, 0.07502 (Table 3, the broad comparison; seed 0 also "
                       f"chose the sparsity level on validation data), recorded beside ({REVIEW}, F5-8; post hoc: PR-0.5). Mapped R2 "
                       f"{closed:.6f} (closed form) = {bisected:.6f} (bisection); the seed-0 value gave {before_r2:.6f}")
    e["excerpt"] = "Table 4. Predictive performance across ten paired seeds (mean ± SD)."
    e["page"] = _locate(entry["raw_key"], e["excerpt"])
    e["table_cells"] = "0.06908 ± 0.00349"
    e["table_page"] = _locate(entry["raw_key"], e["table_cells"])
    e["headline_reason"] = ("the proposed model on the paper's first universe; its ten-seed mean counts, the statistic the source's registered H1 and "
                            f"its abstract report ({REVIEW}, F5-8)")
    e["uncertainty"] = {"type": "standard deviation across ten paired seeds", "note": "+/- 0.00349 (Table 4): a spread over training seeds, not a standard error of the RankIC over dates"}
    return [{"finding": "F5-7", "change": "cos-csi300-ric-4d: kinds [own-ticker] -> [own-ticker, cross-sectional] (a cross-stock RankIC of each stock's own features; as kc-median8-rankic-1d and C4-2)"},
            {"finding": "F5-8", "change": f"cos-csi300-ric-4d: value 0.07502 (seed 0) -> 0.06908 (the ten-seed mean, H1's and the abstract's statistic); mapped R2 {before_r2:.6f} -> {closed:.6f}"}]


# ---------------------------------------------------------------------------------------------------------------------
# F5-9: Hidaka, Saito and Sakamoto -- the UK row, the source's headline predictor.
HSS_UK_ROW = (-0.003, 0.003, -0.010, -0.016, -0.045, -0.013, -0.067, 0.042, 0.053, -0.004, 0.030, 0.060, 0.045, -0.012, 0.089)


def edit_hss(entry: dict[str, Any]) -> list[dict[str, Any]]:
    e = _effect(entry, "hss23-base-med105-r2hm-21d")
    _expect(e["value"], -0.006, "hss23-base value before F5-9")
    ordered = sorted(HSS_UK_ROW)
    median = ordered[len(ordered) // 2]
    if len(HSS_UK_ROW) != 15 or abs(median - (-0.003)) > TOL:
        raise SystemExit("F5-9: the UK row's median is not -0.003")
    for cells in ("EGYPT INDIA MALAYSIA PAKISTAN QATAR SOUTH.AFRICA UAE BAHRAIN -0.003 0.003 -0.010 -0.016 -0.045 -0.013 -0.067 0.042",):
        _locate(entry["raw_key"], cells)
    e["value_105_median_as_cataloged"] = -0.006
    e["value"] = median
    e["value_text"] = ("Table 3 (baseline model), R2OS (fraction), the UK row, the source's headline predictor, over its fifteen former CPMs: "
                       + ", ".join(f"{v:.3f}" for v in HSS_UK_ROW) + "; the median of the fifteen is -0.003 (the source's own Mean column, their "
                       "arithmetic mean, is 0.010); the median over all 105 predictor-market pairs, -0.006, was counted before "
                       f"({REVIEW}, F5-9; post hoc: PR-0.5)")
    e["table_cells"] = "UK 0.053 -0.004 0.030 0.060 0.045 -0.012 0.089 0.010"
    e["table_page"] = _locate(entry["raw_key"], e["table_cells"])
    e["headline_reason"] = ("PR-2.2 counts the source's headline specification, the UK predictor (the title and the abstract: 'lagged UK stock returns "
                            "predict stock returns in emerging markets'); its fifteen target markets are reported side by side, so the entry records "
                            "their median, as the catalog reads one predictor across several markets (sil17). The UK is the best of the seven "
                            "predictors on the evaluation results (its Mean the highest, page 9), so R11 reads it as chosen after the results for "
                            f"PR-5.4's REFUTED condition (an index effect: not a class-0 or class-1 row) ({REVIEW}, F5-9)")
    return [{"finding": "F5-9", "change": "hss23-base-med105-r2hm-21d: value -0.006 (the median of all 105 pairs) -> -0.003 (the median of the UK row's 15 targets, the source's headline predictor, as sil17); the 105-median kept as a record"}]


# ---------------------------------------------------------------------------------------------------------------------
# F5-10: the arXiv ids recorded only as URLs.
def edit_arxiv(stem: str, entry: dict[str, Any]) -> list[dict[str, Any]]:
    ident, title, first, year = ARXIV_IDS[stem]
    if any(i["type"] == "arxiv" for i in entry["identifiers"]):
        raise SystemExit(f"{stem}: an arXiv identifier exists already")
    url = next((i for i in entry["identifiers"] if i["type"] == "url"), None)
    if url is None or ident not in url["value"]:
        raise SystemExit(f"{stem}: no URL identifier carrying {ident}")
    old_title = url.get("title")
    if old_title and not C.norm_title(title).startswith(C.norm_title(old_title)):
        raise SystemExit(f"{stem}: the recorded title is not a prefix of arXiv's")
    if old_title and old_title != title:
        url["title_as_cataloged"] = old_title
        url["title"] = title
    entry["identifiers"].append({"type": "arxiv", "value": ident, "title": title, "first_author": first, "year": year,
                                 "role": (f"the arXiv record of the fetched version (its URL above): title, first author and first version's year as the arXiv API gives them, "
                                          f"resolved by the verify script ({REVIEW}, F5-10; post hoc: PR-0.5)")})
    return [{"finding": "F5-10", "change": f"arXiv identifier {ident} added ({title[:60]}..., {first}, {year})" + (f"; the URL identifier's truncated title completed" if old_title and url["title"] != old_title else "")}]


# ---------------------------------------------------------------------------------------------------------------------
# F5-12: Kellard, Nankervis and Papadimitriou -- the rounding range of an R2 computed from printed RMSEs.
def edit_kellard(entry: dict[str, Any]) -> list[dict[str, Any]]:
    e = _effect(entry, "kel06-med2-r2hm-21d")
    arith = e["h_arithmetic"]
    _expect(arith.get("loss"), "RMSE", "kel06 h_arithmetic before F5-12")
    low = 1.0 - (6.365 / 6.645) ** 2
    high = 1.0 - (6.355 / 6.655) ** 2
    arith["rounding_range"] = [round(low, 6), round(high, 6)]
    arith["rounding_note"] = ("the RMSEs are printed to two decimals (prevailing mean 6.65, each model 6.36), so the R2 is exact only for the printed "
                              f"figures; their rounding allows {low:.4f} to {high:.4f} (protocol_part3.md P3-3) ({REVIEW}, F5-12; post hoc: PR-0.5)")
    return [{"finding": "F5-12", "change": f"kel06-med2-r2hm-21d: the rounding range of its computed R2 recorded, {low:.4f} to {high:.4f}"}]


# ---------------------------------------------------------------------------------------------------------------------
# F5-13: the printed first authors of two DOIs whose Crossref records carry none.
def edit_printed_author(entry: dict[str, Any], name: str) -> list[dict[str, Any]]:
    ident = entry["identifiers"][0]
    _expect((ident["type"], ident["first_author"]), ("doi", ""), f"{entry['key']} identifier before F5-13")
    if not _on_first_page(entry["raw_key"], name):
        raise SystemExit(f"F5-13: {name} is not on page 1 of {entry['raw_key']}")
    ident["first_author_printed"] = name
    ident["first_author_printed_check"] = (f"'{name}' occurs on page 1 of the extraction (checked by util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_edits.py; "
                                           f"{REVIEW}, F5-13): Crossref's record carries no author, so the identifier check compares an empty name with an empty name and checks none")
    return [{"finding": "F5-13", "change": f"the identifier records the printed first author ({name}), checked on page 1, beside Crossref's empty author"}]


# ---------------------------------------------------------------------------------------------------------------------
# C5-7: the momentum-trend grid does not bear (protocol_part5.md P5-2, S1).
def edit_grid(entry: dict[str, Any]) -> list[dict[str, Any]]:
    oos = entry["oos_equity_return"]
    _expect(oos["value"], True, "the grid's oos_equity_return before C5-7")
    entry["oos_equity_return"] = {
        "value": False, "horizons_sessions": oos.get("horizons_sessions", []),
        "basis": ("S1 (v1.3 PR-5.1; protocol_part5.md P5-2): a rule is read as out of sample only when its form and every parameter are stated as fixed "
                  "before the evaluation data; the grid's thresholds, entry rule and regime classifier are withheld (its own S1 grade, UNCLEAR), so it is "
                  f"not shown to be an out-of-sample evaluation and does not bear on E5 or PES; cataloged as step 1 did ({REVIEW}, C5-7; post hoc: PR-0.5). "
                  "As cataloged: " + str(oos.get("basis", ""))),
    }
    return [{"finding": "C5-7", "change": "oos_equity_return value true -> false (S1: parameters withheld, not shown fixed before the evaluation data); the entry no longer bears on E5 or PES"}]


# File stem -> its edits (C5-1's index kinds are found on the catalog as delivered and added in plan()).
EDITS: dict[str, list[Callable[[dict[str, Any]], list[dict[str, Any]]]]] = {
    "p5j_oaw3175739105": [edit_ito_all],
    "p5k_oaw4416078683": [edit_kc],
    "p5j_oaw7144361936": [edit_lee_chun],
    "p5j_oaw2943261979": [edit_avino],
    "p5j_oaw7153289834": [edit_babiak],
    "p5s_oaw4297910699": [edit_almeida],
    "p5j_oaw3046587362": [edit_iyke],
    "p5k_oaw7242007994": [edit_coster],
    "p5j_oaw7113755027": [edit_hss],
    "p5s_oaw3124029809": [edit_kellard],
    "p5k_oaw4312946116": [lambda entry: edit_printed_author(entry, "Keren He")],
    "p5s_oaw4365140906": [lambda entry: edit_printed_author(entry, "Hasan M Sami")],
    "p5a_oaw7164999578": [edit_grid],
}


def _backup(path: Path, sub: str) -> Path:
    """The file as this script first found it (written once; every run starts from it)."""
    dest = BACKUP / sub / path.name
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(path.read_bytes())
    return dest


def _as_delivered(stem: str) -> dict[str, Any]:
    """A cat file as part 5 delivered it: its backup where this script made one, else the file itself."""
    source = BACKUP / "cat" / f"{stem}.json"
    with open(source if source.exists() else CAT / f"{stem}.json", encoding="utf-8") as handle:
        return json.load(handle)


def plan() -> dict[str, list[Callable[[dict[str, Any]], list[dict[str, Any]]]]]:
    """Every stem's edits: the findings' entries, C5-6's hit rates, F5-10's arXiv ids and C5-1's index kinds (found on
    the catalog as part 5 delivered it)."""
    out = {stem: list(fns) for stem, fns in EDITS.items()}
    for stem, eids in Q2_UNMAPPED.items():
        if stem != "p5j_oaw3175739105":
            out.setdefault(stem, []).append(lambda entry, eids=eids: edit_q2(entry, eids))
    for stem in ARXIV_IDS:
        if stem != "p5j_oaw3175739105":
            out.setdefault(stem, []).append(lambda entry, stem=stem: edit_arxiv(stem, entry))
    stems = {p.stem for p in CAT.glob("*.json")} | {p.stem for p in (BACKUP / "cat").glob("*.json")}
    for stem in sorted(stems):
        if stem == F5_11_STEM:
            continue
        entry = _as_delivered(stem)
        if entry.get("part") == 5 and any("own-ticker" in (e.get("kinds") or []) and e.get("universe_type") in INDEX_UNIVERSES for e in entry.get("effects", [])):
            out.setdefault(stem, []).append(edit_index_kinds)
    return out


def edit_stem(stem: str, fns: list[Callable[[dict[str, Any]], list[dict[str, Any]]]], utc: str) -> list[dict[str, Any]]:
    with open(_backup(CAT / f"{stem}.json", "cat"), encoding="utf-8") as handle:
        entry = json.load(handle)
    if (DRAFT / f"{stem}.json").exists():
        _backup(DRAFT / f"{stem}.json", "draft")
    if entry.get("review5_edits"):
        raise SystemExit(f"{stem}: the backup already carries review5_edits")
    changes = []
    for fn in fns:
        changes += fn(entry)
    if not changes:
        raise SystemExit(f"{stem}: no change")
    entry["review5_edits"] = [{"finding": c["finding"], "utc": utc, "by": BY, "change": c["change"], "post_hoc": True, "rule": RULE_POST_HOC} for c in changes]
    text = json.dumps(entry, indent=2, ensure_ascii=False) + "\n"
    (CAT / f"{stem}.json").write_text(text, encoding="utf-8")
    if (DRAFT / f"{stem}.json").exists():
        (DRAFT / f"{stem}.json").write_text(text, encoding="utf-8")
    return [{"source_id": entry["key"], "file_stem": stem, "finding": c["finding"], "change": c["change"]} for c in changes]


# ---------------------------------------------------------------------------------------------------------------------
# F5-11: oaw4413866808 back to part 4's FT-HORIZON.
F5_11_REASON = ("the horizon is stated, so v1.3's ruling S2 (a horizon never stated) does not apply: on daily data the models 'are trained using a "
                "single-step prediction mechanism, they are applied recursively for multistep forecasting over an extended horizon of approximately 5 "
                "years' (page 9), a recursive path of about 1,260 sessions, outside every grid horizon's factor-4 tolerance; part 4's FT-HORIZON "
                f"(P4-X, 2026-12-10T17:25:14Z) is restored and step 1's catalog file is removed ({REVIEW}, F5-11; post hoc: PR-0.5)")


def restore_ft_horizon(utc: str) -> dict[str, Any]:
    path = CAT / f"{F5_11_STEM}.json"
    kept = BACKUP / "cat" / f"{F5_11_STEM}.json"
    if path.exists():
        _backup(path, "cat")
        with open(path, encoding="utf-8") as handle:
            entry = json.load(handle)
        _expect((entry["key"], entry.get("effects", [])), ("oaw4413866808", []), "F5-11's entry before its removal")
        _locate(entry["raw_key"], "they are applied recursively for multistep forecasting over an extended horizon of approximately 5 years")
        path.unlink()
    if not kept.exists():
        raise SystemExit("F5-11: no backup of the removed catalog file")
    line = {"by": BY, "code": "FT-HORIZON", "decision": "excluded", "key": "oaw4413866808", "origin": "review5 F5-11", "raw_key": "oaw4413866808",
            "reason": F5_11_REASON, "record": "oaw4413866808", "round": 2, "utc": utc, "post_hoc": True}
    FT_REVIEW5.write_text(json.dumps(line, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"source_id": "oaw4413866808", "file_stem": F5_11_STEM, "finding": "F5-11", "change": "removed from the catalog (its step-1 file kept in tmp/reeval/l1/editor_p5/backup/cat/); part 4's FT-HORIZON restored by a full-text line the build reads after part 5's; round 2 loses an eligible, non-bearing addition and round 3 a seed not run"}


# ---------------------------------------------------------------------------------------------------------------------
# C5-2: P5-S's keyword-rule decisions made without reading the title, re-coded "not screened".
UNREAD_RULE = ("v1.3 PR-5.6 (a round is complete only when every candidate has been screened at title level); the result review of part 5, C5-2: "
               "coded E-TOPIC by P5-S's keyword rule A or B without the title being read, a rule fixed in no protocol and changed after titles were "
               "read, so the record was not screened at title level; part 5's budget is spent (v1.3 PR-0.7 (22)), so it is not screened now and is "
               "counted in the coverage limit; post hoc (PR-0.5)")


def unread_overlay(utc: str) -> dict[str, Any]:
    """Every P5-S decision on a record that carries an unread rule decision (rule_decisions.tsv, read_in empty), is kept
    by no screen and has no decision in another process's screen (P5-S's later decisions on such a record are carried
    exclusions: its view listed only hits no earlier decision covered)."""
    unread: dict[str, set[tuple[str, int]]] = {}
    with open(RULE_DECISIONS, encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    for row in rows:
        if not row["read_in"].strip() and row["openalex"].strip():
            unread.setdefault(row["openalex"].strip(), set()).add((row["tag"], int(row["i"])))
    decisions: dict[str, list[tuple[str, int, str, str]]] = {}
    for path in sorted(C.SEARCH.glob("screen_*.json")):
        tag = path.stem[len("screen_"):]
        with open(path, encoding="utf-8") as handle:
            screen = json.load(handle)
        for d in screen.get("decisions") or []:
            wid = ((d.get("ids") or {}).get("openalex") or "").strip()
            if wid in unread:
                decisions.setdefault(wid, []).append((tag, int(d["i"]), d.get("decision"), d.get("reason") or ""))
    lines, records, skipped_kept, skipped_other = [], 0, 0, 0
    for wid in sorted(unread):
        decs = decisions.get(wid, [])
        if any(x[2] == "kept" for x in decs):
            skipped_kept += 1
            continue
        if any(not x[0].startswith("p5s_") for x in decs):
            skipped_other += 1
            continue
        records += 1
        for tag, i, decision, reason in sorted(decs):
            lines.append({"tag": tag, "i": i, "by": BY, "rule": UNREAD_RULE, "utc": utc, "record": wid,
                          "old": {"decision": decision, "reason": reason}, "new": {"decision": "not_screened", "reason": "N-UNREAD"}})
    lines.sort(key=lambda x: (x["tag"], x["i"]))
    UNREAD_OVERLAY.write_text("".join(json.dumps(x, sort_keys=True, ensure_ascii=False) + "\n" for x in lines), encoding="utf-8")
    return {"rule_decisions": len(rows), "unread_rule_decisions": sum(len(v) for v in unread.values()), "unread_records": len(unread),
            "records_kept_in_some_screen": skipped_kept, "records_decided_in_another_process_screen": skipped_other,
            "records_set_aside_unread": records, "decisions_recoded": len(lines), "overlay": C.rel(UNREAD_OVERLAY)}


# ---------------------------------------------------------------------------------------------------------------------
# C5-10: the Q6 record's time.
Q6_OLD = "The reading of each line was fixed at 2026-12-11T12:40Z, before step 1's rebuild was run."
Q6_NEW = ("The reading of each line was fixed at about 2026-12-11T12:32Z (the record's utc, 12:33:53Z), before step 1's rebuilds were run "
          "(12:36:10Z and 12:39:46Z); the record first said 12:40Z, after both (the result review of part 5, C5-10; post hoc: PR-0.5).")


def fix_q6_time() -> dict[str, Any]:
    source = _backup(Q6_RECORD, "part5")
    with open(source, encoding="utf-8") as handle:
        record = json.load(handle)
    if Q6_OLD not in record["reading"]:
        raise SystemExit("C5-10: the Q6 record's reading does not carry the expected time")
    record["reading"] = record["reading"].replace(Q6_OLD, Q6_NEW)
    Q6_RECORD.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"source_id": "q6_us_all_stocks", "file_stem": "q6_us_all_stocks", "finding": "C5-10", "change": "the Q6 record's reading time: 12:40Z -> about 12:32Z (the record's utc 12:33:53Z), before step 1's rebuilds"}


def main() -> int:
    prereg = C.check_prereg()
    if C.sha256_file(PROTOCOL) != PROTOCOL_SHA256:
        raise SystemExit(f"{C.rel(PROTOCOL)} changed since part 5 recorded it ({PROTOCOL_SHA256}): refusing")
    EDITOR.mkdir(parents=True, exist_ok=True)
    if not FIRST_UTC.exists():
        FIRST_UTC.write_text(C.utc_now() + "\n", encoding="utf-8")
    utc = FIRST_UTC.read_text(encoding="utf-8").strip()
    edits = plan()
    record: list[dict[str, Any]] = []
    for stem, fns in edits.items():
        record += edit_stem(stem, fns, utc)
    record.append(restore_ft_horizon(utc))
    record.append(fix_q6_time())
    overlay = unread_overlay(utc)
    by_finding: dict[str, int] = {}
    for row in record:
        by_finding[row["finding"]] = by_finding.get(row["finding"], 0) + 1
    C.write_json(REPORT, {"prereg": prereg, "utc": utc, "protocol_part5_sha256": PROTOCOL_SHA256, "entries_edited": len(edits), "changes_by_finding": dict(sorted(by_finding.items())),
                          "changes": record, "c5_2_unread_overlay": overlay, "f5_11_fulltext_line": C.rel(FT_REVIEW5),
                          "note": "every change post hoc (PR-0.5): made at the part-5 result review after the counts were read; counts only, no PES value, no E5 verdict"})
    print(f"review5: {len(edits)} entries edited, {len(record)} changes ({dict(sorted(by_finding.items()))}); unread overlay {overlay}; report {C.rel(REPORT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
