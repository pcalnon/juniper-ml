#!/usr/bin/env python3
"""
Line L2 part A: assemble the D4 rulings (one record per comparison class L5 will make) from the pooled size
simulations and the verified sources, and write d4_rulings.json, the outputs manifest and SHA256SUMS.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-04
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L2 part A: plan Parts 4.2, 7 and 10;
        pre-registration PR-0.2, PR-1.2e, PR-1.3, PR-3.1, PR-3.8, PR-3.9 and Part 9)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-04_lmu_reeval_l2_size_sims.py (sims/size_summary.json);
         util/ad-hoc/2026-12-04_lmu_reeval_l2_sources.py (sources_catalog.json);
         notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md (Part D4)

The route per horizon for return targets is chosen by the decision rules written before any simulation ran
(tmp/reeval/l2/DECISION_RULES.md, copied to reports/.../l2/d4_decision_rules.md): a route must be SIZE-OK and
duplicated on every design AND both readouts at that h (DR-1, DR-2), else DR-3. The script refuses to write a ruling
whose cited source keys are absent from the verified catalog or whose claims failed verification.

After the result review (2026-12-05; the note's Validation record): the candidates are the five routes the decision
rules name (R2 at L_A, L_B and L_2h, R1 on in-fold blocks, R3), R3 now also on the forecast-level series; Bartlett
weights at b near 0.5 and 1 with fixed-b critical values are reported beside, post hoc, and never selected; U2's
null is stated as two readings for the Overtoad (P2) and U1's amendment as a proposal (P1), neither ruled here.
"""

from __future__ import annotations

import importlib.util
import json
import math
import shutil
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

HERE = Path(__file__).resolve().parent


def _load(name: str, filename: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {filename}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


C = _load("lmu_reeval_l2_common", "2026-12-04_lmu_reeval_l2_common.py")
HORIZONS = (1, 2, 3, 5, 10, 21, 42, 63)
DESIGNS = ("t1_lb64", "t1_lb32", "t5_lb64", "t20_lb64")
READOUTS = ("light", "heavy")
ADMITTED = ("R2_L_A", "R2_L_B", "R2_L_2h", "R1_nob", "R3_boot")
LARGE_B = ("R2_L_b05_kv", "R2_L_b05", "R2_L_b1_kv", "R2_L_b1")
ROUTE_TEXT = {
    "R2_L_A": "Bartlett (Newey-West) weights at L = max(2h, ceil(1.3 sqrt(T))) lags, fixed-b critical value at b = (L + 1)/T (Kiefer and Vogelsang's Table I, interpolated)",
    "R2_L_B": "Bartlett (Newey-West) weights at L = max(4h, ceil(1.3 sqrt(T))) lags, fixed-b critical value at b = (L + 1)/T",
    "R2_L_2h": "Bartlett (Newey-West) weights at L = 2h lags (the minimum PR-1.2e admits), fixed-b critical value at b = (2h + 1)/T",
    "R1_nob": "non-overlapping samples: one eval row in h, the blocks starting at each fold's first eval row and staying inside the fold (a fold's last block dropped when its target would cross the fold's last eval row; B = sum over folds of floor(n_k / h)), Student t on B - 1 degrees of freedom",
    "R3_boot": "PR-3.1's stationary block bootstrap: b = max(2h, 15, b_PW), B 2,000, the more conservative of the one-sided percentile bounds at b and 2b",
    "R2_L_b05_kv": "post hoc: Bartlett weights at L = round(T / 2) - 1 lags (b near 0.5), Kiefer and Vogelsang's Table I critical value (2.781 at b 0.5)",
    "R2_L_b05": "post hoc: Bartlett weights at b near 0.5, this line's simulated fixed-b table at T 1,280",
    "R2_L_b1_kv": "post hoc: Bartlett weights at L = T - 1 lags (b = 1), Kiefer and Vogelsang's Table I critical value (3.764, analytical)",
    "R2_L_b1": "post hoc: Bartlett weights at b = 1, this line's simulated fixed-b table at T 1,280 (3.793)",
}


def _candidate(pooled: dict[str, Any], ser: str, h: int, route: str) -> dict[str, Any] | None:
    """One route's pooled size and power at horizon h on series ``ser``, over every design and both readouts."""
    sizes, powers = [], []
    for design in DESIGNS:
        for readout in READOUTS:
            cell = pooled.get(f"{design}|{readout}|{h}")
            if cell is None or route not in cell[ser]:
                continue
            sizes.append({"design": design, "readout": readout, **cell[ser][route]["size"]})
            if "power" in cell[ser][route]:
                powers.append({"design": design, "readout": readout, **cell[ser][route]["power"]})
    if not sizes:
        return None
    worst = max(sizes, key=lambda s: s["p"])
    return {"route": route, "size_ok_all": all(s["size_ok"] for s in sizes), "duplicated_all": all(s["duplicated"] for s in sizes), "max_size": worst["p"], "max_size_mc_se": worst["mc_se"], "max_size_cell": worst["design"] + "|" + worst["readout"], "min_size": min(s["p"] for s in sizes), "min_power": min(p["p"] for p in powers) if powers else None, "min_power_se": max(p["mc_se"] for p in powers) if powers else None, "n_cells": len(sizes)}


def _route_choice(pooled: dict[str, Any], ser: str, h: int) -> dict[str, Any]:
    """DR-2 / DR-3 across every design and both readouts at horizon h for series ``ser``, over the routes the decision
    rules name (ADMITTED); the post hoc large-b routes are reported beside (``posthoc_large_b``), never selected."""
    candidates = [c for c in (_candidate(pooled, ser, h, route) for route in ADMITTED) if c is not None]
    posthoc = {route: _candidate(pooled, ser, h, route) for route in LARGE_B}
    ok = [c for c in candidates if c["size_ok_all"] and c["duplicated_all"]]
    if ok:
        best = max(ok, key=lambda c: c["min_power"])
        ties = [c for c in ok if best["min_power"] - c["min_power"] <= 2.0 * math.sqrt(2.0) * c["min_power_se"]]
        choice = min(ties, key=lambda c: ADMITTED.index(c["route"]))
        rule = "DR-2"
    else:
        choice = min(candidates, key=lambda c: c["max_size"])
        rule = "DR-3"
    return {"h": h, "route": choice["route"], "route_text": ROUTE_TEXT[choice["route"]], "rule": rule, "chosen_max_size": choice["max_size"], "chosen_max_size_mc_se": choice["max_size_mc_se"], "chosen_min_power": choice["min_power"], "candidates": candidates, "posthoc_large_b": {k: v for k, v in posthoc.items() if v is not None}}


def _comparators(pooled: dict[str, Any], h: int, ser: str = "n") -> dict[str, Any]:
    """The study's lags and the inadmissible comparators, largest size over designs and readouts, on series ``ser``."""
    out: dict[str, Any] = {}
    for name in ("normal_harness", "normal_lag15", "normal_lag_h", "normal_L_A", "HLN_rect"):
        rates, rates2 = [], []
        for design in DESIGNS:
            for readout in READOUTS:
                cell = pooled.get(f"{design}|{readout}|{h}")
                if cell is None or name not in cell[ser]:
                    continue
                route = cell[ser][name]
                key = "size" if "size" in route else "size_nonrejecting_negative"
                if key in route:
                    rates.append(route[key]["p"])
                if "size_dm_gt_2" in route:
                    rates2.append(route["size_dm_gt_2"]["p"])
        out[name] = {"max_size": max(rates) if rates else None, "min_size": min(rates) if rates else None, "max_size_dm_gt_2": max(rates2) if rates2 else None}
    return out


def _sources_ok(catalog: dict[str, Any], keys: list[str]) -> dict[str, Any]:
    present = {s["key"]: s for s in catalog["sources"]}
    l1 = {c["l1_key"] for c in catalog["l1_cited"]}
    status = {}
    for key in keys:
        if key.startswith("l1:"):
            status[key] = "L1 entry cited by key" if key[3:] in l1 else "ABSENT"
            continue
        src = present.get(key)
        if src is None:
            status[key] = "ABSENT"
            continue
        claim_ok = all(c["result"] == "PASS" for c in src["claims"])
        ids_ok = all(i["result"] == "PASS" for i in src["identifiers"])
        status[key] = "VERIFIED" if (claim_ok and ids_ok and (src["claims"] or not src["raw_url"])) else "FAILED"
        if src["raw_url"] is None:
            status[key] = "METADATA ONLY (identifier resolved; content through other sources)" if ids_ok else "FAILED"
    if any(v in ("ABSENT", "FAILED") for v in status.values()):
        raise SystemExit(f"a cited source is absent or failed: {status}")
    return status


def _span(vals: list[float], nd: int = 3) -> str:
    """'lo to hi' over a list of rates at ``nd`` decimals."""
    return f"{min(vals):.{nd}f} to {max(vals):.{nd}f}"


def _routes_phrase(routes: dict[str, Any]) -> str:
    """The route per horizon, grouped: 'R1_nob (DR-2) at h 10, 21; R2_L_2h (DR-3) at h 1'."""
    groups: dict[str, list[str]] = {}
    for h in HORIZONS:
        r = routes[str(h)]
        groups.setdefault(f"{r['route']} ({r['rule']})", []).append(str(h))
    return "; ".join(f"{k} at h {', '.join(v)}" for k, v in groups.items())


def _u1_metric(pooled: dict[str, Any], metric: str, readouts: tuple[str, ...] = READOUTS) -> dict[str, dict[str, Any]]:
    """A pooled U1 rate per cell (design|readout|h), for the cells that carry it."""
    out = {}
    for design in DESIGNS:
        for readout in readouts:
            for h in HORIZONS:
                cell = pooled.get(f"{design}|{readout}|{h}")
                if cell is not None and metric in cell["u1"]:
                    out[f"{design}|{readout}|{h}"] = cell["u1"][metric]
    return out


def _rates(cells: dict[str, dict[str, Any]]) -> list[float]:
    return [v["p"] for v in cells.values()]


def _u1_by_h(cells: dict[str, dict[str, Any]], readout: str) -> dict[str, dict[str, Any]]:
    return {str(h): {k.split("|")[0]: v for k, v in cells.items() if k.split("|")[1] == readout and k.split("|")[2] == str(h)} for h in HORIZONS}


def build() -> int:
    prereg = C.check_prereg()
    size = json.loads((C.OUT / "sims" / "size_summary.json").read_text(encoding="utf-8"))
    catalog = json.loads((C.OUT / "sources_catalog.json").read_text(encoding="utf-8"))
    pooled = size["returns_pooled"]
    # U2's null in two readings (the result review's decision E2; P2 for the Overtoad): the method level (the
    # differential centered by its fold-position expectation, the decision rules' primary) and the forecast level (the
    # noise of the differential given the forecasts as made). Each reading's route per h by the decision rules over
    # the routes they name; the post hoc large-b routes beside.
    u2_routes_method = {str(h): _route_choice(pooled, "dtil", h) for h in HORIZONS}
    u2_routes = {str(h): _route_choice(pooled, "n", h) for h in HORIZONS}
    cw_routes = {str(h): _route_choice(pooled, "f", h) for h in HORIZONS}
    comparators = {str(h): _comparators(pooled, h, "n") for h in HORIZONS}
    comparators_method = {str(h): _comparators(pooled, h, "dtil") for h in HORIZONS}
    u1 = _u1_by_h(_u1_metric(pooled, "size_gross"), "light")
    u1_heavy = _u1_by_h(_u1_metric(pooled, "size_gross"), "heavy")
    u1_net = _u1_metric(pooled, "net_rejection")
    u1_line = _u1_metric(pooled, "line_size_gross")
    u1_line_net = _u1_metric(pooled, "line_net_rejection")
    variants = {how: _u1_metric(pooled, f"size_gross_{how}") for how in ("none", "forward", "forward_last_out")}
    variants_net = _u1_metric(pooled, "net_rejection_forward_last_out")
    drift = {how: _u1_metric(pooled, f"drift_{how}") for how in ("eval", "none", "forward", "forward_last_out")}
    const_long = {how: _u1_metric(pooled, f"const_long_drift_{how}", ("light",)) for how in ("eval", "none", "forward", "forward_last_out")}
    reversal = {how: _u1_metric(pooled, f"reversal_{how}", ("light",)) for how in ("eval", "none", "forward", "forward_last_out")}
    e7 = {str(h): {d: pooled[f"{d}|light|{h}"]["e7"] for d in ("t1_lb64", "t1_lb32") if "e7" in pooled.get(f"{d}|light|{h}", {})} for h in (1, 2, 3, 5)}
    probe = {run: json.loads((C.OUT / "sims" / f"u1probe_run{run}.json").read_text(encoding="utf-8"))["summary"] for run in ("A", "B")}
    u1_probe = {d: {str(h): {how: 0.5 * (probe["A"][d][str(h)][how]["p"] + probe["B"][d][str(h)][how]["p"]) for how in ("eval", "none", "forward")} for h in HORIZONS} for d in DESIGNS}
    method_residual = [u2_routes_method[str(h)]["chosen_max_size"] for h in HORIZONS]
    method_b1 = [u2_routes_method[str(h)]["posthoc_large_b"]["R2_L_b1_kv"]["max_size"] for h in HORIZONS]
    method_b1_sim = [u2_routes_method[str(h)]["posthoc_large_b"]["R2_L_b1"]["max_size"] for h in HORIZONS]
    method_b1_power = [u2_routes_method[str(h)]["posthoc_large_b"]["R2_L_b1_kv"]["min_power"] for h in HORIZONS]
    method_all = [c["max_size"] for h in HORIZONS for c in u2_routes_method[str(h)]["candidates"]]
    forecast_sizes = [u2_routes[str(h)]["chosen_max_size"] for h in HORIZONS]
    fwd_lo = variants["forward_last_out"]
    mcs_ok = [h for h in HORIZONS if size["mcs_pooled"][str(h)]["alpha_0.10"]["size_ok"] and size["mcs_pooled"][str(h)]["alpha_0.10"]["duplicated"]]
    mcs_h = " and ".join([", ".join(str(h) for h in mcs_ok[:-1]), str(mcs_ok[-1])]) if len(mcs_ok) > 1 else str(mcs_ok[0])
    fwd_bad = [v for v in fwd_lo.values() if not v["size_ok"]]
    long_lo = const_long["forward_last_out"]
    long_worst = max(long_lo, key=lambda k: long_lo[k]["p"])
    records = [
        {
            "class": "U2 threshold: a fitted readout's forecasts against the fold train mean on y_h (per ticker, five-ticker pools, the 20-ticker pooled design; per-date sums over tickers)",
            "pre_registration": "PR-1.3 (U2 threshold, its null fixed), PR-0.7 (8), PR-1.2e, PR-0.7 (7) and (14)",
            "test": "one-sided Diebold-Mariano statistic on the per-date squared-error loss differential d_t = sum_i [(y_it - m)^2 - (y_it - p_it)^2] against the fold train mean m; R2 > 0 against the train mean is the same sign statistic. Which null it tests is P2 for the Overtoad (null_readings)",
            "null_readings": {
                "status": "POST HOC (DR-8) and for the Overtoad (P2): the decision rules named the method level primary; this line first switched to the forecast level after reading runs A and B; the result review restated the switch as a choice between two admissible readings (its decision E2), which the Overtoad makes",
                "forecast_level": {"reading": "Giacomini and White's conditional null (gw2006: gw-c7, gw-c8, gw-c9; restated by ci2020: ci-c6): given the forecasts as made (each fold's fitted readout, train mean and eval forecasts), their expected squared-error loss over the eval targets is no lower than the train mean's; the series n_t = sum_i 2 (p_it - m)(y_it - E y_it)", "routes_per_h": _routes_phrase(u2_routes), "worst_cell_size_range": _span(forecast_sizes), "what_it_changes": "every U2 verdict, U2's equivalence bound for an absence claim, T1.2's floor under the ruled test and PR-3.1's date-block intervals are conditional on the fitted forecasts; whether the method beats the train mean on new data is carried by the replication rule (two of C1 to C3: PR-1.3)"},
                "method_level": {"reading": "the decision rules' primary (DECISION_RULES.md): the differential centered by its fold-position expectation over replications, whether the forecasting method re-fitted on new data beats the train mean", "routes_per_h_named": _routes_phrase(u2_routes_method), "dr3_residual_range_named_routes": _span(method_residual), "every_named_route_range": _span(method_all), "best_admitted_route": "post hoc: Bartlett weights at b = 1 (L = T - 1) with Kiefer and Vogelsang's critical value 3.764", "best_admitted_route_worst_cell_per_h": dict(zip((str(h) for h in HORIZONS), method_b1)), "best_admitted_route_range": _span(method_b1), "same_route_simulated_cv_range": _span(method_b1_sim), "best_admitted_route_min_power_range": _span(method_b1_power), "what_it_changes": "no admitted route this line or the review tried is SIZE-OK, so every U2 verdict carries the measured residual (a nominal 5% test rejecting at the worst cell's rate), and the large-b route gives up power"},
                "recommendation": "the forecast level: it is the reading PR-1.3's words give ('the null that the fitted forecast is no more accurate than the train mean ... a test of the forecasts as made, of Giacomini and White's kind') and Giacomini and White's own null; its ruled route holds size near nominal where the method level's best admitted route stays oversized; and the question the method level asks is the one PR-1.3's replication rule exists to answer",
            },
            "inference_route_per_h": u2_routes,
            "pre_registered_primary_null_outcome": {"reading": "the method level: the differential centered by its fold-position expectation over replications (DECISION_RULES.md)", "routes_per_h": u2_routes_method, "verdict": f"no admitted route is SIZE-OK at any horizon: the routes the decision rules name reach {_span(method_all, 2)} in the worst cell ({_span(method_residual, 2)} for the route DR-3 selects), and Bartlett weights at b = 1 with fixed-b critical values, admitted by PR-1.2e but not named by the decision rules (post hoc), {_span(method_b1, 3)} (Kiefer and Vogelsang's 3.764; {_span(method_b1_sim, 3)} with this line's simulated table): the per-fold estimation penalty, sum (p - m)^2, is a five-draw, right-skewed random effect that a short-window variance estimate does not see; the Clark-West series, which removes exactly that term, stays near nominal"},
            "lag_set": "the forecast level's ruled route per h (inference_route_per_h): R1 needs no lag (one eval row in h, in-fold blocks); R2 at L_2h uses 2h lags, b = (2h + 1)/T; R2 beside at L_A = max(2h, ceil(1.3 sqrt(T))) lags, b = (L + 1)/T, as the continuation of the study's Bartlett dm_t",
            "small_sample_correction": "R1: Student t on B - 1 df; R2: fixed-b critical values (Kiefer and Vogelsang 2005, Table I, or this line's simulated table at T 1,280, which agrees within 0.02 to b 0.3 and within 0.03 at b 0.5 and 1); R3: none beyond the wider-of-b-and-2b rule. Harvey, Leybourne and Newbold's factor is not used (it corrects the rectangular estimator at lag h - 1, which PR-1.2e does not admit at h > 1, and does not apply to Bartlett weights)",
            "negative_long_run_variance": "cannot occur on any admitted route (Bartlett weights are positive semi-definite; R1 uses a sample variance; R3 uses percentiles); a zero estimate (a constant differential) leaves the statistic undefined and is recorded as no rejection; Diebold and Mariano's treat-as-zero-and-reject is never applied",
            "sources": ["gw2006", "diebold2015", "dm1995", "cw2007", "hlw2017", "ci2020", "kv2005", "llsw2018", "nw1987", "nw1994", "west1996"],
            "evidence_strength": "several independent groups for DM with a robust standard error (Diebold and Mariano, Diebold; Harvey, Leybourne and Whitehouse; Coroneo and Iacone; Lazarus, Lewis, Stock and Watson; no textbook was fetched); several independent groups for fixed-b inference (Kiefer and Vogelsang; Lazarus, Lewis, Stock and Watson; Coroneo and Iacone); one author group for the forecasts-as-made framework (Giacomini and White, Econometrica), restated by an independent group (Coroneo and Iacone: ci-c6), whose theorem excludes expanding windows; no fetched source addresses the non-overlapping-samples route, whose standing is PR-1.2e's admission and this line's size check",
            "size_check": "sims/size_summary.json returns_pooled[*][n] (the forecast level) and [dtil] (the method level); size_tables.md Tables 1, 1b, 1c and 4",
        },
        {
            "class": "the nested-model test reported beside U2 (never decides: PR-1.3, PR-0.7 (8))",
            "pre_registration": "PR-1.3, PR-0.7 (8); plan Part 10 T3.1",
            "test": "one-sided Clark and West MSPE-adjusted statistic on f_t = sum_i 2 (p_it - m)(y_it - m), the same per-date summing, against the population null that every readout coefficient is zero",
            "inference_route_per_h": cw_routes,
            "lag_set": "as U2's route at each h where the decision rules pick the same route; the routes per h in inference_route_per_h",
            "small_sample_correction": "as the ruled route's; Clark and McCracken's (2001) critical values are not used: their tables hold for one-step forecasts under conditionally homoskedastic martingale-difference disturbances and their multistep limits depend on the data-generating process (cm2001: cm-c2, cm-c3), so this line's size check is the calibration at the study's sizes",
            "negative_long_run_variance": "as U2's",
            "sources": ["cw2007", "cm2001", "gw2006", "diebold2015"],
            "evidence_strength": "one author group (Clark and West 2007 and Clark and McCracken 2001 share Todd Clark, so they are not independent under PR-5.3)",
            "size_check": "sims/size_summary.json returns_pooled[*][f]; size_tables.md Table 3",
        },
        {
            "class": "A.6's dm_t at h > 1 (PR-3.9: 'at h > 1 by PR-1.2e's rules'), reported beside every verdict",
            "pre_registration": "PR-3.9, PR-1.2e",
            "test": "the study's dm_t (the U2 statistic) on the forecast level's ruled route at that h, its 2.0 threshold mapped to the route's critical value at the same one-sided level (0.02275): t on B - 1 df at 0.97725 (R1), the fixed-b 0.97725 quantile (R2), the 2.275% bootstrap bound (R3); at h 1 PR-3.9's own readings (the harness lag 7 and lag 15 with 2.0) stand, their sizes reported",
            "inference_route_per_h": {str(h): u2_routes[str(h)]["route"] for h in HORIZONS if h > 1},
            "comparators_size": comparators,
            "comparators_size_method_level": comparators_method,
            "sources": ["nw1994", "llsw2018", "kv2005"],
            "evidence_strength": "as U2's",
            "size_check": "sims/size_summary.json returns_pooled[*][n] normal_harness, normal_lag15 (size_dm_gt_2); size_tables.md Table 2",
        },
        {
            "class": "U1 threshold: the mean net-of-cost return per non-overlapping h-block of the sign rule > 0",
            "pre_registration": "PR-1.3 (U1 metric and threshold); c = 5 bp per round trip (the Overtoad's value of 2026-12-04T07:21:04Z)",
            "test": "one-sided t of the mean block return of the equal-weight book over all folds' in-fold blocks (R1's blocks: no two overlap, so no HAC), Student t on B - 1 df; Holm and the replication rule as PR-1.3 states",
            "size_gross_boundary": {"light": u1, "heavy": u1_heavy},
            "net_rejection_5bp": u1_net,
            "verdict": f"PR-1.3's statistic is not SIZE-OK on any design at any horizon ({_span(_rates(_u1_metric(pooled, 'size_gross')))} at the gross no-skill boundary, both readouts): its demeaning by the eval block's own mean couples the demeaned returns to positions set later in the same fold from earlier returns; the term is random in sign for this line's fitted readouts and systematically positive for a forecast that leans against recent returns (the reversal check: {_span(_rates(reversal['eval']))}); the oversizing is the demeaning's, not the t test's or the block geometry's",
            "line_geometry_check": {"note": "PR-1.3's statistic on the line's first block geometry (every h-th row, fold-end blocks overlapping), at c = 5 bp: the comparison with the line's stored runs (the gross fields reproduce exactly) and with the result review's lane R", "size_gross": u1_line, "net_rejection_5bp": u1_line_net},
            "demeaning_variants": {"note": "post hoc (DR-8): the same paths, readouts and in-fold blocks under the other demeanings, runs A and B pooled", "none": variants["none"], "forward": variants["forward"], "forward_last_out": fwd_lo, "forward_last_out_net_5bp": variants_net},
            "drift_check": {"note": "post hoc (DR-8): a constant drift of 0.0004 a day (about 10% a year) added to every block return, the positions held as made", "readout_positions": drift, "constant_long_position_light": const_long},
            "reversal_check": {"note": "post hoc (DR-8): a no-skill position, minus the sign of the h-session return ending at the block's start, at zero drift", "sizes": reversal},
            "line_probe_superseded": {"note": "the line's own post hoc probe (sims/u1probe_runA.json, sims/u1probe_runB.json; the light readout, its first block geometry, seeds of its own; the mean of two runs), superseded by demeaning_variants", "sizes": u1_probe},
            "proposed_amendment": f"for the Overtoad (P1; a new pre-registration version, PR-0.5): demean each block's return by the mean of the fold's later blocks and leave each fold's last block out of the score (it still enters the later-block means). Every weight on a block return is then fixed before that block starts, and in each fold the weights sum to zero, so a drift constant within a fold cancels exactly: a constant position earns none of it (its score is zero in expectation, though not, as under PR-1.3's statistic, in every sample); at zero drift its t test sized {_span(_rates(fwd_lo))} over both readouts, four designs and eight horizons (runs A and B pooled; {len(fwd_bad)} of {len(fwd_lo)} cells above DR-1's bound), the drift check left every rate unchanged, and a constant long position, which PR-1.3's statistic charges exactly zero, was rejected at up to {long_lo[long_worst]['p']:.3f} ({long_worst.replace('|', ', ')}: the t test on few blocks). Until the Overtoad rules, PR-1.3's statistic remains U1's pre-registered verdict: a U1 verdict is computed on it and reported with its measured distortion beside it, and D4 asks for the ruling before L5's pre-registration is frozen",
            "sources": [],
            "evidence_strength": "no fetched source addresses the t test on non-overlapping block returns: its standing is PR-1.3's and PR-1.2e's admission and this line's size check (Student t on B - 1 is exact only for independent normal blocks); the economic reading of U1 is D4-R5's (l1:kmz2024, l1:nagel2025)",
            "size_check": "sims/size_summary.json returns_pooled[*][u1]; size_tables.md Tables 5, 5b and 5c",
        },
        {
            "class": "U3 threshold: non-inferiority of QLIKE to HAR and to GARCH(1,1), delta_3 on the ratio after removing the proxy's noise floor (owner ruling of 2026-12-04T01:35:00Z)",
            "pre_registration": "PR-1.3 (U3 metric and threshold), PR-2.1 (SESOI_U3), PR-3.1; owner ruling (d) in preregistration_phase1_log.md",
            "test": "PR-3.1's bootstrap on the linear (Fieller) form D = mean L_model - (1 + delta_3) mean L_baseline + delta_3 F_h; non-inferiority is claimed when the more conservative of the 95% upper bounds at b and 2b is below 0, which equals the noise-corrected ratio's bound below 1 + delta_3 whenever mean L_baseline > F_h and never divides by a near-zero excess loss",
            "losses": "QLIKE in Patton's normalized form decides; MSE on variance is reported beside (both robust: Patton 2011)",
            "noise_floor": {"definition": "F_h = E[-ln(RV_h / IV_h)], the QLIKE loss of the latent integrated variance against its daily-squared-return proxy; additive in expected loss, so the corrected ratio is the ratio of losses measured against IV_h", "estimator_choice_dr9": size["floor_dr9"]},
            "u3_size": size["u3_pooled"],
            "sources": ["patton2011_l2", "l1:patton2011"],
            "evidence_strength": "one author group among the fetched sources for the robust losses (Patton 2011, who credits Hansen and Lunde 2006 with the sufficient condition and Meddahi 2001 with the regression result; neither was fetched); the noise-floor estimator is this line's derivation, checked by simulation",
            "size_check": "sims/size_summary.json u3_pooled; floor accuracy in floor_accuracy; size_tables.md Tables 6 and 7",
        },
        {
            "class": "model confidence sets (Hansen, Lunde and Nason 2011)",
            "pre_registration": "none: no rule of the pre-registration names one (PR-0.1 (a)), so an MCS decides no verdict",
            "test": f"reported beside only, and only at h {mcs_h} (DR-6 read at the set's own 0.10 level: SIZE-OK and duplicated there, not at the other horizons; the consequence is post hoc, DR-8): T_max with its elimination rule, stationary bootstrap at PR-3.1's b, B 2,000, alpha_MCS 0.10, on the per-date losses of every configuration and baseline a comparison reads",
            "mcs_size": size["mcs_pooled"],
            "sources": ["hln2011"],
            "evidence_strength": "one author group (peer-reviewed; widely applied in volatility forecasting)",
            "size_check": "sims/size_summary.json mcs_pooled; size_tables.md Table 8",
        },
        {
            "class": "economic metrics as a verdict on return forecasts",
            "pre_registration": "PR-1.3 (U1's economic threshold; U2's statistical one)",
            "test": "U1's pre-registered net-of-cost block test is the only economic verdict (for U1); for U2 and every share verdict economic metrics are reported beside and decide nothing; a positive economic result with R2 at or below the train mean's is reported with its mechanism and never read as U2 skill",
            "sources": ["l1:kmz2024", "l1:nagel2025"],
            "evidence_strength": "contested between two author groups (Kelly, Malamud and Zhou; Nagel)",
            "size_check": "U1's (above)",
        },
        {
            "class": "the factorial's contrasts (PR-7.4)",
            "status": "fixed by the pre-registration (PR-3.1's joint date-block bootstrap, PR-3.3's four values, PR-7.4's estimator): nothing left for D4. The bootstrap machinery's size on a return differential is R3's in size_tables.md Tables 1, 1b and 3, SIZE-OK at no horizon on any of the three series, so PR-3.8's calibration on L5's own configurations must check it",
        },
        {
            "class": "E6's ratio rule (PR-3.6)",
            "status": "stays L5's: its interval is a property of T1.2's Monte Carlo design (levels, repetitions, the probit), which Part 9 leaves to L5's pre-registration",
            "recommendation": "resample T1.2's repetitions within each level independently for the fitted model and the shrunk oracle, refit both probits, B 2,000 percentile interval of the ratio; check its coverage on a synthetic power curve whose ratio is exactly 2 and exactly 1.25 before any T1.2 result is read",
        },
        {
            "class": "E7's heterogeneity test across folds (Cochran's Q)",
            "pre_registration": "plan Part 1.2 E7 row (ratified as written by PR-3.8; alpha and drift size L5's)",
            "test": "Cochran's Q on the five eval blocks' coefficients of the pre-registered predictor, chi-square with K - 1 degrees of freedom",
            "variance_route_size": e7,
            "size_check_design": "the one-ticker designs (t1_lb64, t1_lb32) at h 1, 2, 3 and 5; the predictor the window-end day's return (a stand-in for the one L5 pre-registers), its coefficient zero in every fold; each block's variance by HC1 and by Bartlett weights at max(2h, ceil(1.3 sqrt(n_k))) lags (21 at these sizes)",
            "verdict": "DR-7: neither route SIZE-OK against chi-square (HC1 slightly oversized, Bartlett far), so Q's reference distribution stays L5's to calibrate by simulation, with HC1 the variance at h 1 (heteroskedasticity-consistent with no lag, consistent for a martingale-difference score) and an admitted HAC route at h > 1 (PR-1.2e: the ratified E7 row reads HAC-estimated coefficients)",
            "size_check": "sims/size_summary.json returns_pooled[t1_*|light|h][e7]; size_tables.md Table 9",
        },
    ]
    status = {}
    for rec in records:
        if "sources" in rec:
            status.update(_sources_ok(catalog, rec["sources"]))
    out = {"prereg": prereg, "prereg_log": {"path": C.rel(C.PREREG_LOG_PATH), "sha256": C.sha256_file(C.PREREG_LOG_PATH)}, "decision_rules": size["decision_rules"], "decision_rules_sha256": size["decision_rules_sha256"], "size_summary_sha256": C.sha256_file(C.OUT / "sims" / "size_summary.json"), "sources_catalog_sha256": C.sha256_file(C.OUT / "sources_catalog.json"), "source_status": status, "result_review": "revised after the two-lane result review of 2026-12-05 (validation/l2a-review/; the note's Validation record)", "rulings": records}
    sha = C.write_json(C.OUT / "d4_rulings.json", out)
    C.log_line(f"rulings: d4_rulings.json sha256 {sha[:16]}")
    return 0


def _f(x: Any, nd: int = 3) -> str:
    return "n/a" if x is None else f"{x:.{nd}f}"


def _cand_cells(routes: dict[str, Any], h: int, names: tuple[str, ...]) -> str:
    cand = {c["route"]: c for c in routes[str(h)]["candidates"]}
    return " | ".join(f"{_f(cand[k]['max_size'])}{'' if cand[k]['size_ok_all'] else ' (not OK)'}" if k in cand else "n/a" for k in names)


def _u1_cell(pooled: dict[str, Any], key: str, metrics: tuple[str, ...]) -> str:
    cell = pooled.get(key, {}).get("u1", {})
    return " / ".join(_f(cell[m]["p"]) if m in cell else "n/a" for m in metrics)


def tables() -> int:
    """Render the pooled size checks as markdown tables (reports/.../l2/size_tables.md), so that every number the note
    quotes comes from size_summary.json and d4_rulings.json, never by hand."""
    C.check_prereg()
    size = json.loads((C.OUT / "sims" / "size_summary.json").read_text(encoding="utf-8"))
    rul = json.loads((C.OUT / "d4_rulings.json").read_text(encoding="utf-8"))
    pooled = size["returns_pooled"]
    run_a = json.loads((C.OUT / "sims" / "returns_runA.json").read_text(encoding="utf-8"))["summary"]
    u2 = rul["rulings"][0]["inference_route_per_h"]
    cw = rul["rulings"][1]["inference_route_per_h"]
    out = ["# L2 part A: the D4 size checks, pooled over runs A and B", "", f"From `sims/size_summary.json` (sha256 `{C.sha256_file(C.OUT / 'sims' / 'size_summary.json')}`) and `d4_rulings.json`, as revised after the result review of 2026-12-05 (R1's and U1's blocks inside each fold; U1 at c = 5 bp; R3 on every series; the decision rules' L = 2h candidate in the selection; Bartlett at b near 0.5 and 1 beside, post hoc; the model confidence set read at its own level). Rejection rates under the null at one-sided 5% (largest over the four designs and two readouts unless stated); SIZE-OK means at most 0.05 + 2 sqrt(0.05 x 0.95 / N) (DR-1).", ""]
    u2_method = rul["rulings"][0]["pre_registered_primary_null_outcome"]["routes_per_h"]
    head = "| h | ruled route | rule | R2 at L_A | R2 at L_B | R2 at L_2h | R1 (in-fold blocks) | R3 | ruled route's largest size (MC SE) | ruled route's smallest power |"
    for title, routes in (("Table 1. U2 at the forecast level (the n series): the route per horizon by the decision rules", u2), ("Table 1b. U2 at the method level (the centered differential, the decision rules' primary): the route per horizon by the decision rules", u2_method), ("Table 3. The Clark-West statistic beside U2: the route per horizon by the decision rules", cw)):
        out += [f"## {title}", "", "Largest size over designs and readouts per route; '(not OK)' marks a route not SIZE-OK on every cell.", "", head, "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for h in HORIZONS:
            r = routes[str(h)]
            out.append(f"| {h} | {r['route']} | {r['rule']} | {_cand_cells(routes, h, ADMITTED)} | {_f(r['chosen_max_size'])} ({_f(r['chosen_max_size_mc_se'])}) | {_f(r['chosen_min_power'])} |")
        out.append("")
    out += ["## Table 1c. Post hoc (DR-8): Bartlett weights at b near 0.5 and at b = 1 with fixed-b critical values, admitted by PR-1.2e but not named by the decision rules (never selected)", "", "Largest size over designs and readouts; critical values from Kiefer and Vogelsang's Table I (KV: 2.781 at b 0.5, 3.764 at b 1) and from this line's simulated table at T 1,280 (sim: 2.767, 3.793).", "", "| series | h | b 0.5, KV | b 0.5, sim | b 1, KV | b 1, sim | b 1, KV: smallest power |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for label, routes in (("forecast level (n)", u2), ("method level (centered d)", u2_method), ("Clark-West (f)", cw)):
        for h in HORIZONS:
            ph = routes[str(h)]["posthoc_large_b"]
            cells = " | ".join(f"{_f(ph[k]['max_size'])}{'' if ph[k]['size_ok_all'] else ' (not OK)'}" for k in ("R2_L_b05_kv", "R2_L_b05", "R2_L_b1_kv", "R2_L_b1"))
            out.append(f"| {label} | {h} | {cells} | {_f(ph['R2_L_b1_kv']['min_power'])} |")
    out.append("")
    out += ["## Table 2. The study's lags and the inadmissible comparators at the forecast level (the n series; largest size over designs and readouts)", "", "| h | harness lag 7, normal | lag 15, normal | lag h, normal | L_A, normal | HLN rectangular (negative estimates not rejected) | harness lag, dm_t > 2.0 | lag 15, dm_t > 2.0 |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for h in HORIZONS:
        comp = rul["rulings"][2]["comparators_size"][str(h)]
        out.append(f"| {h} | {_f(comp['normal_harness']['max_size'])} | {_f(comp['normal_lag15']['max_size'])} | {_f(comp['normal_lag_h']['max_size'])} | {_f(comp['normal_L_A']['max_size'])} | {_f(comp['HLN_rect']['max_size'])} | {_f(comp['normal_harness']['max_size_dm_gt_2'])} | {_f(comp['normal_lag15']['max_size_dm_gt_2'])} |")
    out.append("")
    out += ["## Table 4. Per design: the forecast level's ruled route (n), and the same route at the method level (centered d)", "", "| design | readout | h | T | ruled route | size, forecast level (Monte Carlo SE) | power at the local alternative | size, method level | duplicated A and B |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for design in DESIGNS:
        for readout in READOUTS:
            for h in HORIZONS:
                cell = pooled.get(f"{design}|{readout}|{h}")
                if cell is None:
                    continue
                route = u2[str(h)]["route"]
                s = cell["n"][route]["size"]
                pw = cell["n"][route].get("power", {"p": None})
                sm = cell["dtil"][route]["size"]
                out.append(f"| {design} | {readout} | {h} | {run_a[f'{design}|{readout}|{h}']['T_mean']:.0f} | {route} | {_f(s['p'])} ({_f(s['mc_se'])}) | {_f(pw['p'])} | {_f(sm['p'])} | {'yes' if s['duplicated'] else 'NO'} |")
    out.append("")
    out += ["## Table 5. U1 on PR-1.3's statistic: the block t test at the gross no-skill boundary (size) and net of c = 5 bp, on the in-fold blocks and on the line's first geometry", "", "| h | in-fold blocks: largest size | smallest size | net of 5 bp, largest | first geometry: largest size | net of 5 bp, largest |", "| --- | --- | --- | --- | --- | --- |"]
    for h in HORIZONS:
        keys = [f"{d}|{r}|{h}" for d in DESIGNS for r in READOUTS if f"{d}|{r}|{h}" in pooled]
        sizes = [pooled[k]["u1"]["size_gross"]["p"] for k in keys]
        nets = [pooled[k]["u1"]["net_rejection"]["p"] for k in keys]
        line_s = [pooled[k]["u1"]["line_size_gross"]["p"] for k in keys]
        line_n = [pooled[k]["u1"]["line_net_rejection"]["p"] for k in keys]
        out.append(f"| {h} | {_f(max(sizes))} | {_f(min(sizes))} | {_f(max(nets))} | {_f(max(line_s))} | {_f(max(line_n))} |")
    out.append("")
    out += ["## Table 5b. U1's demeaning rules at the gross no-skill boundary, in-fold blocks, both readouts, runs A and B pooled (post hoc, DR-8): the eval block's own mean (PR-1.3) / none / the mean of the fold's later blocks / the same with each fold's last block left out of the score (the proposal, P1)", "", "| design | readout | h 1 | h 2 | h 3 | h 5 | h 10 | h 21 | h 42 | h 63 |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for design in DESIGNS:
        for readout in READOUTS:
            cells = " | ".join(_u1_cell(pooled, f"{design}|{readout}|{h}", ("size_gross", "size_gross_none", "size_gross_forward", "size_gross_forward_last_out")) for h in HORIZONS)
            out.append(f"| {design} | {readout} | {cells} |")
    out.append("")
    out += ["## Table 5c. U1's checks (post hoc, DR-8), same four rules in the same order: a drift of 0.0004 a day added to every block return with the readout's positions held as made (larger of the two readouts), a constant long position under that drift, and a no-skill reversal position (minus the sign of the trailing h-session return) at zero drift", "", "| check | design | h 1 | h 2 | h 3 | h 5 | h 10 | h 21 | h 42 | h 63 |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    four = ("eval", "none", "forward", "forward_last_out")
    for design in DESIGNS:
        cells = []
        for h in HORIZONS:
            vals = []
            for how in four:
                rs = [pooled[f"{design}|{r}|{h}"]["u1"][f"drift_{how}"]["p"] for r in READOUTS if f"{design}|{r}|{h}" in pooled]
                vals.append(_f(max(rs)))
            cells.append(" / ".join(vals))
        out.append(f"| drift, readout positions | {design} | {' | '.join(cells)} |")
    for label, prefix in (("drift, constant long", "const_long_drift"), ("reversal, zero drift", "reversal")):
        for design in DESIGNS:
            cells = " | ".join(_u1_cell(pooled, f"{design}|light|{h}", tuple(f"{prefix}_{how}" for how in four)) for h in HORIZONS)
            out.append(f"| {label} | {design} | {cells} |")
    out.append("")
    u3 = size["u3_pooled"]
    out += ["## Table 6. U3: non-inferiority claimed at the noise-corrected boundary (size) and at a corrected ratio of 1 (power); GARCH(1,1)-t design, one ticker", "", "| h | R3 with the true floor | R3 with M1's floor | R3 with M2's floor | R3 power, true floor | PR-1.3's raw ratio as first written | R2 at L_A (beside) | R1, in-fold blocks (beside) |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for h in HORIZONS:
        row = u3[str(h)]
        out.append(f"| {h} | {_f(row['claim_true']['p'])} | {_f(row['claim_m1']['p'])} | {_f(row['claim_m2']['p'])} | {_f(row['claim_power']['p'])} | {_f(row['claim_raw_ratio_pr13_as_written']['p'])} | {_f(row['claim_R2_L_A']['p'])} | {_f(row['claim_R1_nob']['p'])} |")
    out.append("")
    out += ["## Table 7. The proxy's noise floor: true value and the two estimators (bias, root mean squared error), per ticker", "", "| DGP | h | true F_h | M1 bias | M1 RMSE | M2 bias | M2 RMSE |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for dgp in ("garch", "sv"):
        for h in HORIZONS:
            a = size["floor_accuracy"][dgp]["A"]["per_h"][str(h)]
            b = size["floor_accuracy"][dgp]["B"]["per_h"][str(h)]
            out.append(f"| {dgp} | {h} | {_f(a['F_true'], 4)} | {_f(0.5 * (a['m1_bias'] + b['m1_bias']), 4)} | {_f(0.5 * (a['m1_rmse'] + b['m1_rmse']), 4)} | {_f(0.5 * (a['m2_bias'] + b['m2_bias']), 4)} | {_f(0.5 * (a['m2_rmse'] + b['m2_rmse']), 4)} |")
    out.append("")
    out += [f"DR-9's choice: {size['floor_dr9']['chosen']} (largest RMSE of F_1 over the two DGPs and both runs: {json.dumps({k: round(v, 4) for k, v in size['floor_dr9']['worst_rmse_F1'].items()})}).", ""]
    out += ["## Table 8. The model confidence set: the first equivalence test's rejection rate with four models of equal expected loss, read by DR-1 at each set's own level (bound 0.1134 at alpha_MCS 0.10, 0.0597 at 0.05, N 2,000)", "", "| h | at alpha_MCS 0.10 (MC SE) | SIZE-OK at 0.10 | at 0.05 | SIZE-OK at 0.05 |", "| --- | --- | --- | --- | --- |"]
    for h in HORIZONS:
        m = size["mcs_pooled"][str(h)]
        out.append(f"| {h} | {_f(m['alpha_0.10']['p'])} ({_f(m['alpha_0.10']['mc_se'])}) | {'yes' if m['alpha_0.10']['size_ok'] else 'no'} | {_f(m['alpha_0.05']['p'])} | {'yes' if m['alpha_0.05']['size_ok'] else 'no'} |")
    out.append("")
    out += ["## Table 9. E7: Cochran's Q across the five eval blocks under homogeneity (chi-square, 4 df, 5%)", "", "| design | h | HC1 size | Bartlett size |", "| --- | --- | --- | --- |"]
    for design in ("t1_lb64", "t1_lb32"):
        for h in (1, 2, 3, 5):
            cell = pooled.get(f"{design}|light|{h}", {})
            if "e7" in cell:
                out.append(f"| {design} | {h} | {_f(cell['e7']['size_hc1']['p'])} | {_f(cell['e7']['size_nw']['p'])} |")
    out.append("")
    out += ["## Table 10. For the Overtoad, P1 (U1's test): size at the gross no-skill boundary per readout and horizon, largest / smallest over the four designs (runs A and B pooled, in-fold blocks)", "", "| option | readout | h 1 | h 2 | h 3 | h 5 | h 10 | h 21 | h 42 | h 63 |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for label, metric in (("1, PR-1.3's statistic (as pre-registered)", "size_gross"), ("2, the proposal (later-block mean, last block left out)", "size_gross_forward_last_out"), ("(for reference) later-block mean, last block scored", "size_gross_forward")):
        for readout in READOUTS:
            cells = []
            for h in HORIZONS:
                vals = [pooled[f"{d}|{readout}|{h}"]["u1"][metric]["p"] for d in DESIGNS if f"{d}|{readout}|{h}" in pooled]
                cells.append(f"{_f(max(vals))} / {_f(min(vals))}")
            out.append(f"| {label} | {readout} | {' | '.join(cells)} |")
    out.append("")
    out += ["## Table 11. For the Overtoad, P2 (U2's null): size per readout and horizon, largest over the four designs (runs A and B pooled)", "", "| option and route | readout | h 1 | h 2 | h 3 | h 5 | h 10 | h 21 | h 42 | h 63 |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    rows = (("1, forecast level: the ruled route per h", "n", lambda h: u2[str(h)]["route"]), ("2, method level: Bartlett at b = 1, critical value 3.764 (post hoc)", "dtil", lambda h: "R2_L_b1_kv"), ("2, method level: the route the decision rules select", "dtil", lambda h: u2_method[str(h)]["route"]))
    for label, ser, route_of in rows:
        for readout in READOUTS:
            cells = []
            for h in HORIZONS:
                vals = [pooled[f"{d}|{readout}|{h}"][ser][route_of(h)]["size"]["p"] for d in DESIGNS if f"{d}|{readout}|{h}" in pooled]
                cells.append(_f(max(vals)))
            out.append(f"| {label} | {readout} | {' | '.join(cells)} |")
    out.append("")
    out.append("Routes per h in Table 11: option 1, " + "; ".join(f"h {h} {u2[str(h)]['route']}" for h in HORIZONS) + "; option 2's decision-rule route, " + "; ".join(f"h {h} {u2_method[str(h)]['route']}" for h in HORIZONS) + ".")
    sha = C.write_text(C.OUT / "size_tables.md", "\n".join(out))
    C.log_line(f"tables: size_tables.md sha256 {sha[:16]}")
    return 0


def sha256sums() -> int:
    """Copy the decision rules beside the outputs, then write SHA256SUMS and outputs_manifest.json over every file under
    reports/.../l2/ (except the two files themselves)."""
    C.check_prereg()
    shutil.copyfile(C.L2_TMP / "DECISION_RULES.md", C.OUT / "d4_decision_rules.md")
    files = sorted(p for p in C.OUT.rglob("*") if p.is_file() and p.name not in ("SHA256SUMS", "outputs_manifest.json"))
    lines = [f"{C.sha256_file(p)}  {p.relative_to(C.OUT)}" for p in files]
    C.write_text(C.OUT / "SHA256SUMS", "\n".join(lines))
    manifest = {"prereg": C.check_prereg(), "utc": C.utc_now(), "files": {str(p.relative_to(C.OUT)): C.sha256_file(p) for p in files}}
    C.write_json(C.OUT / "outputs_manifest.json", manifest)
    C.log_line(f"sha256sums: {len(files)} files")
    return 0


if __name__ == "__main__":
    MODES = {"build": build, "tables": tables, "sha256sums": sha256sums}
    sys.exit(MODES[sys.argv[1] if len(sys.argv) > 1 else "build"]())
