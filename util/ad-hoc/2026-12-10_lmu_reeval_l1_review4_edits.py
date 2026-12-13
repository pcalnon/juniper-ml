#!/usr/bin/env python3
"""
Line L1, part 4's result review: the editor's catalog edits (lanes F4 and C4), every change labeled post hoc (PR-0.5:
made at the review, after the counts were read).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-10
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1 part 4's result review: pre-registration v1.2,
        PR-2.2, PR-2.3, PR-5.2, PR-5.3 and PR-5.6; reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part4.md)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py; util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py (its
         page finder is reused); util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py;
         util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_scenarios.py; tmp/reeval/briefs/L1P4_EDITOR.md;
         reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p4/ (the lanes' findings);
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md

Run with ``python -I -B`` (it reads the fetched extractions, which are untrusted data), then run the build. Idempotent:
every file it changes (per-source files under tmp/reeval/l1/cat/, and the draft copy under tmp/reeval/l1/draft/ where
one exists) is backed up once to tmp/reeval/l1/editor_p4/backup/cat/ (and draft/); every run starts from that backup
and keeps its first run's UTC, so a second run writes the same bytes. Before it changes a field it checks the value
part 4 left there, and every excerpt it adds is located on its page in the source's own extraction (the run stops
otherwise). It makes no network request.

What it does (the lanes' findings, archived in reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p4/):
- F4-1 with C4-11: Zhang (2026)'s CSI 300 hit rate is mapped against its constant forecast's hit rate on the same rows
  taken as the train-mean (always-down) constant, 50.83% (PR-2.3 names the no-skill train-mean predictor as the case the
  correction exists for; down days are the majority in training and test), the R2 computed by two paths.
- F4-2 with C4-4, F4-5 and F4-6: Liu's, Scholz's and Cakmakli and van Dijk's S2 UNCLEAR under ruling R7 (a stated
  one-period lag alone shows neither the time stamp nor the estimation window; not shown is UNCLEAR).
- F4-3 with C4-3, C4-13: Feng et al.'s cross-section of 80 unnamed US stocks and 21 ETFs is no class 0 or 1 universe; it
  is coded as portfolios are (class 2 within a factor 2, class 3 within a factor 4), a reading listed for the Overtoad;
  the 20-day rank IC's t of 1.2 moves into the schema's numeric field.
- F4-4: Chue and Xu's quarterly effect is the headline joint model at another horizon (headline, as like sources).
- C4-1: Stockformer's S1 FAIL (its Section 5.4 screens the input factors on a period the paper calls a test set) and
  S2 UNCLEAR (R7 (ii): the adjacency matrix's estimation window is not stated).
- C4-2: Fons et al.'s and Lin et al.'s specifications predict from each stock's own past prices: own-ticker as well as
  cross-sectional (PR-2.2), as the catalog codes Fischer and Krauss and like sources.
- F4-7: the APR entry gains its fetched working paper's own identifier (a URL) and both printed author lists.
- F4-9: Pallavi's printed author recorded beside Crossref's "-", checked on the PDF's first page.
- F4-10: EconStor copies record the cover's "This Version is available at" line as their stamp (Jank's, and the like
  part-4 entries'), with Jank's unstable route bytes noted.
- F4-11: every part-4 route outside protocol_part4.md P4-6's vocabulary mapped to it, the qualifier moved to "basis".
- F4-12: Gao, Gu and Koedijk's S2 reason and excerpt replaced by what the source says (grade unchanged).

Each edited entry gains a ``review4_edits`` list ({finding, utc, by, change, post_hoc, rule}). It computes no PES value
and no E5 verdict, and compares nothing with any SESOI.
"""

from __future__ import annotations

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
BY = "L1P4-editor"
CAT = C.L1_TMP / "cat"
DRAFT = C.L1_TMP / "draft"
EDITOR = C.L1_TMP / "editor_p4"
BACKUP = EDITOR / "backup"
FIRST_UTC = EDITOR / "review4_first_utc.txt"
REPORT = EDITOR / "review4_edits_report.json"
PROTOCOL = C.OUT / "protocol_part4.md"
PROTOCOL_SHA256 = "7c1b39ae4669ccf9e9ffc00a38ce0d91b62967e6211fc3b2f12d4afd9d4a279f"
RULE_POST_HOC = "post hoc (PR-0.5): made at the part-4 result review, after the counts were read"
REVIEW = "the result review of part 4"
TOL = 1e-12
# protocol_part4.md P4-6: the route vocabulary of provenance_v12.
ROUTE_VOCABULARY = ("publisher", "publisher open access", "arXiv", "working-paper series", "repository", "OpenAlex-listed location", "RePEc-listed location", "author's own page")
# F4-11: each route recorded outside the vocabulary, mapped to its term (the qualifier moves to "basis").
ROUTE_MAP = {
    "repository (EconStor)": "repository",
    "repository (institutional)": "repository",
    "repository (preprint server)": "repository",
    "publisher open access (CC BY-SA 4.0)": "publisher open access",
    "open repository": "repository",
    "institutional repository": "repository",
    "publisher (ACL Anthology, open access)": "publisher open access",
    "publisher open-access PDF": "publisher open access",
    "preprint server (the article's preprint)": "arXiv",
    "preprint server (the article's arXiv version)": "arXiv",
    "repository (the published version)": "repository",
    "publisher open access (the DOI resolves to the PDF)": "publisher open access",
    "preprint server": "arXiv",
    "repository (the published version; the journal's own PDF answered with HTTP 415 and then a challenge page)": "repository",
    "preprint server (the paper's arXiv version)": "arXiv",
    "institutional repository (the publisher's version)": "repository",
}
# F4-10: the EconStor copies of part 4 whose stamp is not the cover's "This Version is available at" line.
ECONSTOR_STEMS = ("p4k_oaw3121403382", "p4f_oaw3112391668", "p4k_azevedo2023", "p4k_fieberg2024rdc")
JANK_REFETCH_SHA256_PREFIX = "1938e64b"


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


def _add_claim(entry: dict[str, Any], cid: str, rq: str, text: str, excerpt: str, locator: str) -> None:
    if any(c["id"] == cid for c in entry.get("claims", [])):
        raise SystemExit(f"{entry['key']}: claim {cid} exists already")
    entry.setdefault("claims", []).append({"id": cid, "rq": rq, "text": text, "excerpt": excerpt, "locator": locator, "page": _locate(entry["raw_key"], excerpt)})


def _first_page(raw_key: str) -> str:
    pages = V.pages_of(raw_key)
    return pages[0] if pages else ""


# ---------------------------------------------------------------------------------------------------------------------
# F4-1 with C4-11: Zhang (2026), CSI 300 next-day direction (PR-2.3's hit rate against its constant forecast's p0).
def _signed_square(x: float) -> float:
    """v1.2 PR-2.3, ruling (a) of 2026-12-04T01:35:00Z: a mapped correlation's square keeps its sign."""
    return math.copysign(x * x, x)


def hit_rate_r2(p: float, p0: float) -> tuple[float, float]:
    """PR-2.3: p - p0 + 1/2 mapped through Sheppard's identity, rho = sin(pi (p' - 1/2)), squared with its sign; by the
    closed form and by bisection of the forward relation p' = 1/2 + arcsin(rho)/pi; the two must agree to TOL."""
    target = p - p0 + 0.5
    closed = _signed_square(math.sin(math.pi * (target - 0.5)))
    low, high = -1.0, 1.0
    for _ in range(200):
        mid = 0.5 * (low + high)
        if 0.5 + math.asin(mid) / math.pi < target:
            low = mid
        else:
            high = mid
    bisected = _signed_square(0.5 * (low + high))
    if abs(closed - bisected) > TOL:
        raise SystemExit(f"F4-1: the two paths disagree: {closed} vs {bisected}")
    return closed, bisected


ZW_P_PRINTED = 0.562  # Table 2: random forest (historical only, depth 5), test accuracy 0.5620
ZW_P0_DELIVERED = 0.4917  # the always-up share part 4 used (119 of 242)
ZW_P0 = 0.5083  # the printed down-day share of the test set, 50.83% (123 of 242)


def edit_zhang_csi300(entry: dict[str, Any]) -> list[dict[str, Any]]:
    e = _effect(entry, "zw-csi300-hitp0-1d")
    _expect((e["metric"], e["value"], e["p0"]), ("hit_rate_with_p0", ZW_P_PRINTED, ZW_P0_DELIVERED), "zw-csi300-hitp0-1d before F4-1")
    before, _ = hit_rate_r2(ZW_P_PRINTED, ZW_P0_DELIVERED)
    closed, bisected = hit_rate_r2(ZW_P_PRINTED, ZW_P0)
    exact, _ = hit_rate_r2(ZW_P_PRINTED, 123 / 242)
    e["p0"] = ZW_P0
    e["p0_basis"] = (
        "the train-mean constant forecast's hit rate on the same 242 test days: that forecast is always-down, since down days are the majority of the "
        "training set (431 of 831, claim zw-c7) and the training period's cumulative return is -26.92% (claim zw-c8), so it hits the test set's printed "
        "down-day share, 50.83% (123 of 242, claim zw-c3). PR-2.3 names the no-skill train-mean predictor as the constant forecast its correction exists "
        f"for; the always-up share part 4 used (0.4917) would credit the counted model's down bias as skill ({REVIEW}, F4-1 and C4-11; post hoc: PR-0.5). "
        f"R2 {closed:.6f} by the closed form and {bisected:.6f} by bisection; the exact share 123/242 gives {exact:.6f}; part 4's p0 gave {before:.6f}"
    )
    _add_claim(entry, "zw-c7", "RQ4", "Down days are the majority of the training set (431 of 831, 51.87%).",
               "There are 400 up days (48.13%) and 431 down days (51.87%) in the training set,", "Section 4.1 (descriptive statistics)")
    _add_claim(entry, "zw-c8", "RQ4", "The training period's cumulative return is -26.92%, which the source names as the cause of the model's bearish bias.",
               "the weak market environment in the training period, with a cumulative return of -26.92%, is an important cause of the bearish bias.", "Abstract")
    unit = _unit(entry, "u1")
    unit["what"] = unit["what"].replace("against the always-up forecast's 49.17% (the test set's up-day share)", "against the train-mean constant (always-down) forecast's 50.83% (the test set's down-day share)")
    if "always-down" not in unit["what"]:
        raise SystemExit("F4-1: unit u1's description did not change")
    unit["claims"] = unit["claims"] + ["zw-c7", "zw-c8"]
    reason = entry["eligibility"]["reason"]
    entry["eligibility"]["reason"] = reason.replace("a hit rate with its always-up forecast's p0", "a hit rate with its constant (train-mean, always-down) forecast's p0")
    _expect("always-down" in entry["eligibility"]["reason"], True, "F4-1: the eligibility reason")
    return [{"finding": "F4-1", "change": f"zw-csi300-hitp0-1d: p0 0.4917 (always-up) -> 0.5083 (the train-mean constant, always-down; the printed down-day share); mapped R2 {before:.6f} -> {closed:.6f} (closed form) = {bisected:.6f} (bisection); claims zw-c7 and zw-c8 added"},
            {"finding": "C4-11", "change": "the constant forecast behind p0 recorded with its basis (the training window's majority class and cumulative return)"}]


# ---------------------------------------------------------------------------------------------------------------------
# R7 regrades (v1.2 PR-5.2, ruling R7; protocol_part4.md P4-4): a stated one-period lag alone shows neither condition.
def edit_liu_epu(entry: dict[str, Any]) -> list[dict[str, Any]]:
    unit = _unit(entry, "u1")
    _expect((unit["S2"]["grade"], unit["S2"]["reason"]), ("PASS", "R7: the monthly EPU index of month p+1 forecasts the return of month p+2"), "Liu u1 S2 before F4-2")
    unit["S2"] = _grade(
        entry, "UNCLEAR",
        "R7 (v1.2 PR-5.2; protocol_part4.md P4-4): the source states only a one-period lag (the EPU index of month p+1 forecasts the return of month p+2, "
        "equation (4), page 6), which shows neither the index's release time nor any estimation window; the counted predictor is the three-component index "
        "(EPU1), built from a news index, an economic-forecaster-disagreement index and a tax-code-expiration index, whose release timing the source never "
        f"states: not shown, UNCLEAR ({REVIEW}, F4-2 and C4-4; post hoc: PR-0.5)",
        "This paper records the Three Component EPU Index as EPU1, which is used in the benchmark model")
    return [{"finding": "F4-2", "change": "u1 S2 PASS -> UNCLEAR (R7: a stated one-period lag alone; no release timing for the three-component EPU index); the unit fails PR-5.2"},
            {"finding": "C4-4", "change": "Liu (2024): the same regrade (C4-4 names Liu and Scholz)"}]


def edit_scholz(entry: dict[str, Any]) -> list[dict[str, Any]]:
    unit = _unit(entry, "u1")
    _expect((unit["S2"]["grade"], unit["S2"]["reason"]), ("PASS", "R7: every predictor enters lagged one year"), "Scholz u1 S2 before C4-4")
    unit["S2"] = _grade(
        entry, "UNCLEAR",
        "R7: a stated one-year lag alone shows neither condition; for the counted {l, sp} model (Table 2, row 27), condition (ii) is not shown: the short "
        "rate inside the term spread sp = l - r is, for 1872 to 1957, a fitted value of a regression of the Treasury-bill rate on the commercial-paper rate "
        "that can only be estimated from 1958 on (page 8), over a window the source does not state, and every 1963 to 2022 forecast rests on models fitted "
        "to those values; were that window shown to reach into the evaluation period the grade would be FAIL, and either grade fails the unit "
        f"({REVIEW}, C4-4 and F4-5; post hoc: PR-0.5)",
        "This new series is only available from 1958 onwards. Therefore, we regressed the Treasury-bill rate on the original commercial paper rate from Shiller's data and instrumented the riskfree rate from 1872 to 1957 with corresponding predicted values.")
    return [{"finding": "C4-4", "change": "u1 S2 PASS -> UNCLEAR (R7: a stated one-year lag alone; the instrumented short rate's regression window not stated); the unit fails PR-5.2"},
            {"finding": "F4-5", "change": "Scholz (2022): the same regrade, UNCLEAR (F4-5 allows FAIL under (ii); the window is not stated, so UNCLEAR; no count differs between the two)"}]


def edit_cakmakli(entry: dict[str, Any]) -> list[dict[str, Any]]:
    unit = _unit(entry, "u1")
    _expect((unit["S2"]["grade"], unit["S2"]["reason"]), ("PASS", "R7: macroeconomic variables enter with a one-month lag for their release"), "Cakmakli u1 S2 before F4-6")
    unit["S2"] = _grade(
        entry, "UNCLEAR",
        "R7: the one-month release lag (page 15: month t-1's values, typically released during month t) shows condition (i) for each series' first "
        "release, but the panel is an updated version of Stock and Watson's (2005) dataset, its values the revised vintage rather than those public at "
        "each forecast date (as part 4 graded oaw3177436021's revised FRED-MD data), and condition (ii) is not shown: outliers are found against the "
        "median value of the sample and six interquantile ranges, a filter whose window the source does not state to end before each forecast date: not "
        f"shown, UNCLEAR ({REVIEW}, F4-6, a reading of R7 the editor adopts and lists for the Overtoad; post hoc: PR-0.5)",
        "Outliers are defined as the observations that deviate from the median value of the sample by more than six interquantile ranges")
    return [{"finding": "F4-6", "change": "u1 S2 PASS -> UNCLEAR (R7 (i) shown for first releases only, the panel revised; (ii) the whole-sample outlier screen's window not shown); the unit fails PR-5.2"}]


# ---------------------------------------------------------------------------------------------------------------------
# F4-3 with C4-3 and C4-13: Feng et al. (2026), live ratings over 80 US stocks and 21 ETFs.
FENG_EFFECTS = ("feng-ta-rankic-5d", "feng-ta-rankic-10d", "feng-ta-rankic-20d")


def edit_feng(entry: dict[str, Any]) -> list[dict[str, Any]]:
    _add_claim(entry, "feng-c4", "RQ4", "The Technical Analyst rates every symbol of the universe.", "The Technical Analyst rates each symbol on a five-level scale", "Section 4 (agents and their typed outputs)")
    _add_claim(entry, "feng-c5", "RQ4", "The Technical Analyst scores the whole universe each morning.", "half of the cost is the Technical Analyst scoring the whole universe each morning.", "Appendix (sessions, latency and cost)")
    _add_claim(entry, "feng-c6", "RQ4", "The rank IC is taken over the day's scored symbols.",
               "The rank IC is the daily Spearman correlation between a signal and the market-adjusted forward return, on days with at least eight scored symbols.", "Appendix (scoring and simulation)")
    basis = (
        "PR-2.2's classes (protocol.md section 1): class 1 is individual stocks of a broader universe (all US stocks, or developed-market large "
        "capitalization stocks) and class 0 individual US large-capitalization stocks; the system's universe is 80 US stocks the source neither names nor "
        "sizes and 21 ETFs, every symbol rated and scored (claims feng-c4 to feng-c6), so the rank IC's cross-section holds funds as well as stocks. A "
        "statistic over such a cross-section is placed as its funds are (class 2 within a factor 2, class 3 within a factor 4): universe_type portfolio, "
        f"never class 0 or 1 ({REVIEW}, F4-3 and C4-3; post hoc: PR-0.5; a reading listed for the Overtoad, with the stocks-only reading, class 2 within a "
        "factor 4, and the 'anything else' reading, class 3, beside it)"
    )
    for eid in FENG_EFFECTS:
        e = _effect(entry, eid)
        _expect(e["universe_type"], "us_all_stocks", f"{eid} universe_type before F4-3")
        e["universe_type"] = "portfolio"
        e["universe_type_basis"] = basis
        e["universe"] = "the system's fixed universe of 80 US stocks (neither named nor sized) and 21 ETFs, every symbol rated and scored (see universe_type_basis and S3)"
    e20 = _effect(entry, "feng-ta-rankic-20d")
    _expect(e20["uncertainty"], {"type": "t-statistic on daily means", "note": "t = 1.2"}, "feng-ta-rankic-20d uncertainty before C4-13")
    e20["uncertainty"] = {"type": "t", "t": 1.2, "statistic_tested": "the mean daily rank IC at 20 days, the counted statistic itself (standard errors on the daily means)", "note": f"t = 1.2, as reported (Section 5.2); moved into the schema's numeric field ({REVIEW}, C4-13; post hoc: PR-0.5)"}
    return [{"finding": "F4-3", "change": "feng-ta-rankic-5d, -10d and -20d: universe_type us_all_stocks (class 1 within a factor 2) -> portfolio (class 2 within a factor 2, class 3 within a factor 4), the basis recorded; claims feng-c4 to feng-c6 added; a reading listed for the Overtoad"},
            {"finding": "C4-3", "change": "the same recode (C4-3: neither all US stocks nor individual stocks only)"},
            {"finding": "C4-13", "change": "feng-ta-rankic-20d: t = 1.2 moved from the note into the numeric field t, with the statistic it tests"}]


# ---------------------------------------------------------------------------------------------------------------------
# F4-4: Chue and Xu, the joint model's quarterly effect.
def edit_chue_xu(entry: dict[str, Any]) -> list[dict[str, Any]]:
    q, y = _effect(entry, "cx-joint-r2os-q"), _effect(entry, "cx-joint-r2os-y")
    _expect((q["headline"], q["headline_reason"]), (False, "a second horizon of the same model"), "cx-joint-r2os-q before F4-4")
    q["headline"] = True
    q["headline_reason"] = (
        "the joint model, the source's headline specification (as cx-joint-r2os-y), at one quarter: the introduction reports its one-quarter, one-year "
        "and two-year out-of-sample R2 values together, and the catalog flags every horizon of a headline specification as a headline (Martin's, "
        f"Rapach, Ringgenberg and Zhou's, Martin and Wagner's, Chen et al.'s) ({REVIEW}, F4-4; post hoc: PR-0.5)"
    )
    q["g_chosen_after_results"] = y["g_chosen_after_results"]
    q["g_basis"] = y["g_basis"]
    _add_claim(entry, "cx-c2", "RQ9", "The quarterly forecasts lag quarterly accounting variables four months, for them to become public.",
               "In the quarterly analysis, we impose a four-month gap for quarterly accounting variables to become publicly available", "Section 4 (quarterly analysis)")
    unit = _unit(entry, "u1")
    _expect(unit["S2"]["grade"], "PASS", "Chue and Xu u1 S2")
    unit["S2"] = dict(unit["S2"], reason=unit["S2"]["reason"] + f"; the quarterly forecast lags quarterly accounting variables four months for them to become public (claim cx-c2, page 14; {REVIEW}, F4-4)")
    unit["claims"] = unit["claims"] + ["cx-c2"]
    return [{"finding": "F4-4", "change": "cx-joint-r2os-q: headline false -> true (the headline joint model at one quarter; its g fields as the annual effect's); claim cx-c2 (the quarterly four-month accounting gap) added to u1's S2 reason; R4's nearest own horizon now chooses it at h 63"}]


# ---------------------------------------------------------------------------------------------------------------------
# C4-1: Stockformer (Ma, Xue, Lu and Chen).
def edit_stockformer(entry: dict[str, Any]) -> list[dict[str, Any]]:
    unit = _unit(entry, "u1")
    _expect((unit["S1"]["grade"], unit["S2"]["grade"]), ("PASS", "PASS"), "Stockformer u1 S1 and S2 before C4-1")
    _add_claim(entry, "maxue-c2", "RQ9", "Section 5.4's factor IC analysis takes the sub-dataset period of May 9 to August 2, 2023.",
               "For instance, consider the subdataset from the period of May 9, 2023, to August 2, 2023, for IC value analysis.", "Section 5.4 (factor effectiveness testing)")
    _add_claim(entry, "maxue-c3", "RQ9", "The paper calls May 9 to August 2, 2023 its test dataset (out-of-sample prediction).",
               "the test dataset (out-of-sample prediction) form May 9, 2023, to August 2, 2023.", "Table 11 (caption)")
    unit["S1"] = _grade(
        entry, "FAIL",
        "P3-1 with R2 (S1 grades how a specification's variables were chosen): Section 5.4 screens the 360 price-volume factors by their mean daily rank IC "
        "over each sub-dataset and drops every factor below 0.02 'from further analysis' (page 21); its worked example is the period May 9 to August 2, 2023 "
        "(claim maxue-c2, page 20), which Table 11 calls the test dataset (out-of-sample prediction) (claim maxue-c3, page 41): the inputs are chosen on the "
        f"reported evaluation period, FAIL ({REVIEW}, C4-1; post hoc: PR-0.5)",
        "For other price-volume factors in this subdataset, and factors in other subdatasets, IC values are analyzed in the same manner. If a factor’s mean IC is below 0.02, it is considered ineffective and excluded from further analysis.")
    unit["S2"] = _grade(
        entry, "UNCLEAR",
        "R7: condition (i) holds by observation time (daily factors observed by day T for the return from T+1 to T+2), but condition (ii) is not shown: the "
        "graph encoder's adjacency matrix is the Spearman correlation matrix of the stocks' returns (page 13), an estimate whose window the source does not "
        f"state: UNCLEAR ({REVIEW}, C4-1; post hoc: PR-0.5)",
        "By computing the Spearman correlation coefficients between the returns data of N stocks, we construct an N × N correlation matrix to serve as the adjacency matrix")
    unit["claims"] = unit["claims"] + ["maxue-c2", "maxue-c3"]
    return [{"finding": "C4-1", "change": "u1 S1 PASS -> FAIL (Section 5.4's factor screen on a period the paper calls a test set) and S2 PASS -> UNCLEAR (R7 (ii): the adjacency matrix's window not stated); claims maxue-c2 and maxue-c3 added; the unit fails PR-5.2"}]


# ---------------------------------------------------------------------------------------------------------------------
# C4-2: own-past predictors enter the own-ticker kind (PR-2.2), as the catalog codes Fischer and Krauss and like sources.
def edit_fons(entry: dict[str, Any]) -> list[dict[str, Any]]:
    e = _effect(entry, "fons-lstm-hit-1d")
    _expect(e["kinds"], ["cross-sectional"], "fons-lstm-hit-1d kinds before C4-2")
    e["kinds"] = ["own-ticker", "cross-sectional"]
    e["kind_reason"] = (
        "each stock's own past 240 daily returns predict whether its next-day return is above the day's median across the constituents: own-ticker "
        "predictors and a cross-sectional target, so the specification enters both kinds (PR-2.2: a specification enters every kind its predictors belong "
        "to), as the catalog codes Fischer and Krauss (2018), whose design this source follows, Krauss, Do and Huck (2017) and part 4's Stockformer and "
        f"STRATA ({REVIEW}, C4-2; post hoc: PR-0.5)"
    )
    return [{"finding": "C4-2", "change": "fons-lstm-hit-1d: kinds [cross-sectional] -> [own-ticker, cross-sectional] (own past returns; PR-2.2, as like sources)"}]


def edit_lin_chart(entry: dict[str, Any]) -> list[dict[str, Any]]:
    e = _effect(entry, "lcc-all-rankic")
    _expect(e["kinds"], ["cross-sectional"], "lcc-all-rankic kinds before C4-2")
    e["kinds"] = ["own-ticker", "cross-sectional"]
    e["kind_reason"] = (
        "each stock's own standardized price-volume chart (its own past prices, turnover and indicators) gives its upward probability, scored by the "
        "cross-sectional rank IC: own-ticker predictors and a cross-sectional statistic, so both kinds (PR-2.2), as the catalog codes Fischer and Krauss "
        f"(2018) and part 4's STRATA ({REVIEW}, C4-2; post hoc: PR-0.5). The result review could not re-fetch this source (its only admitted route failed "
        "TLS for lane F4, 2026-12-10), so its excerpts rest on the line's own fetch"
    )
    return [{"finding": "C4-2", "change": "lcc-all-rankic: kinds [cross-sectional] -> [own-ticker, cross-sectional] (each stock's own chart; PR-2.2, as like sources); lane F4 could not re-fetch it (TLS), noted"}]


# ---------------------------------------------------------------------------------------------------------------------
# F4-7: Antolin-Diaz, Petrella and Rubio-Ramirez: the fetched working paper's own identifier and both printed author lists.
APR_URL = "https://documentos.fedea.net/pubs/dt/2021/dt2021-14.pdf"
APR_TITLE = "Dividend Momentum and Stock Return Predictability: A Bayesian Approach"


def edit_apr(entry: dict[str, Any]) -> list[dict[str, Any]]:
    _expect([i["type"] for i in entry["identifiers"]], ["doi"], "APR identifiers before F4-7")
    pages = V.pages_of(entry["raw_key"])
    cover, title_page = C.normalise(pages[0]).casefold(), C.normalise(pages[1]).casefold()
    # The title page prints the accented names with combining marks after a dotless i, so it is checked on unaccented parts.
    for name, page in (("Hernández-Pizarro", cover), ("Petrella", cover), ("Antol", title_page), ("Petrella", title_page), ("Rubio-Ram", title_page)):
        if C.normalise(name).casefold() not in page:
            raise SystemExit(f"F4-7: {name} not on the expected page")
    _expect(C.normalise("Hernández-Pizarro").casefold() in title_page, False, "F4-7: Hernandez-Pizarro absent from the title page")
    doi = entry["identifiers"][0]
    doi["role"] = (
        "published version (The Review of Financial Studies): not fetched. Its first author, Antolín-Díaz, is the first author on the fetched working "
        "paper's own title page (PDF page 2), not on FEDEA's series cover (PDF page 1); the identifier check compares this DOI's record, and the fetched "
        f"version is identified by the URL below ({REVIEW}, F4-7; post hoc: PR-0.5)"
    )
    entry["identifiers"].append({
        "type": "url", "value": APR_URL, "title": APR_TITLE, "first_author": "Antolín-Díaz", "year": 2021,
        "role": ("fetched version: FEDEA Documento de Trabajo 2021/14 (November 2021), an OpenAlex-listed RePEc location of W3212540499; its own title page "
                 "(PDF page 2, dated October 4, 2021) names Juan Antolín-Díaz, Ivan Petrella and Juan F. Rubio-Ramírez, the article's authors; FEDEA's "
                 f"series cover (PDF page 1) names Ivan Petrella, Helena Hernández-Pizarro and Juan F. Rubio-Ramírez ({REVIEW}, F4-7)"),
    })
    names = [a["name"] for a in entry["authors"]]
    _expect(names, ["Ivan Petrella", "Helena Hernández-Pizarro", "Juan F. Rubio-Ramírez"], "APR authors before F4-7")
    entry["authors"] = [{"name": "Juan Antolín-Díaz", "name_basis": "paper (the working paper's own title page, PDF page 2; OpenAlex's authorship record of W3212540499 names him first)", "orcid": None, "orcid_basis": "none found (OpenAlex's authorship record carries none)"}] + entry["authors"]
    entry["authors"][2]["name_basis"] = "paper (FEDEA's series cover, PDF page 1, only; kept for PR-5.3: the union of the two printed lists is the conservative choice, protocol_part3.md P3-6)"
    entry["author_group"] = ["Antolín-Díaz"] + entry["author_group"]
    entry["citation"] = (
        "Antolín-Díaz, J., Petrella, I. and Rubio-Ramírez, J. F. (2026). Dividend Momentum and Stock Return Predictability: A Bayesian Approach. The "
        "Review of Financial Studies (the fetched version: FEDEA Documento de Trabajo 2021/14, November 2021, whose title page names the same three authors "
        "and whose series cover names Petrella, Hernández-Pizarro and Rubio-Ramírez)."
    )
    return [{"finding": "F4-7", "change": "a URL identifier for the fetched FEDEA working paper (title page: Antolín-Díaz, Petrella, Rubio-Ramírez; 2021); the DOI marked published version, not fetched; authors the union of the title page's and the series cover's lists (Antolín-Díaz added) for PR-5.3"}]


# ---------------------------------------------------------------------------------------------------------------------
# F4-9: Pallavi, the printed author beside Crossref's "-".
def edit_pallavi(entry: dict[str, Any]) -> list[dict[str, Any]]:
    ident = entry["identifiers"][0]
    _expect((ident["type"], ident["first_author"]), ("doi", "-"), "pallavi identifier before F4-9")
    if "pallavi" not in C.normalise(_first_page(entry["raw_key"])).casefold():
        raise SystemExit("F4-9: the printed author is not on the first page")
    ident["first_author_printed"] = "Pallavi"
    ident["first_author_printed_check"] = f"'Pallavi' occurs on page 1 of the extraction (checked by util/ad-hoc/2026-12-10_lmu_reeval_l1_review4_edits.py; {REVIEW}, F4-9): the identifier check itself compares Crossref's '-' with the recorded '-', so it checks no name"
    return [{"finding": "F4-9", "change": "the identifier records the printed first author (Pallavi), checked on the PDF's first page, beside Crossref's '-'"}]


# ---------------------------------------------------------------------------------------------------------------------
# F4-10 and F4-11: provenance_v12 (protocol_part4.md P4-6).
def _econstor_stamp(entry: dict[str, Any]) -> list[dict[str, Any]]:
    prov = entry["provenance_v12"]
    page = _first_page(entry["raw_key"])
    handles = [w for w in page.split() if w.startswith("https://hdl.handle.net/10419/")]
    if "This Version is available at:" not in page or not handles:
        raise SystemExit(f"{entry['key']}: no EconStor cover line on page 1")
    old = prov["download_stamp"]
    prov["download_stamp"] = f"EconStor cover page: 'This Version is available at: {handles[0]}'"
    out = [{"finding": "F4-10", "change": f"provenance_v12.download_stamp '{old}' -> the EconStor cover's 'This Version is available at' line (as recorded for part 4's other EconStor copies)"}]
    if entry["key"] == "oaw3121403382":
        prov["basis"] = prov["basis"] + f"; the route's bytes are not stable: the result review's re-fetch of the same URL (2026-12-10) had another sha256 ({JANK_REFETCH_SHA256_PREFIX}...) while every excerpt occurs in it, so the stored sha256 is this fetch's ({REVIEW}, F4-10)"
        out[0]["change"] += "; the route's regenerated bytes noted"
    return out


def _route(entry: dict[str, Any]) -> list[dict[str, Any]]:
    prov = entry["provenance_v12"]
    old = prov["route"]
    if old in ROUTE_VOCABULARY:
        return []
    if old not in ROUTE_MAP:
        raise SystemExit(f"{entry['key']}: route {old!r} has no mapping")
    prov["route"] = ROUTE_MAP[old]
    prov["basis"] = prov["basis"] + f"; route as first recorded: '{old}' ({REVIEW}, F4-11: protocol_part4.md P4-6's vocabulary)"
    return [{"finding": "F4-11", "change": f"provenance_v12.route '{old}' -> '{prov['route']}' (P4-6's vocabulary; the qualifier kept in basis)"}]


# ---------------------------------------------------------------------------------------------------------------------
# F4-12: Gao, Gu and Koedijk, S2's reason and excerpt (the grade stands).
def edit_gao(entry: dict[str, Any]) -> list[dict[str, Any]]:
    unit = _unit(entry, "u1")
    _expect(unit["S2"]["grade"], "PASS", "Gao u1 S2 before F4-12")
    if not unit["S2"]["reason"].startswith("R7: a survey index SENTIX publishes as it collects it"):
        raise SystemExit("F4-12: unexpected S2 reason")
    unit["S2"] = _grade(
        entry, "PASS",
        "R7 (i) by observation time: the monthly institutional sentiment index is the average of the weekly sentiment levels within month t, every one "
        "observed before month t+1's return it forecasts; (ii): the only estimate it depends on is the full-sample standardization, an affine rescaling that "
        "leaves a recursive OLS forecast with an intercept unchanged (S1's reason), so no estimate uses later data in effect "
        f"({REVIEW}, F4-12: the earlier reason's publication claim is not in the source; post hoc: PR-0.5)",
        "We, therefore, transform the weekly SINS into a monthly index by taking the average of weekly sentiment levels within a given month.")
    return [{"finding": "F4-12", "change": "u1 S2 reason and excerpt replaced (the weekly-average construction, page 7; the standardization's invariance); the grade stays PASS"}]


# File stem -> its edits, in the findings' order; every stem is edited once, its edits applied in turn.
EDITS: dict[str, list[Callable[[dict[str, Any]], list[dict[str, Any]]]]] = {
    "p4x_oaw7224317465": [edit_zhang_csi300],
    "p4k_oaw4403341513": [edit_liu_epu],
    "p4f_oaw7223374977": [edit_feng],
    "p4k_oaw4283784718": [edit_chue_xu],
    "p4k_oaw4289521096": [edit_scholz],
    "p4k_oaw2107094664": [edit_cakmakli],
    "p4k_oaw3212540499": [edit_apr],
    "p3s1_pallavi2022sp500": [edit_pallavi],
    "p4k_oaw3093968402": [edit_gao],
    "p4k_oaw4390897246": [edit_stockformer],
    "p4f_oaw3096607841": [edit_fons],
    "p4k_lin2025chart": [edit_lin_chart],
}


def _backup(path: Path, sub: str) -> Path:
    """The file as this script first found it (written once; every run starts from it)."""
    dest = BACKUP / sub / path.name
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(path.read_bytes())
    return dest


def _as_delivered(path: Path) -> dict[str, Any]:
    """A cat file as part 4 delivered it: its backup where this script made one, else the file itself."""
    source = BACKUP / "cat" / path.name
    with open(source if source.exists() else path, encoding="utf-8") as handle:
        return json.load(handle)


def plan() -> dict[str, list[Callable[[dict[str, Any]], list[dict[str, Any]]]]]:
    """Every stem's edits: the findings' entries, the EconStor stamps (F4-10) and every route outside P4-6's vocabulary
    (F4-11), found on the catalog as delivered."""
    out = {stem: list(fns) for stem, fns in EDITS.items()}
    for stem in ECONSTOR_STEMS:
        out.setdefault(stem, []).append(_econstor_stamp)
    for path in sorted(CAT.glob("*.json")):
        entry = _as_delivered(path)
        prov = entry.get("provenance_v12")
        if isinstance(prov, dict) and prov.get("route") not in ROUTE_VOCABULARY:
            out.setdefault(path.stem, []).append(_route)
    return out


def edit_stem(stem: str, fns: list[Callable[[dict[str, Any]], list[dict[str, Any]]]], utc: str) -> list[dict[str, Any]]:
    with open(_backup(CAT / f"{stem}.json", "cat"), encoding="utf-8") as handle:
        entry = json.load(handle)
    if (DRAFT / f"{stem}.json").exists():
        _backup(DRAFT / f"{stem}.json", "draft")
    if entry.get("review4_edits"):
        raise SystemExit(f"{stem}: the backup already carries review4_edits")
    changes = []
    for fn in fns:
        changes += fn(entry)
    if not changes:
        raise SystemExit(f"{stem}: no change")
    entry["review4_edits"] = [{"finding": c["finding"], "utc": utc, "by": BY, "change": c["change"], "post_hoc": True, "rule": RULE_POST_HOC} for c in changes]
    text = json.dumps(entry, indent=2, ensure_ascii=False) + "\n"
    (CAT / f"{stem}.json").write_text(text, encoding="utf-8")
    if (DRAFT / f"{stem}.json").exists():
        (DRAFT / f"{stem}.json").write_text(text, encoding="utf-8")
    return [{"source_id": entry["key"], "file_stem": stem, "finding": c["finding"], "change": c["change"]} for c in changes]


def main() -> int:
    prereg = C.check_prereg()
    if C.sha256_file(PROTOCOL) != PROTOCOL_SHA256:
        raise SystemExit(f"{C.rel(PROTOCOL)} changed since part 4 recorded it ({PROTOCOL_SHA256}): refusing")
    EDITOR.mkdir(parents=True, exist_ok=True)
    if not FIRST_UTC.exists():
        FIRST_UTC.write_text(C.utc_now() + "\n", encoding="utf-8")
    utc = FIRST_UTC.read_text(encoding="utf-8").strip()
    edits = plan()
    record: list[dict[str, Any]] = []
    for stem, fns in edits.items():
        record += edit_stem(stem, fns, utc)
    by_finding: dict[str, int] = {}
    for row in record:
        by_finding[row["finding"]] = by_finding.get(row["finding"], 0) + 1
    C.write_json(REPORT, {"prereg": prereg, "utc": utc, "protocol_part4_sha256": PROTOCOL_SHA256, "entries_edited": len(edits), "changes_by_finding": dict(sorted(by_finding.items())), "changes": record,
                          "note": "every change post hoc (PR-0.5): made at the part-4 result review after the counts were read; counts only, no PES value, no E5 verdict"})
    print(f"review4: {len(edits)} entries edited, {len(record)} changes ({dict(sorted(by_finding.items()))}); report {C.rel(REPORT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
