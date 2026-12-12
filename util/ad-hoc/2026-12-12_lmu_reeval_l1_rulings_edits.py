#!/usr/bin/env python3
"""
Line L1's catalog re-edited to the Overtoad's rulings of 2026-12-11T22:32:51Z (R1 to R4), under pre-registration v1.4,
every change labeled post hoc (PR-0.5: the rulings were made after counts had been read).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-12
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1: pre-registration v1.4, PR-2.2, PR-2.3 and
        PR-5.2 as the rulings of 2026-12-11T22:32:51Z word them; session 8's lane E8)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py; util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py (its
         page finder is reused); util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py;
         util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_edits.py (part 5's result review, its model, run before it);
         util/ad-hoc/2026-12-12_lmu_reeval_l1_rulings_scenarios.py; tmp/reeval/briefs/L1_REEDIT_S8.md;
         reports/2026-12-03_lmu-skill-reevaluation/validation/prereg-v1_4-rulings/RULINGS_NEEDED.txt (the candidate texts
         ruled on); reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md (the rulings' rows);
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md

Run with ``python -I -B`` (it reads the fetched extractions, which are untrusted data), before the build. Do not re-run
util/ad-hoc/2026-12-11_lmu_reeval_l1_review5_edits.py once this script has run: that script reads the current file of any
stem it holds no backup of as part 5 delivered it, so it re-codes this script's own-ticker additions on part-5 index
effects (it did once, at 2026-12-12T02:46Z: four of its backups were then made from this script's output and were moved
aside to tmp/reeval/l1/editor_s8/backup/contaminated_review5_backups/); it also re-records in its report the
pre-registration it runs under. A rebuild that needs it runs this script with ``--undo`` first (every file this script
changed back to its backup), then review5_edits.py, then this script, then the build. Idempotent: every catalog file it changes
(tmp/reeval/l1/cat/, and the draft copy under tmp/reeval/l1/draft/ where one exists, which the verify script's
``fillpages`` copies back into cat/) is backed up once to tmp/reeval/l1/editor_s8/backup/cat/ (and draft/) as part 5's
result review left it; every run starts from that backup and keeps its first run's UTC, so a second run writes the same
bytes. Before it changes a field it checks the value the review left there, and every excerpt it adds is located on its
page in the source's own extraction (the run stops otherwise). It makes no network request.

Scope (the orchestrator's decision, stated in every output): v1.4's texts bind the whole catalog and the arc codes like
entries alike, so each ruling is applied to every entry in every part it reaches, not only to part 5's. Changes inside
part 5's result review's edits are labeled by the ruling alone; every other change is labeled "applied to like
entries". The change groups (``GROUPS``):
- R1-part5: ruling R1 (candidate B) undoes the review's C5-1 with F5-14: each of the 56 part-5 effects C5-1 re-coded
  takes own-ticker and market-wide (28 were own-ticker only as part 5 delivered them; two are sets mixing stocks with
  indexes, which C5-1 had already given both).
- R1-like: an effect in any part whose target is an index's, a fund's or a portfolio's return and whose predictors
  include that instrument's own past (its own lagged returns or prices, its own series fed to a time-series model, or
  technical signals computed from its own prices or volume; for a median, when any specification it is taken over
  includes it, as part 5 coded bt17-med7 and bw24-market-med8) gains whichever of own-ticker and market-wide it lacks
  (82 coded market-wide only gain own-ticker; five coded cross-sectional only, Feng et al.'s three rank ICs among them,
  gain both); an effect outside part 5 already coded own-ticker on such a target gains market-wide (seven, in part 4). Not its own past: a valuation ratio, sentiment or news, an option-implied quantity, tail risk, short
  interest, a macroeconomic series or factor, another asset's return, its constituents' series, and a realized variance
  or volatility used as a risk predictor among aggregate predictors. Decided from the catalog's kind_reason where it
  names the inputs, else from the source (lane E8-A, tmp/reeval/l1/editor_s8/lanes/A/decisions.json, and the editor).
- R2-part5: ruling R2 (candidate B) undoes the review's F5-5: Babiak et al.'s u1 and Almeida et al.'s u1 and u2 S2 back
  to part 5's PASS.
- R2-like: an S2 grade in any part whose UNCLEAR or FAIL rests only on the membership of the cross-section a predictor
  is computed from goes to PASS; a grade whose recorded ground R2 removes keeps a grade only on another ground the source
  shows (lane E8-B, tmp/reeval/l1/editor_s8/lanes/B/decisions.json), its reason rewritten.
- R3-like: ruling R3 (candidate A, as the review edited part 5: C5-6 stands) applied to every other mapped
  ``hit_rate_with_p0`` effect: where the source shows neither the training data's mean sign nor its majority class, and
  did not demean the target, the hit rate is not mapped; each one left mapped records the check (lane E8-B).
- R4-part5: ruling R4 (candidate B, a new coding: the review's F5-2 kept class 0): Kwiatkowski and Chudziak's
  kc-median8-rankic-1d and pgc-sp-ic-1d, with part 5's other like effects (P5-J, P5-K and P5-S), become other_stocks.
- R4-like: every other ``us_large_cap_stocks`` effect keeps class 0 only for a large-capitalization index's full
  membership over time or the broad universe's large-capitalization segment; a chosen subset of them becomes
  other_stocks, by the catalog's recorded universe and, where unclear, the source (lane E8-B; Fons et al., Wolff and
  Echterling and Martin and Wagner verified with excerpts). Each kept entry records the check.
Each edited entry gains a ``rulings_s8_edits`` list ({ruling, group, utc, by, change, post_hoc, rule}); the review's own
record fields (``kinds_before_review5`` and the like) are kept and this script adds its own (``kinds_before_rulings_s8``,
``kind_reason_before_rulings_s8``, ``S2_before_rulings_s8``, ``universe_type_before_rulings_s8``,
``metric_before_rulings_s8``). It writes tmp/reeval/l1/editor_s8/rulings_edits_report.json. It computes no PES value
and no E5 verdict, and compares nothing with any SESOI.
"""

from __future__ import annotations

import importlib.util
import json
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
BY = "L1-S8-editor (lane E8)"
CAT = C.L1_TMP / "cat"
DRAFT = C.L1_TMP / "draft"
EDITOR = C.L1_TMP / "editor_s8"
BACKUP = EDITOR / "backup"
FIRST_UTC = EDITOR / "rulings_s8_first_utc.txt"
REPORT = EDITOR / "rulings_edits_report.json"
REVIEW5_BACKUP = C.L1_TMP / "editor_p5" / "backup" / "cat"
REVIEW5_REPORT = C.L1_TMP / "editor_p5" / "review5_edits_report.json"
PROTOCOL = C.OUT / "protocol_part5.md"
PROTOCOL_SHA256 = "b99631053ea4144beadbc53ff33a31a2380e048f4be4beb8f49701e25445233f"
RULINGS_FILE = C.REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "validation" / "prereg-v1_4-rulings" / "RULINGS_NEEDED.txt"
RULINGS_SHA256 = "ddd307fd"
RULE_POST_HOC = "post hoc (PR-0.5): the rulings of 2026-12-11T22:32:51Z were made after the counts had been read; applied by session 8's catalog re-edit"
WHEN = "2026-12-11T22:32:51Z"
INDEX_UNIVERSES = ("us_index", "index", "portfolio")
GROUPS = ("R1-part5", "R1-like", "R2-part5", "R2-like", "R3-like", "R4-part5", "R4-like")
LIKE = "applied to like entries"
SCOPE = ("v1.4's texts bind the whole catalog and the arc codes like entries alike, so each ruling of 2026-12-11T22:32:51Z is applied "
         "to every entry in every part it reaches, not only to part 5's (the orchestrator's decision, session 8)")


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


def _evidence(entry: dict[str, Any], excerpt: str | None) -> dict[str, Any]:
    """An excerpt located on its page, or nothing."""
    return {"excerpt": excerpt, "page": _locate(entry["raw_key"], excerpt)} if excerpt else {}


def _change(ruling: str, group: str, items: list[str], text: str) -> dict[str, Any]:
    """One change: its ruling, group, the effects or units it touches and what it does."""
    return {"ruling": ruling, "group": group, "items": items, "change": text}


# ---------------------------------------------------------------------------------------------------------------------
# R1: a ticker's own past is own-ticker whatever the instrument, and an index's own past market-wide as well.
R1_TEXT = (f"ruling R1 of {WHEN} (v1.4 PR-2.2): a ticker's own past predicting its return is own-ticker whatever the instrument (a stock, an "
           "index, a fund), and an index's own past is market-wide as well")


def r1_part5_reason(delivered_reason: str, mixed: bool, delivered_both: bool) -> str:
    if mixed:
        return (delivered_reason + f"; {R1_TEXT}: the evaluated set mixes individual stocks with indexes, whose own past enters both kinds, "
                "the coding the part-5 result review's C5-1 gave it (its reason, which cited protocol.md's kinds, is recorded in "
                "kind_reason_before_rulings_s8; post hoc: PR-0.5)")
    coded = "own-ticker and market-wide, as part 5 coded it" if delivered_both else "own-ticker, as part 5 coded it, and market-wide as well"
    return (delivered_reason + f"; {R1_TEXT}: so the specification enters {coded} (the part-5 result review's C5-1 re-coding, recorded in "
            "kinds_before_rulings_s8 and kind_reason_before_rulings_s8, is undone; post hoc: PR-0.5)")


def r1_c51_effects() -> dict[str, list[str]]:
    """The effects C5-1 re-coded, by file stem (the review's report)."""
    with open(REVIEW5_REPORT, encoding="utf-8") as handle:
        report = json.load(handle)
    out: dict[str, list[str]] = {}
    for change in report["changes"]:
        if change["finding"] == "C5-1":
            out.setdefault(change["file_stem"], []).append(change["change"].split(":")[0])
    return out


def edit_r1_part5(entry: dict[str, Any], delivered: dict[str, Any], eids: list[str]) -> list[dict[str, Any]]:
    out = []
    for eid in eids:
        e, d = _effect(entry, eid), _effect(delivered, eid)
        before = e.get("kinds_before_review5")
        _expect(before, d["kinds"], f"{eid}: kinds_before_review5 against part 5's delivered kinds")
        mixed = "own-ticker" in e["kinds"]
        new = list(before) + ([] if "market-wide" in before else ["market-wide"])
        if "own-ticker" not in new:
            raise SystemExit(f"{eid}: part 5 did not code own-ticker")
        e["kinds_before_rulings_s8"] = list(e["kinds"])
        e["kind_reason_before_rulings_s8"] = e.get("kind_reason")
        e["kinds"] = new
        e["kind_reason"] = r1_part5_reason(d.get("kind_reason") or "", mixed, "market-wide" in before)
        out.append(_change("R1", "R1-part5", [eid], f"{eid}: kinds {e['kinds_before_rulings_s8']} -> {new} (C5-1 undone" + ("; a set mixing stocks with indexes: kinds unchanged)" if mixed else ")")))
    return out


# R1-like: (effect id, the predictors that are the instrument's own past, an excerpt from the source where it was read).
R1_LIKE: dict[str, list[tuple[str, str, str | None]]] = {
    "p3s1_chang2026weekly": [("chang-histgb-r2test-w", "the index's own lagged returns, moving averages, volatility and volume measures, as the catalog's kind_reason records", None)],
    "p3s1_chen2026lookahead": [("chen-chrtiny-r2hm-1m", "the market's own monthly return history fed to a foundation model, as the catalog's kind_reason records", None), ("chen-med5-r2hm-1m", "the market's own monthly return history, as the catalog's kind_reason records", None), ("chen-chrtiny-r2hm-3m", "the market's own monthly return history fed to a foundation model, as the catalog's kind_reason records", None)],
    "p3s1_fang2026csihf": [("fang-xgb-ic-1d", "the index's own past with market-state inputs, as the catalog's kind_reason records (own-ticker removed at part 3's integration)", None)],
    "p3s1_liu2026trends": [("liu-r2zero-1d", "the index's own past closes, as the catalog's kind_reason records", None), ("liu-r2zero-5d", "the index's own past closes, as the catalog's kind_reason records", None), ("liu-r2zero-21d", "the index's own past closes, as the catalog's kind_reason records", None)],
    "p3s1_manahov2026tcn": [("man-tcnlstm-r2hm-m", "the index's own past with market-state inputs, as the catalog's kind_reason records (own-ticker removed at part 3's integration)", None)],
    "p3s1_qin2026csi300": [("qin-lstm-r2ar-1d", "the index's own past with market-state inputs, as the catalog's kind_reason records (own-ticker removed at part 3's integration)", None)],
    "p3s1_sitaula2026sp500": [("sit-all-rmse-1d", "the index's own lagged close and technical indicators beside macroeconomic series, as the catalog's kind_reason records", None)],
    "p3s1_wang2026sector": [("wang-lasso-r2zero-1d", "each sector fund's own past with market-state inputs, as the catalog's kind_reason records (own-ticker removed at part 3's integration)", None), ("wang-lasso-r2zero-22d", "each sector fund's own past with market-state inputs, as the catalog's kind_reason records (own-ticker removed at part 3's integration)", None)],
    "p3s1_zhou2023dnn": [("zhou-dnn42-r2hm-m", "DNN+42 takes the 14 Goyal-Welch variables, the 14 Neely et al. technical indicators (moving-average, momentum and volume rules, page 6, on the index's own price and volume) and 14 additional variables, so the S&P 500's own price history is among its inputs (lane E8-A, from the source)", "These are consisted of three groups: 14 macroeconomic variables from Welch and Goyal (2008), 14 technical variables from Neely et al. (2014), and 14 additional variables from existing finance literatures")],
    "p3s2_upadhyay2026": [("upa-median2-ic-d", "the index future's own past bars, as the catalog's kind_reason records", None), ("upa-h9-holdout-ic-d", "the index future's own past bars, as the catalog's kind_reason records", None)],
    "p3u_oaw3003243649": [("lee-dnn-tech-dropout-m", "the index's own technical signals, as the catalog's kind_reason records", None)],
    "p4f_oaw2919933185": [("chalvatzis-index-ret-1d", "each index's own past prices, as the catalog's kind_reason records", None)],
    "p4f_oaw4210596068": [("michankow-spx-ir-1d", "the S&P 500 index's own past returns, as the catalog's kind_reason records", None)],
    "p4f_oaw4324102100": [("matuozzo-cnn-index-pnl-1d", "each index's own lags beside market-level predictors, as the catalog's kind_reason records", None)],
    "p4f_oaw4362735289": [("zhang-airo-mse-1d", "the index's own return series, as the catalog's kind_reason records", None)],
    "p4f_oaw4387158543": [("michankow2023-spx-ir-1d", "the S&P 500 index's own past returns, as the catalog's kind_reason records", None)],
    "p4f_oaw4399121977": [("neufeld-index-sharpe-9d", "the two indexes' own past prices, as the catalog's kind_reason records", None)],
    "p4f_oaw4415174377": [("berger-rnn50-rmse-1d", "the index's own lagged returns, as the catalog's kind_reason records", None)],
    "p4f_oaw4415299013": [("rajpal-index-da-1d", "each index's own past percentage changes, as the catalog's kind_reason records", None)],
    "p4f_oaw7117766478": [("capponi-atoms-r2zero-21d", "each industry portfolio's own lagged returns beside aggregate covariates, as the catalog's kind_reason records", None)],
    "p4f_oaw7163700999": [("bajgai-all-auc-1d", "the index's own technical indicators beside news sentiment, as the catalog's kind_reason records", None)],
    "p4f_oaw7223374977": [("feng-ta-rankic-5d", "The rating counted is the Technical Analyst's, whose steps read each symbol's own price against its moving averages, momentum (RSI, MACD), volatility (Bollinger, ATR) and volume from its own OHLCV; the rated universe mixes 80 stocks with 21 ETFs (lane E8-A, from the source)", "trend (price versus moving averages) → momentum (RSI, MACD) → volatility (Bollinger position, ATR) → volume (confirming or diverging)"), ("feng-ta-rankic-10d", "As feng-ta-rankic-5d: the Technical Analyst's rating is built from each symbol's own price, moving averages, RSI, MACD, Bollinger position, ATR and volume; 80 stocks and 21 ETFs (lane E8-A, from the source)", "trend (price versus moving averages) → momentum (RSI, MACD) → volatility (Bollinger position, ATR) → volume (confirming or diverging)"), ("feng-ta-rankic-20d", "As feng-ta-rankic-5d: the Technical Analyst's rating is built from each symbol's own price, moving averages, RSI, MACD, Bollinger position, ATR and volume; 80 stocks and 21 ETFs (lane E8-A, from the source)", "trend (price versus moving averages) → momentum (RSI, MACD) → volatility (Bollinger position, ATR) → volume (confirming or diverging)")],
    "p4f_oaw7237023653": [("gupta2026-index-acc-5d", "the indexes' own forecasting, technical, fundamental and risk signals, as the catalog's kind_reason records", None)],
    "p4k_cheong2021": [("chq-cq-backtest", "the index's own series beside other markets' series, as the catalog's kind_reason records", None)],
    "p4k_liao2026ssm": [("lks-agssm-mape-d", "each index's own history beside market variables, as the catalog's kind_reason records", None)],
    "p4k_mikeleviciu2026": [("mkv-rf-vs-bh", "each ETF's own technical indicators, as the catalog's kind_reason records", None)],
    "p4k_nyberg2011": [("nyb-ecm-cr", "All four error-correction probit specifications (model 8) include I_t-1, the lagged sign of the S&P 500's own excess return (with the lagged index pi_t-1), beside the financial predictors and the recession forecast: 4 of 4 (lane E8-A, from the source)", "Because of the assumption |α1 | < 1, the coefficient for the lagged return indicator It−1 , 1 − α1 , is always positive.")],
    "p4k_oaw3004096023": [("mcm-median25-rec-q", "one of the 25 single-predictor forecasts the median is taken over is a short lagged moving average of the stock index's own return; lane E8, from the source", "the size premium, the value premium, the momentum premium, the book/market ratio, stock return variance, equity allocation, equity issuance and a short stock return lagged moving average.")],
    "p4k_oaw3122106326": [("afv-stepwise-mz-m", "Every rolling stepwise forecast (Equations 3 and 4, all 8 window lengths) carries the control vector C_t = [SMB, HML, r_t, MSCI EeG, TS, CPI, vola], where r_t is the lagged DAX excess return: 8 of 8 (lane E8-A, from the source)", "To control for possible autocorrelation in DAX log returns, we take a lagged DAX excess return, rt ."), ("afv-cluster7-mz-m", "The cluster forecasts are computed 'as defined in Equations (3) and (4)', whose regressors include C_t with the lagged DAX excess return r_t, word clusters replacing the stepwise word selection (all 9 cluster counts). The cluster section does not restate the controls, so this YES rests on that reference (lane E8-A, from the source)", "We first compute the predicted future DAX excess returns as defined in Equations (3) and (4). However, instead of the stepwise approach, we now instead use wordcount clusters as explanatory variables.")],
    "p4k_oaw4394785806": [("mss-sp500-none-m", "the index's own lags beside aggregate macro-financial predictors, as the catalog's kind_reason records", None)],
    "p4k_papaioannou2017": [("pap-conv-sr-d", "The 42 forecaster signals (the sign of each rebased price against its EMA) include ES1's own, so the 3 settings with all 42 forecasters (one per EMA lag) contain the future's own trend signal; whether the best-Sharpe subsets of 10, 20 and 30 keep it is not shown: at least 3 of 12 (lane E8-A, from the source)", "1. Calculate W from each asset in the dataset including the ES1 Index.")],
    "p4s_oaw7222970008": [("lin-ctcaf-nifty-d", "the index's own price history beside index-centered headlines, as the catalog's kind_reason records", None)],
    "p4w_bs2012": [("bs-fdr-oos-sharpe", "trading rules on the index's own past prices, as the catalog's kind_reason records", None)],
    "p4w_ll2019rf": [("ll-rf-acc4-1d", "the index's own technical indicators beside market-wide series, as the catalog's kind_reason records", None)],
    "p4x_oaw7214944784": [("bak-spx-da-1d", "the index's own past prices beside aggregate news sentiment, as the catalog's kind_reason records", None)],
    "p4x_oaw7215082022": [("agg-spy-hitp0-1d", "the S&P 500 fund's own price and technical features, as the catalog's kind_reason records", None)],
    "p4x_oaw7222072057": [("jb-janbar-hitp0-231d", "the market's own January return, as the catalog's kind_reason records", None)],
    "p4x_oaw7224317465": [("zw-csi300-hitp0-1d", "the index's own past returns, as the catalog's kind_reason records", None)],
    "p5j_oaw2163952404": [("soderlind-r2hm-6m", "Of the 9 forecasts the median covers (dividend yield, returns, t-bill, historical mean, recession, inflation, all above, zero, survey), 'Returns' (the index's past return) and 'All above' include its own past return: 2 of 9; the historical-mean regressor (its mean return since 1926) is also built from its own returns (3 of 9 if counted) (lane E8-A, from the source)", "The other variables (returns, t-bill rate, the historical mean return calculated on a sample from 1926 to the month before the return, an indicator of NBER recessions and the inflation rate) are all worse.")],
    "p5j_oaw2193665509": [("bm16-pc-med3-r2hm-21d", "PCTech (components of the 14 technical indicators) and PCAll (economic and technical together) include the index's own price and volume signals; PCEcon does not: 2 of 3 (lane E8-A, from the source)", "Panel B shows results using principal component extracted from the full set of macroeconomic variables (PCEcon) and technical indicators (PCTech); and Panel C indicates predictive performance by taking economic and technical indicators simultaneously into account (PCAll).")],
    "p5j_oaw2310081078": [("gupta-larsso-r2hm-21d", "The Bayesian (Lasso: LARS) regression uses all 23 variables together in equation 1, whose panel includes the lagged equity premium (the All-share index's own lagged excess return) as a control, beside sub-sector and foreign index returns and macro series (lane E8-A, from the source)", "implying that all the predictors, including the lagged excess returns, in the panel are given nonzero coefficients.")],
    "p5j_oaw3122613348": [("hn22-med31-r2hm-5d", "the Markov-switching models the 31 combinations average take the index's own lagged returns R as a predictor (A-R) or as the transition predictor (A-R- and B-R- models); lane E8, from the source", "For example, A-R-SPC3 is estimated with lagged returns as transition predictor")],
    "p5j_oaw3154062084": [("yin21-med18-r2hm-21d", "Of the 18 forecasts, MA, MOM and MAMOM combine forecasts from Neely et al.'s moving-average and momentum indicators on the S&P 500's own price: 3 of 18; the others use the 14 Goyal-Welch predictors (svar excluded by rule) (lane E8-A, from the source)", "MA, the combined forecasts from the moving average technical indicator according to configurations considered in Neely et al. (2014); MOM, the combined forecasts from the momentum technical indicator according to configurations considered in Neely et al. (2014)")],
    "p5j_oaw4308305283": [("ua22-pc-med3-r2hm-21d", "PC-TECH (components of the 14 technical indicators) and PC-ALL (all 28 predictors) include the index's own price and volume signals; PC-ECON does not: 2 of 3 (lane E8-A, from the source)", "the vector containing the first K principal components estimated from all of the 14 technical indicators;")],
    "p5j_oaw4399457765": [("hollstein-comb-dev-r2hm-21d", "COMB averages the 11 single-predictor forecasts, 3 of them technical indicators on each country's own total return index (MA1,12, MA3,12, MOM6); RVOL is excluded by rule: 3 of 11 components (lane E8-A, from the source)", "we include the following technical indicators: a dummy that is one when the current (USD) total return index value exceeds its twelve-month moving average (M A1,12 )")],
    "p5j_oaw4402082994": [("zografopoulos-lassonet-ind-21d", "For each industry portfolio the 88 covariates include its own up-to-12-month lagged excess returns, beside the other nine industries' 1-month lagged returns, financial ratios and macro and volatility series; the kind_reason names only the other industries' lags (lane E8-A, from the source)", "Thus, for each U.S. industry portfolio, we also include up to 12-month excess lagged returns and the 1-month value-weighted lagged returns of all other nine industries as extra covariates.")],
    "p5j_oaw4406342316": [("daf25-med30-r2hm-21d", "The six EW-TSR combinations (same and different intercepts, k = 1 to 3) use an agreement indicator of the 14 S&P 500 price and volume technical indicators as their state variable, and PCA TECH and PCA ALL use components of those indicators: at least 8 of 30 (the GB and RF inputs are not stated) (lane E8-A, from the source)", "Panels B and C report the results on TSR models with the agreement technical indicators A p,t as observable.")],
    "p5j_oaw4411841342": [("yk25-kospi-unmapped-21d", "The 51 regressors include one- to three-month lagged KOSPI returns (an ARDL design), and the stepwise model keeps the second and third lags (lane E8-A, from the source)", "Based on this evidence, we include one to three-month lagged KOSPI returns as predictive variables in our analysis.")],
    "p5j_oaw7144361936": [("lc26-med32-r2hm-21d", "The 14 technical models (MA, MOM and VOL rules with P_t the KOSPI level and volume) and PC-TECH and PC-ALL in both windows include the index's own price and volume signals: 18 of 32; the 12 macro models (SV excluded by rule) and the 2 PC-ECON do not (lane E8-A, from the source)", "with Pt representing the level of a stock market index. We denote the MA indicator as MA(s, l ), where s stands for short-term (s = 1, 2, 3) and l stands for long-term (l = 5, 6).")],
    "p5j_oaw7162025944": [("xiong26-alloc-unmapped-1d", "The score's growth-crowding penalty is g126, the z-scored 126-trading-day trailing return of G minus D, the very spread the policy allocates, beside rate relief, SPY drawdown and VIX terms (lane E8-A, from the source)", "The full dynamic smooth-score policy requires the 126-trading-day G − D trailing return, so the aligned trading window for main comparisons begins on June 28, 2017.")],
    "p5j_oaw7221467319": [("zhao26-med8-r2hm-21d", "The 11 factors of all 8 specifications (OLS and Lasso, one-shot and three rolling windows) include 1M and 12M momentum, each sector index's own past 1- and 12-month return: 8 of 8 (lane E8-A, from the source)", "Industry index return over the past 1 month Cumulative industry index return over the past 12 months")],
    "p5k_oaw2950843237": [("ze-dnn-acc-1d", "The 60 features include SPY's own return for the current day and the three previous days, their relative differences, exponential moving averages of the SPY return and SPY volume, beside rates, spreads, currencies, foreign indices and eight large stocks (lane E8-A, from the source)", "including the SPY return for the current day and the three previous days, the relative difference in percentage of the SPY return, the exponential moving averages of the SPY return")],
    "p5k_oaw2977140623": [("lcl-c1d-mape-1d", "Inputs are each index's own past opening, closing, high and low prices and volume, technical indicators computed from them, and the dollar index and interbank rate (lane E8-A, from the source)", "The first set is the trading data for the past, including Opening, Closing, High, and Low prices and trading volume.")],
    "p5k_oaw3052356208": [("gzy-ua-rmse-1d", "The seven inputs are each index's own historical open price, close price and volume, MACD and ATR computed from them, and macroeconomic variables (lane E8-A, from the source)", "The first set is historical trading data of each index including open price, close price and trading volume.")],
    "p5k_oaw3115276530": [("cz-galstm-err-1d", "the CSI 300 index's own technical factors (OSC, MASS, UDL, DKX, EMA, MACD, SMA among its top-ranked inputs)", "the factor importance ranking on CSI 300 stock dataset. The top factors OSC, MASS, UDL, DKX, EMA, MACD, SMA,")],
    "p5k_oaw4287589027": [("djo-sp-hitp0-21d", "Each node's 125 features include R^i(t-21:t), the target index's own daily variation over the last 21 market days, and similarities to market regimes defined from its own level series, beside macro, text and other drivers (lane E8-A, from the source)", "At t, the daily variation of market index i (I(t−21:t) ) during the last month or 21 market days.")],
    "p5k_oaw4388844339": [("chd-eb-ls-21d", "The EB-mined portfolio holds the strategies with the highest EB-predicted Sharpe ratios, each a shrunk t-statistic of that long-short strategy's own past 20 years of returns: a portfolio's own past predicting its return (8.6% of the top 1% are also past-return signals, the stocks' own past) (lane E8-A, from the source)", "This estimation is done using the past 20 years of long-short returns, separately for each “forecasting year” spanning 1983-2019.")],
    "p5k_oaw7116350876": [("ala-tasi-r2-21d", "the index's own lagged returns beside news sentiment, as the catalog's kind_reason records", None)],
    "p5k_oaw7162632831": [("bie-sp-auc-14d", "visibility-graph measures of the index's own price path, as the catalog's kind_reason records", None)],
    "p5k_oaw7204606549": [("chs-spy-hitp0-1d", "the index fund's own opening price and lagged prices, as the catalog's kind_reason records", None)],
    "p5k_oaw7223695257": [("tru-sti-rmse-1d", "The model's input window X_t holds the STI's own lagged returns with the USD/SGD, VIX and S&P 500 series (four variables over a historical window of length L) (lane E8-A, from the source)", "Four market variables are considered: the Straits Times Index (STI), the USD/SGD exchange rate, the CBOE Volatility Index (VIX), and the S&P 500 index.")],
    "p5r_oaw2890524355": [("nm-djia-1d", "Inputs are a sliding window of the index's own daily closing prices (five values per pattern) (lane E8-A, from the source)", "The daily closing prices of a stock were represented as a financial time series. A window of fixed size was moved over the series by one step each time.")],
    "p5r_oaw4285376825": [("am-tse-1d", "The LSTM receives the mixture-density network's regime outputs together with lags of the dependent variable (the TEDPIX return) and ARCH and GARCH terms; the Persian excerpt reads 'these factors alongside the lag factors of the dependent variable' (lane E8-A, from the source)", "این فاکتورها درکنار فاکتورهای وقفه متغیر وابسته")],
    "p5r_oaw4385506464": [("ls-spy-arima-1d", "ARIMA(0,1,0) fitted to SPY's own closing-price series, a random walk whose forecast is the fund's own last price (lane E8-A, from the source)", "it was found a single finite difference without AR or MA modelling, which is the ARIMA (0, 1, 0), performs slightly better than other p, d, q combinations for the datasets in this work"), ("ls-spy-lstm-1d", "The LSTM's 4 features are SPY's own past 4 days of closing prices (30 time steps) (lane E8-A, from the source)", "4 features were found to be the most favourable, where the past 4 days of closing prices were input into a single LSTM cell.")],
    "p5r_oaw4405399017": [("nav-pnl-1d", "The 136 features are computed on each of the 10 datasets, the Nifty 50 index first: its own lagged log return, opening gaps, EMAs of closes and returns, RSI and ATR, beside India VIX, gold, oil, the rupee and foreign indices (lane E8-A, from the source)", "LOG_RETURN: The natural logarithm of the ratio of the previous day's closing price to the closing price two days prior.")],
    "p5r_oaw4409270785": [("ay-1-1d", "Inputs are technical indicators (MA, WMA, EMA, momentum, stochastic K and D, RSI, MACD, Williams %R, CCI) computed from the IPC index's own daily closing prices (lane E8-A, from the source)", "Technical indicators calculated based on the daily closing prices between 01.01.2015 and 31.12.2024 were used as inputs for the model."), ("ay-2-1d", "As ay-1-1d: technical indicators computed from the SSE index's own daily closing prices (lane E8-A, from the source)", "Technical indicators calculated based on the daily closing prices between 01.01.2015 and 31.12.2024 were used as inputs for the model."), ("ay-3-1d", "As ay-1-1d: technical indicators computed from the BIST 100 index's own daily closing prices (lane E8-A, from the source)", "Technical indicators calculated based on the daily closing prices between 01.01.2015 and 31.12.2024 were used as inputs for the model."), ("ay-4-1d", "As ay-1-1d: technical indicators computed from the RTS index's own daily closing prices (lane E8-A, from the source)", "Technical indicators calculated based on the daily closing prices between 01.01.2015 and 31.12.2024 were used as inputs for the model."), ("ay-5-1d", "As ay-1-1d: technical indicators computed from the BOVESPA index's own daily closing prices (lane E8-A, from the source)", "Technical indicators calculated based on the daily closing prices between 01.01.2015 and 31.12.2024 were used as inputs for the model."), ("ay-6-1d", "As ay-1-1d: technical indicators computed from the IDX index's own daily closing prices (lane E8-A, from the source)", "Technical indicators calculated based on the daily closing prices between 01.01.2015 and 31.12.2024 were used as inputs for the model."), ("ay-7-1d", "As ay-1-1d: technical indicators computed from the NIFTY 50 index's own daily closing prices (lane E8-A, from the source)", "Technical indicators calculated based on the daily closing prices between 01.01.2015 and 31.12.2024 were used as inputs for the model.")],
    "p5r_oaw7124967256": [("mf-spx-1d", "The Dynamics Agent's forecasting model decomposes the index's own series into trend, seasonality and autoregressive terms, plus external and lagged regressors, so its own past level history is an input (lane E8-A, from the source)", "In this approach, the time series is represented as the sum of key components such as trend, seasonality, autoregressive terms, external factors, and event effects"), ("mf-spx-5d", "As mf-spx-1d: trend, seasonality and autoregressive terms of the index's own series (lane E8-A, from the source)", "In this approach, the time series is represented as the sum of key components such as trend, seasonality, autoregressive terms, external factors, and event effects")],
    "p5r_oaw7140339128": [("cnb-median13-sr-t2", "The benchmark gives every system the 16 sector ETFs' historical price-volume series; of the 13 ranked Track 2 systems, at least 8 use the ETFs' own price signals (FinArbi, FinanceAgent, AEGIS, Turing, AgentWeaver, Texas Hold'em, Uibequant_strategy and Shrike: technical, momentum or price-volume factors); the other 5 are not specific (lane E8-A, from the source)", "Two core inputs are provided for investment agents: timestamped market-wide stream of trending Chinese financial news and historical ETF price-volume time series.")],
    "rq4_nrtz2014": [("nrtz-pcall-m", "PC-ALL uses principal components of the 14 macroeconomic variables and the 14 technical indicators, the latter moving-average, momentum and on-balance-volume rules on the S&P 500's own level and volume (lane E8-A, from the source)", "based on principal components extracted from the entire set of macroeconomic variables and technical indicators taken together (PC-ALL model)"), ("nrtz-median31-m", "Of the 31, the 14 technical indicators (rules on P_t, the stock price index's own level, and its volume), PC-TECH and PC-ALL include the index's own past: 16 of 31; the 14 macroeconomic models and PC-ECON do not (lane E8-A, from the source)", "14 common technical indicators, including those based on moving averages, momentum, and volume.")],
}


def edit_r1_like(entry: dict[str, Any], items: list[tuple[str, str, str | None]]) -> list[dict[str, Any]]:
    out = []
    for eid, basis, excerpt in items:
        e = _effect(entry, eid)
        if e.get("universe_type") not in INDEX_UNIVERSES:
            raise SystemExit(f"{eid}: R1-like reaches index, fund and portfolio targets only ({e.get('universe_type')})")
        before = list(e.get("kinds") or [])
        if "own-ticker" in before and "market-wide" in before:
            raise SystemExit(f"{eid}: already both kinds")
        new = before + [k for k in ("own-ticker", "market-wide") if k not in before]
        e["kinds_before_rulings_s8"] = before
        e["kind_reason_before_rulings_s8"] = e.get("kind_reason")
        e["kinds"] = new
        added = [k for k in new if k not in before]
        e["kind_reason"] = ((e.get("kind_reason") or "") + f"; {R1_TEXT} ({LIKE}): the target is an index's, a fund's or a portfolio's return and "
                            f"the predictors include that instrument's own past ({basis}), so the specification enters {' and '.join(added)} as well "
                            "(post hoc: PR-0.5)")
        ev = _evidence(entry, excerpt)
        if ev:
            e["kind_evidence_rulings_s8"] = ev
        out.append(_change("R1", "R1-like", [eid], f"{eid}: kinds {before} -> {new} ({LIKE}: {basis})"))
    return out


def r1_own_ticker_index_lacking_market_wide(entry: dict[str, Any]) -> list[str]:
    """Effects outside part 5 already coded own-ticker on an index, fund or portfolio target, without market-wide."""
    if entry.get("part") == 5:
        return []
    return [e["id"] for e in entry.get("effects") or [] if e.get("universe_type") in INDEX_UNIVERSES and "own-ticker" in (e.get("kinds") or [])
            and "market-wide" not in (e.get("kinds") or []) and "volatility" not in (e.get("kinds") or [])]


def edit_r1_add_market_wide(entry: dict[str, Any], eids: list[str]) -> list[dict[str, Any]]:
    out = []
    for eid in eids:
        e = _effect(entry, eid)
        before = list(e["kinds"])
        e["kinds_before_rulings_s8"] = before
        e["kind_reason_before_rulings_s8"] = e.get("kind_reason")
        e["kinds"] = before + ["market-wide"]
        e["kind_reason"] = ((e.get("kind_reason") or "") + f"; {R1_TEXT} ({LIKE}): the instrument's own past, already coded own-ticker, is an "
                            "index's (a fund's) own past, so the specification enters market-wide as well (post hoc: PR-0.5)")
        out.append(_change("R1", "R1-like", [eid], f"{eid}: kinds {before} -> {e['kinds']} ({LIKE}: an index's or a fund's own past is market-wide as well)"))
    return out


# ---------------------------------------------------------------------------------------------------------------------
# R2: the membership of the cross-section a predictor is computed from is not an estimate under R7 (ii).
R2_TEXT = (f"ruling R2 of {WHEN} (v1.4 PR-5.2): the membership of the cross-section a predictor is computed from, however chosen, is not an "
           "estimate the input depends on")
R2_PART5 = {"p5j_oaw7153289834": ("u1",), "p5s_oaw4297910699": ("u1", "u2")}


def edit_r2_part5(entry: dict[str, Any], delivered: dict[str, Any], uids: tuple[str, ...]) -> list[dict[str, Any]]:
    out = []
    for uid in uids:
        unit, d = _unit(entry, uid), _unit(delivered, uid)
        _expect((unit["S2"]["grade"], d["S2"]["grade"]), ("UNCLEAR", "PASS"), f"{entry['key']} {uid} S2 (review, delivered)")
        unit["S2_before_rulings_s8"] = unit["S2"]
        restored = dict(d["S2"])
        restored["reason"] = (restored.get("reason") or "") + (f" ({R2_TEXT}; the part-5 result review's F5-5 UNCLEAR, recorded in S2_before_rulings_s8, "
                                                               "is undone and part 5's grade stands; post hoc: PR-0.5)")
        if restored.get("excerpt"):
            restored["page"] = _locate(entry["raw_key"], restored["excerpt"])
        unit["S2"] = restored
        out.append(_change("R2", "R2-part5", [uid], f"{uid}: S2 UNCLEAR -> PASS (F5-5 undone: part 5's grade restored)"))
    return out


# R2-like: (unit id, the grade after R2, the reason it gives, an excerpt located on its page). A unit whose recorded
# ground R2 removes keeps a grade only on a ground the source shows besides the membership (lane E8-B read each source).
R2_LIKE: dict[str, list[tuple[str, str, str, str]]] = {
    "p5j_oaw2148875370": [("u1", "PASS",
                           "R7: the variances come from daily returns within quarter t and the CAPM betas from the 130 days before (available at "
                           "the forecast date); the grade's UNCLEAR rested only on the date at which 'the 100 largest stocks' the average "
                           "idiosyncratic variance is taken over were ranked by size, the membership of the cross-section the predictor is "
                           "computed from",
                           "estimates using daily data over the period d-130 to d-1.")],
    "p5k_oaw2975166957": [("u1", "PASS",
                           "R7: the prices and moving averages are past data; the grade's UNCLEAR rested only on the undated Nikkei Value Search "
                           "relations, which decide which of the 176 companies each stock's graph layer aggregates, the membership of the "
                           "cross-section that predictor is computed from (the relation strengths are learned on the rolling training window; "
                           "read instead as a time-stamped input, the relations would keep the grade UNCLEAR under R7 (i): listed as a limit)",
                           "We used the Nikkei Value Search dataset , which consists of supplier, customer, partner and shareholder relations for each of the 176 relevant companies, as shown in Table 1.")],
    "p5j_oaw4387142759": [(uid, "UNCLEAR",
                           "R2 removes the recorded ground (the availability of the sort characteristics decides each anomaly portfolio's "
                           "membership; the source states it besides: annual accounting data at least four months after fiscal year-end, "
                           "quarterly data at the report date); the grade stands on another ground: the PC and PLS specifications (6 of the 21 "
                           "the median is taken over) use a principal component and a target-relevant factor extracted from the 100 anomaly "
                           "returns over an unstated window (Q5, R7 (ii): not shown is UNCLEAR; ruling R1 of 2026-12-08T04:30:09Z: the worst "
                           "grade over the specifications)",
                           "PC is a univariate predictive regression forecast based on the first principal component and PLS is the target-relevant factor extracted from the 100 anomaly portfolio returns.")
                          for uid in ("u1", "u2")],
    "p4x_oaw4413858580": [("u1", "UNCLEAR",
                           "R2 removes the recorded ground (the equal-weighted benchmark's only whole-period element is its membership, the "
                           "100 highest-volume stocks after a one-year-history screen); the grade stands on another ground: the market-related "
                           "features include a beta coefficient and a market correlation, fitted estimates whose windows are not stated, and the "
                           "30 features were picked from more than 70 over an unstated window (R7 (ii), Q5: not shown is UNCLEAR)",
                           "Beta coefficient, market correlation, and OBV ratio were the most important,")],
    "p5r_oaw4205875928": [("u1", "UNCLEAR",
                           "R2 removes both recorded grounds (the inputs kept for being available throughout the whole examination period, and "
                           "the KOSPI50 stocks listed by their 2020 membership, are the membership of the cross-section the inputs are drawn "
                           "from); what remains: one permutation-importance selection (66 of 764 variables) chose the inputs with a random "
                           "forest fitted on an unstated window, a screen not shown to use only data before the forecasts (Q5: UNCLEAR where "
                           "the source does not show over which rows it was estimated)",
                           "After the variable selection, 66 variables were selected among 764 original variables.")],
}


def edit_r2_like(entry: dict[str, Any], items: list[tuple[str, str, str, str]]) -> list[dict[str, Any]]:
    out = []
    for uid, grade, reason, excerpt in items:
        unit = _unit(entry, uid)
        before = unit["S2"]["grade"]
        if before not in ("UNCLEAR", "FAIL"):
            raise SystemExit(f"{entry['key']} {uid}: S2 {before}, not UNCLEAR or FAIL")
        unit["S2_before_rulings_s8"] = unit["S2"]
        unit["S2"] = {"grade": grade, "reason": f"{reason}; {R2_TEXT} ({LIKE}; post hoc: PR-0.5)", **_evidence(entry, excerpt)}
        if grade == "PASS":
            what = "the grade rested only on a predictor's cross-section membership"
        elif grade == before:
            what = "R2 removes its recorded membership ground; the grade stands on another ground the source shows"
        else:
            what = "R2 removes the membership grounds; another ground the source shows remains"
        out.append(_change("R2", "R2-like", [uid], f"{uid}: S2 {before} -> {grade} ({LIKE}: {what})"))
    return out


# ---------------------------------------------------------------------------------------------------------------------
# R3: no p0 where the source shows neither the training data's mean sign nor its majority class (C5-6 stands).
R3_TEXT = (f"ruling R3 of {WHEN} (v1.4 PR-2.3): where the source shows neither the training data's mean sign nor its majority class, no "
           "constant forecast's hit rate is p0 and the hit rate is not mapped unless the source demeaned the target")
# R3-like: (effect id, what the source shows and does not show, an excerpt where the source was read: lane E8-B).
_MO = ("p0 is the test rows' own base rate of positive cumulative returns at each horizon (Table VII); the source prints no up share, "
       "mean or cumulative return of the training rows (the first 70% of each stock's series)")
_AGG = ("the source defines its base rate as the pooled test region's majority share, 'an oracle that knows test-period class "
        "balance', a constant fitted on the test rows; no training up share or training mean is printed")
_BL = ("the recorded p0 (0.5086) is the always-up forecast's hit rate, the evaluation rows' own up share ('the true fraction of 50.86 "
       "percent'); the source's historical majority forecast (each stock's majority class over an expanding window: hit rate 50.03%) "
       "is not the classifiers' training data's constant (they refit on a rolling 1,000-observation window), so the training data's "
       "majority class is not shown for these rows (the reading that maps against 0.5003 instead is listed for the Overtoad; no count "
       "moves: the unit's S2 is UNCLEAR)")
R3_LIKE: dict[str, list[tuple[str, str, str | None]]] = {
    "p3s1_kharitonov2026news": [("kh-hit-combined-d", "the source prints a positive-class rate only for the whole 2017 to 2023 panel, not for the training rows, and does not say from which rows its classification majority rule takes its class", "The panel contains 16,862 ticker-days, or 5.10 article rows per ticker-day on average, and the positive-class rate is 51.7%.")],
    "p3s1_pallavi2022sp500": [("pal-med4-hitp0-1d", "the always-up rule's 52.7% is the test period's own up share; the source prints no up share, mean or cumulative return of the training rows (its one mean, 0.04% a day, covers the whole file, the test period included)", "A rule that always predicted an up move would have scored 52.7 percent, because 52.7 percent of next-day returns in the bull-market test period were positive.")],
    "p4x_oaw7213012948": [(eid, _MO, "naive always-positive baseline, i.e., the empirical base rate of positive realized cumulative returns at each horizon.") for eid in ("mo-hyb-hitp0-30d", "mo-hyb-hitp0-90d", "mo-hyb-hitp0-252d")],
    "p4x_oaw7215082022": [(eid, _AGG, "The base rate is the majority-class share within the pooled test region, which compares the model against an oracle that knows test-period class balance;") for eid in ("agg-tsla-hitp0-1d", "agg-spy-hitp0-1d")],
    "rq4_becker2018": [(eid, _BL, "benchmarks obtain hitrates between 50.03 percent for the historical majority forecast and 50.86 percent for the optimist forecast.") for eid in ("bl-logit-hr-d", "bl-median6-hr-d")],
}
# R3's like entries left mapped: (effect id, decision, basis, excerpt where the source was read). Each records the check.
R3_KEEP: dict[str, list[tuple[str, str, str, str | None]]] = {
    "p4f_oaw3096607841": [("fons-lstm-hit-1d", "mapped kept (the target demeaned)", "the target is 1 above and 0 below the day's cross-sectional median return, which the source says makes the data set balanced, so every constant forecast hits half the rows and p0 0.5 is that constant's hit rate", "1 if the returns are above the daily median (trend up) and 0 if returns are below the daily median. This leads to a balanced dataset.")],
    "p4x_oaw7224317465": [("zw-csi300-hitp0-1d", "mapped kept (the training data's majority class shown)", "the training set has 400 up and 431 down days and a cumulative return of -26.92%, so the training constant is always-down, and p0 0.5083 is its hit rate on the 242 test days", "There are 400 up days (48.13%) and 431 down days (51.87%) in the training set, and 119 up days (49.17%) and 123 down days (50.83%) in the test set.")],
    "p5k_oaw2794757410": [(eid, "mapped kept (the training data's majority class shown)", "the recorded p0_basis gives the training subset's majority class from the source's Table 1 and p0 as that constant's share of the test days", None) for eid in ("mau-sp-dgm-hitp0-1d", "mau-nk-dgm-hitp0-1d")],
    "p4x_oaw7222072057": [("jb-janbar-hitp0-231d", "mapped kept, left open (listed for the Overtoad)", "a fixed calendar rule has no training data; the only earlier sign the source shows is cited (always-up right about 75% of February-to-December periods since 1927, which implies an up majority before the 2001 to 2025 evaluation years), so whether a cited long history stands in for training data is open; p0 0.76 is the always-up constant's hit rate (19 of 25 years); no count moves either way", "Wealthfront (2024) found that simply predicting an up market for every February-to-December period since 1927 would have been right about 75% of the time, compared with about 62% for the barometer.")],
}


def edit_r3_like(entry: dict[str, Any], items: list[tuple[str, str, str | None]]) -> list[dict[str, Any]]:
    out = []
    for eid, basis, excerpt in items:
        e = _effect(entry, eid)
        _expect(e.get("metric"), "hit_rate_with_p0", f"{eid} metric before R3")
        if e.get("unmapped_reason"):
            raise SystemExit(f"{eid}: carries an unmapped_reason already")
        e["metric_before_rulings_s8"] = "hit_rate_with_p0"
        e["metric"] = "other_unmapped"
        e["unmapped_reason"] = (f"p0 not derivable (Q2): {basis}; {R3_TEXT}, which it did not; p0 and p0_basis are kept as a record ({LIKE}; "
                                "post hoc: PR-0.5)")
        ev = _evidence(entry, excerpt)
        if ev:
            e["p0_evidence_rulings_s8"] = ev
        out.append(_change("R3", "R3-like", [eid], f"{eid}: hit_rate_with_p0 (p0 {e.get('p0')}) -> other_unmapped ({LIKE}: the training data's constant not shown)"))
    return out


def edit_r3_keep(entry: dict[str, Any], items: list[tuple[str, str, str, str | None]]) -> list[dict[str, Any]]:
    out = []
    for eid, decision, basis, excerpt in items:
        e = _effect(entry, eid)
        _expect(e.get("metric"), "hit_rate_with_p0", f"{eid} metric at the R3 check")
        e["p0_r3_check_rulings_s8"] = {"decision": decision, "basis": f"{R3_TEXT} ({LIKE}): {basis}; post hoc: PR-0.5", **_evidence(entry, excerpt)}
        out.append(_change("R3", "R3-like", [eid], f"{eid}: hit_rate_with_p0 kept (p0 {e.get('p0')}; {decision})"))
    return out


# ---------------------------------------------------------------------------------------------------------------------
# R4: class 0's stocks are a large-capitalization index's full membership over time or the broad universe's
# large-capitalization segment; a chosen subset of them is individual stocks of any universe (class 2).
R4_TEXT = (f"ruling R4 of {WHEN} (v1.4 PR-2.2): class 0's stocks are a large-capitalization index's full membership over time or the "
           "broad universe's large-capitalization segment; a chosen subset of them is individual stocks of any universe (class 2)")
R4_WHY = {
    "NAMED": "a fixed set of named stocks",
    "SNAPSHOT": "an index's constituents at one date (a snapshot or a list), not its membership over time",
    "SURVIVORS": "a subset kept for complete histories, continuous trading or price coverage (a selection on later data)",
    "SUBSET_RULE": "a subset chosen by a further rule (size within sectors or industries, the top N of an index or an exchange, a corpus's or a benchmark's list)",
    "NOT_SHOWN": "a constituent set without a stated date or rule, not shown to be the index's membership over time",
    "FIXED_DATE": "an index's members at one date, fixed ex ante and kept, not its membership over time",
}
R4_KEEP_WHY = {
    "MEMBERSHIP": "a large-capitalization index's full membership over time",
    "SEGMENT": "the broad universe's large-capitalization segment, by a size rule applied at each date",
}
# Source id -> (category, the recorded universe's words or the source's, an excerpt where the source was read).
R4_DECISIONS: dict[str, tuple[str, str, str | None]] = {
    "becker2018": ("FIXED_DATE", "the catalog records the universe as 'the 30 DJIA stocks of 1 January 1996, kept until their series end'", None),
    "botunac2025": ("NAMED", "the catalog records the universe as 'AAPL, NFLX, MSFT, CRM and AMZN'", None),
    "chang2026rnn": ("SURVIVORS", "the catalog records the universe as 'four disjoint 50-stock portfolios (V1 to V4) drawn at random from the 203 current S&P 500 constituents with current market capitalization of 2 to 50 billion USD and at least 20 years of continuous CRSP history'", None),
    "csv2023": ("SNAPSHOT", "the catalog records the universe as '29 DJIA stocks'", None),
    "ding2014events": ("NAMED", "the catalog records the universe as 'Google, Boeing and Wal-Mart (three named large caps)'", None),
    "ding2015deep": ("SUBSET_RULE", "the catalog records the universe as '15 S&P 500 companies chosen across Fortune rankings (Ding et al. 2014's list)'", None),
    "elahi2024": ("NAMED", "the catalog records the universe as '20 heavily traded companies across industries (US news sources; Apple among them)'", None),
    "epstein2025attn": ("SEGMENT", "the catalog records the universe as 'the 500 largest CRSP stocks by the previous month's market capitalization'", None),
    "fk2018": ("MEMBERSHIP", "the catalog records the universe as 'S&P 500 constituents (point in time)'", None),
    "gkx2020": ("SEGMENT", "the catalog records the universe as 'the 1,000 largest CRSP stocks by market equity each month (model fitted on all stocks)'", None),
    "gpz2025": ("SEGMENT", "the catalog records the universe as 'the about 550 largest US stocks, point in time'", None),
    "jalali2026mag7": ("NAMED", "the catalog records the universe as 'the seven 'Magnificent Seven' stocks (Apple, Microsoft, Alphabet, Amazon, Meta, Tesla, Nvidia)'", None),
    "jeon2026blind": ("MEMBERSHIP", "the catalog records the universe as 'point-in-time S&P 500 constituents (anonymized)'", None),
    "kdh2017": ("MEMBERSHIP", "the catalog records the universe as 'S&P 500 constituents (point in time)'", None),
    "kharitonov2026news": ("SUBSET_RULE", "the catalog records the universe as '43 large-cap US equities (a news corpus's companies)'", None),
    "kilic2026": ("SURVIVORS", "the catalog records the universe as 'the 40 US stocks of the VOLARE database with a balanced 2015-2025 history'", None),
    "kirtac2025": ("NAMED", "the catalog records the universe as 'Google (Alphabet), Microsoft and Meta'", None),
    "koa2024": ("SUBSET_RULE", "the catalog records the universe as '55 US stocks, the top 5 of each of 11 industries (results for the top stock of each industry)'", None),
    "lai2025attention": ("SURVIVORS", "the catalog records the universe as '420 large-cap NYSE and NASDAQ stocks from CRSP, filtered from the top 15% by market capitalization and required to have no missing data in the test period'", None),
    "lai2025mlp": ("SURVIVORS", "the catalog records the universe as '420 NYSE and NASDAQ large-cap stocks (from the top 15% by market capitalization, no missing data in the test period)'", None),
    "legrice2026": ("SURVIVORS", "the catalog records the universe as 'about 300 S&P 500 constituents'", None),
    "li2024causalstock": ("SUBSET_RULE", "the catalog records the universe as 'ACL18: 88 large US stocks (StockNet's benchmark); CMIN-US, CMIN-CN, KDD17 and others reported apart'", None),
    "liang2026ml": ("SUBSET_RULE", "the catalog records the universe as '346 large-capitalisation liquid U.S. stocks'", None),
    "mandal2026": ("NAMED", "the catalog records the universe as 'NVIDIA and JPMorgan Chase, pooled (476 out-of-sample stock-days)'", None),
    "markovic2026aapl": ("NAMED", "the catalog records the universe as 'Apple Inc. (AAPL), one stock'", None),
    "mumtaz2024": ("NAMED", "the catalog records the universe as 'Microsoft and Alphabet (Google)'", None),
    "mun2025": ("SUBSET_RULE", "the catalog records the universe as 'the 30 largest Nasdaq companies by market capitalization'", None),
    "mw2019": ("MEMBERSHIP", "the catalog records the universe as 'S&P 500 constituents with option data, monthly'", "At a given point in time t, our sample includes all firms that are time-t constituents of the index."),
    "oaw2394439017": ("MEMBERSHIP", "the catalog records the universe as 'S&P 500 constituents, point in time from month-end constituent lists (Datastream)'", None),
    "oaw2568147658": ("MEMBERSHIP", "the catalog records the universe as 'S&P 500 constituents, point in time from month-end constituent lists (Datastream)'", None),
    "oaw2808091802": ("SURVIVORS", "the catalog records the universe as '100 S&P 500 stocks chosen for long histories (a European basket is in the appendix)'", None),
    "oaw2911355214": ("SURVIVORS", "the catalog records the universe as '424 S&P 500 component stocks with 2,000 trading days to December 2017'", None),
    "oaw2917431595": ("MEMBERSHIP", "the catalog records the universe as 'S&P 500 constituents, survivor-bias free, minute-level prices'", None),
    "oaw2950493732": ("NAMED", "the catalog records the universe as 'ten named S&P 500 stocks'", None),
    "oaw2999889947": ("SURVIVORS", "the catalog records the universe as '417 S&P 500 companies from a public Kaggle file'", None),
    "oaw3096607841": ("MEMBERSHIP", "the catalog records the universe as 'S&P 500 constituents, about 500 a day'", "daily returns of all constituent stocks of the S&P500 index, from 1990 to 2018. It comprises 7000 trading days, and approximately 500 stocks per day."),
    "oaw3104820786": ("SNAPSHOT", "the catalog records the universe as '415 stocks of the S&P 500 at the data collection'", None),
    "oaw3126338114": ("MEMBERSHIP", "the catalog records the universe as 'S&P 500 constituents, the index's real members each month'", None),
    "oaw3175739105": ("SNAPSHOT", "the catalog records the universe as 'the 500 stocks listed in the S&P 500 index (Dukascopy data)'", None),
    "oaw3194570300": ("SURVIVORS", "the catalog records the universe as '518 current and former S&P 500 stocks'", None),
    "oaw4281977148": ("MEMBERSHIP", "the catalog records the universe as 'S&P 100 constituents, point in time from Compustat's historical constituent list (170 companies over 2005 to 2017)'", None),
    "oaw4294691400": ("NAMED", "the catalog records the universe as 'ten named US large caps: AAPL, MSFT, QCOM, IBM, RTX, PG, GS, NKE, DIS and AXP'", None),
    "oaw4309848493": ("NAMED", "the catalog records the universe as 'seven named NASDAQ-100 stocks, in seven datasets'", None),
    "oaw4310147724": ("SEGMENT", "the catalog records the universe as 'the 1,000 largest CRSP common stocks by market capitalization (Fama and French's size classes)'", None),
    "oaw4318242471": ("SURVIVORS", "the catalog records the universe as '150 S&P 500 stocks named in Appendix A, split at random into five subsets'", None),
    "oaw4320085943": ("SUBSET_RULE", "the catalog records the universe as 'ACL18's 87 liquid US stocks from Nasdaq and NYSE (members not named in the text read)'", None),
    "oaw4323067301": ("SUBSET_RULE", "the catalog records the universe as 'the 1000 largest Nasdaq listings by market capitalization'", None),
    "oaw4393153055": ("SUBSET_RULE", "the catalog records the universe as 'S&P 500 companies with 2017 earnings calls in Qin and Yang's dataset (253 companies, 400 calls; see S3)'", None),
    "oaw4394978523": ("SNAPSHOT", "the catalog records the universe as '494 of the 505 stocks in the S&P 500 index at download'", None),
    "oaw4398206872": ("NAMED", "the catalog records the universe as 'Google, Microsoft and Intel (and three indexes: HSI, NASDAQ Composite, S&P 500)'", None),
    "oaw4399091994": ("NAMED", "the catalog records the universe as 'eight named companies: Apple, Amazon, Facebook, Netflix, Google, Walmart, Tesla and Ford'", None),
    "oaw4400469846": ("NAMED", "the catalog records the universe as 'five named stocks: AAPL, GOOG, AMZN, MSFT and TSLA'", None),
    "oaw4404351480": ("MEMBERSHIP", "the catalog records the universe as 'point-in-time S&P 500 constituents'", None),
    "oaw4404649746": ("SURVIVORS", "the catalog records the universe as 'ten named S&P 500 stocks with complete 2014-2024 daily prices'", None),
    "oaw4412185259": ("SURVIVORS", "the catalog records the universe as 'S&P 500 constituents screened for price coverage over 2010 to 2025'", None),
    "oaw4413683371": ("NAMED", "the catalog records the universe as 'a selected subset of S&P 500 companies, among them AAPL, MSFT, TSLA and JPM'", None),
    "oaw4414825069": ("SUBSET_RULE", "the catalog records the universe as 'the 20 highest-weighted DJIA stocks'", None),
    "oaw4415082464": ("SURVIVORS", "the catalog records the universe as 'the 500 largest US common stocks with a 240-month history (CRSP, NYSE, Nasdaq and Amex; see S3)'", None),
    "oaw4416078683": ("SUBSET_RULE", "the catalog records the universe as '110 S&P 500 stocks, the 10 largest by market capitalization in each of the 11 GICS sectors (selection date not stated: see S3)'", None),
    "oaw4416371316": ("NOT_SHOWN", "the catalog records the universe as '40 or 50 S&P 100 companies'", None),
    "oaw4417107293": ("NAMED", "the catalog records the universe as 'AAPL, JPM and NVDA (named) and the S&P 500 ETF (SPY)'", None),
    "oaw4417452949": ("SURVIVORS", "the catalog records the universe as '100 US stocks, ten per GICS sector by dollar volume, market capitalization at least $5 billion in January 2015, continuously traded to 2024'", None),
    "oaw7119475148": ("NAMED", "the catalog records the universe as 'Apple Inc. (AAPL), one of five named US stocks'", None),
    "oaw7128518322": ("NAMED", "the catalog records the universe as 'two named US large-capitalization stocks (Apple, Microsoft)'", None),
    "oaw7134250732": ("NAMED", "the catalog records the universe as 'six named US stocks: NVIDIA, Tesla, Super Micro Computer, Alphabet, PayPal and Snap (five large for most of the sample; Super Micro Computer small until 2023)'", None),
    "oaw7134923591": ("SNAPSHOT", "the catalog records the universe as '50 S&P 500 stocks'", None),
    "oaw7138007687": ("SUBSET_RULE", "the catalog records the universe as 'the 30 largest S&P 500 constituents by market capitalization'", None),
    "oaw7140103998": ("NAMED", "the catalog records the universe as 'an equal-weight portfolio of AMD, Tesla and NVIDIA, from 51 NASDAQ-100 constituents'", None),
    "oaw7140224406": ("NAMED", "the catalog records the universe as 'one named stock: Apple (AAPL)'", None),
    "oaw7162131910": ("NAMED", "the catalog records the universe as 'seven named US large-capitalization stocks (AAPL, AMZN, GOOGL, MSFT, NFLX, NVDA, TSLA)'", None),
    "oaw7162506921": ("NAMED", "the catalog records the universe as 'six named NASDAQ stocks (Amazon, Apple, Meta, Microsoft, NVIDIA, Tesla)'", None),
    "oaw7164407409": ("NAMED", "the catalog records the universe as '20 US-listed companies across five sectors (listed in the source's table)'", None),
    "oaw7166672109": ("SURVIVORS", "the catalog records the universe as 'S&P 500 members entered on their index-addition dates (268 to 484 per date), drawn from today's 500 constituents (claim sarkar-c9)'", None),
    "oaw7171556075": ("NAMED", "the catalog records the universe as 'Delta Air Lines (NYSE: DAL), one stock (a survivor named at the writing: see S3)'", None),
    "oaw7213012948": ("NAMED", "the catalog records the universe as 'fourteen named US large caps'", None),
    "oaw7213251478": ("NAMED", "the catalog records the universe as 'five named US stocks: Amazon, Apple, Google, Microsoft and NVIDIA'", None),
    "oaw7214586772": ("SNAPSHOT", "the catalog records the universe as 'a snapshot of S&P 500 constituents (a fixed universe, not point-in-time)'", None),
    "oaw7215082022": ("NAMED", "the catalog records the universe as 'Tesla (one named stock; see S3)'", None),
    "oaw7221355586": ("NAMED", "the catalog records the universe as 'Apple Inc. (AAPL), one stock'", None),
    "oaw7222660835": ("SEGMENT", "the catalog records the universe as 'the 1,000 largest US common stocks (CRSP, June reconstitution), about 984 per period'", None),
    "oaw7234777917": ("SNAPSHOT", "the catalog records the universe as '56 large US stocks in 11 sectors, the list holding today's large caps (claims wang-c2, wang-c9)'", None),
    "oaw7236475145": ("SUBSET_RULE", "the catalog records the universe as '56 large US stocks of rta-bench-1'", None),
    "oaw7240073720": ("SNAPSHOT", "the catalog records the universe as '25 named S&P 500 large caps from the current constituent list'", None),
    "oaw7242853076": ("NAMED", "the catalog records the universe as 'NVIDIA Corporation (NASDAQ: NVDA), one stock (a survivor chosen at the writing: see S3)'", None),
    "pallavi2022sp500": ("SNAPSHOT", "the catalog records the universe as '505 S&P 500 constituents (as of early 2018)'", None),
    "palomino2026": ("SURVIVORS", "the catalog records the universe as '352 S&P 500 stocks with continuous trading 2000-2024'", None),
    "pollok2025": ("MEMBERSHIP", "the catalog records the universe as 'point-in-time S&P 500 members, 1,078 firms'", None),
    "tong2024ploutos": ("SUBSET_RULE", "the catalog records the universe as 'ACL18: 88 high-volume S&P 500 stocks (StockNet's benchmark); CIKM18 reported apart'", None),
    "wang2025llmeval": ("SNAPSHOT", "the catalog records the universe as '505 S&P 500 stocks (with Treasury and commodity futures reported apart)'", None),
    "we2023": ("MEMBERSHIP", "the catalog records the universe as 'historical S&P 500 constituents (index members at the end of each training period)'", "To prevent any survivorship bias, we rely on the historical constituents of the S&P (in total 1164 stocks) and build our analysis on stocks, which are included in the S&P500 at the end of each training period."),
    "xu2018stocknet": ("SUBSET_RULE", "the catalog records the universe as '88 US stocks: the 8 Conglomerates stocks and the 10 largest by capital size in each of 8 other industries'", None),
    "zhang2023": ("SURVIVORS", "the catalog records the universe as '93 of the top 100 S&P 500 components with data over 2011-2021 (survivors)'", None),
    "zhu2026graph": ("MEMBERSHIP", "the catalog records the universe as 'point-in-time S&P 500 constituents (about 1,069 stocks over 2015-2024)'", None),
    "oaw4407837473": ("SNAPSHOT", "the source reads the source's '100 stocks that constitute the NASDAQ-100 index' over 2010 to 2019, one list with no membership date", "The data covers a timeframe from 2010 to 2019, composed of 100 stocks that constitute the NASDAQ-100 index."),
    "zhu2025mcigru": ("SUBSET_RULE", "the source reads fixed lists below each index's size (S&P 500 498, NASDAQ 100 99) over 2018 to 2023, with no membership date", "In contrast, the S&P 5003 dataset represents 500 leading companies across the U.S. market, offering insights into a broad and diverse economic landscape."),
    "oaw4412954078": ("SURVIVORS", "the source reads DJIA and HSI constituents over 2004 to 2024 with no constituent date, stocks with more than 70% missing data excluded", "collect data on the Dow Jones Industrial Average (DJIA) and Hang Seng Index (HSI) constituents from 1 January 2004 to 1 January 2024."),
    "oaw4416232539": ("NAMED", "the source reads the named DOW30 and S&P100 universes over 2010 to 2024, with no membership date", "For the dataset, we used the DOW30 and S&P100 asset universes, covering the period from 01-Jan-2010 to 31-Dec-2024."),
    "ding2024tradexpert": ("SURVIVORS", "the source reads stocks 'on S&P 500 list' with no list date, each with 16 quarterly transcripts over the four years", "This dataset comprises a total of 524,995 news articles for stocks on S&P 500 list,"),
    "oaw4324361235": ("SURVIVORS", "the source reads the S&P 100's component stocks over 2011 to 2021 less those listed after 2011, 94 stocks", "We considered all component stocks in the S&P 100 index during the period of 2011\u20132021, except for those that were listed on the market later than 2011."),
    "chen2026agentic": ("MEMBERSHIP", "the source reads every stock in the Russell 1000 index scored each trading day, live; the membership source and delistings not stated (S3)", "For every stock in the Russell 1000 index, in each day prior to market open, we input an identical prompt into the web interface"),
    "oaw7214786869": ("MEMBERSHIP", "the source reads the Nasdaq-100 constituents scored on each signal date with date-specific membership", "On each signal date, every method scores the Nasdaq-100 (U.S.) or Hang Seng Index (Hong Kong) constituents against the five-session return from the next open, using date-specific membership,"),
    "dehkordi2026": ("SUBSET_RULE", "the source reads the point-in-time S&P 500 members whose news on a session passed a learned importance filter (a 30% budget of covered company-days): a news condition on the stocks", "A learned importance filter, a logistic regression on sentence embeddings of the news (Xiao et al., 2024), selects the company-days that enter the analysis."),
    "oaw7154083884": ("SUBSET_RULE", "the source reads the top 50 S&P 500 constituents by market capitalization, reconstructed for each trading day: the top N of an index", "the system reconstructed the top 50 S&P 500 constituents for each trading day based on historical market capitalization data."),
}
# Part 5's entries R4's candidate B names (Kwiatkowski and Chudziak; pgc-sp-ic-1d) and part 5's other like effects.
R4_PART5_NAMED = {"oaw4416078683": "kc-median8-rankic-1d", "oaw7214586772": "pgc-sp-ic-1d"}


def edit_r4(entry: dict[str, Any], group: str) -> list[dict[str, Any]]:
    category, words, excerpt = R4_DECISIONS[entry["key"]]
    label = "" if group == "R4-part5" else f" ({LIKE})"
    if entry["key"] in R4_PART5_NAMED:
        label = f" (R4's candidate B names {R4_PART5_NAMED[entry['key']]}: RULINGS_NEEDED.txt, R4)"
    out = []
    effects = [e for e in entry.get("effects") or [] if e.get("universe_type") == "us_large_cap_stocks"]
    if not effects:
        raise SystemExit(f"{entry['key']}: no us_large_cap_stocks effect")
    ev = _evidence(entry, excerpt)
    if category in R4_KEEP_WHY:
        check = {"decision": "us_large_cap_stocks kept (class 0)", "basis": f"{R4_TEXT}{label}: the universe is {R4_KEEP_WHY[category]} ({words}); post hoc: PR-0.5", **ev}
        for e in effects:
            e["universe_type_r4_check_rulings_s8"] = check
        out.append(_change("R4", group, [e["id"] for e in effects], f"{', '.join(e['id'] for e in effects)}: us_large_cap_stocks kept ({R4_KEEP_WHY[category]}: {words})"))
        return out
    for e in effects:
        e["universe_type_before_rulings_s8"] = "us_large_cap_stocks"
        e["universe_type"] = "other_stocks"
        e["universe_type_basis_rulings_s8"] = {"decision": "other_stocks (class 2 within a factor 4)",
                                               "basis": f"{R4_TEXT}{label}: the universe is {R4_WHY[category]} ({words}); post hoc: PR-0.5", **ev}
    out.append(_change("R4", group, [e["id"] for e in effects], f"{', '.join(e['id'] for e in effects)}: us_large_cap_stocks -> other_stocks ({R4_WHY[category]}: {words})"))
    return out


# ---------------------------------------------------------------------------------------------------------------------
def _backup(path: Path, sub: str) -> Path:
    """The file as this script first found it (written once; every run starts from it)."""
    dest = BACKUP / sub / path.name
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(path.read_bytes())
    return dest


def _read(path: Path) -> dict[str, Any]:
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def _as_reviewed(stem: str) -> dict[str, Any]:
    """A cat file as part 5's result review left it: this script's backup where it made one, else the file itself."""
    source = BACKUP / "cat" / f"{stem}.json"
    return _read(source if source.exists() else CAT / f"{stem}.json")


def _stems() -> list[str]:
    return sorted({p.stem for p in CAT.glob("*.json")} | {p.stem for p in (BACKUP / "cat").glob("*.json")})


Edit = Callable[[dict[str, Any]], list[dict[str, Any]]]


def plan(groups: tuple[str, ...] = GROUPS) -> dict[str, list[Edit]]:
    """Every stem's edits in the chosen groups, found on the catalog as part 5's result review left it."""
    out: dict[str, list[Edit]] = {}
    if "R1-part5" in groups:
        for stem, eids in r1_c51_effects().items():
            delivered = _read(REVIEW5_BACKUP / f"{stem}.json")
            out.setdefault(stem, []).append(lambda entry, d=delivered, e=eids: edit_r1_part5(entry, d, e))
    if "R2-part5" in groups:
        for stem, uids in R2_PART5.items():
            delivered = _read(REVIEW5_BACKUP / f"{stem}.json")
            out.setdefault(stem, []).append(lambda entry, d=delivered, u=uids: edit_r2_part5(entry, d, u))
    if "R1-like" in groups:
        for stem, items in R1_LIKE.items():
            out.setdefault(stem, []).append(lambda entry, i=items: edit_r1_like(entry, i))
    if "R2-like" in groups:
        for stem, items in R2_LIKE.items():
            out.setdefault(stem, []).append(lambda entry, i=items: edit_r2_like(entry, i))
    if "R3-like" in groups:
        for stem, items in R3_LIKE.items():
            out.setdefault(stem, []).append(lambda entry, i=items: edit_r3_like(entry, i))
        for stem, keep in R3_KEEP.items():
            out.setdefault(stem, []).append(lambda entry, k=keep: edit_r3_keep(entry, k))
    for stem in _stems():
        entry = _as_reviewed(stem)
        if "R1-like" in groups:
            lacking = r1_own_ticker_index_lacking_market_wide(entry)
            if lacking:
                out.setdefault(stem, []).append(lambda entry, e=lacking: edit_r1_add_market_wide(entry, e))
        if any(e.get("universe_type") == "us_large_cap_stocks" for e in entry.get("effects") or []):
            if entry["key"] not in R4_DECISIONS:
                raise SystemExit(f"{stem}: a us_large_cap_stocks entry without an R4 decision")
            group = "R4-part5" if entry.get("part") == 5 else "R4-like"
            if group in groups:
                out.setdefault(stem, []).append(lambda entry, g=group: edit_r4(entry, g))
    return out


def apply(entry: dict[str, Any], fns: list[Edit], utc: str) -> list[dict[str, Any]]:
    """Apply a stem's edits to an entry as the review left it; returns the changes (the entry is changed in place)."""
    if entry.get("rulings_s8_edits"):
        raise SystemExit(f"{entry['key']}: the backup already carries rulings_s8_edits")
    changes = []
    for fn in fns:
        changes += fn(entry)
    if not changes:
        raise SystemExit(f"{entry['key']}: no change")
    entry["rulings_s8_edits"] = [{"ruling": f"{c['ruling']} of {WHEN}", "group": c["group"], "items": c["items"], "utc": utc, "by": BY, "change": c["change"], "post_hoc": True,
                                  "rule": RULE_POST_HOC + ("" if c["group"].endswith("part5") else f"; {LIKE}: {SCOPE}")} for c in changes]
    return changes


def edit_stem(stem: str, fns: list[Edit], utc: str) -> list[dict[str, Any]]:
    entry = _read(_backup(CAT / f"{stem}.json", "cat"))
    if (DRAFT / f"{stem}.json").exists():
        _backup(DRAFT / f"{stem}.json", "draft")
    changes = apply(entry, fns, utc)
    text = json.dumps(entry, indent=2, ensure_ascii=False) + "\n"
    (CAT / f"{stem}.json").write_text(text, encoding="utf-8")
    if (DRAFT / f"{stem}.json").exists():
        (DRAFT / f"{stem}.json").write_text(text, encoding="utf-8")
    return [{"source_id": entry["key"], "file_stem": stem, "part": entry.get("part"), **c} for c in changes]


def undo() -> int:
    """Put every file this script changed back to its backup (the state part 5's result review left)."""
    n = 0
    for path in sorted((BACKUP / "cat").glob("*.json")):
        (CAT / path.name).write_bytes(path.read_bytes())
        n += 1
    for path in sorted((BACKUP / "draft").glob("*.json")):
        (DRAFT / path.name).write_bytes(path.read_bytes())
    print(f"rulings s8 undone: {n} catalog files restored from {C.rel(BACKUP / 'cat')}")
    return 0


def main() -> int:
    prereg = C.check_prereg()
    if "--undo" in sys.argv[1:]:
        return undo()
    if C.sha256_file(PROTOCOL) != PROTOCOL_SHA256:
        raise SystemExit(f"{C.rel(PROTOCOL)} changed since part 5 recorded it ({PROTOCOL_SHA256}): refusing")
    if not C.sha256_file(RULINGS_FILE).startswith(RULINGS_SHA256):
        raise SystemExit(f"{C.rel(RULINGS_FILE)} is not the candidate-text file ruled on ({RULINGS_SHA256}...): refusing")
    EDITOR.mkdir(parents=True, exist_ok=True)
    if not FIRST_UTC.exists():
        FIRST_UTC.write_text(C.utc_now() + "\n", encoding="utf-8")
    utc = FIRST_UTC.read_text(encoding="utf-8").strip()
    edits = plan()
    record: list[dict[str, Any]] = []
    for stem, fns in edits.items():
        record += edit_stem(stem, fns, utc)
    # A file an earlier run edited that this run's plan no longer reaches goes back to the review's state (its backup).
    for path in sorted((BACKUP / "cat").glob("*.json")):
        if path.stem not in edits:
            (CAT / path.name).write_bytes(path.read_bytes())
            if (BACKUP / "draft" / path.name).exists():
                (DRAFT / path.name).write_bytes((BACKUP / "draft" / path.name).read_bytes())
    by_group: dict[str, int] = {}
    effects_by_group: dict[str, set[str]] = {}
    entries_by_group: dict[str, set[str]] = {}
    for row in record:
        by_group[row["group"]] = by_group.get(row["group"], 0) + 1
        entries_by_group.setdefault(row["group"], set()).add(row["source_id"])
        effects_by_group.setdefault(row["group"], set()).update(f"{row['source_id']} {item}" for item in row["items"])
    C.write_json(REPORT, {"prereg": prereg, "utc": utc, "protocol_part5_sha256": PROTOCOL_SHA256, "rulings_file_sha256": C.sha256_file(RULINGS_FILE),
                          "scope": SCOPE, "groups": list(GROUPS), "entries_edited": len(edits), "changes_by_group": dict(sorted(by_group.items())),
                          "entries_by_group": {g: len(v) for g, v in sorted(entries_by_group.items())}, "items_by_group": {g: len(v) for g, v in sorted(effects_by_group.items())},
                          "changes": record,
                          "note": "every change post hoc (PR-0.5): the rulings of 2026-12-11T22:32:51Z were made after counts had been read; counts only, no PES value, no E5 verdict"})
    print(f"rulings s8: {len(edits)} entries edited, {len(record)} changes ({dict(sorted(by_group.items()))}); report {C.rel(REPORT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
