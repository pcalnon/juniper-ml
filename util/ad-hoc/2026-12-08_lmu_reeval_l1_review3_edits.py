#!/usr/bin/env python3
"""
Line L1, part 3's result review: the editor's catalog edits (findings F3-1, F3-3 to F3-5, C3-1 to C3-5 and C3-14), every
change labeled post hoc (PR-0.5: made at the review, after the counts were read).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-08
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L1 part 3's result review: PR-2.2, PR-2.3, PR-5.2, PR-5.3)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l1_common.py; util/ad-hoc/2026-12-03_lmu_reeval_l1_verify_citations.py;
         util/ad-hoc/2026-12-07_lmu_reeval_l1_part3_regrade.py; util/ad-hoc/2026-12-03_lmu_reeval_l1_build.py;
         util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_scenarios.py;
         reports/2026-12-03_lmu-skill-reevaluation/l1/protocol_part3.md; tmp/reeval/briefs/L1P3_EDITOR.md;
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md

Run with ``python -I -B`` (it reads the fetched extractions, which are untrusted data), AFTER
util/ad-hoc/2026-12-07_lmu_reeval_l1_part3_regrade.py and again after any re-run of it (that script rebuilds part 1's
and part 2's entries from its own backups); then run the build. Idempotent: every file it changes (per-source files
under tmp/reeval/l1/cat/ and draft/, and tmp/reeval/l1/part3/regrade_edits.json) is backed up once to
tmp/reeval/l1/editor_p3/backup/, every run starts from that backup and keeps its first run's UTC, so a second run writes
the same bytes. Before it changes a field it checks the value part 3 left there, and every excerpt it adds is located on
its page in the source's own extraction (the run stops otherwise).

What it does (the lanes' findings: reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p3/):
- F3-1: Wang (2026)'s two effects become R2 values against the historical mean, computed under protocol_part3.md's P3-3
  from the RMSEs Table 2 prints for LASSO and the historical mean on the same pooled rows (two algebraic forms, and the
  ratio of the two printed R2 values against the zero forecast as a third check); they are no longer (O1) records.
- C3-1 to C3-4, like sources graded alike from the rules' text: Becker and Leschinski's S2 UNCLEAR (P3-1, as
  Kharitonov and Algazinov's); Mandal's S3 FAIL (protocol.md, as Park's and Marković and Dukić's); Jiang, Lee, Martin and
  Zhou's S2 UNCLEAR (P3-5, as part 3 graded Mandal's lexicon); Chen et al.'s S1 kept PASS with its reason stated against
  the source's own statement (as every pretrained model part 3 screened), and the per-vintage S2 reading (p3-f) marked
  post hoc in the three entries it governs.
- C3-5: every grade and signal kind part 3 changed after its first trial build had been read (2026-12-07T23:46:34Z)
  labeled post hoc with its time, in the entries and in regrade_edits.json, which the build copies into
  regrade_part3.json, with this script's own changes beside them.
- C3-14: Becker and Leschinski's two ORCIDs (OpenAlex, P3-6's third basis).
- F3-3, F3-4: for every copy retrieved from an author's own site or a third-party host, the serving host, its owner (or
  that none is named) and whether an admitted route lists the same report; the entries are kept, flagged.
- F3-5: for the three medians over an even number of specifications, the value in both orders.

Each edited entry gains a ``review3_edits`` list ({finding, utc, change, post_hoc}). It computes no PES value and no E5
verdict, and compares nothing with any SESOI.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import math
import sys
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
BY = "L1P3-editor"
CAT = C.L1_TMP / "cat"
DRAFT = C.L1_TMP / "draft"
PART3 = C.L1_TMP / "part3"
EDITOR = C.L1_TMP / "editor_p3"
BACKUP = EDITOR / "backup"
FIRST_UTC = EDITOR / "review3_first_utc.txt"
REPORT = EDITOR / "review3_edits_report.json"
PROTOCOL = C.OUT / "protocol_part3.md"
PROTOCOL_SHA256 = "0f2ed806675932c21e64a9f089ea5cbe9f133dc94a9f64cf3f302fdebe06eee9"
FIRST_TRIAL_BUILD = "2026-12-07T23:46:34Z"
RULE_POST_HOC = "post hoc (PR-0.5): made at the part-3 result review, after the counts were read"
LANE_C3_OPENALEX = Path("tmp/reeval-l1-review-p3/lane-C3/net/openalex_becker2018.json")
LANE_C3_OPENALEX_SHA256 = "d0c1c0812a63f44e8c5b9d817eada1b7e877c4940dabd1c2202ed624c9f7ac90"


def _locate(raw_key: str, excerpt: str) -> int:
    """The first page of the source's extraction holding the excerpt (whitespace and quotes normalized, as the verify
    script reads it); the run stops if it is absent or over 50 words."""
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


def _signed_square(x: float) -> float:
    """v1.1 PR-2.3, ruling (a) of 2026-12-04T01:35:00Z: a mapped correlation's square keeps its sign."""
    return math.copysign(x * x, x)


def _median(values: list[float]) -> float:
    ordered = sorted(values)
    mid = len(ordered) // 2
    return ordered[mid] if len(ordered) % 2 else 0.5 * (ordered[mid - 1] + ordered[mid])


# ---------------------------------------------------------------------------------------------------------------------
# F3-1: Wang (2026), Table 2 (page 6): RMSEs in percent of LASSO and the historical mean on the same pooled rows.
WANG_TABLE2 = {
    "wang-lasso-r2zero-1d": {
        "h": 1, "model": 1.1306, "mean": 1.1305, "r2_zero_model": 0.0011, "r2_zero_mean": 0.0013,
        "cells": "1 Historical mean 1.1305 0.7935 0.0013 -0.715 0.4745 -0.624 0.5329 1 ARIMA 1.1537 0.8120 -0.0402 2.754 0.0059 2.689 0.0072 1 LASSO 1.1306 0.7935 0.0011",
    },
    "wang-lasso-r2zero-22d": {
        "h": 22, "model": 4.4973, "mean": 4.5387, "r2_zero_model": 0.0633, "r2_zero_mean": 0.0460,
        "cells": "22 Historical mean 4.5387 3.4996 0.0460 -2.901 0.0037 -1.129 0.2589 22 ARIMA 4.5308 3.4978 0.0493 -2.855 0.0043 -1.109 0.2673 22 LASSO 4.4973 3.4872 0.0633",
    },
}
HALF_UNIT = 5e-5  # half of the last printed digit of Table 2's RMSEs


def wang_r2(m: float, b: float) -> tuple[float, float, list[float]]:
    """P3-3 with RMSEs: 1 - (m/b)^2 and (b^2 - m^2)/b^2, which must agree to 1e-12; and the range the printed rounding
    allows."""
    one, two = 1.0 - (m / b) ** 2, (b * b - m * m) / (b * b)
    if abs(one - two) > 1e-12:
        raise SystemExit(f"P3-3 forms disagree: {one} vs {two}")
    low = 1.0 - ((m + HALF_UNIT) / (b - HALF_UNIT)) ** 2
    high = 1.0 - ((m - HALF_UNIT) / (b + HALF_UNIT)) ** 2
    return one, two, [low, high]


def edit_wang2026sector(entry: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for eid, row in WANG_TABLE2.items():
        e = _effect(entry, eid)
        _expect((e["metric"], e["value"], e.get("o1_lower_bound")), ("oos_r2_vs_zero", row["r2_zero_model"], False), f"{eid} before F3-1")
        one, two, rounding = wang_r2(row["model"], row["mean"])
        check = 1.0 - (1.0 - row["r2_zero_model"]) / (1.0 - row["r2_zero_mean"])
        if abs(one - check) > 2e-4:
            raise SystemExit(f"{eid}: P3-3's value {one} and the ratio of the printed R2 values against zero {check} disagree beyond rounding")
        value = round(one, 6)
        old_value, old_text, old_basis = e["value"], e["value_text"], e.get("o1_basis")
        e["metric"] = "oos_r2_vs_hist_mean"
        e["value"] = value
        e["value_text"] = (
            f"LASSO's out-of-sample R2 against the historical mean on the same pooled rows, {100 * one:.3f}%, computed under protocol_part3.md's P3-3 "
            f"(ruling (h)) from Table 2's RMSEs in percent: 1 - ({row['model']} / {row['mean']})^2 = {one:.6f} (the printed rounding allows "
            f"{100 * rounding[0]:.3f}% to {100 * rounding[1]:.3f}%); the ratio of the two printed R2 values against the zero-return forecast gives "
            f"1 - (1 - {row['r2_zero_model']}) / (1 - {row['r2_zero_mean']}) = {check:.6f} (the result review, part 3: F3-1). As reported: {old_text}"
        )
        e["computed_from_reported"] = "R2 computed by L1 from Table 2's reported RMSEs of LASSO and the historical mean on the same pooled rows (ruling (h), protocol_part3.md P3-3; the result review, part 3: F3-1)"
        e["h_arithmetic"] = {
            "loss": "RMSE", "scale": "percent (Table 2's note: RMSE and MAE are in percent)", "model": row["model"], "mean": row["mean"], "statistic": "single",
            "rows": f"Table 2 at h = {row['h']}: the same pooled out-of-sample rows (every sector-date observation of the eleven sector ETFs, expanding window) for every model and benchmark",
            "locator": "Table 2 (page 6)", "forms": {"one_minus_ratio_squared": one, "difference_over_mean_squared": two}, "rounding_range": rounding,
            "check_from_printed_r2_vs_zero": check,
        }
        e["table_cells"] = row["cells"]
        e["table_page"] = _locate(entry["raw_key"], row["cells"])
        e["uncertainty"] = dict(e["uncertainty"], note=e["uncertainty"].get("note", "") + "; these tests are against the zero-return forecast: none is a bound of the R2 against the historical mean")
        e.pop("o1_lower_bound", None)
        e.pop("o1_basis", None)
        out.append({"finding": "F3-1", "change": f"effect {eid}: metric oos_r2_vs_zero -> oos_r2_vs_hist_mean, value {old_value} -> {value} (P3-3 from Table 2's RMSEs, LASSO {row['model']} and the historical mean {row['mean']}, page 6; two forms agree to 1e-12); o1_lower_bound False and o1_basis removed (an (h) value is not an (O1) record; part 3's basis read: {old_basis})"})
    five = next(s for s in entry["statistics_not_mapped"] if s["statistic"].startswith("five-day horizon R2"))
    one5, _, rounding5 = wang_r2(2.4300, 2.4292)
    five["reason"] = (
        "between the 1- and 22-day effects recorded; not cataloged as an effect. Under P3-3 Table 2's 5-day row gives LASSO's R2 against the "
        f"historical mean, 1 - (2.4300 / 2.4292)^2 = {one5:.6f} (rounding {rounding5[0]:.6f} to {rounding5[1]:.6f}); the result review's F3-1 proposed "
        "adding it (class 2 at h 3, 5 and 10, class 3 at h 2: Wang's counted effect would be class 2 at h 3 and 10 and one market-wide effect added at "
        "h 5, no cell's state changing); the editor's brief mapped the two cataloged effects only"
    )
    out.append({"finding": "F3-1", "change": f"statistics_not_mapped, the 5-day row: its P3-3 value ({one5:.6f}) and what adding it would move recorded; not added as an effect"})
    return out


# ---------------------------------------------------------------------------------------------------------------------
BECKER_U1_S2 = (
    "P3-1 (the result review, part 3: C3-1; post hoc): the counted logistic regression's seven inputs (Table 11) include the VIX return, the "
    "variance premium and the third principal component (curvature) of the yield curve. Whether their day-t values were available at the 3:55pm "
    "forecast time is not stated (the paper cuts daily returns at the 3:55pm prices; the VIX's and the bonds' times are not given), the variance "
    "premium's conditional variance comes from a HAR model (footnote 3) and the components from US bonds of over 40 maturities, with no estimation "
    "window stated for either: inputs whose availability is not stated, UNCLEAR, graded as Kharitonov and Algazinov's news without an intraday time "
    "and as Gu, Kelly and Xiu's macroeconomic predictors without a stated lag. Part 3 kept part 2's PASS on 'no stated input is unavailable at the "
    "forecast date', which is FAIL's test, not PASS's (PASS needs every input shown available at forecast time)"
)
BECKER_U2_S2 = (
    "P3-1 (the result review, part 3: C3-1; post hoc): the median's counted specification is the six classifiers it is taken over, so its S2 is "
    "the worst among them: four of the six include the variance premium and the curvature of the yield curve (Table 2), inputs whose "
    "availability at the 3:55pm forecast time and whose estimation windows are not stated, as u1's: UNCLEAR"
)
MANDAL_S3 = (
    "protocol.md S3 (the result review, part 3: C3-2; post hoc): two large-capitalization stocks named in a 2026 paper, NVIDIA and JPMorgan "
    "Chase, with no stated selection rule, evaluated over 2019-2020 on prices from December 2016: stocks chosen with knowledge of their survival "
    "and later standing and used back in time (protocol.md's FAIL: survivors used back in time), graded as Park's ten hand-named large "
    "caps and Marković and Dukić's AAPL (both FAIL). A set drawn from a stated source without a stated rule and not named, as Kharitonov and "
    "Algazinov's 43 large caps, stays UNCLEAR. Part 2 and part 3 had graded it UNCLEAR ('nothing shows selection on later survival or performance, nothing "
    "excludes it')"
)
JLMZ_S2 = (
    "P3-5, applied as part 3 applied it to Mandal's VADER lexicon (the result review, part 3: C3-3; post hoc): the counted index measures tone "
    "with the Loughran and McDonald (2011) word lists, a lexicon published in 2011, after the 2007:01 start of the forecast evaluation period, and no "
    "fetched source states the span of the filings the lists were built from: a model released after the evaluation period began whose cut-off "
    "no fetched source states, UNCLEAR. Whether a lexicon is a pretrained model under ruling (i) at all is a reading put to the Overtoad (the "
    "editor's RULINGS_NEEDED.txt); the other inputs, filing and call tone dated within the month, were public at filing"
)
CHEN_S1 = (
    "P3-1 (re-examined at the result review, part 3: C3-4; post hoc; grade unchanged): the source states that its PIT label covers the training "
    "data only and that the architecture and released parameters were not available at the historical forecast dates. P3-1's S1 asks how the "
    "specification was chosen, not when it became available: the states are re-estimated on expanding samples (annual vintages), the architectures "
    "are Chronos's and TimesFM's with their hyperparameters following the original model specifications, fixed in advance (rahimikia2025: claim "
    "rahimikia-p3r-c1), and nothing is fitted or tuned on this evaluation (released parameters used directly), so PASS, graded as every pretrained "
    "model part 3 screened (Kelly et al.'s and Yan et al.'s vintages, Upadhyay's, Rahimikia et al.'s, Wan et al.'s and Huang's units: S1 PASS). "
    "Whether a specification whose architecture and parameters postdate the forecast dates can pass S1 at all is put to the Overtoad with p3-f "
    "(RULINGS_NEEDED.txt); read that way, this unit would be UNCLEAR and fail"
)
P3F_NOTE = (
    " [the result review, part 3: C3-4; post hoc: this per-forecast reading (p3-f) was confirmed by P3-A at integration (2026-12-08T00:50:47Z), "
    "after trial builds had been read; read whole-period, as P3-5's text ('before the evaluation period begins') reads it, the training data "
    "reach into the evaluation period and S2 would FAIL]"
)


def edit_becker2018(entry: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for uid, reason, excerpt in (
        ("u1", BECKER_U1_S2, "S&P 500 Return VIX Return Variance Premium Level Third PC (Curvature) Stock Return 5-Day Moving Average Return A/O Oscillator"),
        ("u2", BECKER_U2_S2, "Four out of six models include the log-realized variance, the variance premium, and the curvature of the yield curve."),
    ):
        unit = _unit(entry, uid)
        _expect(unit["S2"]["grade"], "PASS", f"becker2018 {uid} S2 before C3-1")
        unit["S2_superseded_review3"] = unit["S2"]
        unit["S2"] = _grade(entry, "UNCLEAR", reason, excerpt)
        out.append({"finding": "C3-1", "change": f"screen_v11 {uid} S2 PASS -> UNCLEAR (P3-1: inputs whose availability at the 3:55pm forecast time and whose estimation windows are not stated; part 3's grade kept as S2_superseded_review3); the unit now fails"})
    out += _becker_orcids(entry)
    out += _median_orders(entry, "bl-median6-hr-d")
    return out


def _becker_orcids(entry: dict[str, Any]) -> list[dict[str, Any]]:
    """C3-14: P3-6's ORCID basis order (the paper, Crossref, OpenAlex) gives OpenAlex's two ORCIDs (W2900321929), read
    from the record the result review's lane C3 fetched (its sha256 checked); no group changes."""
    path = C.REPO / LANE_C3_OPENALEX
    if C.sha256_file(path) != LANE_C3_OPENALEX_SHA256:
        raise SystemExit(f"{LANE_C3_OPENALEX}: sha256 differs from the lane's record")
    with open(path, encoding="utf-8") as handle:
        record = json.load(handle)
    record = record.get("body", record)
    orcids = {a["author"]["display_name"]: (a["author"].get("orcid") or "").rsplit("/", 1)[-1] for a in record["authorships"]}
    _expect(record["id"], "https://openalex.org/W2900321929", "OpenAlex work id")
    out = []
    for author in entry["authors"]:
        _expect(author.get("orcid"), None, f"becker2018 {author['name']} ORCID before C3-14")
        author["orcid"] = orcids[author["name"]]
        author["orcid_basis"] = f"openalex (W2900321929; the record the part-3 result review's lane C3 fetched, sha256 {LANE_C3_OPENALEX_SHA256[:12]}...: C3-14); no ORCID printed and no DOI"
        out.append({"finding": "C3-14", "change": f"authors: {author['name']} ORCID {author['orcid']} (basis openalex, P3-6's third basis); no independent group changes"})
    return out


def edit_mandal2026(entry: dict[str, Any]) -> list[dict[str, Any]]:
    s3 = entry["screen_v11"]["S3"]
    _expect(s3["grade"], "UNCLEAR", "mandal2026 S3 before C3-2")
    entry["screen_v11"]["S3_superseded_review3"] = s3
    entry["screen_v11"]["S3"] = _grade(entry, "FAIL", MANDAL_S3, "Using 4,843 headlines and daily prices for NVIDIA (NVDA) and JPMorgan Chase (JPM)")
    return [{"finding": "C3-2", "change": "screen_v11 S3 UNCLEAR -> FAIL (protocol.md: hand-named current large caps carried back, graded as park2026joint and markovic2026aapl; part 3's grade kept as S3_superseded_review3); its unit now fails"}]


def edit_jlmz2019(entry: dict[str, Any]) -> list[dict[str, Any]]:
    unit = _unit(entry, "u1")
    _expect(unit["S2"]["grade"], "PASS", "jlmz2019 u1 S2 before C3-3")
    unit["S2_superseded_review3"] = unit["S2"]
    unit["S2"] = _grade(entry, "UNCLEAR", JLMZ_S2, "Using the standard dictionary method and the Loughran and McDonald (2011) financial and accounting dictionaries, we measure textual tone")
    out = [{"finding": "C3-3", "change": "screen_v11 u1 S2 PASS -> UNCLEAR (P3-5 as applied to Mandal's VADER: the Loughran and McDonald (2011) lexicon was released after the 2007:01 evaluation start, its cut-off not stated in any fetched source; part 3's grade kept as S2_superseded_review3); the unit now fails"}]
    return out + _provenance(entry)


def edit_chen2026lookahead(entry: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for uid in ("u1", "u2"):
        unit = _unit(entry, uid)
        _expect((unit["S1"]["grade"], unit["S2"]["grade"]), ("PASS", "PASS"), f"chen2026lookahead {uid} S1, S2 before C3-4")
        unit["S1_superseded_review3"] = unit["S1"]
        unit["S1"] = _grade(entry, "PASS", CHEN_S1, "The PIT designation refers only to the timing of the model's training data. The model architecture and released parameters were not available at the historical forecast date.")
        unit["S2"] = dict(unit["S2"], reason=unit["S2"]["reason"] + P3F_NOTE)
        out.append({"finding": "C3-4", "change": f"screen_v11 {uid} S1 PASS kept, its reason re-examined against the source's statement that the architecture and released parameters postdate the forecast dates (P3-1 grades how they were chosen; part 3's reason kept as S1_superseded_review3); S2's per-forecast reading (p3-f) marked post hoc"})
    out.append({"finding": "C3-5", "change": "label: the per-forecast S2 reading (p3-f), first graded by P3-S1, was confirmed by P3-A at integration (2026-12-08T00:50:47Z) after trial builds had been read: post hoc; read whole-period the units fail and the market-wide cells lose one effect and one group at h 10 to 63, no state changing (as part 3 delivered the catalog)"})
    return out


def edit_per_vintage(entry: dict[str, Any]) -> list[dict[str, Any]]:
    """C3-4 (c): Kelly et al.'s and Yan et al.'s u1 S2 PASS rest on the per-vintage reading p3-f names for Chen et al."""
    unit = _unit(entry, "u1")
    _expect(unit["S2"]["grade"], "PASS", f"{entry['key']} u1 S2 before C3-4")
    unit["S2"] = dict(unit["S2"], reason=unit["S2"]["reason"] + " [the result review, part 3: C3-4; post hoc: graded per vintage, the reading p3-f names for chen2026lookahead; read whole-period it would FAIL; no effect of this source is counted either way]")
    return [{"finding": "C3-4", "change": "screen_v11 u1 S2 PASS kept; its reason marks the per-vintage reading (p3-f) it rests on, post hoc; no count moves (the source has no counted effect)"}]


def edit_rahimikia2025(entry: dict[str, Any]) -> list[dict[str, Any]]:
    claim = {
        "id": "rahimikia-p3r-c1", "rq": "RQ8",
        "text": "The finance-native TSFM states' hyperparameters follow the original model specifications (Chronos, TimesFM) unless the source states otherwise, fixed in advance rather than chosen on an evaluation; the scaled-down TimesFM variants reduce the core Transformer hyperparameters proportionally, for computational reasons.",
        "excerpt": "Unless explicitly stated otherwise, TSFM hyperparameters follow the original model specifications.",
        "locator": "Section 5.1 (U.S. Evidence and Motivation for Finance-Native Pre-Training)",
    }
    if any(c["id"] == claim["id"] for c in entry["claims"]):
        raise SystemExit("rahimikia2025: claim rahimikia-p3r-c1 exists in the backup")
    entry["claims"].append(dict(claim, page=_locate(entry["raw_key"], claim["excerpt"]), added_by=BY))
    return [{"finding": "C3-4", "change": "claim rahimikia-p3r-c1 added (the basis of chen2026lookahead's S1: the TSFM hyperparameters follow the original model specifications)"}]


# ---------------------------------------------------------------------------------------------------------------------
# C3-5: what part 3 changed after its first trial build had been read (2026-12-07T23:46:34Z), from the entries'
# part3_edits and tmp/reeval/l1/LOG.md; "moved" is what the change moved in part 3's catalog as delivered (checked by
# util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_scenarios.py).
POST_HOC_PART3 = [
    {"source": "gkx2020", "unit": "u1", "field": "S2", "old": "PASS", "new": "UNCLEAR", "utc": "2026-12-07T23:51:00Z", "by": "P3-A",
     "moved": "its (O1) lower bound (class 1 at h 21 and 42) left PR-5.4's (O1) count; no PES cell (a bound never enters PES)"},
    {"source": "yae2023r2hack", "unit": "u1", "field": "S2", "old": "PASS", "new": "UNCLEAR", "utc": "2026-12-08T00:23:48Z", "by": "P3-S1",
     "moved": "its effect left the market-wide pools at h 10 to 63, which it had entered in a trial build"},
    {"source": "laguerre2026", "unit": "u1, u2", "field": "S2", "old": "PASS", "new": "UNCLEAR", "utc": "2026-12-08T00:30:29Z", "by": "P3-S2",
     "moved": "no count (both units fail S5 as well)"},
    {"source": "np2016", "unit": "u1", "field": "S2", "old": "PASS", "new": "UNCLEAR", "utc": "2026-12-08T00:30:29Z", "by": "P3-S2",
     "moved": "no count (the unit fails S1 as well)"},
    {"source": "fang2026csihf", "effect": "fang-xgb-ic-1d", "field": "kinds", "old": ["own-ticker", "market-wide"], "new": ["market-wide"], "utc": "2026-12-08T01:00:08Z", "by": "P3-S1",
     "moved": "with own-ticker kept, the own-ticker cell at h 1 would have been determinable at class 2"},
    {"source": "qin2026csi300", "effect": "qin-lstm-r2ar-1d", "field": "kinds", "old": ["own-ticker", "market-wide"], "new": ["market-wide"], "utc": "2026-12-08T01:00:08Z", "by": "P3-S1",
     "moved": "no count"},
    {"source": "wang2026sector", "effect": "wang-lasso-r2zero-1d, wang-lasso-r2zero-22d", "field": "kinds", "old": ["own-ticker", "market-wide"], "new": ["market-wide"], "utc": "2026-12-08T01:00:08Z", "by": "P3-S1",
     "moved": "no count while the effects were unmapped (as part 3 delivered them)"},
    {"source": "manahov2026tcn", "effect": "man-tcnlstm-r2hm-m", "field": "kinds", "old": ["own-ticker", "market-wide"], "new": ["market-wide"], "utc": "2026-12-08T01:00:08Z", "by": "P3-S1",
     "moved": "no count"},
    {"source": "upadhyay2026", "effect": "upa-median2-ic-d, upa-h9-holdout-ic-d", "field": "kinds", "old": ["own-ticker", "market-wide"], "new": ["market-wide"], "utc": "2026-12-08T00:59:54Z", "by": "P3-A",
     "moved": "no count (the counted median's unit fails S2)"},
    {"source": "chen2026lookahead", "unit": "u1, u2", "field": "S2 (reading)", "old": "graded per forecast by P3-S1", "new": "per-forecast reading confirmed (p3-f)", "utc": "2026-12-08T00:50:47Z", "by": "P3-A",
     "moved": "read whole-period the units fail: the market-wide cells lose one effect and one group at h 10 to 63, no state changing"},
]


def _labels(source: str) -> list[dict[str, Any]]:
    """C3-5: a post-hoc label for each part-3 change of this source made after the first trial build had been read."""
    out = []
    for item in POST_HOC_PART3:
        if item["source"] != source or source == "chen2026lookahead":
            continue
        what = item.get("unit") or item.get("effect")
        out.append({"finding": "C3-5", "change": f"label: part 3's change of {item['field']} for {what}, {item['old']} -> {item['new']} ({item['by']}, {item['utc']}), was made after the first trial build ({FIRST_TRIAL_BUILD}) had been read: post hoc; what it moved in part 3's catalog: {item['moved']}"})
    return out


def _check_label_times(entry: dict[str, Any]) -> None:
    """Every labeled change has a part3_edits record at its stated UTC (the kinds and S2 changes)."""
    times = {p["utc"] for p in entry.get("part3_edits") or []}
    for item in POST_HOC_PART3:
        if item["source"] == entry["key"] and item["source"] != "chen2026lookahead" and item["utc"] not in times:
            raise SystemExit(f"{entry['key']}: no part3_edits record at {item['utc']}")


# ---------------------------------------------------------------------------------------------------------------------
# F3-5: medians over an even number of specifications, both orders, with signed mappings (ruling (a)).
def _median_orders(entry: dict[str, Any], eid: str) -> list[dict[str, Any]]:
    e = _effect(entry, eid)
    if eid == "bl-median6-hr-d":
        specs, p0 = [0.5199, 0.5135, 0.5051, 0.5102, 0.5051, 0.5092], 0.5086
        mapped = [_signed_square(math.sin(math.pi * (p - p0))) for p in specs]
        then_map = _signed_square(math.sin(math.pi * (_median(specs) - p0)))
        statistic = "hit rates against the always-up forecast's 50.86% (Table 3)"
    elif eid == "pal-med4-hitp0-1d":
        specs, p0 = [0.4992, 0.5009, 0.4982, 0.5017], 0.527
        mapped = [_signed_square(math.sin(math.pi * (p - p0))) for p in specs]
        then_map = _signed_square(math.sin(math.pi * (_median(specs) - p0)))
        statistic = "directional accuracies against the always-up rule's 52.7%"
    else:
        specs = [0.116, -0.032]
        mapped = [_signed_square(2.0 * math.sin(math.pi * v / 6.0)) for v in specs]
        then_map = _signed_square(2.0 * math.sin(math.pi * _median(specs) / 6.0))
        statistic = "rank ICs of H9 and H11 on NQ Blind"
    _expect(round(_median(specs), 6), round(e["value"], 6), f"{eid}'s recorded median")
    e["median_order_review3"] = {
        "specifications": specs, "statistic": statistic,
        "median_then_map_r2": then_map, "map_then_median_r2": _median(mapped), "mapped_per_specification": mapped,
        "catalog_value": "the median of the statistic, then mapped (the build's mapping of the recorded value)",
        "reads": "no rule fixes the order for a median of ICs or hit rates (P3-3 fixes it, map first, for (h) values only); L5 reads the order the Overtoad rules (the editor's RULINGS_NEEDED.txt, F3-5); no count moves either way",
        "finding": "F3-5 (the result review, part 3)",
    }
    return [{"finding": "F3-5", "change": f"effect {eid}: both orders recorded (median then map {then_map:.6g}; map then median {_median(mapped):.6g}); the value is unchanged"}]


def edit_upadhyay2026(entry: dict[str, Any]) -> list[dict[str, Any]]:
    return _labels("upadhyay2026") + _median_orders(entry, "upa-median2-ic-d")


def edit_pallavi2022sp500(entry: dict[str, Any]) -> list[dict[str, Any]]:
    return _median_orders(entry, "pal-med4-hitp0-1d")


# ---------------------------------------------------------------------------------------------------------------------
# F3-3, F3-4: copies served from an author's own site or a third-party host (the lane F3 findings and the entries' raw
# meta.json); "admitted route" is the part-3 brief's: publisher open access, arXiv, a working-paper series, an
# institutional repository or the authors' own pages; never SSRN, a login or a challenge page.
PROVENANCE = {
    "gwz2024": {"finding": "F3-3", "serving_host": "drive.google.com (a Google Drive file)", "host_owner": "linked from Amit Goyal's own site (sites.google.com/view/agoyal145): an author's own page",
                "copy": "the publisher's PDF (Review of Financial Studies 2024, Open Access, CC BY-NC; its page stamp: downloaded from academic.oup.com on 17 October 2024)",
                "admitted_route_lists_the_same_report": "yes: the publisher's Open Access copy (OpenAlex: hybrid, cc-by-nc; no file URL given, so not fetched)", "flag": "kept: a publisher PDF on an author's own page, its text openly licensed"},
    "cgs2020": {"finding": "F3-3", "serving_host": "drive.google.com (a Google Drive file)", "host_owner": "linked from Amit Goyal's own site (sites.google.com/view/agoyal145): an author's own page",
                "copy": "the publisher's PDF of the Review of Financial Studies article, carrying a licensed institutional download stamp (a Lausanne university user, 1 May 2020)",
                "admitted_route_lists_the_same_report": "none reachable: OpenAlex lists the publisher (closed), SSRN (not admitted), the Swiss Finance Institute series (an IDEAS page whose file is SSRN's), Figshare and the University of Lausanne's repository (script-only pages, no static file)",
                "flag": "kept, flagged: a licensed download reposted on an author's own page, the only route reached; for the Overtoad's provenance ruling"},
    "voelker2018": {"finding": "F3-3", "serving_host": "compneuro.uwaterloo.ca", "host_owner": "the authors' lab site (the University of Waterloo's Computational Neuroscience Research Group): the authors' own pages",
                    "copy": "the MIT Press PDF of the Neural Computation article (its copyright line), no download stamp",
                    "admitted_route_lists_the_same_report": "the authors' own page is itself an admitted route; no publisher open-access copy is recorded", "flag": "kept: a publisher PDF on the authors' own pages (named in the note, Part 8)"},
    "hjtz2015": {"finding": "F3-4", "serving_host": "down.aefweb.net", "host_owner": "none named (its root serves a default server page; www.aefweb.net fails TLS certificate verification, not bypassed)",
                 "copy": "the published Review of Financial Studies article as a JSTOR download (its pages carry JSTOR's download stamp, dated 2 June 2022); OpenAlex lists the file as a RePEc location marked submittedVersion",
                 "admitted_route_lists_the_same_report": "OpenAlex lists Singapore Management University's InK repository, which served the review's client a challenge page (not passed)", "flag": "kept, flagged: a third-party repost of a licensed download; for the Overtoad's provenance ruling"},
    "jlmz2019": {"finding": "F3-4", "serving_host": "down.aefweb.net", "host_owner": "none named (its root serves a default server page; www.aefweb.net fails TLS certificate verification, not bypassed)",
                 "copy": "the Elsevier typeset PDF of the Journal of Financial Economics article (its 2018 copyright line); OpenAlex lists the file as a RePEc location marked submittedVersion",
                 "admitted_route_lists_the_same_report": "OpenAlex lists Brigham Young University's ScholarsArchive, which answered the review's client HTTP 403", "flag": "kept, flagged: a third-party repost of a publisher PDF; a counted source; for the Overtoad's provenance ruling"},
    "rrz2016": {"finding": "F3-4", "serving_host": "down.aefweb.net", "host_owner": "none named (its root serves a default server page; www.aefweb.net fails TLS certificate verification, not bypassed)",
                "copy": "the Elsevier typeset PDF of the Journal of Financial Economics article (its 2016 copyright line); OpenAlex lists the file as a RePEc location marked submittedVersion",
                "admitted_route_lists_the_same_report": "none besides SSRN (not admitted) in OpenAlex's locations", "flag": "kept, flagged: a third-party repost of a publisher PDF; a counted source (part 2's entry); for the Overtoad's provenance ruling"},
    "lns2013": {"finding": "F3-4", "serving_host": "www.lsvasset.com", "host_owner": "LSV Asset Management, an author's firm",
                "copy": "the authors' manuscript of March 2013 (the published Journal of Financial Economics version was not fetched)",
                "admitted_route_lists_the_same_report": "not established; the result review could not re-fetch it (the host ended the TLS handshake, 2026-12-08: F3-6), so its excerpts rest on the line's own fetch alone", "flag": "kept, flagged (no count: its unit fails the screen)"},
    "jm2020": {"finding": "F3-4", "serving_host": "www.wiwi.hu-berlin.de", "host_owner": "Humboldt University of Berlin (a finance seminar's papers page), not a repository",
               "copy": "the authors' accepted version (October 2018)", "admitted_route_lists_the_same_report": "not established", "flag": "kept, flagged (a university page serving an author's version)"},
    "ptv2014": {"finding": "F3-4", "serving_host": "topcat.aeaweb.org", "host_owner": "the American Economic Association (its 2014 annual meeting's paper site)",
                "copy": "the working paper of October 2013", "admitted_route_lists_the_same_report": "the published version's OpenAlex locations are the publisher, SSRN and an Aarhus University landing page (the entry's fetched_version); none was fetched", "flag": "kept, flagged (a conference paper site)"},
    "egt2013": {"finding": "F3-4", "serving_host": "rady.ucsd.edu", "host_owner": "Allan Timmermann's research files at UC San Diego's Rady School: an author's own pages",
                "copy": "the working paper of 7 November 2012 (manuscript)", "admitted_route_lists_the_same_report": "the authors' own pages are an admitted route", "flag": "kept (an author's own page)"},
    "cheng2021": {"finding": "F3-4", "serving_host": "norman-swanson.github.io", "host_owner": "Norman Swanson's site: an author's own page",
                  "copy": "the working paper of February 2020 (manuscript)", "admitted_route_lists_the_same_report": "the authors' own pages are an admitted route", "flag": "kept (an author's own page)"},
    "jheng2026": {"finding": "F3-4", "serving_host": "zenodo.org", "host_owner": "Zenodo, CERN's open repository (the record carries CC BY 4.0, in the 'eu' and 'digitalfinance' communities)",
                  "copy": "the published article", "admitted_route_lists_the_same_report": "Zenodo is an open repository; the copy is CC BY 4.0", "flag": "kept (an open repository)"},
}


def _provenance(entry: dict[str, Any]) -> list[dict[str, Any]]:
    prov = PROVENANCE[entry["key"]]
    with open(C.RAW / entry["raw_key"] / "meta.json", encoding="utf-8") as handle:
        url = json.load(handle)["url"]
    host = prov["serving_host"].split(" ", 1)[0]
    if f"//{host}/" not in url:
        raise SystemExit(f"{entry['key']}: the raw fetch's URL {url} is not on {host}")
    entry["provenance_review3"] = dict(prov, fetched_url=url, basis="the result review's lane F3 (F3-3, F3-4; its prov/ and api/ records) and the entry's raw fetch record")
    return [{"finding": prov["finding"], "change": f"provenance_review3 recorded: served by {host} ({prov['host_owner']}); admitted route: {prov['admitted_route_lists_the_same_report']}; the entry kept, flagged"}]


def edit_provenance_only(entry: dict[str, Any]) -> list[dict[str, Any]]:
    return _provenance(entry)


def edit_wang_all(entry: dict[str, Any]) -> list[dict[str, Any]]:
    return edit_wang2026sector(entry) + _labels("wang2026sector")


def edit_labels_only(entry: dict[str, Any]) -> list[dict[str, Any]]:
    return _labels(entry["key"])


# File stem -> its edit. The order is the findings' order; every stem is edited once.
EDITS = {
    "p3s1_wang2026sector": edit_wang_all,
    "rq4_becker2018": edit_becker2018,
    "rq4_mandal2026": edit_mandal2026,
    "p3k_jlmz2019": edit_jlmz2019,
    "p3s1_chen2026lookahead": edit_chen2026lookahead,
    "p3s2_kelly2026pit": edit_per_vintage,
    "p3s2_yan2026datedgpt": edit_per_vintage,
    "sb2_rahimikia2025": edit_rahimikia2025,
    "gkx2020": edit_labels_only,
    "p3s1_yae2023r2hack": edit_labels_only,
    "p3s2_laguerre2026": edit_labels_only,
    "p3s2_np2016": edit_labels_only,
    "p3s1_fang2026csihf": edit_labels_only,
    "p3s1_qin2026csi300": edit_labels_only,
    "p3s1_manahov2026tcn": edit_labels_only,
    "p3s2_upadhyay2026": edit_upadhyay2026,
    "p3s1_pallavi2022sp500": edit_pallavi2022sp500,
    "p3u_gwz2024": edit_provenance_only,
    "p3u_cgs2020": edit_provenance_only,
    "p3u_voelker2018": edit_provenance_only,
    "p3k_hjtz2015": edit_provenance_only,
    "rq4_rrz2016": edit_provenance_only,
    "p3k_lns2013": edit_provenance_only,
    "p3u_jm2020": edit_provenance_only,
    "p3k_ptv2014": edit_provenance_only,
    "p3k_egt2013": edit_provenance_only,
    "p3k_cheng2021": edit_provenance_only,
    "p3k_jheng2026": edit_provenance_only,
}


def _backup(path: Path, sub: str) -> Path:
    """The file as this script first found it (written once; every run starts from it)."""
    dest = BACKUP / sub / path.name
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(path.read_bytes())
    return dest


def edit_stem(stem: str, utc: str) -> list[dict[str, Any]]:
    with open(_backup(CAT / f"{stem}.json", "cat"), encoding="utf-8") as handle:
        entry = json.load(handle)
    if (DRAFT / f"{stem}.json").exists():
        _backup(DRAFT / f"{stem}.json", "draft")
    if entry.get("review3_edits"):
        raise SystemExit(f"{stem}: the backup already carries review3_edits")
    _check_label_times(entry)
    changes = EDITS[stem](entry)
    entry["review3_edits"] = [{"finding": c["finding"], "utc": utc, "by": BY, "change": c["change"], "post_hoc": True, "rule": RULE_POST_HOC} for c in changes]
    text = json.dumps(entry, indent=2, ensure_ascii=False) + "\n"
    (CAT / f"{stem}.json").write_text(text, encoding="utf-8")
    if (DRAFT / f"{stem}.json").exists():
        (DRAFT / f"{stem}.json").write_text(text, encoding="utf-8")
    return [{"source": entry["key"], "file_stem": stem, "finding": c["finding"], "change": c["change"]} for c in changes]


def main() -> int:
    prereg = C.check_prereg()
    if C.sha256_file(PROTOCOL) != PROTOCOL_SHA256:
        raise SystemExit(f"{C.rel(PROTOCOL)} changed since part 3 recorded it ({PROTOCOL_SHA256}): refusing")
    EDITOR.mkdir(parents=True, exist_ok=True)
    if not FIRST_UTC.exists():
        FIRST_UTC.write_text(C.utc_now() + "\n", encoding="utf-8")
    utc = FIRST_UTC.read_text(encoding="utf-8").strip()
    record: list[dict[str, Any]] = []
    for stem in EDITS:
        record += edit_stem(stem, utc)
    with open(_backup(PART3 / "regrade_edits.json", "part3"), encoding="utf-8") as handle:
        edits = json.load(handle)
    for name in ("post_hoc_part3_after_trial_builds", "result_review_p3_changes"):
        if name in edits:
            raise SystemExit(f"regrade_edits.json backup already carries {name}")
    edits["post_hoc_part3_after_trial_builds"] = {
        "note": f"the result review, part 3 (C3-5): every grade, signal kind and reading part 3 changed or confirmed after its first trial build had been read ({FIRST_TRIAL_BUILD}), each post hoc (PR-0.5), with what it moved in part 3's catalog as delivered; added by util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_edits.py",
        "after_trial_build": FIRST_TRIAL_BUILD, "changes": copy.deepcopy(POST_HOC_PART3),
    }
    edits["result_review_p3_changes"] = {
        "note": "every catalog change the part-3 result review's editor made (util/ad-hoc/2026-12-08_lmu_reeval_l1_review3_edits.py), all post hoc (PR-0.5: made after the counts were read); the findings are archived in reports/2026-12-03_lmu-skill-reevaluation/validation/l1-review-p3/",
        "by": BY, "utc": utc, "changes": record,
    }
    digest = C.write_json(PART3 / "regrade_edits.json", edits)
    C.write_json(REPORT, {"prereg": prereg, "utc": utc, "entries_edited": len(EDITS), "changes": record, "regrade_edits_sha256": digest})
    print(f"review3: {len(EDITS)} entries edited, {len(record)} changes; regrade_edits.json {digest[:16]}; report {C.rel(REPORT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
