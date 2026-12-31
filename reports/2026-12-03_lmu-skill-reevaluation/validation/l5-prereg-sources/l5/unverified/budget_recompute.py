"""
Recompute lane L5D's BUDGET.md from its own stated inputs, re-cost it under draft v0.2's declared inputs, and trace its
timing rates to their records (lane L5U, item U1). Arithmetic only: no timing probe, no model, no harness.

Project: juniper-ml
Sub-Project: ad-hoc tooling (LMU skill-study reevaluation arc, line L5, lane L5U)
Author: Paul Calnon
Created: 2026-12-13
Status: ad-hoc -- investigation (tmp/reeval/briefs/L5_UNVERIFIED.md, item U1)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/reeval/l5/prereg_draft/BUDGET.md (sha256 1d6b2b92...); tmp/reeval/l5/prereg_v0_2/l5_preregistration_DRAFT_v0_2.md

Usage (JuniperCascor1, -B, PYTHONDONTWRITEBYTECODE=1): python -B budget_recompute.py > budget_recompute.out
Writes budget_recompute.json beside it. Every figure is CPU time at one BLAS thread, in hours unless named seconds.
The variants are this lane's arithmetic on BUDGET.md's own rates unless a variant names another rate and its record.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import re
import statistics
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
BUDGET = ROOT / "tmp" / "reeval" / "l5" / "prereg_draft" / "BUDGET.md"
DRAFT = ROOT / "tmp" / "reeval" / "l5" / "prereg_v0_2" / "l5_preregistration_DRAFT_v0_2.md"
PROBES = ROOT / "tmp" / "reeval-design-r1" / "lane-DB" / "probes"
N3 = ROOT / "reports" / "2026-12-03_lmu-skill-reevaluation" / "l0" / "n3_step_matrices.json"
STUDY_RESULTS = ROOT / "reports" / "2026-12-01_lmu-equities-skill-study" / "results"
OUT_JSON = HERE / "budget_recompute.json"
BUDGET_SHA256 = "1d6b2b925caf9a062c48f9502f1f7235f4fb63d866cb2e305269f0a8bc9f5122"
DRAFT_SHA256 = "f722a0494b01f676f086cdcae15526612dca9c3032bbc318a6e1b55b44278461"

# BUDGET.md's stated inputs (its section 1, its extrapolation paragraph, and lane L5D's LOG.md step R3-30).
RATES = {"lin1": 0.014, "rff1": 0.16, "lin5": 0.07, "rff5": 0.6, "lin20": 0.28}
D32_FACTOR = 2.0
LEVELS_BASE, LEVELS_EXT, VALUE_LEVELS_BUDGET, REPS = 11, 2, 6, 200
FULL_CV_LOW, FULL_CV_HIGH = 0.7, 8.0
PRINTED = {
    "A": (38.7, 22.7), "B": (38.2, 21.2), "C": (18.5, 10.9), "D": (106.8, 62.6), "E": (39.0, 22.9), "F": (37.0, 21.7),
    "G": (139.8, 82.0), "P": (102.9, 60.3), "T1.2": (521.0, 304.2), "T1.3": (174.5, 15.3), "factorial": (12.4, 1.1),
    "T3.2": (4.3, 0.4), "T2.1+C5(i)": (50.0, 15.0), "T1.1": (0.5, 0.5), "total": (763.0, 337.0), "wall": (191.0, 84.0),
    "G_under_Q4_B": (283.4, None), "T1.2_wall": (130.0, 76.0),
}


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def reps_per_cell(value_levels: int, extension: bool = True, dup_value_levels: bool = True, null: bool = True) -> int:
    """Cross-validations per (configuration, dataset, structure or arm): primary levels, the duplicate (L5-1.11: the two
    bracketing levels and every value level), the null arm and its duplicate (L5-4.5)."""
    primary = (LEVELS_BASE + (LEVELS_EXT if extension else 0) + value_levels) * REPS
    duplicate = (2 + (value_levels if dup_value_levels else 0)) * REPS
    return primary + duplicate + (2 * REPS if null else 0)


# Blocks: (rate key, count of (configuration, dataset, structure or arm, horizon) cells, rate multiplier).
def blocks(pooled_datasets: int = 1, g_pooled_arms: int = 2) -> dict[str, list[tuple[str, int, float]]]:
    return {
        "A": [("rff1", 2 * 4, 1.0), ("lin1", 3 * 4, 1.0), ("rff5", 2 * 16, 1.0), ("lin5", 3 * 16, 1.0)],
        "B": [("rff1", 2 * 4 * 2, 1.0), ("lin1", 3 * 4 * 2, 1.0), ("rff5", 2 * 8 * 2, 1.0), ("lin5", 3 * 8 * 2, 1.0)],
        "C": [("rff1", 2 * 4, 1.0), ("lin1", 1 * 4, 1.0), ("rff5", 2 * 8, 1.0), ("lin5", 1 * 8, 1.0)],
        "D": [("rff1", 2 * 8, D32_FACTOR), ("lin1", 1 * 8, D32_FACTOR), ("rff5", 2 * 24, D32_FACTOR), ("lin5", 1 * 24, D32_FACTOR)],
        "E": [("rff1", 2 * 4 * 2, 1.0), ("lin1", 2 * 4 * 2, 1.0), ("rff5", 2 * 8 * 2, 1.0), ("lin5", 2 * 8 * 2, 1.0)],
        "F": [("rff1", 2 * 4 * 2, 1.0), ("lin1", 1 * 4 * 2, 1.0), ("rff5", 2 * 8 * 2, 1.0), ("lin5", 1 * 8 * 2, 1.0)],
        "G": [("rff5", 2 * 8 * 7, 1.0), ("lin5", 3 * 8 * 7, 1.0), ("lin20", 2 * 7 * g_pooled_arms * pooled_datasets, 1.0)],
        "P": [("lin20", 2 * 2 * pooled_datasets, 1.0), ("lin20", 10 * 2 * 8 * pooled_datasets, 1.0), ("lin5", 4 * 8 * 8, 1.0)],
    }


def t12(reps: int, reps_b: int, rates: dict[str, float] | None = None, **kw: Any) -> dict[str, float]:
    rates = rates or RATES
    out = {}
    for name, spec in blocks(**kw).items():
        r = reps_b if name == "B" else reps
        out[name] = sum(n * r * rates[key] * mult for key, n, mult in spec) / 3600.0
    out["T1.2"] = sum(out[k] for k in "ABCDEFGP")
    return out


def t13(series: int) -> tuple[float, float]:
    low = series * (8 * FULL_CV_LOW + 9 * RATES["lin1"]) / 3600.0
    high = series * (8 * FULL_CV_HIGH + 9 * RATES["rff1"]) / 3600.0
    return low, high


def totals(t12_high: float, t12_low: float, t13_pair: tuple[float, float], extra_high: float = 0.0, extra_low: float = 0.0) -> tuple[float, float]:
    t21 = (15.0, 15.0 * 10 / 3)
    fact = (5600 * FULL_CV_LOW / 3600.0, 5600 * FULL_CV_HIGH / 3600.0)
    t32 = (1920 * FULL_CV_LOW / 3600.0, 1920 * FULL_CV_HIGH / 3600.0)
    high = t12_high + t13_pair[1] + t21[1] + fact[1] + t32[1] + 0.5 + extra_high
    low = t12_low + t13_pair[0] + t21[0] + fact[0] + t32[0] + 0.5 + extra_low
    return high, low


def probe_rates() -> list[dict[str, Any]]:
    """Lane D-B's measured seconds per cross-validation (its probe outputs), with each run's dataset and configuration."""
    rows = []
    for path in sorted(PROBES.glob("fitted_power_probe_*.out")):
        with open(path, encoding="utf-8") as handle:
            lines = handle.read().splitlines()
        current = None
        for line in lines:
            head = re.match(r"^(\S+) (\S+): memory columns (\d+), eval rows (\d+)", line)
            if head:
                current = {"file": str(path.relative_to(ROOT)), "dataset": head.group(1), "configuration": head.group(2), "memory_columns": int(head.group(3)), "eval_rows": int(head.group(4))}
            timing = re.search(r"(\d+) cross-validations in ([\d.]+) s \(([\d.]+) s each", line)
            if timing and current:
                rows.append({**current, "cross_validations": int(timing.group(1)), "seconds_each": float(timing.group(3))})
    return rows


def n3_means() -> dict[str, float]:
    with open(N3, encoding="utf-8") as handle:
        points = json.load(handle)["result"]["points"]
    by_d: dict[int, list[float]] = {}
    for p in points:
        by_d.setdefault(int(p["d"]), []).append(float(p["seconds"]))
    return {str(d): round(statistics.mean(v), 3) for d, v in sorted(by_d.items()) if d in (16, 24, 32, 64, 100)}


def study_seconds() -> dict[str, Any]:
    """The study's per-record seconds (result.seconds) by (file, d, readout): the record behind '0.7 to 8 s'."""
    out: dict[str, Any] = {}
    for name in ("s1_ofat", "g02_prototypes"):
        by: dict[tuple[Any, Any], list[float]] = {}
        with gzip.open(STUDY_RESULTS / f"{name}.jsonl.gz", "rt", encoding="utf-8") as handle:
            for line in handle:
                rec = json.loads(line)
                sec = (rec.get("result") or {}).get("seconds")
                if isinstance(sec, (int, float)):
                    cfg = rec.get("cfg") or {}
                    by.setdefault((cfg.get("d"), cfg.get("readout")), []).append(float(sec))
        for (d, readout), vals in sorted(by.items(), key=lambda kv: (str(kv[0][0]).zfill(4), str(kv[0][1]))):
            if d in (16, 24, 32):
                vals.sort()
                n = len(vals)
                out[f"{name} d{d} {readout}"] = {"n": n, "q25": round(vals[n // 4], 2), "median": round(statistics.median(vals), 2), "q75": round(vals[(3 * n) // 4], 2)}
    return out


def main() -> int:
    if sha256_of(BUDGET) != BUDGET_SHA256 or sha256_of(DRAFT) != DRAFT_SHA256:
        raise SystemExit("BUDGET.md or the v0.2 draft differs from the sha256 this script was written against: stop")
    report: dict[str, Any] = {"inputs": {"BUDGET.md": {"path": str(BUDGET.relative_to(ROOT)), "sha256": BUDGET_SHA256}, "draft_v0_2": {"path": str(DRAFT.relative_to(ROOT)), "sha256": DRAFT_SHA256}}}

    # 1. BUDGET.md's figures from its own stated inputs.
    u, l_ = reps_per_cell(VALUE_LEVELS_BUDGET), 13 * REPS + 2 * REPS + 2 * REPS
    base = t12(u, u - 400)
    base_low = t12(l_, l_ - 400)
    t13_pair = t13(24 * 200 * 2)
    high, low = totals(base["T1.2"], base_low["T1.2"], t13_pair)
    g_q4b = (2 * 4 * 7 * u * RATES["rff1"] + 3 * 4 * 7 * u * RATES["lin1"] + 2 * 16 * 7 * u * RATES["rff5"] + 3 * 16 * 7 * u * RATES["lin5"] + 2 * 7 * 2 * u * RATES["lin20"]) / 3600.0
    block_a_parts = {"rff_single_s": 2 * 4 * u * RATES["rff1"], "lin_single_s": 3 * 4 * u * RATES["lin1"], "rff_pools_s": 2 * 16 * u * RATES["rff5"], "lin_pools_s": 3 * 16 * u * RATES["lin5"]}
    recomputed = {k: (round(base[k], 3), round(base_low[k], 3)) for k in "ABCDEFGP"}
    recomputed["T1.2"] = (round(base["T1.2"], 3), round(base_low["T1.2"], 3))
    recomputed["T1.3"] = (round(t13_pair[1], 3), round(t13_pair[0], 3))
    recomputed["factorial"] = (round(5600 * FULL_CV_HIGH / 3600, 3), round(5600 * FULL_CV_LOW / 3600, 3))
    recomputed["T3.2"] = (round(1920 * FULL_CV_HIGH / 3600, 3), round(1920 * FULL_CV_LOW / 3600, 3))
    recomputed["T2.1+C5(i)"] = (50.0, 15.0)
    recomputed["T1.1"] = (0.5, 0.5)
    recomputed["total"] = (round(high, 3), round(low, 3))
    recomputed["wall"] = (round(high / 4, 3), round(low / 4, 3))
    recomputed["G_under_Q4_B"] = (round(g_q4b, 3), None)
    recomputed["T1.2_wall"] = (round(base["T1.2"] / 4, 3), round(base_low["T1.2"] / 4, 3))
    rounded_low_sum = round(base_low["T1.2"], 1) + round(t13_pair[0], 1) + 15.0 + round(5600 * FULL_CV_LOW / 3600, 1) + round(1920 * FULL_CV_LOW / 3600, 1) + 0.5
    check = {}
    for key, (p_hi, p_lo) in PRINTED.items():
        r_hi, r_lo = recomputed[key]
        digits = 0 if key in ("total", "wall", "T1.2_wall") else 1
        ok_hi = round(r_hi, digits) == p_hi
        ok_lo = True if p_lo is None else round(r_lo, digits) == p_lo
        check[key] = {"printed": [p_hi, p_lo], "recomputed": [r_hi, r_lo], "match_at_printed_rounding": ok_hi and ok_lo}
    report["step1_budget_as_stated"] = {
        "U_cvs_per_cell": u, "L_cvs_per_cell": l_, "U_block_B": u - 400, "L_block_B": l_ - 400,
        "block_A_at_U_seconds": {k: round(v, 1) for k, v in block_a_parts.items()} | {"total_s": round(sum(block_a_parts.values()), 1)},
        "block_A_cvs_at_U": 5 * 20 * u, "G_ratio_Q4_B_over_A": round(g_q4b / base["G"], 3),
        "lower_total_from_rounded_parts": round(rounded_low_sum, 2), "figures": check,
        "keras_rate_arithmetic": {"min_per_500_epochs": [round(500 * 5.35 / 60, 1), round(500 * 6.01 / 60, 1)], "18_runs_h": [round(18 * 500 * 5.35 / 3600, 2), round(18 * 500 * 6.01 / 3600, 2)], "60_runs_h": [round(60 * 500 * 5.35 / 3600, 2), round(60 * 500 * 6.01 / 3600, 2)]},
    }

    # 2. Variants: BUDGET.md's inputs replaced by v0.2's declared ones (definite), or by an open point's reading (conditional).
    v: dict[str, Any] = {}
    u7 = reps_per_cell(7)
    hi7 = t12(u7, u7 - 400)["T1.2"]
    v["M1_value_levels_7"] = {"kind": "definite (v0.2 L5-4.3: at most seven per (cell, structure); BUDGET.md: six)", "U_cvs_per_cell": u7, "delta_upper_h": round(hi7 - base["T1.2"], 2), "delta_lower_h": 0.0}
    l_dup = 13 * REPS + (2 + 2) * REPS + 2 * REPS
    lo_dup = t12(l_dup, l_dup - 400)["T1.2"]
    v["M2_lower_count_duplicate"] = {"kind": "definite, internal (L5-1.11 duplicates every value level; L counts the two bracketing levels only)", "L_cvs_per_cell": l_dup, "delta_upper_h": 0.0, "delta_lower_h": round(lo_dup - base_low["T1.2"], 2)}
    t13_single = t13(24 * 200)
    v["M3_t13_not_resimulated"] = {"kind": "definite (v0.1 and v0.2 L5-5.5 duplicate T1.3 by two implementations, not a second simulation)", "delta_upper_h": round(t13_single[1] - t13_pair[1], 2), "delta_lower_h": round(t13_single[0] - t13_pair[0], 2)}
    for p_reps, tag in ((u, "at_U_5800"), (u7, "at_U_6200")):
        two = t12(p_reps, p_reps - 400, pooled_datasets=2)["T1.2"] - t12(p_reps, p_reps - 400)["T1.2"]
        v.setdefault("C1_pooled_design_two_lookbacks", {"kind": "conditional on open point P7 (one pooled dataset or two)"})[f"delta_upper_h_{tag}"] = round(two, 2)
    one_arm = t12(u, u - 400, g_pooled_arms=1)["T1.2"] - base["T1.2"]
    v["C2_block_G_pooled_one_arm"] = {"kind": "conditional on open point P6 (both pooled arms at h > 1, or one)", "delta_upper_h": round(one_arm, 2)}
    v["C3_e5_single_ticker_arm"] = {"kind": "conditional on open point P6 (v0.2 L5-7.7: own-ticker floor from the single-ticker in-span arm; BUDGET.md runs E5's predictors on the pooled design only); assumed: 10 non-tree predictors x 4 single-ticker datasets x 8 horizons at BUDGET.md's lin1 rate",
                                    "delta_upper_h": round(10 * 4 * 8 * u * RATES["lin1"] / 3600, 2), "delta_lower_h": round(10 * 4 * 8 * l_ * RATES["lin1"] / 3600, 2)}
    v["M4_t32_pooled_design"] = {"kind": "definite (v0.2 L5-7.2 runs T3.2 on the pooled design too; BUDGET.md counts 20 datasets); assumed: 96 full cross-validations per pooled dataset at 4 x BUDGET.md's full-CV range",
                                 "delta_upper_h": round(96 * 4 * FULL_CV_HIGH / 3600, 2), "delta_lower_h": round(96 * 4 * FULL_CV_LOW / 3600, 2)}
    v["C4_reselected_configuration_block_A"] = {"kind": "conditional on PR-4.6's re-selection adding a configuration (L5-4.2 (e); open points P13, P20, P28); block A only",
                                                "delta_upper_h_if_rff": round((4 * u * RATES["rff1"] + 16 * u * RATES["rff5"]) / 3600, 2), "delta_upper_h_if_linear": round((4 * u * RATES["lin1"] + 16 * u * RATES["lin5"]) / 3600, 2)}
    v["C5_block_G_no_null_arm_at_h_gt_1"] = {"kind": "conditional on open point P26 (whether block G's null arm runs at each h > 1)", "delta_upper_h": round(t12(u - 400, u - 400)["G"] - base["G"], 2)}
    v["N1_t21_seeds_per_v0_2"] = {"kind": "conservative, not a mismatch: BUDGET.md takes all six TF configurations to 10 seeds; v0.2 caps at 10 only T2.1's comparison (L5-6.1 (e)) and asks at least three for C5's rungs (L5-6.4 (c)); if K1's two configurations reach 10 and the four rungs stay at 3 (32 runs)",
                                  "upper_h": round(32 * 500 * 6.01 / 3600, 2), "delta_upper_h": round(32 * 500 * 6.01 / 3600 - 50.0, 2)}
    ss = study_seconds()
    d32 = {"rff": ss.get("s1_ofat d32 rff", {}).get("median"), "linear": ss.get("s1_ofat d32 linear", {}).get("median")}
    eigen_d32_cells = 4 * 20 * 8 + 32
    if d32["rff"] and d32["linear"]:
        per_cv = (2 * d32["rff"] + 2 * d32["linear"]) / 4
        v["C6_factorial_d32_eigen_route"] = {"kind": "rate outside BUDGET.md's range (the study's own d 32 records), for the factorial's eigen-route d 32 arms; assumed: 4 rows x 20 datasets x 8 other arms + 32 placebo arms, duplicated",
                                             "cvs": 2 * eigen_d32_cells, "per_cv_s_study_median_mix": round(per_cv, 2), "h_at_study_median": round(2 * eigen_d32_cells * per_cv / 3600, 2), "h_as_counted_at_8s": round(2 * eigen_d32_cells * FULL_CV_HIGH / 3600, 2),
                                             "delta_upper_h": round(2 * eigen_d32_cells * (per_cv - FULL_CV_HIGH) / 3600, 2)}
    # The factorial's count (BUDGET.md: "about 2,800", no derivation recorded), from v1.5's PR-7.1 and PR-7.2: 4 rows x 20
    # datasets x d {16, 32}, 2^4 arms; DATA acts on the 12 ruled-column datasets, MEMORY only where the eigen route is not
    # ADEQUATE (every d 32 cell, no d 16 cell); a placebo DATA level on megacap5 2015-2022 (2 datasets); 3 anomaly cells
    # at d 16 (one of them with the placebo level).
    no_drop = 4 * 20 * 2 * 16 + 4 * 2 * 2 * 8 + 3 * 16
    with_drop = 4 * (12 * (8 + 16) + 8 * (4 + 8)) + 4 * 2 * (4 + 8) + (3 * 8 + 4)
    eigen_d32_with_drop = 4 * (12 * 8 + 8 * 4) + 4 * 2 * 4
    v["N2_factorial_count"] = {"kind": "untraced input reconstructed: BUDGET.md's 2,800 per run (x2 duplicated) has no recorded derivation; this lane's count from PR-7.1 and PR-7.2",
                               "cell_arms_without_drops": no_drop, "cell_arms_with_drops": with_drop, "upper_h_at_8s_with_drops": round(2 * with_drop * FULL_CV_HIGH / 3600, 2),
                               "eigen_d32_arms_with_drops": eigen_d32_with_drop}
    if "C6_factorial_d32_eigen_route" in v:
        per_cv = v["C6_factorial_d32_eigen_route"]["per_cv_s_study_median_mix"]
        v["C6_factorial_d32_eigen_route"]["delta_upper_h_with_drops"] = round(2 * eigen_d32_with_drop * (per_cv - FULL_CV_HIGH) / 3600, 2)
    neg_t32 = {n: round(n * (4 * RATES["lin1"] + 16 * RATES["lin5"]) * 8 * 200 / 3600, 2) for n in (6, 12)}
    v["O1_negative_controls_t32"] = {"kind": "open: L5-1.9 asks 200 negative-control repetitions per (configuration, dataset, h) of every deciding comparison; BUDGET.md calls only tier 3's closed-form ones small; T3.2's LMU U3 comparisons as readout refits on cached memory at BUDGET.md's linear rates (6 deciding configurations if absret decides, open point P18; 12 if every one decides)",
                                     "upper_h_6_or_12_configurations": neg_t32, "pooled_design_extra_h_12": round(12 * RATES["lin20"] * 8 * 200 / 3600, 2)}
    rff_mix = 2 * (4 * RATES["rff1"] + 16 * RATES["rff5"])
    lin_mix = 2 * (4 * RATES["lin1"] + 16 * RATES["lin5"])
    v["O2_negative_controls_factorial_literal"] = {"kind": "open: a literal reading of L5-1.9 for the factorial's cells (200 refits per cell arm, d 32 at 2x), at BUDGET.md's per-fit rates; excludes placebo and anomaly arms",
                                                   "upper_h": round((rff_mix + lin_mix) * 16 * 200 * (1 + D32_FACTOR) / 3600, 1)}
    v["M5_rates_as_recorded_sensitivity"] = {}
    report["step2_variants"] = v

    # 3. The record behind each rate.
    probes = probe_rates()
    gcv_ratio = None
    by_cfg = {(p["dataset"].split("_")[0], p["configuration"]): p["seconds_each"] for p in probes}
    if ("aapl", "lingcv_retmin") in by_cfg and ("aapl", "lin1000_retmin") in by_cfg:
        gcv_ratio = by_cfg[("aapl", "lingcv_retmin")] / by_cfg[("aapl", "lin1000_retmin")]
    rec = {"lin1_retmin": by_cfg.get(("aapl", "lin1000_retmin")), "lin1_gcv_retmin": by_cfg.get(("aapl", "lingcv_retmin")), "lin1_raw": by_cfg.get(("aapl", "lin1e4_raw")),
           "rff1_raw": by_cfg.get(("aapl", "rff1e5_raw")), "lin5_retmin": by_cfg.get(("megacap5", "lin1000_retmin")), "lin5_raw": by_cfg.get(("megacap5", "lin1e4_raw"))}
    if gcv_ratio and all(rec.values()):
        r_rec = {"rff1": rec["rff1_raw"], "rff5": RATES["rff5"], "lin1_raw_gcv": rec["lin1_raw"] * gcv_ratio, "lin1_retmin": rec["lin1_retmin"], "lin1_vol": rec["lin1_gcv_retmin"],
                 "lin5_raw_gcv": rec["lin5_raw"] * gcv_ratio, "lin5_retmin": rec["lin5_retmin"], "lin5_vol": rec["lin5_retmin"] * gcv_ratio}
        r_rec["lin20_retmin"], r_rec["lin20_vol"] = 4 * r_rec["lin5_retmin"], 4 * r_rec["lin5_vol"]
        a_cfg = [("rff", 2), ("raw_gcv", 1), ("retmin", 1), ("vol", 1)]

        def cell(kind: str, size: str) -> float:
            return {("rff", "1"): r_rec["rff1"], ("rff", "5"): r_rec["rff5"], ("raw_gcv", "1"): r_rec["lin1_raw_gcv"], ("raw_gcv", "5"): r_rec["lin5_raw_gcv"],
                    ("retmin", "1"): r_rec["lin1_retmin"], ("retmin", "5"): r_rec["lin5_retmin"], ("vol", "1"): r_rec["lin1_vol"], ("vol", "5"): r_rec["lin5_vol"]}[(kind, size)]

        def block(cfgs: list[tuple[str, int]], singles: int, pools: int, mult: float, reps: int, arms: int = 1) -> float:
            return sum(n * arms * reps * mult * (singles * cell(k, "1") + pools * cell(k, "5")) for k, n in cfgs) / 3600.0

        def t12_rec(reps: int) -> dict[str, float]:
            out = {"A": block(a_cfg, 4, 16, 1.0, reps), "B": block(a_cfg, 4, 8, 1.0, reps - 400, arms=2), "C": block([("rff", 2), ("raw_gcv", 1)], 4, 8, 1.0, reps),
                   "D": block([("rff", 2), ("raw_gcv", 1)], 8, 24, D32_FACTOR, reps), "E": block([("rff", 2), ("raw_gcv", 1), ("retmin", 1)], 4, 8, 1.0, reps, arms=2),
                   "F": block([("rff", 2), ("raw_gcv", 1)], 4, 8, 1.0, reps, arms=2)}
            out["G"] = block(a_cfg, 0, 8, 1.0, reps) * 7 + (r_rec["lin20_retmin"] + r_rec["lin20_vol"]) * 7 * 2 * reps / 3600.0
            out["P"] = ((r_rec["lin20_retmin"] + r_rec["lin20_vol"]) * 2 * reps + 10 * 2 * 8 * reps * RATES["lin20"] + 4 * 8 * 8 * reps * RATES["lin5"]) / 3600.0
            out["T1.2"] = sum(out[k] for k in "ABCDEFGP")
            return {k: round(x, 2) for k, x in out.items()}

        v["M5_rates_as_recorded_sensitivity"] = {
            "kind": "sensitivity (this lane's): each configuration costed at the probe rate of its own input set where one is on record; the gcv factor and the volatility control's rate are extrapolations, the RFF pool rate stays lane D-B's estimate (no RFF pool run is on record)",
            "rates_used_s": {k: round(x, 4) for k, x in r_rec.items()}, "gcv_over_fixed_ratio": round(gcv_ratio, 3),
            "T1.2_at_U_5800": t12_rec(u), "T1.2_at_U_6200": t12_rec(u7), "budget_T1.2_at_U_5800": round(base["T1.2"], 2)}
    report["step3_rate_records"] = {
        "lane_DB_probe_outputs": probes,
        "n3_step_matrices_mean_seconds_by_d": n3_means(),
        "study_records_seconds": ss,
        "n8": {"record": "reports/2026-12-03_lmu-skill-reevaluation/l0/checks_summary.md lines 113-115", "records": 674, "cpu_hours": 1.08, "seconds_each": round(1.08 * 3600 / 674, 2)},
        "ld": {"record": "notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md lines 242, 268, 275", "cvs": 85, "worker_cpu_s": 241, "seconds_each": round(241 / 85, 2)},
        "keras_per_epoch": {"record": "K0 branch fix-mackey-glass, commit 9e28b7f6, notebook outputs on CPU (the authors' TF1 build): reports/2026-12-03_lmu-skill-reevaluation/validation/design-r1/lane-DA_findings.txt lines 136-141; design-r2/lane-Y_findings.txt S102; design-r2/lane-Z_findings.txt Z-18; local copy tmp/reeval/ext/abr-fix-mg/mackey-glass.ipynb", "seconds_per_epoch": [5.35, 6.01]},
    }
    report["upper_total_v0_2_definite"] = round(high + v["M1_value_levels_7"]["delta_upper_h"] + v["M3_t13_not_resimulated"]["delta_upper_h"] + v["M4_t32_pooled_design"]["delta_upper_h"], 2)
    report["lower_total_v0_2_definite"] = round(low + v["M2_lower_count_duplicate"]["delta_lower_h"] + v["M3_t13_not_resimulated"]["delta_lower_h"] + v["M4_t32_pooled_design"]["delta_lower_h"], 2)
    report["script_sha256"] = sha256_of(Path(__file__).resolve())
    with open(OUT_JSON, "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=1, sort_keys=True)
        handle.write("\n")
    print(json.dumps(report, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
