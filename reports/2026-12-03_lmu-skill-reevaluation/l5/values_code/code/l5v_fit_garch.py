#!/usr/bin/env python3
"""
Compute line L5's GARCH(1,1) values in JuniperCascor1 by two independent paths: V10 (NF_h, M2's proxy noise floor, with its bootstrap intervals) and V11's GARCH half (q's GARCH(1,1) baseline losses), plus the timing probe of draft L5-0.7 (2a).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-21
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L5 values code, lane L5VC; lane L5VC6B, round 6,
        2026-12-24: V11's per-fit loss sums, output fields only, L5R7C-6)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/reeval/l5/values_code_rev6b/DESIGN.md; tmp/reeval/l5/values_code_rev6b/FIT_INTERFACE.md;
         tmp/reeval/s14/l5_preregistration_DRAFT_v0_3_rev8.md (L5-0.7 (2a), L5-1.1 (c), L5-1.11, L5-2.4 (a) and (b));
         tmp/reeval/s14/VALUES_SPEC_v0_3_rev8.txt (G2, G3, G6, V10, V11); pinned to rev8 as landed (lane L5VC6B round 11, 2026-12-26; the section numbers above are rev8's, unchanged from rev7's); rev7 as landed (tmp/reeval/s14/*_rev7.*) and rev6 as landed (tmp/reeval/s13/) superseded (l5v_common.py DRAFT, VALUES_SPEC); tmp/reeval/l5/prereg_v0_3_rev/REPIN_LIST_rev3.txt
         (R10, R11, R11b, R13, R17, R18); util/ad-hoc/2026-12-04_lmu_reeval_l2_stats.py (floor_m2, path A)

Run it in JuniperCascor1 (rulings L5V-Q10 and L5V-Q1), one process, one BLAS thread:

    PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
      /opt/miniforge3/envs/JuniperCascor1/bin/python -B -s l5v_fit_garch.py fit --inputs FIT_INPUTS.npz \
      --inputs-sha256 HEX --out GARCH_OUTPUTS.json [--only nf|q|both] [--max-datasets N]
    ... l5v_fit_garch.py probe --out PROBE.json --n N --reps R --seed S      (synthetic returns only)

It imports numpy, scipy, mpmath, the standard library, the shared reader l5v_fit_shared.py and line L2's statistics
file (sha256-checked; its variance filter compiles with numba): never arch, statsmodels, the model or the harness
(R17; checked at exit and recorded). Exit 0 on success, 2 on a refusal, 1 on any other error. It computes; the
driver judges.

Path A (R10: path A IS line L2's function): floor_m2 of util/ad-hoc/2026-12-04_lmu_reeval_l2_stats.py for every M2 and
GARCH baseline fit, point estimates and bootstrap refits alike (its three fixed starts, L-BFGS-B with numerical
gradients, its bounds); its garch_t_negloglik for the likelihood at a given estimate; scipy.special.digamma;
numpy.interp; numpy.percentile; the GARCH forecast's variance path by scipy.signal.lfilter and its h-step sum by the
closed form (R18). Path B: its own likelihood of the same model (recursion by recursive doubling in numpy, analytic
gradient), maximized by SLSQP over the same box with alpha + beta <= 0.9999 as a linear constraint, from the same
three fixed starts (NPR-5); its own plain loop for the likelihood at a given estimate; mpmath.digamma; its own table
interpolation and percentiles; the forecast's recursion by a Python loop and its h-step sum term by term (R18). Shared:
the inputs, each fit series, b_PW and the resample indices, and the per-fit choice of the estimate with the higher
reported maximum (L5-1.11 as ruled by L5V-Q7), which both paths then evaluate with their own formulas.
"""

from __future__ import annotations

import argparse
import bisect
import copy
import hashlib
import importlib.util
import math
import os
import sys
from importlib import metadata
from pathlib import Path
from typing import Any

import mpmath
import numpy as np
from scipy import optimize, signal, special

HERE = Path(__file__).resolve().parent


def _load_sibling(name: str, filename: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {filename}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


SH = _load_sibling("l5v_fit_shared", "l5v_fit_shared.py")
Refusal = SH.Refusal

SCHEMA_OUT = "l5v-garch-outputs-1"
SCHEMA_PROBE = "l5v-garch-probe-1"
#: Line L2's statistics file: path A calls its floor_m2 and garch_t_negloglik (R10); its sha256 is checked before use.
L2_STATS_PATH = "util/ad-hoc/2026-12-04_lmu_reeval_l2_stats.py"
L2_STATS_SHA256 = "cba45516f9e47343b4bba5eec642fdf0115b2d609c476d5c21d16b27d7fe8bcf"
#: floor_m2's three fixed starts and bounds, (omega / sample variance, alpha, beta, nu), WRITTEN OUT for path B (NPR-5:
#: every fit and refit from these three; never from a point estimate). The synthetic tests check they equal floor_m2's.
B_STARTS = ((0.02, 0.08, 0.90, 6.0), (0.05, 0.05, 0.90, 10.0), (0.10, 0.10, 0.80, 4.5))
B_BOUNDS = ((1e-6, 2.0), (1e-6, 0.5), (0.0, 0.9998), (2.1, 200.0))
#: garch_t_negloglik's domain: alpha + beta below 0.9999 and nu above 2.05 (outside it the function is 1e12).
PERSIST_MAX = 0.9999
NU_DOMAIN_LO = 2.05
#: Path B keeps alpha + beta at most PERSIST_MAX - B_PERSIST_MARGIN (a strict inequality made closed).
B_PERSIST_MARGIN = 1e-10
B_SLSQP_OPTIONS = {"ftol": 1e-15, "maxiter": 3000}
MP_DPS = 50
TIMING_KEYS = ("m2_fit_seconds_a", "m2_fit_seconds_b", "m2_refit_sets_a", "m2_refit_sets_b", "garch_baseline_fit_seconds_a", "garch_baseline_fit_seconds_b", "garch_forecast_seconds_a", "garch_forecast_seconds_b", "resample_draw_seconds")
TIMINGS_FORMAT = "Each *_seconds_* entry is [series length n, wall seconds, CPU seconds] per fit (garch_forecast lists [n, h, wall, CPU] per (fold, ticker, estimate set)); each m2_refit_sets_* entry is [n, refits in the set, wall, CPU]; resample_draw_seconds lists [n, B, wall, CPU]. CPU is time.process_time()."
FORBIDDEN_MODULES = ("arch", "statsmodels", "juniper_recurrence_model", "juniper_recurrence", "juniper_data_client")
CHOICES = (
    "R10: M2 and every GARCH(1,1) baseline are fitted in line L2's form: path A by floor_m2 itself (returns demeaned by numpy's mean, the recursion started at numpy's sample variance, its bounds and three fixed starts), path B by its own maximization of the same likelihood over the same box from the same three starts. Parameters travel between the paths as (omega / sample variance, alpha, beta, nu); omega = that ratio times the path's own sample variance of the series' demeaned returns."
    + " No 100 scale: floor_m2 fits raw returns.",
    "NPR-5: every bootstrap refit, by both paths, starts from the three fixed starts (path A's floor_m2 has no start argument); no refit starts from a point estimate.",
    "R13 (ruling L5V-Q9): a fitted nu below the table's smallest finite nu is read at that smallest grid point for h > 1 (both readers clamp) and counted: 'below_table' per point fit, 'refits_below_table' per b-flag, and 'nu_below_table_count' per unit (point fits plus refits, each path its own); F_1 stays closed form at the fitted nu.",
    "R11 (ruling L5V-Q7): per fit, 'same_function' holds each path's likelihood at the other's estimate beside that path's reported maximum, and 'higher' names the path whose reported maximum is higher (ties to 'a'). Each path also reports its formulas at the other path's estimate ('F_at_other' in V10; 'L_garch_at_other' in V11)"
    + " and, in V11, at the per-fit higher estimate ('L_garch_at_higher'), so that the driver can take the higher maximum by both paths' formulas where it must."
    + " V11 also records each path's baseline loss sum per (fold, ticker code) at its own estimates and at the per-fit higher estimate ('L_garch_sum_by_fit', 'L_garch_at_higher_sum_by_fit'; output fields only, lane L5VC6B round 6, lane L5R7C's L5R7C-6), so that the driver resolves q's L_garch fit by fit.",
    "R18 (ruling L5V-Q11): q's GARCH(1,1) forecast of RV_h(t) at window end t: the fold's fit on the ticker's training rows at h (zero returns kept); every return of the ticker from its first training row demeaned by the training returns' mean; the recursion sigma2 started at the first training row at the training returns' sample variance and run through the training rows, the embargo and the eval rows,"
    + " sigma2_t the variance for y_1(t) from returns through y_1(t-1); the forecast sum_{j<h} E_t sigma2_{t+j} + h mu^2 (path A closed form h s + (sigma2_t - s)(1 - phi^h)/(1 - phi), s = omega/(1 - phi); path B term by term).",
    "Every forecast is floored at qlike_floor_fraction times the fold's per-ticker training mean of RV_h (each path computes that mean itself); rows with RV_h = 0 are dropped for every model and counted; NF per row per p8d_pool_nf from the path's own V10.",
    "R9b: under reuse_where_rows_equal a pooled ticker takes its source dataset's M2 entry when its unit's eval dates at h 1 equal the source ticker's (every fold's, or the fold's under per_fold_eval_rows), and is otherwise fitted on its own eval rows; 'pooled_fit' records which, with the date counts.",
)


def _find_repo() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "AGENTS.md").is_file() and (parent / "util" / "ad-hoc").is_dir():
            return parent
    raise SystemExit(f"no checkout root above {here}")


_L2: dict[str, Any] = {}


def l2() -> Any:
    """Line L2's statistics module, loaded once by path after its sha256 is checked (R10, R2)."""
    if "mod" not in _L2:
        path = _find_repo() / L2_STATS_PATH
        with open(path, "rb") as fh:
            digest = hashlib.sha256(fh.read()).hexdigest()
        if digest != L2_STATS_SHA256:
            raise Refusal(f"{L2_STATS_PATH} has sha256 {digest}, not {L2_STATS_SHA256}")
        spec = importlib.util.spec_from_file_location("lmu_reeval_l2_stats", path)
        if spec is None or spec.loader is None:
            raise Refusal(f"cannot load {L2_STATS_PATH}")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
        _L2.update(mod=mod, sha256=digest, path=L2_STATS_PATH)
    return _L2["mod"]


def _table_smallest_nu(table: dict[str, Any]) -> float:
    nus = np.asarray(table["nu"], dtype=np.float64)
    return float(np.min(nus[np.isfinite(nus)]))


def _empty_path(reason: str) -> dict[str, Any]:
    return {"nu": None, "omega_over_var": None, "alpha": None, "beta": None, "omega": None, "converged": False, "loglik": None, "F1_closed": None, "F1_table": None, "F": None, "F_at_other": None, "below_table": None, "interval": None, "interval_b": None, "interval_2b": None, "b": None, "b_pw": None, "B": 0, "nu_below_table_count": None, "error": reason}


# --- path A: line L2's floor_m2 (R10) -----------------------------------------------------------------------------------


def m2_fit_a(returns: np.ndarray) -> dict[str, Any]:
    """Path A: floor_m2 itself (its demeaning, start, bounds and three fixed starts); omega = ratio x numpy.var."""
    y = np.asarray(returns, dtype=np.float64)
    fit = l2().floor_m2(y)
    r = y - y.mean()
    var = float(np.var(r))
    return {"omega_over_var": fit["omega_over_var"], "alpha": fit["alpha"], "beta": fit["beta"], "nu": fit["nu"], "omega": fit["omega_over_var"] * var, "var": var, "mu": float(np.mean(y)), "loglik": -float(fit["negloglik"]), "converged": bool(fit["converged"]), "n": int(y.shape[0])}


def m2_loglik_a(returns: np.ndarray, ratio: float, alpha: float, beta: float, nu: float) -> float:
    """Path A's function: minus line L2's garch_t_negloglik at (omega / sample variance, alpha, beta, nu), on the series
    demeaned as floor_m2 demeans it (outside its domain the function is -1e12)."""
    y = np.asarray(returns, dtype=np.float64)
    r = y - y.mean()
    return -float(l2().garch_t_negloglik(np.array([ratio, alpha, beta, nu], dtype=np.float64), r))


def f1_a(nu: float) -> float:
    """Path A: F_1 = psi(nu/2) - psi(1/2) - ln(nu - 2) by scipy.special.digamma; the Gaussian limit -psi(1/2) - ln 2."""
    if math.isinf(nu):
        return float(-special.digamma(0.5) - np.log(2.0))
    return float(special.digamma(nu / 2.0) - special.digamma(0.5) - np.log(nu - 2.0))


def table_read_a(nu: float, h: int, table: dict[str, Any], method: str) -> float:
    """Path A: the F_h table read at nu by numpy (numpy.interp clamps below the grid: R13; numpy.argmin for the nearest
    grid point)."""
    nus = np.asarray(table["nu"], dtype=np.float64)
    row = np.asarray(table["vals"], dtype=np.float64)[int(np.flatnonzero(np.asarray(table["h"]) == h)[0])]
    if method == "linear_in_inv_nu":
        inv = np.where(np.isinf(nus), 0.0, 1.0 / nus)
        order = np.argsort(inv, kind="stable")
        x = 0.0 if math.isinf(nu) else 1.0 / nu
        return float(np.interp(x, inv[order], row[order]))
    if method == "linear_in_nu":
        finite = np.isfinite(nus)
        order = np.argsort(nus[finite], kind="stable")
        grid, vals = nus[finite][order], row[finite][order]
        if nu > grid[-1]:
            return float(row[~finite][0]) if np.any(~finite) else float(vals[-1])
        return float(np.interp(nu, grid, vals))
    if method == "nearest_grid_nu":
        inv = np.where(np.isinf(nus), 0.0, 1.0 / nus)
        order = np.argsort(inv, kind="stable")
        x = 0.0 if math.isinf(nu) else 1.0 / nu
        return float(row[order][int(np.argmin(np.abs(inv[order] - x)))])
    raise ValueError(f"unknown table read {method!r}")


def f_values_a(nu: float, table: dict[str, Any], method: str) -> dict[str, float]:
    return {str(h): (f1_a(nu) if h == 1 else table_read_a(nu, h, table, method)) for h in table["h"]}


def garch_forecast_a(span: np.ndarray, mu: float, var_train: float, ratio: float, alpha: float, beta: float, h: int, positions: np.ndarray) -> np.ndarray:
    """Path A (R18): sigma2 over the span (the ticker's rows from its first training row) by scipy.signal.lfilter,
    sigma2_0 = var_train, sigma2_t = omega + alpha e_{t-1}^2 + beta sigma2_{t-1}, e = span - mu, omega = ratio var_train;
    at each position t the closed form h s + (sigma2_t - s)(1 - phi^h)/(1 - phi) + h mu^2."""
    pos = np.asarray(positions, dtype=np.int64)
    if pos.size == 0:
        return np.zeros(0)
    if int(pos.min()) < 1:
        raise ValueError("an eval row at or before the ticker's first training row")
    e = np.asarray(span, dtype=np.float64) - mu
    omega = ratio * var_train
    x = np.empty(e.shape[0])
    x[0] = var_train
    x[1:] = omega + alpha * e[:-1] ** 2
    s2 = signal.lfilter([1.0], [1.0, -beta], x)
    phi = alpha + beta
    s_bar = omega / (1.0 - phi)
    return h * s_bar + (s2[pos] - s_bar) * (1.0 - phi**h) / (1.0 - phi) + h * mu * mu


def _rv_a(y1: np.ndarray, last_row: np.ndarray, ticker: np.ndarray, h: int) -> np.ndarray:
    """Path A: RV_h(t) = y1(t)^2 + ... + y1(t+h-1)^2 by h shifted vector additions; nan past the ticker's last row."""
    sq = y1 * y1
    n = sq.shape[0]
    rv = np.zeros(n)
    for lag in range(h):
        rv[: n - lag] += sq[lag:]
    rv[np.arange(n) + h - 1 > last_row[ticker]] = np.nan
    return rv


# --- path B: an independent maximization of the same likelihood (R10) ------------------------------------------------


def _b_scan(x: np.ndarray, coef: float) -> np.ndarray:
    """Path B: y_t = x_t + coef * y_{t-1} along the last axis, y_{-1} = 0, by recursive doubling in numpy."""
    y = np.array(x, dtype=np.float64, copy=True)
    n = y.shape[-1]
    width = 1
    while width < n:
        y[..., width:] = y[..., width:] + math.pow(coef, width) * y[..., :-width]
        width *= 2
    return y


def _b_prepare(returns: np.ndarray) -> tuple[float, np.ndarray, float]:
    """Path B: (mu, r2, var): mu by math.fsum, r = y - mu, var = the mean squared deviation of r from its own mean (as
    numpy.var of the demeaned series), every sum by math.fsum."""
    values = [float(v) for v in np.asarray(returns, dtype=np.float64).tolist()]
    n = len(values)
    mu = math.fsum(values) / n
    r = [v - mu for v in values]
    center = math.fsum(r) / n
    var = math.fsum((v - center) ** 2 for v in r) / n
    r_arr = np.asarray(r, dtype=np.float64)
    return mu, r_arr * r_arr, var


def _b_objective(theta: np.ndarray, r2: np.ndarray, var: float) -> tuple[float, np.ndarray]:
    """Path B: the mean negative log likelihood of the unit-variance Student t GARCH(1,1), sigma2_0 = var,
    sigma2_t = omega + alpha r_{t-1}^2 + beta sigma2_{t-1}, omega = theta_0 var, and its analytic gradient in theta =
    (omega / var, alpha, beta, nu). Evaluated anywhere in the box; the persistence bound is SLSQP's constraint."""
    ratio, alpha, beta, nu = (float(v) for v in theta)
    omega = ratio * var
    n = r2.shape[0]
    x = np.empty(n)
    x[0] = var
    x[1:] = omega + alpha * r2[:-1]
    s2 = _b_scan(x, beta)
    if not (np.all(np.isfinite(s2)) and np.all(s2 > 0.0)):
        return 1e10, np.zeros(4)
    nm2 = nu - 2.0
    q = r2 / (s2 * nm2)
    log1pq = np.log1p(q)
    const = math.lgamma((nu + 1.0) / 2.0) - math.lgamma(nu / 2.0) - 0.5 * math.log(math.pi * nm2)
    loglik = n * const - 0.5 * float(np.sum(np.log(s2))) - 0.5 * (nu + 1.0) * float(np.sum(log1pq))
    dll_ds2 = (-1.0 + (nu + 1.0) * q / (1.0 + q)) / (2.0 * s2)
    deriv_in = np.zeros((3, n))
    deriv_in[0, 1:] = 1.0
    deriv_in[1, 1:] = r2[:-1]
    deriv_in[2, 1:] = s2[:-1]
    ds2 = _b_scan(deriv_in, beta)
    g_omega, g_alpha, g_beta = (ds2 @ dll_ds2).tolist()
    g_nu = n * (0.5 * (float(special.digamma((nu + 1.0) / 2.0)) - float(special.digamma(nu / 2.0))) - 0.5 / nm2) + float(np.sum(0.5 * (nu + 1.0) * q / (nm2 * (1.0 + q)) - 0.5 * log1pq))
    grad = np.array([g_omega * var, g_alpha, g_beta, g_nu])
    return -loglik / n, -grad / n


def _b_persistence_slack(theta: np.ndarray) -> float:
    return PERSIST_MAX - B_PERSIST_MARGIN - float(theta[1]) - float(theta[2])


def _b_persistence_jac(theta: np.ndarray) -> np.ndarray:
    return np.array([0.0, -1.0, -1.0, 0.0]) + 0.0 * np.asarray(theta, dtype=np.float64)


B_CONSTRAINTS = ({"type": "ineq", "fun": _b_persistence_slack, "jac": _b_persistence_jac},)


def m2_fit_b(returns: np.ndarray) -> dict[str, Any]:
    """Path B: M2 by its own likelihood, SLSQP with the analytic gradient over floor_m2's box and alpha + beta below
    0.9999, the lowest objective kept over floor_m2's three fixed starts (written out in B_STARTS)."""
    mu, r2, var = _b_prepare(returns)
    if not var > 0.0:
        raise ValueError("a series with no variation")
    n = int(r2.shape[0])
    best = None
    tried = []
    for i, start in enumerate(B_STARTS):
        res = optimize.minimize(_b_objective, np.array(start, dtype=np.float64), args=(r2, var), jac=True, method="SLSQP", bounds=B_BOUNDS, constraints=B_CONSTRAINTS, options=dict(B_SLSQP_OPTIONS))
        feasible = bool(res.x[1] + res.x[2] < PERSIST_MAX and res.x[3] > NU_DOMAIN_LO)
        tried.append({"start": i, "loglik": -float(res.fun) * n, "success": bool(res.success), "feasible": feasible})
        if feasible and (best is None or res.fun < best[1].fun):
            best = (i, res)
    if best is None:
        raise ValueError("no start ended inside the likelihood's domain")
    won, res = best
    ratio, alpha, beta, nu = (float(v) for v in res.x)
    return {"omega_over_var": ratio, "alpha": alpha, "beta": beta, "nu": nu, "omega": ratio * var, "var": var, "mu": mu, "loglik": -float(res.fun) * n, "converged": bool(res.success), "optimizer_message": str(res.message), "start_won": won, "starts": tried, "n": n}


def _b_loop_filter(omega: float, alpha: float, beta: float, r2: list[float], start: float) -> list[float]:
    """Path B's plain Python loop of the recursion: sigma2_0 = start, sigma2_t = omega + alpha r2_{t-1} + beta sigma2_{t-1}."""
    out = [start]
    for t in range(1, len(r2)):
        out.append(omega + alpha * r2[t - 1] + beta * out[-1])
    return out


def m2_loglik_b(returns: np.ndarray, ratio: float, alpha: float, beta: float, nu: float) -> float:
    """Path B's function at (omega / var, alpha, beta, nu): its own demeaning and variance, a plain loop filter and
    math.fsum; -1e12 outside garch_t_negloglik's domain (alpha + beta >= 0.9999 or nu <= 2.05), as that function is."""
    if alpha + beta >= PERSIST_MAX or nu <= NU_DOMAIN_LO:
        return -1e12
    _, r2, var = _b_prepare(returns)
    r2_list = r2.tolist()
    s2 = _b_loop_filter(ratio * var, alpha, beta, r2_list, var)
    if min(s2) <= 0.0:
        return -1e12
    nm2 = nu - 2.0
    const = math.lgamma((nu + 1.0) / 2.0) - math.lgamma(nu / 2.0) - 0.5 * math.log(math.pi * nm2)
    return math.fsum(const - 0.5 * math.log(s) - 0.5 * (nu + 1.0) * math.log1p(v / (s * nm2)) for s, v in zip(s2, r2_list))


def f1_b(nu: float) -> float:
    """Path B: F_1 by mpmath.digamma at 50 digits (the Gaussian limit -psi(1/2) - ln 2 at nu = inf)."""
    with mpmath.workdps(MP_DPS):
        half = mpmath.mpf(1) / 2
        if math.isinf(nu):
            value = -mpmath.digamma(half) - mpmath.log(2)
        else:
            x = mpmath.mpf(nu)
            value = mpmath.digamma(x / 2) - mpmath.digamma(half) - mpmath.log(x - 2)
        return float(value)


def _b_interp(x: float, xs: list[float], vs: list[float]) -> float:
    """Path B: linear interpolation on ascending xs, clamped at the ends (R13), by bisect and the two-point formula."""
    if x <= xs[0]:
        return vs[0]
    if x >= xs[-1]:
        return vs[-1]
    j = bisect.bisect_right(xs, x)
    x0, x1, v0, v1 = xs[j - 1], xs[j], vs[j - 1], vs[j]
    return v0 + (v1 - v0) * (x - x0) / (x1 - x0)


def table_read_b(nu: float, h: int, table: dict[str, Any], method: str) -> float:
    """Path B: the F_h table read at nu by its own bracket search and linear formula (Python floats and lists)."""
    nus = [float(v) for v in np.asarray(table["nu"]).tolist()]
    hs = [int(v) for v in np.asarray(table["h"]).tolist()]
    row = [float(v) for v in np.asarray(table["vals"])[hs.index(int(h))].tolist()]
    if method in ("linear_in_inv_nu", "nearest_grid_nu"):
        pairs = sorted((0.0 if math.isinf(v) else 1.0 / v, f) for v, f in zip(nus, row))
        xs = [p[0] for p in pairs]
        vs = [p[1] for p in pairs]
        x = 0.0 if math.isinf(nu) else 1.0 / nu
        if method == "linear_in_inv_nu":
            return _b_interp(x, xs, vs)
        best_j = 0
        for j in range(1, len(xs)):
            if abs(xs[j] - x) < abs(xs[best_j] - x):
                best_j = j
        return vs[best_j]
    if method == "linear_in_nu":
        finite = sorted((v, f) for v, f in zip(nus, row) if not math.isinf(v))
        gaussian = [f for v, f in zip(nus, row) if math.isinf(v)]
        if nu > finite[-1][0]:
            return gaussian[0] if gaussian else finite[-1][1]
        return _b_interp(nu, [p[0] for p in finite], [p[1] for p in finite])
    raise ValueError(f"unknown table read {method!r}")


def f_values_b(nu: float, table: dict[str, Any], method: str) -> dict[str, float]:
    out = {}
    for h in table["h"]:
        out[str(h)] = f1_b(nu) if h == 1 else table_read_b(nu, h, table, method)
    return out


def _b_percentile(values: list[float], pct: float) -> float:
    """Path B: the 'linear' percentile (virtual index (m - 1) pct / 100 on the sorted values)."""
    ordered = sorted(values)
    m = len(ordered)
    if m == 0:
        return float("nan")
    pos = (pct / 100.0) * (m - 1)
    lo = int(math.floor(pos))
    if lo + 1 >= m:
        return ordered[-1]
    return ordered[lo] + (ordered[lo + 1] - ordered[lo]) * (pos - lo)


def garch_forecast_b(span: Any, mu: float, var_train: float, ratio: float, alpha: float, beta: float, h: int, positions: Any) -> list[float]:
    """Path B (R18): the recursion by a Python loop from sigma2_0 = var_train over e = span - mu, omega = ratio var_train;
    at each position t the sum of the h expected variances term by term, f_0 = sigma2_t, f_j = omega + phi f_{j-1}, plus
    h mu^2."""
    e2 = [(float(v) - mu) ** 2 for v in np.asarray(span, dtype=np.float64).tolist()]
    omega = ratio * var_train
    s2 = _b_loop_filter(omega, alpha, beta, e2, var_train)
    phi = alpha + beta
    out = []
    for t in [int(v) for v in np.asarray(positions).tolist()]:
        if t < 1:
            raise ValueError("an eval row at or before the ticker's first training row")
        f = s2[t]
        terms = []
        for _ in range(int(h)):
            terms.append(f)
            f = omega + phi * f
        out.append(math.fsum(terms) + h * mu * mu)
    return out


# --- V10: NF_h per unit, both paths ------------------------------------------------------------------------------------


def _interval_choice(interval_b: dict[str, list[float]], interval_2b: dict[str, list[float]] | None, horizons: list[int]) -> tuple[dict[str, list[float]], dict[str, str]]:
    interval: dict[str, list[float]] = {}
    choice: dict[str, str] = {}
    for h in horizons:
        key = str(h)
        ib = interval_b[key]
        if interval_2b is None:
            interval[key], choice[key] = ib, "b"
            continue
        i2 = interval_2b[key]
        width_b, width_2b = ib[1] - ib[0], i2[1] - i2[0]
        if math.isfinite(width_2b) and (not math.isfinite(width_b) or width_2b > width_b):
            interval[key], choice[key] = i2, "2b"
        else:
            interval[key], choice[key] = ib, "b"
    return interval, choice


def _nf_path_a(series: np.ndarray, table: dict[str, Any], options: dict[str, Any], sets: list[dict[str, Any]], b_pw: Any, timings: dict[str, list[Any]]) -> dict[str, Any]:
    method = options["p8c_table_read"]
    horizons = table["h"]
    smallest = _table_smallest_nu(table)
    start = SH._clock()
    try:
        fit = m2_fit_a(series)
    except Exception as exc:  # recorded, never silent
        return _empty_path(f"path A point fit raised {type(exc).__name__}: {exc}")
    timings["m2_fit_seconds_a"].append([int(series.shape[0]), *SH._since(start)])
    nu = fit["nu"]
    out = {key: fit[key] for key in ("nu", "omega_over_var", "alpha", "beta", "omega", "var", "mu", "converged", "loglik")}
    out.update(F1_closed=f1_a(nu), F1_table=table_read_a(nu, 1, table, method), F=f_values_a(nu, table, method), below_table=bool(nu < smallest), error=None, b_pw=b_pw, B=int(options["p8b_B"]) if sets else 0)
    count = 1 if nu < smallest else 0
    if not sets:
        out.update(interval=None, interval_b=None, interval_2b=None, interval_choice=None, b=None, refits_nonconverged=None, refits_failed=None, refits_below_table=None, nu_below_table_count=count)
        return out
    interval_b: dict[str, list[float]] = {}
    interval_2b: dict[str, list[float]] | None = {} if any(s["flag"] == 1 for s in sets) else None
    nonconverged = {"b": 0, "2b": 0}
    failed = {"b": 0, "2b": 0}
    below = {"b": 0, "2b": 0}
    b_by_set: dict[int, float] = {}
    for rs in sets:
        label = "b" if rs["flag"] == 0 else "2b"
        b_by_set[rs["h"]] = rs["b"]
        idx = rs["idx"]
        nus = np.full(idx.shape[0], np.nan)
        start = SH._clock()
        for rep in range(idx.shape[0]):
            try:
                refit = m2_fit_a(series[idx[rep]])
            except Exception:  # a refit that raises is counted and left out
                failed[label] += 1
                continue
            nus[rep] = refit["nu"]
            nonconverged[label] += 0 if refit["converged"] else 1
            below[label] += 1 if refit["nu"] < smallest else 0
        timings["m2_refit_sets_a"].append([int(series.shape[0]), int(idx.shape[0]), *SH._since(start)])
        good = nus[np.isfinite(nus)]
        target = interval_b if rs["flag"] == 0 else interval_2b
        for h in horizons if rs["h"] == 0 else [rs["h"]]:
            vals = np.array([f1_a(v) if h == 1 else table_read_a(v, h, table, method) for v in good])
            lo_hi = np.percentile(vals, SH.PERCENTILES) if vals.size else np.array([np.nan, np.nan])
            target[str(h)] = [float(lo_hi[0]), float(lo_hi[1])]
    interval, choice = _interval_choice(interval_b, interval_2b, horizons)
    if interval_2b is None:
        for d in (nonconverged, failed, below):
            d.pop("2b")
    out.update(interval=interval, interval_b=interval_b, interval_2b=interval_2b, interval_choice=choice, b=SH._b_value(b_by_set, options), refits_nonconverged=nonconverged, refits_failed=failed, refits_below_table=below, nu_below_table_count=count + sum(below.values()))
    return out


def _nf_path_b(series: np.ndarray, table: dict[str, Any], options: dict[str, Any], sets: list[dict[str, Any]], b_pw: Any, timings: dict[str, list[Any]]) -> dict[str, Any]:
    method = options["p8c_table_read"]
    horizons = table["h"]
    smallest = min(float(v) for v in np.asarray(table["nu"]).tolist() if not math.isinf(v))
    start = SH._clock()
    try:
        fit = m2_fit_b(series)
    except Exception as exc:  # recorded, never silent
        return _empty_path(f"path B point fit raised {type(exc).__name__}: {exc}")
    timings["m2_fit_seconds_b"].append([int(series.shape[0]), *SH._since(start)])
    nu = fit["nu"]
    out = {key: fit[key] for key in ("nu", "omega_over_var", "alpha", "beta", "omega", "var", "mu", "converged", "loglik", "optimizer_message", "start_won", "starts")}
    out.update(F1_closed=f1_b(nu), F1_table=table_read_b(nu, 1, table, method), F=f_values_b(nu, table, method), below_table=bool(nu < smallest), error=None, b_pw=b_pw, B=int(options["p8b_B"]) if sets else 0)
    count = 1 if nu < smallest else 0
    if not sets:
        out.update(interval=None, interval_b=None, interval_2b=None, interval_choice=None, b=None, refits_nonconverged=None, refits_failed=None, refits_below_table=None, nu_below_table_count=count)
        return out
    by_flag: dict[int, dict[str, list[float]]] = {0: {}}
    if any(s["flag"] == 1 for s in sets):
        by_flag[1] = {}
    labels = ["b"] + (["2b"] if 1 in by_flag else [])
    nonconverged = dict.fromkeys(labels, 0)
    failed = dict.fromkeys(labels, 0)
    below = dict.fromkeys(labels, 0)
    b_by_set: dict[int, float] = {}
    for rs in sets:
        label = "b" if rs["flag"] == 0 else "2b"
        b_by_set[rs["h"]] = rs["b"]
        refit_nus: list[float] = []
        start = SH._clock()
        for rep_idx in rs["idx"]:
            try:
                refit = m2_fit_b(series[rep_idx])
            except Exception:  # a refit that raises is counted and left out
                failed[label] += 1
                continue
            refit_nus.append(refit["nu"])
            if not refit["converged"]:
                nonconverged[label] += 1
            if refit["nu"] < smallest:
                below[label] += 1
        timings["m2_refit_sets_b"].append([int(series.shape[0]), int(rs["idx"].shape[0]), *SH._since(start)])
        for h in horizons if rs["h"] == 0 else [rs["h"]]:
            vals = [f1_b(v) if h == 1 else table_read_b(v, h, table, method) for v in refit_nus if math.isfinite(v)]
            by_flag[rs["flag"]][str(h)] = [_b_percentile(vals, SH.PERCENTILES[0]), _b_percentile(vals, SH.PERCENTILES[1])]
    interval = {}
    choice = {}
    for h in horizons:
        key = str(h)
        lo_b, hi_b = by_flag[0][key]
        if 1 not in by_flag:
            interval[key], choice[key] = [lo_b, hi_b], "b"
            continue
        lo_2, hi_2 = by_flag[1][key]
        wider_2b = math.isfinite(hi_2 - lo_2) and (not math.isfinite(hi_b - lo_b) or (hi_2 - lo_2) > (hi_b - lo_b))
        interval[key] = [lo_2, hi_2] if wider_2b else [lo_b, hi_b]
        choice[key] = "2b" if wider_2b else "b"
    out.update(interval=interval, interval_b=by_flag[0], interval_2b=by_flag.get(1), interval_choice=choice, b=SH._b_value(b_by_set, options), refits_nonconverged=nonconverged, refits_failed=failed, refits_below_table=below, nu_below_table_count=count + sum(below.values()))
    return out


def same_function(series: np.ndarray, pa: dict[str, Any] | None, pb: dict[str, Any] | None) -> dict[str, Any] | None:
    """R11: each path's function at the other's estimate beside the other's reported maximum, and which reported
    maximum is higher ('a' on a tie). Outside both paths' estimates; recorded, never adjusted."""
    if not pa or not pb or pa.get("error") or pb.get("error") or pa.get("loglik") is None or pb.get("loglik") is None:
        return None
    b_at_a = m2_loglik_b(series, pa["omega_over_var"], pa["alpha"], pa["beta"], pa["nu"])
    a_at_b = m2_loglik_a(series, pb["omega_over_var"], pb["alpha"], pb["beta"], pb["nu"])
    return {"a_reported_at_a": pa["loglik"], "b_function_at_a": b_at_a, "b_reported_at_b": pb["loglik"], "a_function_at_b": a_at_b, "loglik_b_minus_a": pb["loglik"] - pa["loglik"], "higher": "b" if pb["loglik"] > pa["loglik"] else "a"}


def _nf_unit(ds: dict[str, Any], code: int, fold: int | None, table: dict[str, Any], options: dict[str, Any], only: str, timings: dict[str, list[Any]]) -> dict[str, Any]:
    rows = SH.fit_rows_h1(ds, code, fold)
    y = ds["y1"][rows]
    nonzero = y != 0.0
    series = np.ascontiguousarray(y[nonzero])
    entry: dict[str, Any] = {"unit": options["p8a_fit_unit"], "n_used": int(series.shape[0]), "dropped_zero": int(np.sum(~nonzero)), "first_date": int(ds["date"][rows[0]]) if rows.size else None, "last_date": int(ds["date"][rows[-1]]) if rows.size else None, "dates_sha256": hashlib.sha256(np.ascontiguousarray(ds["date"][rows], dtype=np.int64).tobytes()).hexdigest(), "n_dates": int(rows.size)}
    if fold is not None:
        entry["fold"] = fold
    if series.shape[0] < SH.MIN_FIT_ROWS:
        reason = f"{series.shape[0]} returns after the zero drop (fewer than {SH.MIN_FIT_ROWS})"
        entry.update(path_a=_empty_path(reason), path_b=_empty_path(reason), resample_keys=None, same_function=None)
        return entry
    fold_key = SH.NO_FOLD_KEY if fold is None else fold
    if only == "q":
        b_pw = None
        sets: list[dict[str, Any]] = []
    else:
        b_pw = float(SH.pw_block_length(series)["b_sb"])
        sets = SH._resample_sets(int(series.shape[0]), b_pw, int(ds["index"]), code, fold_key, table["h"], options, timings)
    entry["resample_keys"] = [s["key"] for s in sets] if sets else None
    pa = _nf_path_a(series, table, options, sets, b_pw, timings)
    pb = _nf_path_b(series, table, options, sets, b_pw, timings)
    method = options["p8c_table_read"]
    if not pa.get("error") and not pb.get("error"):
        pa["F_at_other"] = f_values_a(pb["nu"], table, method)
        pb["F_at_other"] = f_values_b(pa["nu"], table, method)
    entry.update(path_a=pa, path_b=pb, same_function=same_function(series, pa, pb))
    return entry


def _nf_dataset(ds: dict[str, Any], table: dict[str, Any], options: dict[str, Any], only: str, timings: dict[str, list[Any]], done: dict[str, dict[str, Any]]) -> dict[str, Any]:
    entries: dict[str, Any] = {}
    mode = options["p8e_pooled_fits"]
    for code, sym in enumerate(ds["tickers"]):
        pooled = ds["role"] == "pooled"
        if pooled and mode == "reuse_source_datasets":
            src, src_sym = ds["pooled_sources"][code]
            entry = copy.deepcopy(done[src][src_sym])
            entry["copied_from"] = [src, src_sym]
            entry["pooled_fit"] = "reused_source (reuse_source_datasets)"
            entries[sym] = entry
            continue
        if pooled and mode == "reuse_where_rows_equal":
            src, src_sym = ds["pooled_sources"][code]
            src_entry = done[src][src_sym]
            if options["p8a_fit_unit"] == "dataset_ticker_eval_rows":
                rows = SH.fit_rows_h1(ds, code, None)
                digest = hashlib.sha256(np.ascontiguousarray(ds["date"][rows], dtype=np.int64).tobytes()).hexdigest()
                if digest == src_entry.get("dates_sha256") and int(rows.size) == src_entry.get("n_dates"):
                    entry = copy.deepcopy(src_entry)
                    entry.update(copied_from=[src, src_sym], pooled_fit="reused_source (eval dates equal)")
                    entries[sym] = entry
                    continue
                entry = _nf_unit(ds, code, None, table, options, only, timings)
                entry.update(folds=None, pooled_fit="own_rows (eval dates differ from the source's)", source=[src, src_sym], source_n_dates=src_entry.get("n_dates"), source_first_last_date=[src_entry.get("first_date"), src_entry.get("last_date")])
                entries[sym] = entry
                continue
            folds = []
            for k in range(SH.N_FOLDS):
                rows = SH.fit_rows_h1(ds, code, k)
                digest = hashlib.sha256(np.ascontiguousarray(ds["date"][rows], dtype=np.int64).tobytes()).hexdigest()
                sf = (src_entry.get("folds") or [None] * SH.N_FOLDS)[k]
                if sf is not None and digest == sf.get("dates_sha256") and int(rows.size) == sf.get("n_dates"):
                    f = copy.deepcopy(sf)
                    f.update(copied_from=[src, src_sym], pooled_fit="reused_source (eval dates equal)")
                else:
                    f = _nf_unit(ds, code, k, table, options, only, timings)
                    f["pooled_fit"] = "own_rows (eval dates differ from the source's)"
                folds.append(f)
            entries[sym] = {"unit": options["p8a_fit_unit"], "n_used": sum(f["n_used"] for f in folds), "dropped_zero": sum(f["dropped_zero"] for f in folds), "path_a": None, "path_b": None, "folds": folds, "source": [src, src_sym]}
            continue
        if options["p8a_fit_unit"] == "dataset_ticker_eval_rows":
            entry = _nf_unit(ds, code, None, table, options, only, timings)
            entry["folds"] = None
        else:
            folds = [_nf_unit(ds, code, k, table, options, only, timings) for k in range(SH.N_FOLDS)]
            entry = {"unit": options["p8a_fit_unit"], "n_used": sum(f["n_used"] for f in folds), "dropped_zero": sum(f["dropped_zero"] for f in folds), "path_a": None, "path_b": None, "folds": folds}
        if pooled:
            entry["pooled_fit"] = "own_rows (own_fits)"
        entries[sym] = entry
    return entries


def _nf_point(entries: dict[str, Any], sym: str, fold: int, h: int, path: str) -> float:
    entry = entries[sym]
    part = entry[path] if entry.get("folds") is None else entry["folds"][fold][path]
    if not part or not part.get("F") or part["F"].get(str(h)) is None:
        return float("nan")
    return float(part["F"][str(h)])


def _nf_point_at_higher(entries: dict[str, Any], sym: str, fold: int, h: int, path: str) -> float:
    """R11: the path's F_h at the estimate with the higher reported maximum (its F when its own maximum is the higher,
    else its formulas at the other path's estimate)."""
    entry = entries[sym]
    unit = entry if entry.get("folds") is None else entry["folds"][fold]
    part, sf = unit.get(path), unit.get("same_function")
    if not part or not sf or not part.get("F_at_other"):
        return float("nan")
    own = sf["higher"] == path[-1]
    value = (part["F"] if own else part["F_at_other"]).get(str(h))
    return float("nan") if value is None else float(value)


# --- V11's GARCH half: q's GARCH(1,1) baseline, both paths (R10, R11, R18) ---------------------------------------------


def _q_fits(ds: dict[str, Any], h: int, timings: dict[str, list[Any]]) -> dict[str, Any]:
    """Every (fold, ticker) GARCH(1,1) baseline fit at h by both paths, on the ticker's training rows at h (zero returns
    kept), with the same-function check of each pair."""
    tick, y1 = ds["ticker"], ds["y1"]
    n_t = len(ds["tickers"])
    fits: dict[str, list[list[Any]]] = {"a": [], "b": []}
    checks: list[list[Any]] = []
    for k in range(SH.N_FOLDS):
        tr, ev = ds["train"][(h, k)], ds["eval"][(h, k)]
        row_a: list[Any] = []
        row_b: list[Any] = []
        row_c: list[Any] = []
        for j in range(n_t):
            if not np.any(tick[ev] == j):
                row_a.append(None)
                row_b.append(None)
                row_c.append(None)
                continue
            y = np.ascontiguousarray(y1[tr[tick[tr] == j]])
            start = SH._clock()
            try:
                fa = m2_fit_a(y)
            except Exception as exc:  # recorded, never silent
                fa = {"error": f"{type(exc).__name__}: {exc}"}
            timings["garch_baseline_fit_seconds_a"].append([int(y.shape[0]), *SH._since(start)])
            start = SH._clock()
            try:
                fb = m2_fit_b(y)
            except Exception as exc:  # recorded, never silent
                fb = {"error": f"{type(exc).__name__}: {exc}"}
            timings["garch_baseline_fit_seconds_b"].append([int(y.shape[0]), *SH._since(start)])
            row_a.append(fa)
            row_b.append(fb)
            row_c.append(same_function(y, fa, fb))
        fits["a"].append(row_a)
        fits["b"].append(row_b)
        checks.append(row_c)
    return {"fits": fits, "same_function": checks}


def _params(fit: Any) -> tuple[float, float, float] | None:
    if not fit or fit.get("error"):
        return None
    return (float(fit["omega_over_var"]), float(fit["alpha"]), float(fit["beta"]))


def _param_sets(fq: dict[str, Any]) -> dict[str, Any]:
    """The three estimate sets every path evaluates: each path's own, the other path's, and per fit the higher reported
    maximum's (shared choice, recorded)."""
    own_a = [[_params(f) for f in row] for row in fq["fits"]["a"]]
    own_b = [[_params(f) for f in row] for row in fq["fits"]["b"]]
    higher = [[None if sf is None else sf["higher"] for sf in row] for row in fq["same_function"]]
    at_higher = [[None if hi is None else (a if hi == "a" else b) for a, b, hi in zip(ra, rb, rh)] for ra, rb, rh in zip(own_a, own_b, higher)]
    return {"own_a": own_a, "own_b": own_b, "higher": higher, "at_higher": at_higher}


def _q_losses_a(ds: dict[str, Any], h: int, options: dict[str, Any], params: list[list[Any]], nf_by_fold: list[np.ndarray], timings: dict[str, list[Any]]) -> dict[str, Any]:
    """Path A: the GARCH(1,1) baseline's mean QLIKE at one (dataset, h) for one estimate set, vectorized numpy, and the
    row-weighted NF mean over the same rows (nf_by_fold: per fold, NF_h per ticker code)."""
    y1, tick = ds["y1"], ds["ticker"]
    n_t = len(ds["tickers"])
    rv = _rv_a(y1, ds["last_row"], tick, h)
    qff = options["qlike_floor_fraction"]
    losses: list[np.ndarray] = []
    nf_rows: list[np.ndarray] = []
    kept_rows: list[list[int]] = []
    sum_by_fit: list[list[float]] = []
    dropped = 0
    for k in range(SH.N_FOLDS):
        tr, ev = ds["train"][(h, k)], ds["eval"][(h, k)]
        tr_code, ev_code = tick[tr], tick[ev]
        tm = np.array([float(np.mean(rv[tr[tr_code == j]])) if np.any(tr_code == j) else np.nan for j in range(n_t)])
        fc = np.full(ev.shape[0], np.nan)
        for j in range(n_t):
            mask = ev_code == j
            if not np.any(mask) or params[k][j] is None:
                continue
            rows_tr = tr[tr_code == j]
            first, last = int(rows_tr[0]), int(ev[mask].max())
            y_tr = y1[rows_tr]
            mu = float(np.mean(y_tr))
            var = float(np.var(y_tr - mu))
            ratio, alpha, beta = params[k][j]
            start = SH._clock()
            fc[mask] = garch_forecast_a(y1[first : last + 1], mu, var, ratio, alpha, beta, h, ev[mask] - first)
            timings["garch_forecast_seconds_a"].append([last + 1 - first, int(h), *SH._since(start)])
        proxy = rv[ev]
        keep = proxy != 0.0
        dropped += int(np.sum(~keep))
        kept_rows.append([int(v) for v in np.bincount(ev_code[keep], minlength=n_t)])
        floored = np.maximum(fc, qff * tm[ev_code])[keep]
        ratio_rows = proxy[keep] / floored
        losses.append(ratio_rows - np.log(ratio_rows) - 1.0)
        # per-fit loss sums (output only; lane L5VC6B round 6, L5R7C-6): the driver's fit-by-fit L_garch
        sum_by_fit.append([float(np.sum(losses[-1][ev_code[keep] == j])) for j in range(n_t)])
        nf_code = nf_by_fold[k]
        nf_rows.append(nf_code[ev_code[keep]] if options["p8d_pool_nf"] == "row_own_ticker" else np.full(int(np.sum(keep)), float(np.mean(nf_code))))
    all_losses = np.concatenate(losses)
    return {"L_garch": float(np.mean(all_losses)) if all_losses.size else float("nan"), "NF_mean": float(np.mean(np.concatenate(nf_rows))) if all_losses.size else float("nan"), "n_rows": int(all_losses.shape[0]), "dropped_rv0": dropped, "nf_kept_rows": kept_rows, "loss_sum_by_fit": sum_by_fit}


def _q_losses_b(ds: dict[str, Any], h: int, options: dict[str, Any], params: list[list[Any]], nf_by_fold: list[list[float]], timings: dict[str, list[Any]]) -> dict[str, Any]:
    """Path B: as _q_losses_a, written apart: per-row Python loops, RV_h by math.fsum, means by math.fsum."""
    y1_list = [float(v) for v in ds["y1"].tolist()]
    codes = [int(v) for v in ds["ticker"].tolist()]
    last_rows = [int(v) for v in ds["last_row"].tolist()]
    n_t = len(ds["tickers"])
    qff = float(options["qlike_floor_fraction"])
    terms: list[float] = []
    nf_terms: list[float] = []
    kept_rows: list[list[int]] = []
    terms_by_fit: list[list[list[float]]] = []  # per-fit loss terms (output only; lane L5VC6B round 6, L5R7C-6)
    dropped = 0

    def rv_of(row: int) -> float:
        if row + h - 1 > last_rows[codes[row]]:
            raise ValueError("RV_h past the ticker's last row")
        return math.fsum(v * v for v in y1_list[row : row + h])

    for k in range(SH.N_FOLDS):
        train_by: list[list[int]] = [[] for _ in range(n_t)]
        eval_by: list[list[int]] = [[] for _ in range(n_t)]
        for row in ds["train"][(h, k)].tolist():
            train_by[codes[row]].append(int(row))
        for row in ds["eval"][(h, k)].tolist():
            eval_by[codes[row]].append(int(row))
        nf_code = nf_by_fold[k]
        nf_dataset = math.fsum(nf_code) / n_t
        kept_rows.append([0] * n_t)
        terms_by_fit.append([[] for _ in range(n_t)])
        for j in range(n_t):
            if not eval_by[j]:
                continue
            rows_tr = train_by[j]
            train_mean = math.fsum(rv_of(t) for t in rows_tr) / len(rows_tr)
            floor_j = qff * train_mean
            fc_by_row: dict[int, float] = {}
            if params[k][j] is not None:
                y_tr = [y1_list[t] for t in rows_tr]
                mu = math.fsum(y_tr) / len(y_tr)
                dev = [v - mu for v in y_tr]
                center = math.fsum(dev) / len(dev)
                var = math.fsum((v - center) ** 2 for v in dev) / len(dev)
                first, last = rows_tr[0], max(eval_by[j])
                ratio, alpha, beta = params[k][j]
                start = SH._clock()
                sums = garch_forecast_b(y1_list[first : last + 1], mu, var, ratio, alpha, beta, h, [t - first for t in eval_by[j]])
                timings["garch_forecast_seconds_b"].append([last + 1 - first, int(h), *SH._since(start)])
                fc_by_row = dict(zip(eval_by[j], sums))
            for t in eval_by[j]:
                proxy = rv_of(t)
                if proxy == 0.0:
                    dropped += 1
                    continue
                kept_rows[k][j] += 1
                raw = fc_by_row.get(t, float("nan"))
                fc = raw if (math.isnan(raw) or raw >= floor_j) else floor_j
                ratio_t = proxy / fc
                terms.append(ratio_t - math.log(ratio_t) - 1.0 if math.isfinite(ratio_t) and ratio_t > 0.0 else float("nan"))
                terms_by_fit[k][j].append(terms[-1])
                nf_terms.append(nf_code[j] if options["p8d_pool_nf"] == "row_own_ticker" else nf_dataset)
    n_rows = len(terms)
    return {"L_garch": math.fsum(terms) / n_rows if n_rows else float("nan"), "NF_mean": math.fsum(nf_terms) / n_rows if n_rows else float("nan"), "n_rows": n_rows, "dropped_rv0": dropped, "nf_kept_rows": kept_rows, "loss_sum_by_fit": [[math.fsum(t) for t in row] for row in terms_by_fit]}


def _fit_record(fits: list[list[Any]], key: str) -> list[list[Any]]:
    return [[None if (f is None or f.get("error")) else f.get(key) for f in row] for row in fits]


def _q_dataset_h(ds: dict[str, Any], h: int, options: dict[str, Any], nf_entries: dict[str, Any], timings: dict[str, list[Any]]) -> dict[str, Any]:
    fq = _q_fits(ds, h, timings)
    sets = _param_sets(fq)
    tickers = ds["tickers"]
    # tickers, nf_pool and each path's nf_kept_rows / nf_by_fold / nf_at_higher_by_fold (lane L5VC6B, L5Q15C-1): what the
    # driver needs to form q's NF_h ticker by ticker as V10 decided it (v1.5 PR-2.1; VALUES_SPEC V10, G2; L5-1.11)
    out: dict[str, Any] = {"rows": SH.kept_rows_digest(ds, h), "same_function": fq["same_function"], "higher": sets["higher"], "tickers": list(tickers), "nf_pool": options["p8d_pool_nf"]}
    for path, own, other, losses in (("path_a", sets["own_a"], sets["own_b"], _q_losses_a), ("path_b", sets["own_b"], sets["own_a"], _q_losses_b)):
        nf_own = [[_nf_point(nf_entries, sym, k, h, path) for sym in tickers] for k in range(SH.N_FOLDS)]
        nf_hi = [[_nf_point_at_higher(nf_entries, sym, k, h, path) for sym in tickers] for k in range(SH.N_FOLDS)]
        if path == "path_a":
            nf_own = [np.asarray(v, dtype=np.float64) for v in nf_own]
            nf_hi = [np.asarray(v, dtype=np.float64) for v in nf_hi]
        r_own = losses(ds, h, options, own, nf_own, timings)
        r_other = losses(ds, h, options, other, nf_own, timings)
        r_hi = losses(ds, h, options, sets["at_higher"], nf_hi, timings)
        fits = fq["fits"]["a" if path == "path_a" else "b"]
        out[path] = {
            "L_garch": r_own["L_garch"],
            "NF_mean": r_own["NF_mean"],
            "L_garch_at_other": r_other["L_garch"],
            "L_garch_at_higher": r_hi["L_garch"],
            # per (fold, ticker code) loss sums at the path's own and at the per-fit higher estimates (output fields only;
            # lane L5VC6B round 6 for lane L5R7C's L5R7C-6): the driver resolves q's L_garch fit by fit (draft L5-1.11)
            "L_garch_sum_by_fit": r_own["loss_sum_by_fit"],
            "L_garch_at_higher_sum_by_fit": r_hi["loss_sum_by_fit"],
            "NF_mean_at_higher": r_hi["NF_mean"],
            "n_rows": r_own["n_rows"],
            "dropped_rv0": r_own["dropped_rv0"],
            "nf_kept_rows": r_own["nf_kept_rows"],
            "nf_by_fold": [[float(v) for v in row] for row in nf_own],
            "nf_at_higher_by_fold": [[float(v) for v in row] for row in nf_hi],
            "garch_params": [[None if p is None else [p[0], p[1], p[2], f.get("nu")] for p, f in zip(prow, frow)] for prow, frow in zip(own, fits)],
            "garch_loglik": _fit_record(fits, "loglik"),
            "garch_converged": _fit_record(fits, "converged"),
            "garch_errors": _fit_record(fits, "error"),
        }
    return out


# --- orchestration ------------------------------------------------------------------------------------------------------


def _env_record() -> dict[str, Any]:
    mod = l2()
    forbidden = sorted(m for m in sys.modules if m.split(".")[0] in FORBIDDEN_MODULES)
    return {
        "role": "garch (JuniperCascor1; ruling L5V-Q10)",
        "python": sys.version,
        "executable": sys.executable,
        "numpy": np.__version__,
        "scipy": metadata.version("scipy"),
        "mpmath": mpmath.__version__,
        "numba": metadata.version("numba"),
        "numba_kernel_compiled": mod._GARCH_NUMBA not in (None, False),
        "l2_stats": {"path": _L2.get("path"), "sha256": _L2.get("sha256")},
        "forbidden_modules_loaded": forbidden,
        "thread_env": {key: os.environ.get(key) for key in SH.THREAD_ENV},
        "flags": {"dont_write_bytecode": bool(sys.flags.dont_write_bytecode), "no_user_site": bool(sys.flags.no_user_site), "isolated": bool(sys.flags.isolated), "ignore_environment": bool(sys.flags.ignore_environment)},
    }


def _settings_record() -> dict[str, Any]:
    return {"path_b_starts_ratio_alpha_beta_nu": [list(s) for s in B_STARTS], "path_b_bounds": [list(b) for b in B_BOUNDS], "persistence_max": PERSIST_MAX, "path_b_persistence_margin": B_PERSIST_MARGIN, "path_b_slsqp_options": dict(B_SLSQP_OPTIONS), "mpmath_dps": MP_DPS, "percentiles": list(SH.PERCENTILES), "min_fit_rows": SH.MIN_FIT_ROWS, "min_train_rows": SH.MIN_TRAIN_ROWS, "scale": "none: raw returns, as floor_m2 fits them"}


def _log(message: str) -> None:
    print(f"[l5v_fit_garch {SH._utc_now()}] {message}", file=sys.stderr, flush=True)


def run(inputs_path: str | Path, inputs_sha256: str, out_path: str | Path, only: str = "both", max_datasets: int | None = None) -> dict[str, Any]:
    """Read and check the inputs (Refusal on any problem), compute V10 and V11's GARCH half by both paths, write the
    outputs JSON atomically, and return it."""
    if only not in ("nf", "q", "both"):
        raise Refusal(f"--only {only!r} is not nf, q or both")
    if max_datasets is not None and (not SH._is_int(max_datasets) or max_datasets < 1):
        raise Refusal(f"--max-datasets {max_datasets!r} is not a positive integer")
    utc_start = SH._utc_now()
    l2()
    loaded = SH._load_inputs(inputs_path, inputs_sha256)
    options, table = loaded["options"], loaded["table"]
    datasets = loaded["datasets"] if max_datasets is None else loaded["datasets"][:max_datasets]
    kept = {ds["name"] for ds in datasets}
    if options["p8e_pooled_fits"] != "own_fits":
        for ds in datasets:
            if ds["role"] == "pooled":
                outside = sorted({src for src, _ in ds["pooled_sources"]} - kept)
                if outside:
                    raise Refusal(f"pooled dataset {ds['name']} reuses {outside}, outside --max-datasets {max_datasets}")
    timings: dict[str, list[Any]] = {key: [] for key in TIMING_KEYS}
    nf_done: dict[str, dict[str, Any]] = {}
    for ds in [d for d in datasets if d["role"] == "study"] + [d for d in datasets if d["role"] == "pooled"]:
        nf_done[ds["name"]] = _nf_dataset(ds, table, options, only, timings, nf_done)
        _log(f"V10 {ds['name']}: {len(ds['tickers'])} ticker(s) done")
    q_out: dict[str, Any] = {}
    if only != "nf":
        for ds in datasets:
            q_out[ds["name"]] = {str(h): _q_dataset_h(ds, h, options, nf_done[ds["name"]], timings) for h in ds["horizons"]}
            _log(f"V11 GARCH {ds['name']}: horizons {ds['horizons']} done")
    output = {
        "schema": SCHEMA_OUT,
        "role": "garch",
        "inputs": SH.inputs_record(loaded),
        "env": _env_record(),
        "settings": _settings_record(),
        "choices": list(CHOICES),
        "only": only,
        "max_datasets": max_datasets,
        "options": options,
        "floor_source": table["source"],
        "floor_h": table["h"],
        "table_smallest_nu": _table_smallest_nu(table),
        "utc_start": utc_start,
        "utc_end": SH._utc_now(),
        "timings_format": TIMINGS_FORMAT,
        "timings": timings,
        "nf_h": {ds["name"]: nf_done[ds["name"]] for ds in datasets},
        "q": q_out,
    }
    SH._write_json_atomic(Path(out_path), output)
    return output


def simulate_garch_t(n: int, ratio: float, alpha: float, beta: float, nu: float, sd: float, seed: int, burn: int = 500) -> np.ndarray:
    """Synthetic GARCH(1,1) returns with unit-variance Student t innovations (unconditional sd ``sd``) for the probe and
    the tests: never a study input."""
    rng = np.random.default_rng(seed)
    z = rng.standard_t(nu, n + burn) * math.sqrt((nu - 2.0) / nu)
    var_u = sd * sd
    omega = var_u * (1.0 - alpha - beta) if ratio is None else ratio * var_u
    s2 = var_u
    out = np.empty(n + burn)
    for t in range(n + burn):
        out[t] = math.sqrt(s2) * z[t]
        s2 = omega + alpha * out[t] * out[t] + beta * s2
    return out[burn:]


def probe(out_path: str | Path, n: int, reps: int, seed: int) -> dict[str, Any]:
    """Draft L5-0.7 (2a)'s timing probe (rulings L5V-Q1, L5V-Q10): both paths' M2 fits from the three fixed starts on
    ``reps`` synthetic GARCH(1,1)-t series of length ``n`` (line L2's design: alpha 0.08, beta 0.90, nu 5, sd 0.018), in
    this process, seconds only; no value computed, no threshold. The projection is written by the driver's estimate."""
    utc_start = SH._utc_now()
    l2()
    rows = []
    for rep in range(reps):
        y = simulate_garch_t(n, None, 0.08, 0.90, 5.0, 0.018, seed + rep)
        start = SH._clock()
        fa = m2_fit_a(y)
        wall_a, cpu_a = SH._since(start)
        start = SH._clock()
        fb = m2_fit_b(y)
        wall_b, cpu_b = SH._since(start)
        rows.append({"rep": rep, "seed": seed + rep, "cpu_a": cpu_a, "wall_a": wall_a, "cpu_b": cpu_b, "wall_b": wall_b, "converged_a": fa["converged"], "converged_b": fb["converged"]})
    steady = rows[1:] if len(rows) > 1 else rows
    out = {
        "schema": SCHEMA_PROBE,
        "what": "timing probe of draft L5-0.7 (2a): seconds per M2 fit by each path on synthetic GARCH(1,1)-t returns; no value computed; no threshold (ruling L5V-Q10)",
        "env": _env_record(),
        "settings": _settings_record(),
        "n": n,
        "reps": reps,
        "seed": seed,
        "design": {"alpha": 0.08, "beta": 0.90, "nu": 5.0, "sd": 0.018, "source": "line L2's GARCH design (util/ad-hoc/2026-12-04_lmu_reeval_l2_size_sims.py GARCH)"},
        "per_fit": rows,
        "mean_cpu_s": {"a": math.fsum(r["cpu_a"] for r in steady) / len(steady), "b": math.fsum(r["cpu_b"] for r in steady) / len(steady), "first_fit_a_includes_numba_compile": rows[0]["cpu_a"] if rows else None},
        "utc_start": utc_start,
        "utc_end": SH._utc_now(),
    }
    SH._write_json_atomic(Path(out_path), out)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Line L5's GARCH(1,1) values (V10, V11's GARCH half) by two paths in JuniperCascor1, and the timing probe.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    pf = sub.add_parser("fit")
    pf.add_argument("--inputs", required=True, help="the fit-inputs NPZ (schema l5v-fit-inputs-2)")
    pf.add_argument("--inputs-sha256", required=True, help="the inputs file's sha256 (hex); a mismatch is refused")
    pf.add_argument("--out", required=True, help="the outputs JSON (written atomically)")
    pf.add_argument("--only", choices=("nf", "q", "both"), default="both")
    pf.add_argument("--max-datasets", type=int, default=None)
    pp = sub.add_parser("probe")
    pp.add_argument("--out", required=True)
    pp.add_argument("--n", type=int, required=True)
    pp.add_argument("--reps", type=int, required=True)
    pp.add_argument("--seed", type=int, required=True)
    args = parser.parse_args(argv)
    try:
        if args.cmd == "fit":
            run(args.inputs, args.inputs_sha256, args.out, only=args.only, max_datasets=args.max_datasets)
        else:
            probe(args.out, args.n, args.reps, args.seed)
    except Refusal as exc:
        print(f"l5v_fit_garch: REFUSED: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
