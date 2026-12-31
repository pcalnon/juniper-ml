#!/usr/bin/env python3
"""
Synthetic tests of line L5's fit code after lane L5VC's changes: lane L5VP's tests (a) to (h) re-run on the split code, and a test per changed rule (R10, R11, R11b, R13, R17, R18, R9b).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-21
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L5 values code, lane L5VC; lane L5VC6B,
        2026-12-23: test r11's V11 outputs carry the per-ticker NF_h record, L5Q15C-1)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/reeval/l5/values_code_rev6/DESIGN.md; tmp/reeval/l5/values_code_rev6/FIT_INTERFACE.md; tmp/reeval/l5/values_code_rev6/TOLERANCES.json;
         tmp/reeval/l5/values_prep/code/l5v_fit_synthetic.py (lane L5VP's original, whose tests (a) to (h) these re-run);
         util/ad-hoc/2026-12-04_lmu_reeval_l2_stats.py (floor_m2); util/ad-hoc/2026-12-04_lmu_reeval_l2_size_sims.py (_garch_et_rv)

SYNTHETIC DATA ONLY: every series is simulated here from made-up parameters and seeds and the F_h table is invented; no
real input (the study archive, line L1's catalog, vol_truth.json) is opened. Run in JuniperCascor1 (test (e) runs
itself again in JuniperRecurrence as a subprocess; test (g) runs both fit processes):

    PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
      /opt/miniforge3/envs/JuniperCascor1/bin/python -B -s l5v_fit_synthetic.py [--tests a,b,...]

Every test writes its inputs (or their seeds), outputs and verdict under tests/fit/ beside this code's directory.
"""

from __future__ import annotations

import argparse
import ast
import datetime
import hashlib
import importlib.util
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
LANE = HERE.parent
OUT_DIR = LANE / "tests" / "fit"
TOLERANCES_PATH = LANE / "TOLERANCES.json"
GARCH_PYTHON = "/opt/miniforge3/envs/JuniperCascor1/bin/python"
HAR_PYTHON = "/opt/miniforge3/envs/JuniperRecurrence/bin/python"
THREAD_ENV = {"PYTHONDONTWRITEBYTECODE": "1", "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
L2_SIZE_SIMS = "util/ad-hoc/2026-12-04_lmu_reeval_l2_size_sims.py"
L2_SIZE_SIMS_SHA256 = "ceba655e0a33af3ea3985408f7c929daec087b97639f55e2c1fafe201c5a5e16"
SEEDS = {"a": 50_000_017, "b": (1_265_101, 1_265_202, 1_265_303, 1_265_404, 1_265_505), "e": 77_123, "f": 88_456, "h": (1_295_011, 1_295_022, 1_295_033, 1_295_044, 1_295_055), "r13": 2_500_013, "r18": 1_800_018}
G_ROWS = 1500
G_LOOKBACK = 32
G_HORIZONS = [1, 2, 5, 21]
G_ZEROS_PER_TICKER = 8
G_TABLE_NU = [2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 8.0, 10.0, 15.0, 20.0, 30.0, 50.0, math.inf]
G_TABLE_H = [1, 2, 3, 5, 10, 21, 42, 63]
G_TICKERS = {"SOLO": ((0.08, 0.90, 6.0, 0.012), 41_001, 51_001), "FA": ((0.06, 0.92, 5.0, 0.010), 41_101, 51_101), "FB": ((0.10, 0.85, 8.0, 0.015), 41_102, 51_102), "FC": ((0.05, 0.93, 10.0, 0.011), 41_103, 51_103), "FD": ((0.09, 0.88, 4.5, 0.013), 41_104, 51_104), "FE": ((0.07, 0.90, 12.0, 0.012), 41_105, 51_105)}
G_DATASETS = [
    {"name": "syn_one", "index": 0, "tickers": ["SOLO"], "role": "study", "offset": 0, "rows": G_ROWS},
    {"name": "syn_five", "index": 1, "tickers": ["FA", "FB", "FC", "FD", "FE"], "role": "study", "offset": 0, "rows": G_ROWS},
    {"name": "syn_pool", "index": 2, "tickers": ["FA", "FB", "FC", "FD", "FE"], "role": "pooled", "offset": 50, "rows": G_ROWS - 50},
    {"name": "syn_pool_same", "index": 3, "tickers": ["FA", "FB", "FC", "FD", "FE"], "role": "pooled", "offset": 0, "rows": G_ROWS},
]
BASE_OPTIONS = {"p8a_fit_unit": "dataset_ticker_eval_rows", "p8b_B": 20, "p8b_b_rule": "max_2_15_bpw", "p8b_b_and_2b": "wider_of_b_and_2b", "p8c_table_read": "linear_in_inv_nu", "p8d_pool_nf": "row_own_ticker", "p8e_pooled_fits": "reuse_where_rows_equal", "g1_garch_convention": "l2_floor_m2_sample_variance_start", "g2_har_variant": "full", "g2_h1_target": "rv1", "g3_har_pooling": "per_ticker", "seed_entropy": 424_241, "delta_3": 0.02, "qlike_floor_fraction": 0.01}
G_RUNS = {
    "run1_ruled": dict(BASE_OPTIONS),
    "run2_per_fold": {**BASE_OPTIONS, "p8a_fit_unit": "per_fold_eval_rows", "p8b_B": 10, "p8b_b_rule": "max_2h_15_bpw", "p8b_b_and_2b": "b_only", "p8c_table_read": "linear_in_nu", "p8d_pool_nf": "dataset_mean_of_tickers", "p8e_pooled_fits": "own_fits", "g2_har_variant": "stronger_of_both", "g2_h1_target": "absret_k_g2", "g3_har_pooling": "pooled_over_tickers", "seed_entropy": 424_242},
    "run3_other": {**BASE_OPTIONS, "p8b_B": 10, "p8b_b_rule": "max_2h_15_bpw", "p8c_table_read": "nearest_grid_nu", "p8e_pooled_fits": "reuse_source_datasets", "g2_har_variant": "lagged", "seed_entropy": 424_243},
}


def utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def find_repo() -> Path:
    for parent in HERE.parents:
        if (parent / "AGENTS.md").is_file() and (parent / "util" / "ad-hoc").is_dir():
            return parent
    raise SystemExit("no checkout root")


def load(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def jsonable(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k): jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jsonable(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return jsonable(obj.tolist())
    if isinstance(obj, (np.bool_, bool)):
        return bool(obj)
    if isinstance(obj, (np.integer, int)):
        return int(obj)
    if isinstance(obj, (np.floating, float)):
        return float(obj) if math.isfinite(float(obj)) else None
    return obj


def write_json(path: Path, obj: Any) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".partial")
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(jsonable(obj), fh, indent=1, allow_nan=False)
        fh.write("\n")
    os.replace(tmp, path)
    return sha256_file(path)


def rel_diff(a: float, b: float) -> float:
    scale = max(abs(a), abs(b))
    return abs(a - b) / scale if scale > 0 else 0.0


def within(a: Any, b: Any, entry: dict[str, Any]) -> bool:
    if a is None or b is None:
        return a is None and b is None
    d = abs(float(a) - float(b))
    return ("rel" in entry and d <= entry["rel"] * max(abs(float(a)), abs(float(b)))) or ("abs" in entry and d <= entry["abs"])


# --- the modules under test (JuniperCascor1 only; test (e) loads the HAR module in JuniperRecurrence) --------------------


def garch_module() -> Any:
    return load("l5v_fit_garch", HERE / "l5v_fit_garch.py")


def sim(g: Any, n: int, alpha: float, beta: float, nu: float, sd: float, seed: int) -> np.ndarray:
    return g.simulate_garch_t(n, None, alpha, beta, nu, sd, seed)


# --- (a) recovery, (b) path A against path B, (h) Gaussian returns ------------------------------------------------------


def hessian_se(g: Any, y: np.ndarray, theta: np.ndarray) -> np.ndarray:
    """Standard errors from the inverse of path B's analytic-gradient Hessian (central differences of the gradient)."""
    _, r2, var = g._b_prepare(y)
    n = r2.shape[0]
    steps = np.maximum(np.abs(theta) * 1e-4, 1e-7)
    hess = np.empty((4, 4))
    for j in range(4):
        up, dn = theta.copy(), theta.copy()
        up[j] += steps[j]
        dn[j] -= steps[j]
        hess[:, j] = (g._b_objective(up, r2, var)[1] - g._b_objective(dn, r2, var)[1]) * n / (2.0 * steps[j])
    hess = 0.5 * (hess + hess.T)
    return np.sqrt(np.diag(np.linalg.inv(hess)))


def test_a(g: Any, tol: dict[str, Any]) -> dict[str, Any]:
    syn = tol["synthetic_known_answer"]["garch_recovery"]
    truth = {"alpha": 0.08, "beta": 0.90, "nu": 6.0, "sd": 0.015}
    y = sim(g, 50_000, truth["alpha"], truth["beta"], truth["nu"], truth["sd"], SEEDS["a"])
    fa, fb = g.m2_fit_a(y), g.m2_fit_b(y)
    se = hessian_se(g, y, np.array([fb["omega_over_var"], fb["alpha"], fb["beta"], fb["nu"]]))
    checks = {}
    for path, f in (("a", fa), ("b", fb)):
        checks[path] = {"alpha_z": (f["alpha"] - truth["alpha"]) / se[1], "beta_z": (f["beta"] - truth["beta"]) / se[2], "nu_rel": rel_diff(f["nu"], truth["nu"]), "omega_z": (f["omega"] - truth["sd"] ** 2 * (1 - truth["alpha"] - truth["beta"])) / (se[0] * f["var"])}
    ok = all(abs(c["alpha_z"]) <= syn["z"] and abs(c["beta_z"]) <= syn["z"] and abs(c["omega_z"]) <= syn["z"] and c["nu_rel"] <= syn["nu_rel"] for c in checks.values())
    return {"verdict": "PASS" if ok else "FAIL", "inputs": {"n": 50_000, "truth": truth, "seed": SEEDS["a"]}, "fits": {"a": fa, "b": fb}, "se_ratio_alpha_beta_nu": se.tolist(), "checks": checks, "bounds": syn}


def test_b(g: Any, tol: dict[str, Any]) -> dict[str, Any]:
    rows = []
    for seed in SEEDS["b"]:
        y = sim(g, 1265, 0.08, 0.90, 5.0, 0.016, seed)
        fa, fb = g.m2_fit_a(y), g.m2_fit_b(y)
        sf = g.same_function(y, fa, fb)
        ok = within(fa["nu"], fb["nu"], tol["values"]["V10_nu"]) and within(fa["loglik"], fb["loglik"], tol["values"]["V10_loglik"]) and within(sf["a_reported_at_a"], sf["b_function_at_a"], tol["values"]["V10_loglik"]) and within(sf["b_reported_at_b"], sf["a_function_at_b"], tol["values"]["V10_loglik"])
        rows.append({"seed": seed, "nu_a": fa["nu"], "nu_b": fb["nu"], "nu_rel": rel_diff(fa["nu"], fb["nu"]), "loglik_rel": rel_diff(fa["loglik"], fb["loglik"]), "same_function": sf, "ok": ok})
    return {"verdict": "PASS" if all(r["ok"] for r in rows) else "FAIL", "inputs": {"n": 1265, "alpha": 0.08, "beta": 0.90, "nu": 5.0, "sd": 0.016, "seeds": list(SEEDS["b"])}, "rows": rows}


def test_h(g: Any, tol: dict[str, Any]) -> dict[str, Any]:
    rows = []
    for seed in SEEDS["h"]:
        y = np.random.default_rng(seed).standard_normal(1295) * 0.011
        fa, fb = g.m2_fit_a(y), g.m2_fit_b(y)
        sf = g.same_function(y, fa, fb)
        ll_ok = within(fa["loglik"], fb["loglik"], tol["values"]["V10_loglik"])
        sf_ok = within(sf["a_reported_at_a"], sf["b_function_at_a"], tol["values"]["V10_loglik"]) and within(sf["b_reported_at_b"], sf["a_function_at_b"], tol["values"]["V10_loglik"])
        resolution = "paths_agree" if ll_ok and within(fa["nu"], fb["nu"], tol["values"]["V10_nu"]) else (("weakly_identified" if ll_ok else "higher_maximum") if sf_ok else "blocked_same_function_failed")
        rows.append({"seed": seed, "nu_a": fa["nu"], "nu_b": fb["nu"], "loglik_rel": rel_diff(fa["loglik"], fb["loglik"]), "loglik_b_minus_a": fb["loglik"] - fa["loglik"], "F1_a": g.f1_a(fa["nu"]), "F1_b": g.f1_b(fb["nu"]), "same_function": sf, "diagnostic_loglik_within_1e-6": ll_ok, "same_function_ok": sf_ok, "resolution_L5_1_11": resolution})
    ok = all(r["resolution_L5_1_11"] != "blocked_same_function_failed" for r in rows)
    return {
        "verdict": "PASS" if ok else "FAIL",
        "inputs": {"n": 1295, "sd": 0.011, "gaussian": True, "seeds": list(SEEDS["h"])},
        "rows": rows,
        "resolutions": {k: sum(r["resolution_L5_1_11"] == k for r in rows) for k in ("paths_agree", "weakly_identified", "higher_maximum")},
        "note": "true nu is infinite and the profile in nu is flat; floor_m2 (path A, L-BFGS-B) stopped below path B's maximum on every seed of the first run (by 0.002 to 0.89 log-likelihood). The verdict is L5-1.11 as ruled (L5V-Q7 A, R11): each pair agrees or passes the same-function check (then the value is the higher maximum's); the strict 1e-6 comparison is kept as a diagnostic. Point L5VC-N3.",
    }


# --- (c) F_1, (d) the table reads, R13 ------------------------------------------------------------------------------


def synthetic_table() -> dict[str, Any]:
    """An invented F_h table: F(nu, h) = ln(h/2) - psi(h/2) + (F_1(nu) - F_1(inf)) / sqrt(h); NOT vol_truth.json's."""
    import mpmath

    vals = np.empty((len(G_TABLE_H), len(G_TABLE_NU)))
    with mpmath.workdps(40):
        f1_inf = -mpmath.digamma(mpmath.mpf(1) / 2) - mpmath.log(2)
        for c, nu in enumerate(G_TABLE_NU):
            f1 = f1_inf if math.isinf(nu) else mpmath.digamma(mpmath.mpf(nu) / 2) - mpmath.digamma(mpmath.mpf(1) / 2) - mpmath.log(mpmath.mpf(nu) - 2)
            for r, h in enumerate(G_TABLE_H):
                vals[r, c] = float(mpmath.log(mpmath.mpf(h) / 2) - mpmath.digamma(mpmath.mpf(h) / 2) + (f1 - f1_inf) / mpmath.sqrt(h))
    return {"nu": np.array(G_TABLE_NU, dtype=np.float64), "h": list(G_TABLE_H), "vals": vals}


def test_c(g: Any, tol: dict[str, Any]) -> dict[str, Any]:
    l2 = g.l2()
    rows = []
    for nu in (2.2, 2.5, 3.0, 5.0, 8.0, 30.0, 199.0, math.inf):
        a, b, ref = g.f1_a(nu), g.f1_b(nu), l2.floor_h1(nu)
        rows.append({"nu": nu, "a": a, "b": b, "l2_floor_h1": ref, "ok": within(a, b, tol["values"]["V10_F1_from_nu"]) and within(a, ref, {"abs": 1e-12})})
    gauss = -0.5772156649015329 * 0 + 1.2703628454614782
    ok_g = abs(g.f1_a(math.inf) - gauss) < 1e-12
    return {"verdict": "PASS" if all(r["ok"] for r in rows) and ok_g else "FAIL", "rows": rows, "gaussian_limit_known": gauss, "gaussian_ok": ok_g}


def test_d(g: Any, tol: dict[str, Any]) -> dict[str, Any]:
    """The three table reads, both paths, on the invented table; linear_in_inv_nu against line L2's floor_from_table;
    R13: a nu below the smallest grid nu (2.5) reads the 2.5 column at h > 1 in both paths."""
    table = synthetic_table()
    l2 = g.l2()
    l2_table = {"nu": table["nu"].tolist(), "floor": {str(h): table["vals"][i].tolist() for i, h in enumerate(table["h"])}}
    rows = []
    for method in ("linear_in_inv_nu", "linear_in_nu", "nearest_grid_nu"):
        for nu in (2.2, 2.5, 2.7, 4.4, 9.0, 49.0, 80.0, math.inf):
            for h in (2, 5, 63):
                a, b = g.table_read_a(nu, h, table, method), g.table_read_b(nu, h, table, method)
                ok = within(a, b, tol["values"]["V10_table_from_nu"])
                if method == "linear_in_inv_nu":
                    ok &= abs(a - l2.floor_from_table(nu, h, l2_table)) <= 1e-12
                if nu < 2.5 and method != "nearest_grid_nu":
                    ok &= a == float(table["vals"][table["h"].index(h)][0])
                rows.append({"method": method, "nu": nu, "h": h, "a": a, "b": b, "ok": ok})
    return {"verdict": "PASS" if all(r["ok"] for r in rows) else "FAIL", "table": "synthetic_table() (invented)", "rows": rows}


def test_r13(g: Any, tol: dict[str, Any]) -> dict[str, Any]:
    """R13 (ruling L5V-Q9): heavy-tailed returns whose fitted nu lies below 2.5: below_table set, F_h (h > 1) read at the
    2.5 column, F_1 closed form at the fitted nu, and the count = point fit + refits below 2.5, per path."""
    sh = g.SH
    table = synthetic_table()
    rng = np.random.default_rng(SEEDS["r13"])
    y = rng.standard_t(2.15, 1300) * 0.01
    options = {"p8c_table_read": "linear_in_inv_nu", "p8b_B": 20, "p8b_b_rule": "max_2_15_bpw", "p8b_b_and_2b": "b_only", "seed_entropy": 13}
    timings = {k: [] for k in g.TIMING_KEYS}
    b_pw = float(sh.pw_block_length(y)["b_sb"])
    sets = sh._resample_sets(y.shape[0], b_pw, 0, 0, 9, table["h"], options, timings)
    pa = g._nf_path_a(y, table, options, sets, b_pw, timings)
    pb = g._nf_path_b(y, table, options, sets, b_pw, timings)
    col25 = {str(h): float(table["vals"][i][0]) for i, h in enumerate(table["h"])}
    checks = {}
    for name, p, f1 in (("a", pa, g.f1_a), ("b", pb, g.f1_b)):
        below = p["nu"] < 2.5
        checks[name] = {"nu": p["nu"], "below_table": p["below_table"], "count": p["nu_below_table_count"], "refits_below_table": p["refits_below_table"], "F_h_at_2_5": all(p["F"][h] == col25[h] for h in p["F"] if h != "1") if below else None, "F1_closed": p["F"]["1"] == f1(p["nu"]), "count_consistent": p["nu_below_table_count"] == (1 if below else 0) + sum(p["refits_below_table"].values())}
    ok = all(c["below_table"] and c["F_h_at_2_5"] and c["F1_closed"] and c["count_consistent"] and c["count"] >= 1 for c in checks.values())
    return {"verdict": "PASS" if ok else "FAIL", "inputs": {"innovations": "i.i.d. Student t(2.15) x 0.01", "n": 1300, "seed": SEEDS["r13"], "B": 20}, "checks": checks}


# --- (f) arithmetic pieces, R10, R18 --------------------------------------------------------------------------------


def test_f(g: Any, d: Any, tol: dict[str, Any]) -> dict[str, Any]:
    rng = np.random.default_rng(SEEDS["f"])
    out: dict[str, Any] = {}
    x = rng.standard_normal((3, 257))
    scan = g._b_scan(x, 0.93)
    loop = np.empty_like(x)
    for i in range(3):
        prev = 0.0
        for t in range(x.shape[1]):
            prev = x[i, t] + 0.93 * prev
            loop[i, t] = prev
    out["scan_vs_loop_max_rel"] = float(np.max(np.abs(scan - loop) / np.maximum(np.abs(loop), 1e-300)))
    span = rng.standard_normal(400) * 0.01 + 0.0004
    pos = np.arange(30, 400)
    fa = g.garch_forecast_a(span, 0.0004, 1.1e-4, 0.03, 0.07, 0.9, 5, pos)
    fb = np.array(g.garch_forecast_b(span, 0.0004, 1.1e-4, 0.03, 0.07, 0.9, 5, pos))
    out["forecast_a_vs_b_max_rel"] = float(np.max(np.abs(fa - fb) / np.abs(fa)))
    combos = []
    for variant in ("full", "lagged", "stronger_of_both"):
        ca = d._load("a").q_combine_a(0.9, 0.7, 0.65, 0.68, 0.3, variant, 0.02)
        cb = d._load("b").q_combine_b(0.9, 0.7, 0.65, 0.68, 0.3, variant, 0.02)
        l_har = {"full": 0.7, "lagged": 0.65, "stronger_of_both": 0.65}[variant]
        expect = (min(l_har, 0.68) - 0.3) / (0.9 - 0.3)
        combos.append({"variant": variant, "a": ca, "b": cb, "expected_q": expect, "ok": rel_diff(ca["q"], expect) <= 1e-12 and rel_diff(cb["q"], expect) <= 1e-12 and ca["strong"] == cb["strong"]})
    out["q_combine"] = combos
    ok = out["scan_vs_loop_max_rel"] <= 1e-10 and out["forecast_a_vs_b_max_rel"] <= 1e-12 and all(c["ok"] for c in combos)
    return {"verdict": "PASS" if ok else "FAIL", "seed": SEEDS["f"], **out}


def _l2_literals(path: Path) -> dict[str, Any]:
    """floor_m2's three starts and its bounds, read from line L2's source by its AST (never by running it)."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "floor_m2":
            src = ast.unparse(node)
            starts, bounds = None, None
            for sub in ast.walk(node):
                if isinstance(sub, ast.For) and isinstance(sub.iter, ast.Tuple):
                    starts = [tuple(ast.literal_eval(call.args[0])) for call in sub.iter.elts]
                if isinstance(sub, ast.keyword) and sub.arg == "bounds":
                    bounds = [tuple(v) for v in ast.literal_eval(sub.value)]
            return {"starts": starts, "bounds": bounds, "source_sha256": hashlib.sha256(src.encode()).hexdigest()}
    raise SystemExit("floor_m2 not found")


def test_r10(g: Any, tol: dict[str, Any]) -> dict[str, Any]:
    """R10: path A IS floor_m2 (its outputs carried unchanged); path B's starts and bounds equal floor_m2's literals;
    each path's function at floor_m2's optimum reproduces -negloglik."""
    repo = find_repo()
    lit = _l2_literals(repo / g.L2_STATS_PATH)
    y = sim(g, 1270, 0.08, 0.90, 5.0, 0.018, 1_010_101)
    ref = g.l2().floor_m2(y)
    fa = g.m2_fit_a(y)
    same = fa["nu"] == ref["nu"] and fa["alpha"] == ref["alpha"] and fa["beta"] == ref["beta"] and fa["omega_over_var"] == ref["omega_over_var"] and fa["loglik"] == -ref["negloglik"]
    la = g.m2_loglik_a(y, ref["omega_over_var"], ref["alpha"], ref["beta"], ref["nu"])
    lb = g.m2_loglik_b(y, ref["omega_over_var"], ref["alpha"], ref["beta"], ref["nu"])
    checks = {"path_a_equals_floor_m2": same, "starts_equal": lit["starts"] == [tuple(s) for s in g.B_STARTS], "bounds_equal": lit["bounds"] == [tuple(b) for b in g.B_BOUNDS], "loglik_a_at_opt_exact": la == -ref["negloglik"], "loglik_b_at_opt_rel": rel_diff(lb, -ref["negloglik"])}
    ok = checks["path_a_equals_floor_m2"] and checks["starts_equal"] and checks["bounds_equal"] and checks["loglik_a_at_opt_exact"] and checks["loglik_b_at_opt_rel"] <= 1e-9
    return {"verdict": "PASS" if ok else "FAIL", "inputs": {"n": 1270, "seed": 1_010_101}, "floor_m2_literals": lit, "checks": checks}


def _garch_et_rv_from_source(repo: Path) -> tuple[Any, dict[str, float]]:
    """_garch_et_rv and its module's GARCH constant, compiled from line L2's size_sims source by AST (sha256-checked);
    executing the whole module would call activate(), which this test does not need."""
    path = repo / L2_SIZE_SIMS
    digest = sha256_file(path)
    if digest != L2_SIZE_SIMS_SHA256:
        raise SystemExit(f"{L2_SIZE_SIMS} sha256 {digest} differs from {L2_SIZE_SIMS_SHA256}")
    tree = ast.parse(path.read_text(encoding="utf-8"))
    nodes = [n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name == "_garch_et_rv") or (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "GARCH" for t in n.targets))]
    mod = ast.Module(body=nodes, type_ignores=[])
    namespace: dict[str, Any] = {"np": np}
    exec(compile(mod, str(path), "exec"), namespace)  # noqa: S102 -- two literal nodes of a sha256-checked file
    return namespace["_garch_et_rv"], namespace["GARCH"]


def test_r18(g: Any, tol: dict[str, Any]) -> dict[str, Any]:
    """R18 (ruling L5V-Q11): both forecasters agree with each other and with line L2's _garch_et_rv at known parameters on
    a zero-mean synthetic series (the mean term h mu^2 removed before the comparison and checked on its own), and read
    no return of the day they forecast."""
    repo = find_repo()
    et_rv, design = _garch_et_rv_from_source(repo)
    alpha, beta, sd = design["alpha"], design["beta"], design["daily_sd"]
    y = sim(g, 2000, alpha, beta, design["nu"], sd, SEEDS["r18"])
    first_train, n_train = 0, 1200
    mu = float(np.mean(y[first_train:n_train]))
    var_train = float(np.var(y[first_train:n_train] - mu))
    omega = sd * sd * (1.0 - alpha - beta)
    ratio = omega / var_train
    pos = np.arange(1250, 1990)
    rows = []
    s2 = [var_train]
    for t in range(1, y.shape[0]):
        s2.append(omega + alpha * (y[t - 1] - mu) ** 2 + beta * s2[-1])
    s2_arr = np.array(s2)
    for h in (1, 2, 5, 21, 63):
        fa = g.garch_forecast_a(y, mu, var_train, ratio, alpha, beta, h, pos)
        fb = np.array(g.garch_forecast_b(y, mu, var_train, ratio, alpha, beta, h, pos))
        ref = et_rv(s2_arr[pos], h)
        rows.append({"h": h, "a_vs_b_max_rel": float(np.max(np.abs(fa - fb) / fa)), "a_minus_mean_term_vs_l2_max_rel": float(np.max(np.abs(fa - h * mu * mu - ref) / ref)), "b_minus_mean_term_vs_l2_max_rel": float(np.max(np.abs(fb - h * mu * mu - ref) / ref))})
    y2 = y.copy()
    y2[1500] += 0.05
    look_t = g.garch_forecast_a(y2, mu, var_train, ratio, alpha, beta, 5, np.array([1500]))[0] == g.garch_forecast_a(y, mu, var_train, ratio, alpha, beta, 5, np.array([1500]))[0]
    look_t1 = g.garch_forecast_b(y2, mu, var_train, ratio, alpha, beta, 5, [1501])[0] != g.garch_forecast_b(y, mu, var_train, ratio, alpha, beta, 5, [1501])[0]
    mean_term = g.garch_forecast_a(y + 0.001, mu + 0.001, var_train, ratio, alpha, beta, 3, pos[:5]) - g.garch_forecast_a(y, mu, var_train, ratio, alpha, beta, 3, pos[:5])
    mean_ok = bool(np.all(np.abs(mean_term - 3 * ((mu + 0.001) ** 2 - mu * mu)) <= 1e-15))
    ok = all(r["a_vs_b_max_rel"] <= 1e-12 and r["a_minus_mean_term_vs_l2_max_rel"] <= 1e-10 and r["b_minus_mean_term_vs_l2_max_rel"] <= 1e-10 for r in rows) and look_t and look_t1 and mean_ok
    return {"verdict": "PASS" if ok else "FAIL", "inputs": {"design": design, "n": 2000, "seed": SEEDS["r18"], "train_rows": [first_train, n_train], "positions": [int(pos[0]), int(pos[-1])]}, "rows": rows, "no_look_ahead": {"y1_t_moved_forecast_at_t_unchanged": bool(look_t), "y1_t_moved_forecast_at_t_plus_1_changed": bool(look_t1)}, "mean_term_h_mu2_ok": mean_ok, "l2_size_sims_sha256": L2_SIZE_SIMS_SHA256}


# --- (e) HAR, in JuniperRecurrence ----------------------------------------------------------------------------------


def har_e_inprocess(tol_rel: float) -> dict[str, Any]:
    har = load("l5v_fit_recurrence", HERE / "l5v_fit_recurrence.py")
    rng = np.random.default_rng(SEEDS["e"])
    past = rng.standard_normal((800, 23)) * 0.01
    coef = np.array([1e-4, 0.3, 0.2, 0.1])
    out = {}
    for lagged in (False, True):
        x = har._har_design(past, lagged)
        target = x @ coef
        ca, cb = har.har_fit_a(x, target), har.har_fit_b(x, target)
        out["lagged" if lagged else "full"] = {"a": ca.tolist(), "b": cb.tolist(), "max_rel_a": float(np.max(np.abs(ca - coef) / coef)), "max_rel_b": float(np.max(np.abs(cb - coef) / coef))}
    ok = all(v["max_rel_a"] <= tol_rel and v["max_rel_b"] <= tol_rel for v in out.values())
    forbidden = sorted(m for m in sys.modules if m.split(".")[0] in ("arch", "juniper_recurrence_model"))
    return {"verdict": "PASS" if ok and not forbidden else "FAIL", "seed": SEEDS["e"], "coef": coef.tolist(), "fits": out, "forbidden_modules_loaded": forbidden, "executable": sys.executable}


def test_e(tol: dict[str, Any]) -> dict[str, Any]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
    env.update(THREAD_ENV)
    out = OUT_DIR / "e_har_jr.json"
    proc = subprocess.run([HAR_PYTHON, "-B", "-s", str(Path(__file__).resolve()), "--har-e-out", str(out)], env=env, capture_output=True, text=True, check=False)
    if proc.returncode != 0 or not out.is_file():
        return {"verdict": "FAIL", "exit": proc.returncode, "stderr_tail": proc.stderr[-2000:]}
    with open(out, encoding="utf-8") as fh:
        return json.load(fh)


# --- (g) end to end: both fit processes on synthetic fit inputs, judged by the driver's own rules -----------------------


def business_days(count: int) -> list[int]:
    out = []
    day = datetime.date(2010, 1, 4)
    while len(out) < count:
        if day.weekday() < 5:
            out.append(int(day.strftime("%Y%m%d")))
        day += datetime.timedelta(days=1)
    return out


def synthetic_series(g: Any) -> dict[str, np.ndarray]:
    out = {}
    for sym, ((alpha, beta, nu, sd), seed, zseed) in G_TICKERS.items():
        r = sim(g, G_ROWS + 23, alpha, beta, nu, sd, seed)
        r[np.sort(np.random.default_rng(zseed).choice(G_ROWS + 23, size=G_ZEROS_PER_TICKER, replace=False))] = 0.0
        out[sym] = r
    return out


def synthetic_dataset(spec: dict[str, Any], series: dict[str, np.ndarray], dates: list[int]) -> dict[str, Any]:
    """Rows by ticker code then date; row t: y1 = r[t + 23], past[t, j] = r[t + 22 - j]. Folds: fold_size = rows // 6,
    fold k evaluates rows (k+1) fs .. (k+2) fs - 1 less the last h - 1, trains on rows < (k+1) fs - max(lookback, h)."""
    n_rows, offset = spec["rows"], spec["offset"]
    parts: dict[str, list[np.ndarray]] = {"ticker": [], "date": [], "y1": [], "past": []}
    for code, sym in enumerate(spec["tickers"]):
        r = series[sym][offset : offset + n_rows + 23]
        parts["ticker"].append(np.full(n_rows, code, dtype=np.int32))
        parts["date"].append(np.array(dates[offset : offset + n_rows], dtype=np.int32))
        parts["y1"].append(r[23 : 23 + n_rows])
        parts["past"].append(np.stack([r[22 - j : 22 - j + n_rows] for j in range(23)], axis=1))
    arrays: dict[str, Any] = {k: np.concatenate(v) for k, v in parts.items()}
    fs = n_rows // 6
    folds = {}
    for h in G_HORIZONS:
        for k in range(5):
            tr, ev = [], []
            for code in range(len(spec["tickers"])):
                first = code * n_rows
                ev.extend(first + p for p in range((k + 1) * fs, min((k + 2) * fs, n_rows - (h - 1))))
                tr.extend(first + p for p in range(0, (k + 1) * fs - max(G_LOOKBACK, h)))
            folds[(h, k)] = (np.array(tr, dtype=np.int64), np.array(ev, dtype=np.int64))
    arrays["folds"] = folds
    return arrays


def write_fit_inputs(path: Path, options: dict[str, Any], arrays_by_name: dict[str, Any], table: dict[str, Any], schema: str = "l5v-fit-inputs-2") -> str:
    payload: dict[str, Any] = {}
    ds_json = []
    for spec in G_DATASETS:
        ds_json.append({"name": spec["name"], "index": spec["index"], "lookback": G_LOOKBACK, "tickers": spec["tickers"], "horizons": G_HORIZONS, "role": spec["role"], "pooled_sources": [["syn_five", s] for s in spec["tickers"]] if spec["role"] == "pooled" else None})
        arr = arrays_by_name[spec["name"]]
        pre = f"d{spec['index']}_"
        for key in ("ticker", "date", "y1", "past"):
            payload[pre + key] = arr[key]
        for (h, k), (tr, ev) in arr["folds"].items():
            payload[f"{pre}h{h}_f{k}_train"] = tr
            payload[f"{pre}h{h}_f{k}_eval"] = ev
    payload.update(schema=np.array(schema), datasets_json=np.array(json.dumps(ds_json)), options_json=np.array(json.dumps(options)), floor_nu=np.asarray(table["nu"], dtype=np.float64), floor_h=np.asarray(table["h"], dtype=np.int64), floor_vals=np.asarray(table["vals"], dtype=np.float64), floor_source=np.array("synthetic table of l5v_fit_synthetic.py (invented)"))
    with open(path, "wb") as fh:
        np.savez(fh, **payload)
    return sha256_file(path)


def run_process(python: str, script: str, args: list[str]) -> dict[str, Any]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
    env.update(THREAD_ENV)
    t0 = time.time()
    proc = subprocess.run([python, "-B", "-s", str(HERE / script), *args], env=env, capture_output=True, text=True, check=False)
    return {"exit": proc.returncode, "wall_s": time.time() - t0, "stderr_tail": proc.stderr[-1500:]}


def driver_judge(d: Any, tol: dict[str, Any], garch: dict[str, Any], har: dict[str, Any] | None, options: dict[str, Any], out_dir: Path) -> Any:
    """The driver's own judging code (_compare_nf, _compare_q) on fit outputs, through a Runner built without a run."""
    runner = d.Runner.__new__(d.Runner)
    runner.tol, runner.duplicates, runner.values, runner.outputs = tol["values"], [], {}, {}
    runner.options = {"param_delta_3": str(options["delta_3"]), "g2_har_variant": options["g2_har_variant"]}
    runner.A, runner.B, runner.out_dir = d._load("a"), d._load("b"), out_dir
    runner._compare_nf(garch)
    if har is not None:
        runner._compare_q(garch, har)
    return runner


def judge_summary(runner: Any) -> dict[str, Any]:
    blocking = [x for x in runner.duplicates if not x["agree"] and x.get("blocking", True)]
    nonblocking = [x for x in runner.duplicates if not x["agree"] and not x.get("blocking", True)]
    by_tol: dict[str, int] = {}
    for x in nonblocking:
        by_tol[x["tolerance"]] = by_tol.get(x["tolerance"], 0) + 1
    return {"compared": len(runner.duplicates), "blocking_disagreements": len(blocking), "blocking_examples": blocking[:6], "non_blocking_by_tolerance": by_tol, "would_exit": 3 if blocking else 0}


def test_g(g: Any, d: Any, tol: dict[str, Any]) -> dict[str, Any]:
    table = synthetic_table()
    series = synthetic_series(g)
    dates = business_days(G_ROWS + 100)
    arrays = {spec["name"]: synthetic_dataset(spec, series, dates) for spec in G_DATASETS}
    runs: dict[str, Any] = {}
    for name, options in G_RUNS.items():
        rd = OUT_DIR / f"g_{name}"
        rd.mkdir(parents=True, exist_ok=True)
        npz = rd / "fit_inputs.npz"
        sha = write_fit_inputs(npz, options, arrays, table)
        info: dict[str, Any] = {"options": options, "inputs_npz": str(npz.relative_to(LANE)), "inputs_sha256": sha}
        print(f"[l5v_fit_synthetic {utc_now()}] (g) {name}: GARCH process", file=sys.stderr, flush=True)
        info["garch_process"] = run_process(GARCH_PYTHON, "l5v_fit_garch.py", ["fit", "--inputs", str(npz), "--inputs-sha256", sha, "--out", str(rd / "garch_outputs.json")])
        print(f"[l5v_fit_synthetic {utc_now()}] (g) {name}: HAR process", file=sys.stderr, flush=True)
        info["har_process"] = run_process(HAR_PYTHON, "l5v_fit_recurrence.py", ["--inputs", str(npz), "--inputs-sha256", sha, "--out", str(rd / "har_outputs.json")])
        if info["garch_process"]["exit"] != 0 or info["har_process"]["exit"] != 0:
            info["verdict"] = "FAIL"
            runs[name] = info
            continue
        with open(rd / "garch_outputs.json", encoding="utf-8") as fh:
            garch = json.load(fh)
        with open(rd / "har_outputs.json", encoding="utf-8") as fh:
            har = json.load(fh)
        runner = driver_judge(d, tol, garch, har, options, rd)
        info["judged"] = judge_summary(runner)
        info["outputs_sha256"] = {"garch_outputs.json": sha256_file(rd / "garch_outputs.json"), "har_outputs.json": sha256_file(rd / "har_outputs.json")}
        # R17: two processes, two environments, the same inputs, no forbidden module
        ge, he = garch["env"], har["env"]
        info["r17"] = {"garch_executable": ge["executable"], "har_executable": he["executable"], "numba": ge.get("numba"), "numba_kernel_compiled": ge.get("numba_kernel_compiled"), "garch_forbidden_loaded": ge["forbidden_modules_loaded"], "har_forbidden_loaded": he["forbidden_modules_loaded"], "same_inputs": garch["inputs"]["sha256_read"] == har["inputs"]["sha256_read"] == sha, "l2_stats_sha256": ge["l2_stats"]["sha256"]}
        r17_ok = "JuniperCascor1" in ge["executable"] and "JuniperRecurrence" in he["executable"] and not ge["forbidden_modules_loaded"] and not he["forbidden_modules_loaded"] and info["r17"]["same_inputs"] and ge.get("numba_kernel_compiled")
        # R9b: which pooled tickers reused their source's fit
        pooled = {ds: {sym: e.get("pooled_fit") for sym, e in per.items()} for ds, per in garch["nf_h"].items() if ds.startswith("syn_pool")}
        info["r9b_pooled_fit"] = pooled
        if options["p8e_pooled_fits"] == "reuse_where_rows_equal":
            r9b_ok = all(v.startswith("reused_source") for v in pooled["syn_pool_same"].values()) and all(v.startswith("own_rows") for v in pooled["syn_pool"].values())
        else:
            r9b_ok = True
        nf_res = sorted({p["resolution"] for per in runner.values["nf_h"].values() for e in per.values() for p in e["by_part"].values()})
        q_res = sorted({v["resolution"] for per in runner.values["q"].values() for v in per.values()})
        info["resolutions"] = {"nf": nf_res, "q": q_res}
        info["withheld_intervals"] = sum(1 for per in runner.values["nf_h"].values() for e in per.values() for p in e["by_part"].values() for v in p["by_h"].values() if v["interval_withheld"])
        info["nu_below_table_counts"] = {f"{ds}|{sym}": e["nu_below_table_count"] for ds, per in runner.values["nf_h"].items() for sym, e in per.items()}
        info["timings_cpu_s"] = {k: float(sum(row[-1] for row in v)) for k, v in garch["timings"].items()}
        info["timings_counts"] = {k: len(v) for k, v in garch["timings"].items()}
        info["verdict"] = "PASS" if (info["judged"]["blocking_disagreements"] == 0 and r17_ok and r9b_ok) else "FAIL"
        runs[name] = info
    # refusals: a wrong sha256, the retired schema, a retired g1 convention
    refusals = []
    npz1 = OUT_DIR / "g_run1_ruled" / "fit_inputs.npz"
    sha1 = sha256_file(npz1)
    for case, args_g, expect in (("wrong sha256", ["fit", "--inputs", str(npz1), "--inputs-sha256", "0" * 64], "sha256"),):
        r = run_process(GARCH_PYTHON, "l5v_fit_garch.py", args_g + ["--out", str(OUT_DIR / "g_refusal.json")])
        refusals.append({"case": case, "process": "garch", **r, "ok": r["exit"] == 2 and expect in r["stderr_tail"]})
    bad = {**BASE_OPTIONS, "g1_garch_convention": "demean_zero_mean_ewma_backcast"}
    npzb = OUT_DIR / "g_refusal_g1_inputs.npz"
    shab = write_fit_inputs(npzb, bad, arrays, table)
    for python, script, pre in ((GARCH_PYTHON, "l5v_fit_garch.py", ["fit"]), (HAR_PYTHON, "l5v_fit_recurrence.py", [])):
        r = run_process(python, script, pre + ["--inputs", str(npzb), "--inputs-sha256", shab, "--out", str(OUT_DIR / "g_refusal.json")])
        refusals.append({"case": "a retired g1 convention (lane L5VP's arch EWMA backcast)", "process": script, **r, "ok": r["exit"] == 2 and "g1_garch_convention" in r["stderr_tail"]})
    npzs = OUT_DIR / "g_refusal_schema_inputs.npz"
    shas = write_fit_inputs(npzs, BASE_OPTIONS, arrays, table, schema="l5v-fit-inputs-1")
    r = run_process(HAR_PYTHON, "l5v_fit_recurrence.py", ["--inputs", str(npzs), "--inputs-sha256", shas, "--out", str(OUT_DIR / "g_refusal.json")])
    refusals.append({"case": "lane L5VP's schema l5v-fit-inputs-1", "process": "har", **r, "ok": r["exit"] == 2 and "schema" in r["stderr_tail"]})
    ok = all(v.get("verdict") == "PASS" for v in runs.values()) and all(r["ok"] for r in refusals) and not (OUT_DIR / "g_refusal.json").exists()
    return {"verdict": "PASS" if ok else "FAIL", "runs": runs, "refusals": refusals, "inputs_sha256_run1": sha1}


# --- R11 and R11b: the driver's judging on fabricated fit outputs --------------------------------------------------------


def _fab_path(nu: float, ll: float, f: float, f_other: float, interval: list[float]) -> dict[str, Any]:
    return {"nu": nu, "loglik": ll, "omega_over_var": 0.03, "alpha": 0.07, "beta": 0.9, "F": {"1": f, "2": f}, "F_at_other": {"1": f_other, "2": f_other}, "interval": {"1": interval, "2": interval}, "nu_below_table_count": 1}


def test_r11(d: Any, tol: dict[str, Any]) -> dict[str, Any]:
    """R11 (L5V-Q7 A), R11b (L5V-Q8 A), R13 at the driver: five fabricated V10 units, each with a known resolution, and two
    fabricated V11 cells (rows that differ; a disagreeing fit resolved at the higher maximum)."""
    cases = {
        "agree": ({"path_a": _fab_path(5.0, 4000.0, 1.30, 1.30, [1.2, 1.4]), "path_b": _fab_path(5.0, 4000.0, 1.30, 1.30, [1.2, 1.4]), "same_function": {"a_reported_at_a": 4000.0, "b_function_at_a": 4000.0, "b_reported_at_b": 4000.0, "a_function_at_b": 4000.0, "higher": "a"}}, "paths_agree", 1.30, True),
        "higher_maximum": ({"path_a": _fab_path(4.0, 3999.0, 1.40, 1.30, [1.2, 1.4]), "path_b": _fab_path(5.0, 4000.0, 1.30, 1.40, [1.2, 1.4]), "same_function": {"a_reported_at_a": 3999.0, "b_function_at_a": 3999.0, "b_reported_at_b": 4000.0, "a_function_at_b": 4000.0, "higher": "b"}}, "higher_maximum", 1.30, True),
        "weakly_identified": ({"path_a": _fab_path(4.0, 4000.0, 1.40, 1.30, [1.2, 1.4]), "path_b": _fab_path(5.0, 4000.0001, 1.30, 1.40, [1.2, 1.4]), "same_function": {"a_reported_at_a": 4000.0, "b_function_at_a": 4000.0, "b_reported_at_b": 4000.0001, "a_function_at_b": 4000.0001, "higher": "b"}}, "weakly_identified", 1.30, True),
        "same_function_fails": ({"path_a": _fab_path(4.0, 3999.0, 1.40, 1.30, [1.2, 1.4]), "path_b": _fab_path(5.0, 4000.0, 1.30, 1.40, [1.2, 1.4]), "same_function": {"a_reported_at_a": 3999.0, "b_function_at_a": 3990.0, "b_reported_at_b": 4000.0, "a_function_at_b": 4000.0, "higher": "b"}}, "blocked_same_function_failed", None, False),
        "interval_disagrees": ({"path_a": _fab_path(5.0, 4000.0, 1.30, 1.30, [1.2, 1.4]), "path_b": _fab_path(5.0, 4000.0, 1.30, 1.30, [1.0, 1.4]), "same_function": {"a_reported_at_a": 4000.0, "b_function_at_a": 4000.0, "b_reported_at_b": 4000.0, "a_function_at_b": 4000.0, "higher": "a"}}, "paths_agree", 1.30, True),
    }
    rows = []
    for name, (unit, resolution, nf_expect, exit0) in cases.items():
        garch = {"nf_h": {"syn": {"T": {"unit": "dataset_ticker_eval_rows", "n_used": 100, "dropped_zero": 0, "folds": None, **unit}}}, "q": {}}
        runner = driver_judge(d, tol, garch, None, {"delta_3": 0.02, "g2_har_variant": "full"}, OUT_DIR / "r11" / name)
        part = runner.values["nf_h"]["syn"]["T"]["by_part"]["all"]
        summ = judge_summary(runner)
        got_nf = part["by_h"]["1"]["nf"]
        ok = part["resolution"] == resolution and (got_nf == nf_expect) and ((summ["would_exit"] == 0) == exit0) and runner.values["nf_h"]["syn"]["T"]["nu_below_table_count"] == {"path_a": 1, "path_b": 1}
        if name == "interval_disagrees":
            ok &= part["by_h"]["1"]["interval"] is None and part["by_h"]["1"]["interval_withheld"] and got_nf == 1.30
        rows.append({"case": name, "expected_resolution": resolution, "got": part["resolution"], "nf": got_nf, "expected_nf": nf_expect, "would_exit": summ["would_exit"], "interval": part["by_h"]["1"]["interval"], "ok": ok})
    # V11: rows that differ between the processes -> blocked; a disagreeing fit with the same function -> higher maximum
    rows_digest = {"n_rows": 10, "dropped_rv0": 0, "rows_sha256": "x"}
    har_path = {"L_trainmean": 1.0, "L_har_full": 0.8, "L_har_lagged": 0.85, "n_rows": 10, "dropped_rv0": 0, "har_coef": None}
    g_path_a = {"L_garch": 0.75, "L_garch_at_higher": 0.70, "NF_mean": 0.3, "NF_mean_at_higher": 0.3, "n_rows": 10, "dropped_rv0": 0, "garch_params": [[[0.03, 0.07, 0.9, 5.0]]] + [[None]] * 4, "garch_loglik": [[3999.0]] + [[None]] * 4}
    g_path_b = {"L_garch": 0.70, "L_garch_at_higher": 0.70, "NF_mean": 0.3, "NF_mean_at_higher": 0.3, "n_rows": 10, "dropped_rv0": 0, "garch_params": [[[0.03, 0.05, 0.9, 6.0]]] + [[None]] * 4, "garch_loglik": [[4000.0]] + [[None]] * 4}
    sf = [[{"a_reported_at_a": 3999.0, "b_function_at_a": 3999.0, "b_reported_at_b": 4000.0, "a_function_at_b": 4000.0, "higher": "b"}]] + [[None]] * 4
    # lane L5VC6B (L5Q15C-1): the per-ticker NF_h record q now reads, and V10's (agreeing) NF_h fit of ticker T
    nf_rec = {"nf_kept_rows": [[10]] + [[0]] * 4, "nf_by_fold": [[0.3]] * 5, "nf_at_higher_by_fold": [[0.3]] * 5}
    g_path_a, g_path_b = {**g_path_a, **nf_rec}, {**g_path_b, **nf_rec}
    nf_agree = {"syn": {"T": {"unit": "dataset_ticker_eval_rows", "n_used": 100, "dropped_zero": 0, "folds": None, "path_a": _fab_path(5.0, 4000.0, 0.3, 0.3, [0.2, 0.4]), "path_b": _fab_path(5.0, 4000.0, 0.3, 0.3, [0.2, 0.4]), "same_function": {"a_reported_at_a": 4000.0, "b_function_at_a": 4000.0, "b_reported_at_b": 4000.0, "a_function_at_b": 4000.0, "higher": "a"}}}}
    q_cases = {
        "rows_differ": ({"rows": rows_digest, "tickers": ["T"], "nf_pool": "row_own_ticker", "path_a": g_path_a, "path_b": g_path_b, "same_function": sf}, {"rows": {**rows_digest, "rows_sha256": "y"}, "path_a": har_path, "path_b": har_path}, None),
        "fit_resolved_higher": ({"rows": rows_digest, "tickers": ["T"], "nf_pool": "row_own_ticker", "path_a": g_path_a, "path_b": g_path_b, "same_function": sf}, {"rows": rows_digest, "path_a": har_path, "path_b": har_path}, (0.70 - 0.3) / (1.0 - 0.3)),
    }
    for name, (gq, hq, q_expect) in q_cases.items():
        runner = driver_judge(d, tol, {"nf_h": nf_agree, "q": {"syn": {"1": gq}}}, {"q": {"syn": {"1": hq}}}, {"delta_3": 0.02, "g2_har_variant": "full"}, OUT_DIR / "r11" / name)
        got = runner.values["q"]["syn"]["1"]
        ok = (got["q"] is None) if q_expect is None else (got["q"] is not None and rel_diff(got["q"], q_expect) <= 1e-12 and got["resolution"] == "higher_maximum")
        rows.append({"case": f"V11 {name}", "got_q": got["q"], "expected_q": q_expect, "resolution": got.get("resolution"), "ok": ok})
    return {"verdict": "PASS" if all(r["ok"] for r in rows) else "FAIL", "rows": rows, "note": "fabricated fit outputs (numbers chosen by hand) to prove the driver's L5-1.11 branches; no fit was run"}


# --- main ---------------------------------------------------------------------------------------------------------------


TESTS = ("a", "b", "c", "d", "e", "f", "h", "r10", "r11", "r13", "r18", "g")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lane L5VC's synthetic fit tests (no real input).")
    parser.add_argument("--tests", default=",".join(TESTS))
    parser.add_argument("--har-e-out", default=None, help="internal: run test (e) in this (JuniperRecurrence) process")
    args = parser.parse_args(argv)
    with open(TOLERANCES_PATH, encoding="utf-8") as fh:
        tol = json.load(fh)
    if args.har_e_out:
        write_json(Path(args.har_e_out), har_e_inprocess(tol["synthetic_known_answer"]["har_exact_linear"]["rel"]))
        return 0
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    g = garch_module()
    d = load("l5v_driver", HERE / "l5v_driver.py")
    results: dict[str, Any] = {"what": "lane L5VC's synthetic fit tests (synthetic inputs only)", "utc_start": utc_now(), "tolerances_sha256": sha256_file(TOLERANCES_PATH), "code_sha256": {p.name: sha256_file(p) for p in sorted(HERE.glob("*.py"))}, "seeds": dict(SEEDS), "tests": {}}
    for name in args.tests.split(","):
        print(f"[l5v_fit_synthetic {utc_now()}] test ({name}) starting", file=sys.stderr, flush=True)
        t0 = time.process_time()
        if name == "e":
            res = test_e(tol)
        elif name == "r11":
            res = test_r11(d, tol)
        elif name in ("f", "g"):
            res = {"f": test_f, "g": test_g}[name](g, d, tol)
        else:
            res = {"a": test_a, "b": test_b, "c": test_c, "d": test_d, "h": test_h, "r10": test_r10, "r13": test_r13, "r18": test_r18}[name](g, tol)
        res["cpu_s"] = time.process_time() - t0
        res["code_sha256_at_run"] = results["code_sha256"]
        res["utc_end"] = utc_now()
        results["tests"][name] = res
        write_json(OUT_DIR / f"{name}.json", res)
        print(f"[l5v_fit_synthetic {utc_now()}] test ({name}): {res['verdict']}", file=sys.stderr, flush=True)
    results["utc_end"] = utc_now()
    # a subset run keeps the earlier runs' records of the other tests (each with the code hashes it ran on)
    if (OUT_DIR / "RESULTS.json").is_file():
        with open(OUT_DIR / "RESULTS.json", encoding="utf-8") as fh:
            earlier = json.load(fh)
        for name, rec in earlier.get("tests", {}).items():
            if name not in results["tests"]:
                rec.setdefault("code_sha256_at_run", earlier.get("code_sha256"))
                results["tests"][name] = rec
    results["summary"] = {k: results["tests"][k]["verdict"] for k in TESTS if k in results["tests"]}
    write_json(OUT_DIR / "RESULTS.json", results)
    print(json.dumps(results["summary"]))
    return 0 if all(v == "PASS" for v in results["summary"].values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
