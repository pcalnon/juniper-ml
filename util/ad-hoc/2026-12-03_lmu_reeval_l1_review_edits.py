#!/usr/bin/env python3
"""
Apply line L1's result review to its catalogue entries: the catalogue-side fixes of the two review lanes.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1's result review: the editor's catalogue edits)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py; util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py;
         util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py;
         reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review/ (the lanes' findings and fixes);
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md (Validation record)

Run with ``python -I -B``; then the build and ``verify_citations.py run``. The build reads tmp/reeval/l1/cat/*.json; the
verify script's ``fillpages`` rewrites cat/ from draft/, so every edit is applied to the draft too where one exists,
with explicit pages, and a later ``fillpages`` reproduces it. Each edited entry gains a ``result_review`` list naming
the finding behind every change. Every edit first checks the value it replaces (the script stops on any mismatch) and
an entry that already carries ``result_review`` is left alone, so a second run changes nothing. Every new excerpt was
located on its stated page with ``verify_citations.py locate`` before it was written here; the verify run checks it
again. The note's own text fixes are applied separately (util/ad-hoc/2026-12-03_lmu_reeval_apply_fixes.py).
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any, Callable

_COMMON = Path(__file__).resolve().with_name("2026-12-03_lmu_reeval_l1_common.py")


def load_common() -> Any:
    """Load the shared helpers by path (the ad-hoc directory is not a package)."""
    spec = importlib.util.spec_from_file_location("lmu_reeval_l1_common", _COMMON)
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {_COMMON}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


C = load_common()

# Excerpts (verbatim; each at most 50 words; page as located in the line's own extraction).
FK_FN6 = "In initial experiments, we have come to the conclusion that our LSTM networks react sensitive to higher values, so we opt for only slight dropout regularization."  # fk2017 p13
FK_LSTM = "By contrast, the LSTM continues realizing higher accuracy scores in almost all years and is able to keep capital approximately constant, after transaction costs."  # fk2017 p22
KDH_P21 = "This assumption is corroborated by the fact that all our models still produce positive mean returns prior to transaction costs. As such, some structure is detected, but the effects are not large enough to construct a profitable strategy."  # kdh2016 p21
CSV_P16 = "The regression trees are also inferior to HAR, especially bagging, whereas the random forest is about equal in performance."  # csv2023 p16
SGPT_P9 = "As standard in asset pricing research, I include only common stocks with a share code of 10 or 11 traded on three main exchanges NYSE, AMEX and NASDAQ."  # stockgpt2024 p9
GNS_P1 = "Our empirical results show that the multi-feature setting provides a daily return, prior to transaction costs, of 0.64% using LSTM networks, and 0.54% using random forests."  # gns2022 p1
GNS_FN4 = "Our empirical study from hyperparameter tuning suggests that forests with maximum depth of 10 give the highest accuracy."  # gns2022 p6
GNS_FN5 = "We tested several values for the amount of cells, as well as several LSTM architectures. They only marginally influence the empirical results."  # gns2022 p6
GNS_P3 = "having complete historical data available at the end of each study period i."  # gns2022 p3
GNS_COST = "Each long and short transaction are subjected to 0.05% slippage cost on each half-turn"  # gns2022 p6
HMRT_P4 = "In contrast, in the overparametrized regime (γ > 1), the risk is composed of both bias and variance"  # hmrt2022 p4
CT_P2 = "forecasting variables with significant forecasting power insample generally have a better out-of-sample performance than a forecast based on the historical average return, once sensible restrictions are imposed on the signs of coefficients and return forecasts. The out-of-sample predictive power is small, but we find that it is economically meaningful."  # ct2005 p2
KMZ_P50 = "In Panel A, the out-of-sample R2 is 1% per month, with a Sharpe ratio of 0.46 with an information ratio of 0.31 versus the market."  # kmz2022 p50
KMZ_TABLE = "Nonlinear z = 103 0.6% 0.47 4.5 0.31 2.9 0.26 2.5 1.2 2.5"  # kmz2022 p49 (Table 1, Panel A; "103" is 10^3)

ECONSTOR = (
    "; EconStor stamps each download (a cover page carrying that download's creation date), so raw_sha256 is this"
    " copy's and cannot be reproduced from the URL: text_sha256 is the reproducible identity"
)
SHARPE_REFUSAL = (
    "PR-2.3's Sharpe branch maps a Sharpe-ratio increment against a baseline Sharpe ratio S at the effect's horizon,"
    " the timing of one asset against holding it; a cross-sectional long-short portfolio of 20 positions drawn from"
    " about 500 stocks has no single-asset baseline S and its Sharpe ratio grows with breadth, so it has none of"
    " PR-2.3's forms: not mapped"
)
KMZ_ELIGIBILITY = (
    "market-index timing out of sample (PR-5.1: indexes bear on E5 and PES): market-wide, class 2 at h 21 and 42 and"
    " class 3 at h 10 and 63. Its headline shrunk models' out-of-sample R2 is positive (Table 1, nonlinear z = 10^3:"
    " 0.6%, 0.5% and 0.3% a month at T = 12, 60 and 120); the ridgeless and lightly shrunk fits' is negative. That R2 is"
    " against a zero forecast on a volatility-standardised target (not mapped), its information ratio has no PR-2.3 form"
    " as reported, and its economic claims state no transaction costs (S5 FAIL). The line had recorded 'its R2 effects"
    " are negative ... not as an E5 effect'"
)
KMZ_R2_TEXT = (
    "out-of-sample R2 of 0.6% a month (Table 1, Panel A: the 'Nonlinear' random-feature model, c = 1000, z = 10^3,"
    " training window T = 12; 0.5% and 0.3% at T = 60 and 120; the text gives '1% per month' for the same model),"
    " against a zero forecast on the volatility-standardised target"
)
KMZ_IR_TEXT = (
    "information ratio 0.31 a year (alpha t = 2.9) against the volatility-standardised market, from a time-series"
    " regression of the timing return on it; the strategy's own Sharpe ratio 0.47 (t = 4.5; the text says 0.46); both"
    " before transaction costs (Table 1, Panel A, T = 12)"
)


def _find(items: list[dict[str, Any]], ident: str) -> dict[str, Any]:
    hits = [x for x in items if x.get("id") == ident]
    if len(hits) != 1:
        raise SystemExit(f"expected one item {ident}, found {len(hits)}")
    return hits[0]


def _expect(actual: Any, expected: Any, what: str) -> None:
    if actual != expected:
        raise SystemExit(f"precondition failed for {what}: {actual!r} != {expected!r}")


def _add_claim(src: dict[str, Any], claim: dict[str, Any]) -> None:
    if any(c.get("id") == claim["id"] for c in src.get("claims", [])):
        raise SystemExit(f"claim {claim['id']} already present")
    src.setdefault("claims", []).append(claim)


def edit_fk2018(src: dict[str, Any]) -> list[dict[str, str]]:
    _expect(src["screen"]["S1"]["grade"], "PASS", "fk2018 S1")
    _expect(src["screen"]["S4"]["grade"], "UNCLEAR", "fk2018 S4")
    src["screen"]["S1"] = {"grade": "UNCLEAR", "reason": "walk-forward study periods put the evaluation after estimation, but the text does not say the hyperparameters were chosen without it: the dropout rate was set 'in initial experiments' on data it does not name, and how the LSTM topology was chosen is not stated (the excerpt cited before, scaling from the training set only, concerns look-ahead in standardisation, not the choice of hyperparameters)", "excerpt": FK_FN6, "page": 13}
    src["screen"]["S4"] = {"grade": "FAIL", "reason": "higher dropout values were tried and dropped without a count (footnote 6): the protocol's S4 FAIL; the four methods and five portfolio sizes are all reported", "excerpt": FK_FN6, "page": 13}
    eff = _find(src["effects"], "fk-net-2010-2015")
    _expect(eff["page"], 22, "fk-net-2010-2015 page")
    if "random forest loses its edge" not in eff["excerpt"]:
        raise SystemExit("fk-net-2010-2015: unexpected excerpt")
    eff["excerpt"] = FK_LSTM
    src["statistics_not_mapped"] = [{"statistic": "the k = 10 long-short portfolio's annualised Sharpe ratio (5.8 before costs, 1992-2015: fk-c1)", "reason": SHARPE_REFUSAL}]
    src["fetched_version"] += ECONSTOR
    return [
        {"finding": "L1F-2", "change": "S1 PASS -> UNCLEAR and S4 UNCLEAR -> FAIL (footnote 6, p13); screen PASS -> FAIL"},
        {"finding": "L1F-15", "change": "fk-net-2010-2015's excerpt is now the LSTM's sentence (p22); it was the random forest's"},
        {"finding": "L1F-17", "change": "the long-short Sharpe ratio's PR-2.3 refusal recorded (statistics_not_mapped)"},
        {"finding": "L1F-21", "change": "fetched_version: EconStor stamps each download; text_sha256 is the reproducible identity"},
    ]


def edit_kdh2017(src: dict[str, Any]) -> list[dict[str, str]]:
    _find(src["effects"], "kdh-ens-k10-net-2010")
    _add_claim(src, {"id": "kdh-c4", "rq": "RQ9", "text": "In 2010-2015 every model still earns a positive mean return before transaction costs ('some structure is detected'); only the after-cost profit is gone.", "excerpt": KDH_P21, "page": 21, "locator": "Section 5.3"})
    src["statistics_not_mapped"] = [{"statistic": "the k = 10 long-short portfolios' annualised Sharpe ratios (for example 0.51 after costs in 2001-2008: kdh-c2)", "reason": SHARPE_REFUSAL}]
    src["fetched_version"] += ECONSTOR
    return [
        {"finding": "L1F-3", "change": "claim kdh-c4 added (p21, Section 5.3): returns before costs still positive in 2010-2015"},
        {"finding": "L1F-17", "change": "kdh-ens-k10-net-2010's refusal now gives its PR-2.3 reason (the build); the long-short Sharpe ratios' refusal recorded"},
        {"finding": "L1F-21", "change": "fetched_version: EconStor stamps each download; text_sha256 is the reproducible identity"},
    ]


def edit_csv2023(src: dict[str, Any]) -> list[dict[str, str]]:
    eff = _find(src["effects"], "csv-rf-mse-1d")
    _expect(eff["data"], "high-frequency realized variance, 29 January 2001 to 31 December 2017", "csv-rf-mse-1d data")
    eff["data"] = "high-frequency realized variance, 29 January 2001 to 31 December 2017; information set M_ALL (Table 3): HAR's three lags plus nine firm and macro predictors, implied volatility and the VIX among them"
    eff["value_text"] = "random forest with the expanded information set M_ALL: 9.9% lower out-of-sample MSE than HAR (one day ahead, cross-sectional average); on HAR's own lags (M_HAR, Table 2) it is about equal to HAR (csv-c3)"
    _add_claim(src, {"id": "csv-c3", "rq": "RQ5", "text": "On HAR's own lags (the information set M_HAR, Table 2) the random forest is about equal to HAR and the other regression trees are worse; the 9.9% gain (csv-rf-mse-1d) needs the expanded set M_ALL.", "excerpt": CSV_P16, "page": 16, "locator": "Section 4.1, Table 2"})
    return [{"finding": "L1F-4", "change": "csv-rf-mse-1d names its information set M_ALL; claim csv-c3 added (p16, Section 4.1)"}]


def edit_stockgpt2024(src: dict[str, Any]) -> list[dict[str, str]]:
    _expect(src["screen"]["S3"]["grade"], "UNCLEAR", "stockgpt2024 S3")
    src["screen"]["S3"] = {"grade": "PASS", "reason": "all CRSP common stocks (share codes 10 and 11) on NYSE, AMEX and NASDAQ, each in the sample while it trades: the protocol's first S3 PASS branch (a universe fixed ex ante from information available at each date), graded as gkx2020's same CRSP universe is; neither text mentions delisting returns, the reason the line had graded it UNCLEAR", "excerpt": SGPT_P9, "page": 9}
    for ident, text in (
        ("stockgpt-fm-d", "average daily cross-sectional adjusted R2 of 1.2% (the mean of per-day adjusted R2, in effect of IC^2: the adjustment is immaterial at 3,000 to 4,000 stocks a day), described as an 11% correlation"),
        ("stockgpt-fm-20d", "average monthly cross-sectional adjusted R2 of 0.55% (the mean of per-date adjusted R2, as in the daily test), described as a 7.4% correlation"),
    ):
        eff = _find(src["effects"], ident)
        _expect(eff["kinds"], ["own-ticker"], f"{ident} kinds")
        eff["kinds"] = ["own-ticker", "cross-sectional"]
        eff["kind_reason"] = "inputs are each stock's own past daily returns (own-ticker); the statistic averages per-date cross-sectional regressions that rank stocks against one another (cross-sectional), as fk2018's kinds are given"
        eff["value_text"] = text
    return [
        {"finding": "L1F-5, L1C-6", "change": "S3 UNCLEAR -> PASS, graded as gkx2020's same CRSP universe (p9); screen FAIL -> PASS (S4 its one UNCLEAR)"},
        {"finding": "L1F-18", "change": "stockgpt-fm-d and stockgpt-fm-20d gain the cross-sectional kind; 'adjusted R2' in value_text"},
    ]


def edit_gns2022(src: dict[str, Any]) -> list[dict[str, str]]:
    screen = src["screen"]
    _expect([screen[g]["grade"] for g in ("S1", "S3", "S4", "S5")], ["PASS", "PASS", "UNCLEAR", "FAIL"], "gns2022 S1, S3, S4, S5")
    screen["S1"] = {"grade": "UNCLEAR", "reason": "rolling study periods put the evaluation after estimation, but the hyperparameters were tuned on data the text does not name, by 'the highest accuracy', its reported metric (footnote 4)", "excerpt": GNS_FN4, "page": 6}
    screen["S3"] = {"grade": "UNCLEAR", "reason": "the stocks are the S&P 500 constituents of the last training day 'having complete historical data available at the end of each study period', which may drop stocks delisted inside the trading period; the grade given before cited the benchmark papers' design, not this rule", "excerpt": GNS_P3, "page": 3}
    screen["S4"] = {"grade": "FAIL", "reason": "several numbers of cells and several LSTM architectures were tested, uncounted (footnote 5): the protocol's S4 FAIL", "excerpt": GNS_FN5, "page": 6}
    screen["S5"] = {"grade": "PASS", "reason": "the economic results are reported after 0.05% slippage per half-turn (Table 3, 'after transaction cost'); the 0.64% headline is the before-cost figure, reported beside them (gns-c2)", "excerpt": GNS_COST, "page": 6}
    _add_claim(src, {"id": "gns-c2", "rq": "RQ4", "text": "The multi-feature setting earns 0.64% a day (LSTM) and 0.54% (random forest) before transaction costs, S&P 500 constituents 1993-2018.", "excerpt": GNS_P1, "page": 1, "locator": "Abstract"})
    return [
        {"finding": "L1F-7", "change": "S1 PASS -> UNCLEAR (fn 4), S3 PASS -> UNCLEAR (p3), S4 UNCLEAR -> FAIL (fn 5), S5 FAIL -> PASS (p6, Table 3); screen still FAIL, on S4 and S1"},
        {"finding": "L1F-14", "change": "claim gns-c2 added (p1, Abstract): the 0.64% sentence, which gns-c1 does not hold"},
    ]


def edit_kmz2024(src: dict[str, Any]) -> list[dict[str, str]]:
    _expect(src["eligibility"]["bears_on_e5"], False, "kmz2024 bears_on_e5")
    if src.get("effects") or src.get("screen"):
        raise SystemExit("kmz2024 already has effects or a screen")
    src["eligibility"] = {"bears_on_e5": True, "reason": KMZ_ELIGIBILITY}
    common = {
        "rq": "RQ4", "horizon_sessions": 21, "horizon_label": "one month", "kinds": ["market-wide"],
        "kind_reason": "predictors of the market's return (Goyal and Welch's predictors through random features)",
        "universe_type": "us_index", "universe": "the US market (CRSP), its monthly return standardised by its rolling 12-month volatility",
        "period": [1926, 2020], "data": "CRSP market return and Goyal and Welch's predictors, 1926-2020; out of sample after each rolling training window",
        "excerpt": KMZ_P50, "page": 50, "table_cells": KMZ_TABLE, "table_page": 49, "locator": "Table 1, Panel A",
    }
    src["effects"] = [
        dict(
            common, id="kmz-nl-r2-m", metric="oos_r2_vs_zero", value=0.006, value_text=KMZ_R2_TEXT, uncertainty={"type": "none reported for the R2"}, headline=True,
            headline_reason="the paper's 'Nonlinear' high-complexity model in its comparison table, at its main training window (T = 12)",
            n_specs="a grid of complexity c and shrinkage z, all reported (Figures 7 to 9), at three training windows",
        ),
        dict(
            common, id="kmz-nl-ir-m", metric="information_ratio_vs_market", value=0.31, value_text=KMZ_IR_TEXT, uncertainty={"type": "alpha t statistic", "t": 2.9}, headline=False,
            headline_reason="the economic statistic of the same specification as kmz-nl-r2-m", n_specs="as kmz-nl-r2-m",
        ),
    ]
    graded_by_s5 = {"grade": "NOT GRADED", "reason": "not graded: S5's FAIL decides the screen (result review L1F-10)"}
    src["screen"] = {"S1": dict(graded_by_s5), "S2": dict(graded_by_s5), "S3": dict(graded_by_s5), "S4": dict(graded_by_s5), "S5": {"grade": "FAIL", "reason": "the economic claims (the timing strategy's Sharpe ratio and its information ratio against the market) are made before transaction costs only: 'cost' occurs in the fetched text only as statistical cost; the R2 is a statistical claim, to which S5 does not apply"}}
    return [{"finding": "L1F-10", "change": "eligibility corrected (bears_on_e5 true; the headline R2 is positive); effects kmz-nl-r2-m (R2 against zero: not mapped) and kmz-nl-ir-m (information ratio: no PR-2.3 form as reported; the reading DeltaS^2 = IR^2 is for the orchestrator) recorded; screened: S5 FAIL"}]


def edit_hmrt2022(src: dict[str, Any]) -> list[dict[str, str]]:
    c1 = _find(src["claims"], "hmrt-c1")
    if not c1["text"].startswith("Min-norm least squares: below the interpolation boundary"):
        raise SystemExit("hmrt-c1: unexpected text")
    c1["text"] = "Min-norm least squares: the risk diverges as the ratio of features to rows approaches 1 (the interpolation boundary). In the study's fold 0 the capped RFF readout (P = T) sits at it; the linear readout's 242 columns against 189 rows at d 16 (ratio 1.28) lie above it, where the risk has both bias and variance (hmrt-c2)."
    _add_claim(src, {"id": "hmrt-c2", "rq": "RQ7", "text": "Above the interpolation boundary (gamma > 1, more features than rows) the risk has both bias and variance.", "excerpt": HMRT_P4, "page": 4, "locator": "Section 2 (main results)"})
    return [{"finding": "L1F-11", "change": "claim hmrt-c2 added (p4, Section 2); hmrt-c1's text no longer places the linear readout (242 columns, 189 rows) below the boundary"}]


def edit_corsi2009(src: dict[str, Any]) -> list[dict[str, str]]:
    c3 = _find(src["claims"], "corsi-c3")
    _expect(c3["text"], "Out of sample (moving-window re-estimation) HAR(3) beats short-memory models at 1 day, 1 week and 2 weeks.", "corsi-c3 text")
    c3["text"] = "Out of sample (moving-window re-estimation) HAR(3) beats short-memory models at 1 day, 1 week and 2 weeks, and compares similarly to an ARFIMA, on USD/CHF, S&P 500 futures and T-Bond futures realized volatility (no single stock), scored by RMSE, MAE and the Mincer-Zarnowitz R2 (Table 5)."
    return [{"finding": "L1F-16", "change": "corsi-c3's text carries its setting: the three series and the three metrics"}]


def edit_ct2008(src: dict[str, Any]) -> list[dict[str, str]]:
    c1 = _find(src["claims"], "ct-c1")
    _expect(c1["page"], 2, "ct-c1 page")
    _expect(c1["excerpt"], "sensible restrictions are imposed on the signs of coefficients and return forecasts. The out-of-sample", "ct-c1 excerpt")
    c1["excerpt"] = CT_P2
    return [{"finding": "L1F-22", "change": "ct-c1's excerpt is the whole 49-word abstract passage (p2) that holds its claim"}]


def edit_wg2008(src: dict[str, Any]) -> list[dict[str, str]]:
    _expect(src["eligibility"]["bears_on_e5"], False, "wg2008 bears_on_e5")
    src["eligibility"] = {"bears_on_e5": True, "reason": "market-wide (index) predictability out of sample (PR-5.1: indexes bear on E5 and PES). Its per-predictor monthly effects (the working paper's Table 1 gives each predictor's and the prevailing mean's out-of-sample RMSE, hence the out-of-sample R2 against the historical mean) are not extracted yet and it is NOT SCREENED: both are part 2's. The line had recorded bears_on_e5 false: 'no per-predictor effect extracted (budget)'"}
    return [{"finding": "L1C-2", "change": "eligibility: bears_on_e5 true (PR-5.1 admits index effects); extraction and screen left to part 2"}]


# Catalogue file stem (cat/ and, where present, draft/) -> the edit.
EDITS: dict[str, Callable[[dict[str, Any]], list[dict[str, str]]]] = {
    "fk2018": edit_fk2018,
    "kdh2017": edit_kdh2017,
    "vol_csv2023": edit_csv2023,
    "stockgpt2024": edit_stockgpt2024,
    "rq4_gns2022": edit_gns2022,
    "kmz2024": edit_kmz2024,
    "rq7_hmrt": edit_hmrt2022,
    "vol_corsi2009": edit_corsi2009,
    "ct2008": edit_ct2008,
    "rq4_wg2008": edit_wg2008,
}


def main() -> int:
    prereg = C.check_prereg()
    report = {"prereg": prereg, "utc": C.utc_now(), "edited": {}, "skipped": []}
    for stem, edit in EDITS.items():
        targets = [C.L1_TMP / "cat" / f"{stem}.json"]
        draft = C.L1_TMP / "draft" / f"{stem}.json"
        if draft.exists():
            targets.append(draft)
        for path in targets:
            src = json.loads(path.read_text(encoding="utf-8"))
            if "result_review" in src:
                report["skipped"].append(C.rel(path))
                continue
            src["result_review"] = edit(src)
            path.write_text(json.dumps(src, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            report["edited"][C.rel(path)] = [r["finding"] for r in src["result_review"]]
    print(json.dumps(report, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
