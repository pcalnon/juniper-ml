#!/usr/bin/env python3
"""
Line L2 part A (the D4 rulings): size simulations, on synthetic data only, for every test the rulings choose, at the
study's sample sizes and over the pre-registered horizon grid, with the overlap an h-session target induces.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-04
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L2 part A: pre-registration PR-1.2a, PR-1.2e,
        PR-1.3, PR-3.1, PR-3.8; plan Parts 4.4, 7 and 10)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-04_lmu_reeval_l2_stats.py (the statistics); tmp/reeval/l2/DECISION_RULES.md and its copy
         reports/2026-12-03_lmu-skill-reevaluation/l2/d4_decision_rules.md (the rules the results are read by, written
         before any run); notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md (D4)

No study data is read. Every run records the pinned environment (``activate()``, which also pins BLAS to one thread
before numpy loads), the pre-registration's sha256 (refusing on a mismatch), the seeds, and the sha256 of every output.
At most 4 worker processes; each calls ``activate()`` when it imports this module.

Subcommands
-----------
``fixedb``     simulate the Bartlett fixed-b critical values (one-sided 95% and 97.725%) at T 1,280 and compare them
               with Kiefer and Vogelsang's Table I and the cubic Coroneo and Iacone quote.
``calibrate``  the per-fold expectation of the loss differential under the null (the centering of the primary null).
``returns``    U2's test routes, the Clark-West test, U1's block test and E7's Cochran Q on the return designs.
``revise``     the result review's revision of runs A and B (2026-12-05): re-make each chunk's paths from its own
               seed, recompute every field ``returns`` now writes except the two stored bootstraps (on the centered
               and Clark-West series), check every recomputed field the line stored against the stored raw records,
               and write the merged records (what ``returns`` writes today) beside the line's raw files.
``vol``        U3's non-inferiority test with the proxy's noise floor, and the floor estimators' accuracy.
``mcs``        the model confidence set's size (all models of equal expected loss).
``summarize``  pool the two runs, apply the decision rules and write the summary tables.
``u1``         the line's post hoc U1 probe (light readout, its first block geometry, seeds of its own), kept unchanged
               so that its stored outputs stay reproducible; ``revise`` supersedes it.

The result review of 2026-12-05 changed (its decisions E3, E4, E6 and E7; the note's Validation record): R1's and
U1's blocks stay inside each fold (``nob_positions``, ``u1_block_test``); U1 runs at c = 5 bp and carries its
demeaning variants, a constant-drift check and a reversal-position check; PR-3.1's bootstrap also runs on the
forecast-level series (from a seed stream of its own, so the stored bootstraps stay reproducible); Bartlett weights
at b near 0.5 and 1 with fixed-b critical values are reported beside (post hoc); the fixed-b table reaches b = 1;
the decision rules' L = 2h candidate enters the route selection; the model confidence set is read at its own level.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import sys
import time
from pathlib import Path
from types import ModuleType
from typing import Any

HERE = Path(__file__).resolve().parent
_THREAD_VARS = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")
for _var in _THREAD_VARS:
    os.environ[_var] = "1"


def _load(name: str, filename: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {filename}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


C = _load("lmu_reeval_l2_common", "2026-12-04_lmu_reeval_l2_common.py")
_PINNED = _load("lmu_reeval_pinned_env", "2026-12-03_lmu_reeval_pinned_env.py")
ACTIVATION = _PINNED.activate(prereg_path=str(C.PREREG_PATH), prereg_sha256=C.PREREG_SHA256, blas_threads="1")

import numpy as np  # noqa: E402  (after activate(), which pins BLAS threads before numpy loads)
from scipy import stats  # noqa: E402

S = _load("lmu_reeval_l2_stats", "2026-12-04_lmu_reeval_l2_stats.py")

SIM_OUT = C.OUT / "sims"
SIM_TMP = C.L2_TMP / "sim"
HORIZONS = (1, 2, 3, 5, 10, 21, 42, 63)
KAPPA = 2.4865  # z_0.95 + z_0.80: an oracle one-sided 5% z test has power 0.80 at this shift
GARCH = {"alpha": 0.08, "beta": 0.90, "nu": 5.0, "daily_sd": 0.018, "burn": 500}
SV = {"phi": 0.98, "sigma_eta": 0.15, "nu": 5.0, "daily_sd": 0.018, "burn": 500}
DECAYS = (0.5, 0.8, 0.95, 0.99)
DESIGNS: dict[str, dict[str, Any]] = {
    "t1_lb64": {"tickers": 1, "rho": 0.0, "pool": 1522, "lookback": 64},
    "t1_lb32": {"tickers": 1, "rho": 0.0, "pool": 1554, "lookback": 32},
    "t5_lb64": {"tickers": 5, "rho": 0.5, "pool": 1522, "lookback": 64},
    "t20_lb64": {"tickers": 20, "rho": 0.44, "pool": 1522, "lookback": 64},
}
READOUTS = {"light": 0.05, "heavy": 20.0}  # ridge penalty per training row, on standardized features
BOOT_B = 2000
# c = 5 bp per round trip: the Overtoad's value of 2026-12-04T07:21:04Z, which replaced the 10 bp ratified at 01:35:00Z
# after the source check; the line's runs A and B first ran at 0.0010 (the note's Part D4.3 says what moved).
COST_ROUND_TRIP = 0.0005
DELTA3 = 0.02
S_BASE = 0.30  # the baseline forecast's log-error sd in U3's boundary design
LOG_ERR_PHI = 0.9
RUN_SEEDS = {"A": 20261204, "B": 9070401, "C": 31415926}
EXP_CODES = {"calibrate": 1, "returns": 2, "vol": 3, "mcs": 4, "fixedb": 5, "voltruth": 6, "u1probe": 7, "nboot": 8}
# Post hoc (DR-8, the result review): Bartlett weights at b = (L + 1)/T near 0.5 and 1 (L = round(b T) - 1), which
# PR-1.2e admits (lags of at least 2h, fixed-b critical values) though the decision rules did not name them.
LARGE_B = {"L_b05": 0.5, "L_b1": 1.0}
# Kiefer and Vogelsang's (2005) Table I, 95% column, the rows around b 0.5 and 1 (kv2005: kv-c8, kv-c9; b = 1 analytical).
KV_TABLE_I_95 = {0.48: 2.739, 0.5: 2.781, 0.52: 2.828, 0.98: 3.764, 1.0: 3.764}
# U1's constant-drift check (post hoc, the result review's decision E4): a daily drift added to the block returns with
# the positions held as made (about 10% a year, lane R's value).
DRIFT_DAILY = 0.0004
U1_VARIANTS = ("eval", "none", "forward", "forward_last_out")
# The merged raw records of runs A and B after the review (``revise``, or ``returns`` as it stands) go beside the
# line's raw files under this tag; the line's own raw files stay untouched.
RAW_REVISION = "rev1"
_T95: dict[int, float] = {}


def _t95(df: int) -> float:
    """Student t's 0.95 quantile on ``df`` degrees of freedom (cached: scipy's ppf is slow, its value deterministic)."""
    if df not in _T95:
        _T95[df] = float(stats.t.ppf(0.95, df))
    return _T95[df]


def _kv_cv(b: float) -> float:
    """Kiefer and Vogelsang's Table I 95% critical value at ``b`` (linear interpolation between its rows near b)."""
    grid = sorted(KV_TABLE_I_95)
    return float(np.interp(b, grid, [KV_TABLE_I_95[g] for g in grid]))


def _seed(run: str, experiment: str, *parts: int) -> np.random.SeedSequence:
    return np.random.SeedSequence([RUN_SEEDS[run] if run in RUN_SEEDS else int(run), EXP_CODES[experiment], *parts])


def _std_t(rng: np.random.Generator, nu: float, size: tuple[int, ...]) -> np.ndarray:
    return rng.standard_t(nu, size=size) * math.sqrt((nu - 2.0) / nu)


def simulate_garch(rng: np.random.Generator, reps: int, n_tick: int, n_days: int, rho: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """GARCH(1,1) returns with unit-variance Student-t innovations, pairwise innovation correlation rho through a
    common factor. Returns r (reps, tickers, days), the conditional variance of each day's return (same shape, plus
    one day: s2[..., k] is the variance of r[..., k]) and the EWMA features (reps, tickers, days, 8)."""
    p = GARCH
    tot = n_days + p["burn"]
    var_u = p["daily_sd"] ** 2
    omega = var_u * (1.0 - p["alpha"] - p["beta"])
    v = _std_t(rng, p["nu"], (reps, n_tick, tot))
    if rho > 0:
        w = _std_t(rng, p["nu"], (reps, 1, tot))
        z = math.sqrt(rho) * w + math.sqrt(1.0 - rho) * v
    else:
        z = v
    r = np.empty((reps, n_tick, tot))
    s2 = np.empty((reps, n_tick, tot + 1))
    s2[..., 0] = var_u
    feats = np.empty((reps, n_tick, tot, 2 * len(DECAYS)))
    ew = np.zeros((reps, n_tick, 2 * len(DECAYS)))
    ew[..., len(DECAYS) :] = p["daily_sd"] * math.sqrt(2.0 / math.pi)
    lam = np.array(DECAYS * 2)
    for t in range(tot):
        r[..., t] = np.sqrt(s2[..., t]) * z[..., t]
        s2[..., t + 1] = omega + p["alpha"] * r[..., t] ** 2 + p["beta"] * s2[..., t]
        cur = np.concatenate([np.repeat(r[..., t, None], len(DECAYS), axis=-1), np.repeat(np.abs(r[..., t, None]), len(DECAYS), axis=-1)], axis=-1)
        ew = lam * ew + (1.0 - lam) * cur
        feats[..., t, :] = ew
    b = p["burn"]
    return r[..., b:], s2[..., b:], feats[..., b:, :]


def fold_geometry(pool: int, lookback: int, h: int) -> list[dict[str, int]]:
    """walk_forward_folds' expanding geometry (juniper-model-core crossval/splits.py): fold size pool // 6, fold i
    evaluates block i + 1 and trains on rows before it minus the embargo max(look-back, h) (PR-1.2e); eval rows whose
    h-session target would run past the pool are dropped (PR-1.2b)."""
    fs = pool // 6
    emb = max(lookback, h)
    last_ok = pool - h
    out = []
    for i in range(5):
        ev0 = (i + 1) * fs
        ev1 = min((i + 2) * fs, last_ok + 1)
        out.append({"fold": i, "train_end": ev0 - emb, "eval_start": ev0, "eval_stop": ev1})
    return out


def targets(r: np.ndarray, lookback: int, pool: int, h: int) -> np.ndarray:
    """y_h for pool rows 0..pool-1: row i's window ends at day lookback + i; y_h = r[t+1] + ... + r[t+h]."""
    csum = np.concatenate([np.zeros(r.shape[:-1] + (1,)), np.cumsum(r, axis=-1)], axis=-1)
    t_end = lookback + np.arange(pool)
    return csum[..., t_end + h + 1] - csum[..., t_end + 1]


def readout_forecasts(feats_rows: np.ndarray, y: np.ndarray, folds: list[dict[str, int]], ridge_per_row: float) -> tuple[list[np.ndarray], list[float]]:
    """Per fold: the train mean m and a ridge readout on train-standardized features fitted to y - m on the pooled
    training rows; returns each fold's eval forecasts (tickers, eval rows) and m."""
    preds = []
    means = []
    n_feat = feats_rows.shape[-1]
    for fold in folds:
        tr = slice(0, fold["train_end"])
        ev = slice(fold["eval_start"], fold["eval_stop"])
        x_tr = feats_rows[:, tr, :].reshape(-1, n_feat)
        y_tr = y[:, tr].reshape(-1)
        m = float(y_tr.mean())
        mu = x_tr.mean(axis=0)
        sd = x_tr.std(axis=0) + 1e-12
        z = (x_tr - mu) / sd
        gram = z.T @ z + ridge_per_row * y_tr.size * np.eye(n_feat)
        beta = np.linalg.solve(gram, z.T @ (y_tr - m))
        z_ev = (feats_rows[:, ev, :] - mu) / sd
        preds.append(m + z_ev @ beta)
        means.append(m)
    return preds, means


def series_for(y: np.ndarray, folds: list[dict[str, int]], preds: list[np.ndarray], means: list[float]) -> dict[str, np.ndarray]:
    """The per-date (summed over tickers) loss differential d = (y - m)^2 - (y - p)^2, the Clark-West adjusted
    differential 2 (p - m)(y - m), the noise-only part 2 (p - m)(y - E y) with E y = 0, each fold's id per date, and
    the forecasts' deviations for U1."""
    d_parts, f_parts, n_parts, fold_ids = [], [], [], []
    for fold, p, m in zip(folds, preds, means):
        ye = y[:, fold["eval_start"] : fold["eval_stop"]]
        dev = p - m
        d_parts.append(((ye - m) ** 2 - (ye - p) ** 2).sum(axis=0))
        f_parts.append((2.0 * dev * (ye - m)).sum(axis=0))
        n_parts.append((2.0 * dev * ye).sum(axis=0))
        fold_ids.append(np.full(ye.shape[1], fold["fold"]))
    return {"d": np.concatenate(d_parts), "f": np.concatenate(f_parts), "n": np.concatenate(n_parts), "fold": np.concatenate(fold_ids)}


def block_starts(fold: dict[str, int], h: int, in_fold: bool = True) -> np.ndarray:
    """One eval row in h of a fold, the blocks starting at its first eval row (PR-1.2e). ``in_fold`` keeps only the
    blocks whose h rows stay inside the fold's eval rows (a fold's last block is dropped when its h-session target
    would cross the fold's last eval row: the result review's decision E3), floor(n_k / h) of them; ``in_fold=False``
    is the line's first geometry, every h-th row, whose last block in each of folds 0 to 3 shares h - (n_k mod h)
    sessions with the next fold's first block at every h of 2 or more."""
    starts = np.arange(fold["eval_start"], fold["eval_stop"], h)
    return starts[starts + h <= fold["eval_stop"]] if in_fold else starts


def nob_positions(folds: list[dict[str, int]], h: int) -> np.ndarray:
    """Positions (in the concatenated eval series) of PR-1.2e's non-overlapping samples: ``block_starts`` per fold
    (in-fold blocks), each fold's rows counted from its own first eval row."""
    pos: list[int] = []
    offset = 0
    for fold in folds:
        pos.extend(int(s) - fold["eval_start"] + offset for s in block_starts(fold, h))
        offset += fold["eval_stop"] - fold["eval_start"]
    return np.asarray(pos)


def lag_set(t_len: int, h: int) -> dict[str, int]:
    lags = {"harness": S.harness_rule_lag(t_len), "lag15": 15, "lag_h": h, "L_2h": 2 * h, "L_A": max(2 * h, S.llsw_lag(t_len)), "L_B": max(4 * h, S.llsw_lag(t_len))}
    for name, b in LARGE_B.items():
        lags[name] = min(max(int(round(b * t_len)) - 1, 2 * h), t_len - 1)
    return lags


def analytic(series: np.ndarray, t_len: int, h: int, fb_table: dict[str, Any], nob_pos: np.ndarray) -> dict[str, Any]:
    """Every analytic route on one series: t statistics, their standard errors and critical values."""
    lags = lag_set(t_len, h)
    ac = S.acov(series, max(max(lags.values()), h) + 1)
    mean = float(series.mean())
    out: dict[str, Any] = {"mean": mean}
    for name, lag in lags.items():
        lrv = float(S.bartlett_lrv(ac, lag))
        out[f"se_{name}"] = math.sqrt(lrv / t_len) if lrv > 0 else float("nan")
        out[f"b_{name}"] = (lag + 1.0) / t_len
        if name in ("L_2h", "L_A", "L_B") or name in LARGE_B:
            out[f"cv_{name}"] = S.fixedb_cv((lag + 1.0) / t_len, fb_table, 0.95)
            out[f"cv2_{name}"] = S.fixedb_cv((lag + 1.0) / t_len, fb_table, 0.97725)
    rect = float(S.rect_lrv(ac, h - 1))
    out["hln_negative"] = bool(rect <= 0)
    out["hln_t"] = (mean / math.sqrt(rect / t_len)) * S.hln_factor(t_len, h) if rect > 0 else float("nan")
    out["hln_cv"] = _t95(t_len - 1)
    vals = series[nob_pos]
    sd = float(vals.std(ddof=1))
    out["nob_mean"] = float(vals.mean())
    out["nob_se"] = sd / math.sqrt(vals.size) if sd > 0 else float("nan")
    out["nob_B"] = int(vals.size)
    out["nob_cv"] = _t95(vals.size - 1)
    out["nob_cv2"] = float(stats.t.ppf(0.97725, vals.size - 1))
    return out


def bootstrap_route(series: np.ndarray, h: int, rng: np.random.Generator, upper: bool = False) -> dict[str, Any]:
    """PR-3.1's bootstrap on a per-date series: b = max(2h, 15, b_PW), B = 2,000, the one-sided 5% percentile bound at
    b and at 2b; ``upper`` gives the 95% upper bound (U3's non-inferiority), else the 5% lower bound."""
    b_pw = S.pw_block_length(series)["b_sb"]
    b = max(2.0 * h, 15.0, b_pw)
    q = 0.95 if upper else 0.05
    bounds = []
    for mb in (b, 2.0 * b):
        means = S.stationary_bootstrap_means_fast(series, mb, BOOT_B, int(rng.integers(1, 2**31 - 1)))[:, 0]
        bounds.append(float(np.quantile(means, q)))
    return {"b_pw": float(b_pw), "b": float(b), "bound_b": bounds[0], "bound_2b": bounds[1]}


def _hc1_and_nw(x: np.ndarray, y: np.ndarray, lag: int) -> tuple[float, float, float]:
    xc = x - x.mean()
    sxx = float(xc @ xc)
    beta = float(xc @ (y - y.mean())) / sxx
    resid = (y - y.mean()) - beta * xc
    u = xc * resid
    n = x.size
    v_hc1 = float(u @ u) / sxx**2 * n / (n - 2.0)
    ac = S.acov(u, lag)
    v_nw = float(S.bartlett_lrv(ac, lag)) * n / sxx**2
    return beta, v_hc1, v_nw


def _cochran(betas: np.ndarray, var: np.ndarray) -> float:
    w = 1.0 / var
    pooled = float(np.sum(w * betas) / np.sum(w))
    return float(np.sum(w * (betas - pooled) ** 2))


def trailing_returns(r: np.ndarray, lookback: int, rows: np.ndarray, h: int) -> np.ndarray:
    """The h-session return ending at each listed pool row's window end (r[t - h + 1] + ... + r[t], t = lookback + row),
    the input of the reversal-leaning no-skill position U1's check uses; NaN where the path starts later than that."""
    csum = np.concatenate([np.zeros(r.shape[:-1] + (1,)), np.cumsum(r, axis=-1)], axis=-1)
    t_end = lookback + rows
    first = t_end + 1 - h
    out = csum[..., t_end + 1] - csum[..., np.maximum(first, 0)]
    out[..., first < 0] = np.nan
    return out


def run_returns_chunk(task: dict[str, Any]) -> dict[str, Any]:
    """One chunk of the return designs: per replication, every horizon, both readouts. PR-3.1's bootstrap on the
    forecast-level series draws from its own seed stream (``seed_nboot``), so the bootstraps on the centered and
    Clark-West series draw exactly what they drew in the line's runs; ``skip_stored_boot`` (``revise``) leaves those
    two out, to be read from the stored records."""
    design = DESIGNS[task["design"]]
    rng = np.random.default_rng(task["seed"])
    fb_table = task["fb_table"]
    centers = task.get("centers")
    skip_stored_boot = bool(task.get("skip_stored_boot"))
    reps = task["reps"]
    pool, lookback, n_tick = design["pool"], design["lookback"], design["tickers"]
    n_days = lookback + pool + max(HORIZONS) + 2
    r, _s2, feats = simulate_garch(rng, reps, n_tick, n_days, design["rho"])
    rng_n = np.random.default_rng(task["seed_nboot"]) if centers is not None else None
    t_end = lookback + np.arange(pool)
    records: list[dict[str, Any]] = []
    for rep in range(reps):
        feats_rows = feats[rep][:, t_end, :]
        for h in HORIZONS:
            y = targets(r[rep], lookback, pool, h)
            folds = fold_geometry(pool, lookback, h)
            nob_pos = nob_positions(folds, h)
            back = trailing_returns(r[rep], lookback, np.arange(pool), h) if centers is not None else None
            for readout, ridge in READOUTS.items():
                preds, means = readout_forecasts(feats_rows, y, folds, ridge)
                ser = series_for(y, folds, preds, means)
                rec: dict[str, Any] = {"rep": rep, "h": h, "readout": readout, "T": int(ser["d"].size)}
                if centers is None:
                    rec["fold_means_d"] = [float(ser["d"][ser["fold"] == k].mean()) for k in range(5)]
                    rec["fold_means_f"] = [float(ser["f"][ser["fold"] == k].mean()) for k in range(5)]
                    records.append(rec)
                    continue
                center = np.asarray(centers[f"{h}|{readout}"])[ser["fold"]]
                d_tilde = ser["d"] - center
                t_len = int(d_tilde.size)
                rec["dtil"] = analytic(d_tilde, t_len, h, fb_table, nob_pos)
                rec["f"] = analytic(ser["f"], t_len, h, fb_table, nob_pos)
                rec["n"] = analytic(ser["n"], t_len, h, fb_table, nob_pos)
                if not skip_stored_boot:
                    rec["dtil_boot"] = bootstrap_route(d_tilde, h, rng)
                    rec["f_boot"] = bootstrap_route(ser["f"], h, rng)
                rec["n_boot"] = bootstrap_route(ser["n"], h, rng_n)
                rec["u1"] = u1_block_test(y, folds, preds, means, h, back if readout == "light" else None)
                if n_tick == 1 and h in (1, 2, 3, 5) and readout == "light":
                    rec["e7"] = e7_q(r[rep], lookback, folds, h)
                records.append(rec)
    return {"task": {k: v for k, v in task.items() if k not in ("fb_table", "centers", "seed", "seed_nboot", "skip_stored_boot")}, "records": records}


def _u1_demean(yb: np.ndarray, how: str) -> np.ndarray:
    """One fold's block returns (tickers x blocks) under a U1 demeaning rule: 'eval' (each ticker's mean over the fold's
    blocks: PR-1.3 as written), 'none', or 'forward' and 'forward_last_out' (each block less the mean of the fold's
    later blocks, which no position taken before them can depend on; the fold's last block keeps its raw return)."""
    if how == "eval":
        return yb - yb.mean(axis=1, keepdims=True)
    if how == "none":
        return yb
    later = np.zeros_like(yb)
    n_b = yb.shape[1]
    if n_b > 1:
        csum = np.cumsum(yb[:, ::-1], axis=1)[:, ::-1]
        later[:, :-1] = csum[:, 1:] / np.arange(n_b - 1, 0, -1)
    return yb - later


def _u1_series(blocks: list[np.ndarray], positions: list[np.ndarray], how: str, cost: float) -> tuple[np.ndarray, np.ndarray]:
    """The equal-weight book's per-block gross and net returns over every fold's blocks under rule ``how``; costs c per
    round trip on every position change (half on the first opening). 'forward_last_out' scores every block but each
    fold's last (which still enters the later-block means; its position is still held, and its change is not
    charged), so that the weights on the block returns sum to zero in every fold: a constant drift cancels exactly."""
    gross, net = [], []
    prev = None
    n_tick = blocks[0].shape[0]
    for yb, pos in zip(blocks, positions):
        if yb.shape[1] == 0:
            continue
        g = (pos * _u1_demean(yb, how)).sum(axis=0) / n_tick
        chg = np.empty(yb.shape[1])
        chg[0] = 0.5 * n_tick if prev is None else float(np.sum(pos[:, 0] != prev))
        chg[1:] = np.sum(pos[:, 1:] != pos[:, :-1], axis=0)
        prev = pos[:, -1].copy()
        nt = g - cost * chg / n_tick
        if how == "forward_last_out":
            g, nt = g[:-1], nt[:-1]
        gross.append(g)
        net.append(nt)
    return np.concatenate(gross), np.concatenate(net)


def _u1_t(arr: np.ndarray) -> dict[str, Any]:
    """Mean, standard error, block count and the one-sided 5% critical value (t on B - 1) of per-block values."""
    sd = float(arr.std(ddof=1))
    return {"B": int(arr.size), "cv": _t95(arr.size - 1), "mean": float(arr.mean()), "se": sd / math.sqrt(arr.size)}


def _u1_reject(x: dict[str, Any]) -> bool:
    """One-sided rejection at 5%: mean / se above t on B - 1 (an undefined statistic is not a rejection)."""
    return bool(x["se"] > 0 and x["mean"] / x["se"] > x["cv"])


def u1_block_test(y: np.ndarray, folds: list[dict[str, int]], preds: list[np.ndarray], means: list[float], h: int, back: np.ndarray | None = None) -> dict[str, Any]:
    """U1's statistic: the equal-weight book's return per non-overlapping h-block (in-fold blocks: ``block_starts``),
    the position the sign of the forecast's deviation from the fold's train mean at the block's first row, block
    returns demeaned by the fold's own block mean per ticker (PR-1.3); gross (the null boundary) and net of c per round
    trip. Beside it (the result review's decision E4; post hoc, DR-8): the same t under the other demeanings
    (``U1_VARIANTS``), the readout's positions with a constant drift added to the block returns, PR-1.3's statistic on
    the line's first block geometry (the cross-check against the stored records and lane R), and, when ``back`` (the
    trailing h-session returns per pool row) is given, a constant long position under the drift and a no-skill
    reversal position (minus the sign of the trailing return) at zero drift."""
    blocks, pos_list, blocks_line, pos_line, starts_all = [], [], [], [], []
    for fold, p, m in zip(folds, preds, means):
        for in_fold, b_out, p_out in ((True, blocks, pos_list), (False, blocks_line, pos_line)):
            starts = block_starts(fold, h, in_fold)
            pos = np.sign(p[:, starts - fold["eval_start"]] - m)
            pos[pos == 0] = 1.0
            b_out.append(y[:, starts])
            p_out.append(pos)
            if in_fold:
                starts_all.append(starts)
    g, nt = _u1_series(blocks, pos_list, "eval", COST_ROUND_TRIP)
    gt, ntt = _u1_t(g), _u1_t(nt)
    out: dict[str, Any] = {"B": gt["B"], "cv": gt["cv"], "gross_mean": gt["mean"], "gross_se": gt["se"], "net_mean": ntt["mean"], "net_se": ntt["se"]}
    variants: dict[str, Any] = {}
    for how in U1_VARIANTS[1:]:
        g_v, n_v = _u1_series(blocks, pos_list, how, COST_ROUND_TRIP)
        gv = _u1_t(g_v)
        variants[how] = {"B": gv["B"], "cv": gv["cv"], "gross_mean": gv["mean"], "gross_se": gv["se"]}
        if how == "forward_last_out":
            nv = _u1_t(n_v)
            variants[how].update({"net_mean": nv["mean"], "net_se": nv["se"]})
    out["variants"] = variants
    drift_h = DRIFT_DAILY * h
    drifted = [b + drift_h for b in blocks]
    out["drift"] = {how: _u1_t(_u1_series(drifted, pos_list, how, 0.0)[0]) for how in U1_VARIANTS}
    g_l, n_l = _u1_series(blocks_line, pos_line, "eval", COST_ROUND_TRIP)
    gl, nl = _u1_t(g_l), _u1_t(n_l)
    out["line"] = {"B": gl["B"], "cv": gl["cv"], "gross_mean": gl["mean"], "gross_se": gl["se"], "net_mean": nl["mean"], "net_se": nl["se"]}
    if back is not None:
        longs = [np.ones_like(b) for b in blocks]
        out["const_long_drift"] = {how: _u1_t(_u1_series(drifted, longs, how, 0.0)[0]) for how in U1_VARIANTS}
        rev_pos = []
        for starts in starts_all:
            pos = -np.sign(back[:, starts])
            pos[pos == 0] = 1.0
            rev_pos.append(pos)
        out["reversal"] = {how: _u1_t(_u1_series(blocks, rev_pos, how, 0.0)[0]) for how in U1_VARIANTS}
    return out


def e7_q(r: np.ndarray, lookback: int, folds: list[dict[str, int]], h: int) -> dict[str, Any]:
    """E7: Cochran's Q over the five eval blocks of a regression of y_h on the window-end day's return (the reversal
    predictor), homogeneous (zero) coefficient; HC1 at h 1 and Bartlett at max(2h, ceil(1.3 sqrt(n_k)))."""
    pool = folds[-1]["eval_stop"] + 1
    y = targets(r, lookback, max(pool, folds[-1]["eval_stop"]), h)[0]
    x_all = r[0, lookback + np.arange(y.size)]
    betas, v_hc, v_nw = [], [], []
    for fold in folds:
        ev = slice(fold["eval_start"], fold["eval_stop"])
        n_k = fold["eval_stop"] - fold["eval_start"]
        lag = max(2 * h, S.llsw_lag(n_k))
        beta, vh, vn = _hc1_and_nw(x_all[ev], y[ev], lag)
        betas.append(beta)
        v_hc.append(vh)
        v_nw.append(vn)
    b_arr = np.asarray(betas)
    return {"q_hc1": _cochran(b_arr, np.asarray(v_hc)), "q_nw": _cochran(b_arr, np.asarray(v_nw)), "crit": float(stats.chi2.ppf(0.95, 4))}


def _pool_init() -> None:
    """Worker initializer: the module import already ran activate(); nothing else is shared."""
    return None


def _run_parallel(func: Any, tasks: list[dict[str, Any]], procs: int) -> list[dict[str, Any]]:
    import multiprocessing as mp

    ctx = mp.get_context("spawn")
    with ctx.Pool(processes=min(procs, 4), initializer=_pool_init) as pool:
        return pool.map(func, tasks, chunksize=1)


def _fb_table() -> dict[str, Any]:
    path = SIM_OUT / "fixedb_cv_table.json"
    return json.loads(path.read_text(encoding="utf-8"))["table_T1280"]


def fixedb_grid() -> np.ndarray:
    """The simulated table's b grid: 0.001 to 0.300 in steps of 0.001 (the line's), then 0.31 to 1.00 in steps of 0.01
    (added by the result review for the large-b routes; the draws are the same, so the line's part is unchanged)."""
    return np.concatenate([np.round(np.arange(0.001, 0.3005, 0.001), 3), np.round(np.arange(0.31, 1.0001, 0.01), 2)])


def cmd_fixedb(args: argparse.Namespace) -> int:
    prereg = C.check_prereg()
    rng = np.random.default_rng(_seed(args.run, "fixedb", 1))
    grid = fixedb_grid()
    started = time.time()
    table = S.fixedb_cv_table(1280, grid, args.draws, rng)
    kv_table_i = {"0.02": 1.690, "0.04": 1.731, "0.06": 1.772, "0.08": 1.813, "0.1": 1.861, "0.12": 1.902, "0.14": 1.944, "0.16": 1.988, "0.18": 2.030, "0.2": 2.081, "0.22": 2.124, "0.24": 2.179}
    poly = (1.6449, 2.1859, 0.3142, -0.3427)
    compare = []
    for b_txt, kv_val in kv_table_i.items():
        b = float(b_txt)
        sim = S.fixedb_cv(b, table, 0.95)
        compare.append({"b": b, "simulated_T1280": sim, "kv2005_table_I": kv_val, "kv_cubic_via_ci2020": S.kv_bartlett_cv_poly(b, poly), "sim_minus_table": sim - kv_val})
    worst = max(abs(c["sim_minus_table"]) for c in compare)
    compare_large = []
    for b, kv_val in sorted(KV_TABLE_I_95.items()):
        sim = S.fixedb_cv(b, table, 0.95)
        compare_large.append({"b": b, "simulated_T1280": sim, "kv2005_table_I": kv_val, "sim_minus_table": sim - kv_val})
    out = {"prereg": prereg, "activation": _activation_summary(), "seed": {"run": args.run, "entropy": _seed(args.run, "fixedb", 1).entropy}, "draws": args.draws, "table_T1280": table, "comparison": compare, "max_abs_diff_vs_kv_table": worst, "tolerance": 0.03, "pass": worst <= 0.03, "comparison_large_b": compare_large, "large_b_note": "rows b 0.48 to 1.0 added by the result review (2026-12-05) for the post hoc large-b routes; reported, not part of the pass criterion (Kiefer and Vogelsang's b < 1 values are themselves simulated, 50,000 replications at T 1,000; b = 1 is analytical)", "cpu_seconds": time.process_time(), "wall_seconds": time.time() - started}
    sha = C.write_json(SIM_OUT / "fixedb_cv_table.json", out)
    C.log_line(f"sims fixedb: {args.draws} draws, max |sim - KV Table I| {worst:.4f}, sha256 {sha[:16]}")
    print(f"fixedb: max |sim - KV table I| = {worst:.4f}")
    return 0 if worst <= 0.03 else 1


def _activation_summary() -> dict[str, Any]:
    keep = ("activated_utc", "interpreter", "packages", "pins_verified", "prereg", "thread_env", "blas")
    return {k: ACTIVATION.get(k) for k in keep if k in ACTIVATION}


def cmd_calibrate(args: argparse.Namespace) -> int:
    """Per-fold expectations of d and f under the null, from a run on seeds of its own (never the main runs')."""
    prereg = C.check_prereg()
    fb = _fb_table()
    tasks = []
    for d_idx, name in enumerate(DESIGNS):
        reps_total = args.reps if DESIGNS[name]["tickers"] < 20 else max(args.reps // 2, 200)
        chunk = 50
        for c_idx in range(math.ceil(reps_total / chunk)):
            n = min(chunk, reps_total - c_idx * chunk)
            tasks.append({"design": name, "reps": n, "seed": _seed("C", "calibrate", d_idx, c_idx), "fb_table": fb, "centers": None})
    started = time.time()
    results = _run_parallel(run_returns_chunk, tasks, args.procs)
    centers: dict[str, dict[str, list[float]]] = {}
    counts: dict[str, int] = {}
    for res in results:
        name = res["task"]["design"]
        for rec in res["records"]:
            key = f"{rec['h']}|{rec['readout']}"
            acc = centers.setdefault(name, {}).setdefault(key, [0.0] * 5)
            for k in range(5):
                acc[k] += rec["fold_means_d"][k]
            counts[f"{name}|{key}"] = counts.get(f"{name}|{key}", 0) + 1
    for name, per in centers.items():
        for key, acc in per.items():
            n = counts[f"{name}|{key}"]
            per[key] = [v / n for v in acc]
    out = {"prereg": prereg, "activation": _activation_summary(), "seed_run": "C", "reps": counts, "centers": centers, "garch": GARCH, "decays": DECAYS, "readouts": READOUTS, "designs": DESIGNS, "cpu_seconds_main": time.process_time(), "wall_seconds": time.time() - started}
    sha = C.write_json(SIM_OUT / "calibration_centers.json", out)
    C.log_line(f"sims calibrate: centers for {len(centers)} designs, sha256 {sha[:16]}")
    return 0


def returns_tasks(run: str, reps: int, reps_t20: int, designs: list[str] | None, skip_stored_boot: bool = False) -> list[dict[str, Any]]:
    """The return designs' chunks of 25 repetitions, in the order the line's runs wrote them, each with its path seed
    and the forecast-level bootstrap's own seed."""
    fb = _fb_table()
    cal = json.loads((SIM_OUT / "calibration_centers.json").read_text(encoding="utf-8"))
    tasks = []
    for d_idx, name in enumerate(DESIGNS):
        if designs and name not in designs:
            continue
        reps_total = reps if DESIGNS[name]["tickers"] < 20 else reps_t20
        chunk = 25
        for c_idx in range(math.ceil(reps_total / chunk)):
            n = min(chunk, reps_total - c_idx * chunk)
            task = {"design": name, "reps": n, "seed": _seed(run, "returns", d_idx, c_idx), "seed_nboot": _seed(run, "nboot", d_idx, c_idx), "fb_table": fb, "centers": cal["centers"][name], "run": run, "chunk": c_idx}
            if skip_stored_boot:
                task["skip_stored_boot"] = True
            tasks.append(task)
    return tasks


def _scripts_sha256() -> dict[str, str]:
    """The sha256 of the scripts that produce a run's records, recorded in its output (the line's runs did not)."""
    names = ("2026-12-04_lmu_reeval_l2_size_sims.py", "2026-12-04_lmu_reeval_l2_stats.py", "2026-12-04_lmu_reeval_l2_common.py")
    return {name: C.sha256_file(HERE / name) for name in names}


def cmd_returns(args: argparse.Namespace) -> int:
    prereg = C.check_prereg()
    tasks = returns_tasks(args.run, args.reps, args.reps_t20, args.designs)
    started = time.time()
    results = _run_parallel(run_returns_chunk, tasks, args.procs)
    SIM_TMP.mkdir(parents=True, exist_ok=True)
    raw_path = SIM_TMP / f"returns_run{args.run}_{RAW_REVISION}.json"
    raw_path.write_text(json.dumps(results), encoding="utf-8")
    out = {"prereg": prereg, "activation": _activation_summary(), "scripts_sha256": _scripts_sha256(), "run": args.run, "seed_entropy": RUN_SEEDS.get(args.run), "designs": [t for t in DESIGNS if not args.designs or t in args.designs], "reps": args.reps, "reps_t20": args.reps_t20, "cost_round_trip": COST_ROUND_TRIP, "raw_records": C.rel(raw_path), "raw_sha256": C.sha256_file(raw_path), "summary": summarize_returns(results), "wall_seconds": time.time() - started}
    sha = C.write_json(SIM_OUT / f"returns_run{args.run}.json", out)
    C.log_line(f"sims returns run {args.run}: {sum(len(r['records']) for r in results)} records, sha256 {sha[:16]}")
    return 0


_STORED_NOB = ("nob_mean", "nob_se", "nob_B", "nob_cv", "nob_cv2")


def _iter_json_array(path: Path) -> Any:
    """The elements of a top-level JSON array, decoded one at a time (the raw return files are about 340 MB)."""
    text = path.read_text(encoding="utf-8")
    decoder = json.JSONDecoder()
    pos = text.index("[") + 1
    end = len(text)
    while True:
        while pos < end and text[pos] in " \t\r\n,":
            pos += 1
        if pos >= end or text[pos] == "]":
            return
        element, pos = decoder.raw_decode(text, pos)
        yield element


def _same(a: Any, b: Any) -> bool:
    """Exact equality of two JSON values, NaN equal to NaN."""
    if isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b):
        return True
    return bool(a == b)


def _merge_chunk(stored: dict[str, Any], fresh: dict[str, Any], tally: dict[str, Any]) -> dict[str, Any]:
    """One chunk of ``revise``: every field the line stored and the review did not change must equal the recomputed one
    exactly (the three series' analytic routes but R1's in-fold samples, E7, T); the two stored bootstraps are carried
    over; R1's samples, U1, the forecast-level bootstrap and the large-b routes are the recomputed ones. Also checks
    PR-1.3's U1 statistic on the line's block geometry against the stored U1 (relative 1e-12: the book sum's order)."""
    if stored["task"]["design"] != fresh["task"]["design"] or stored["task"]["chunk"] != fresh["task"]["chunk"] or len(stored["records"]) != len(fresh["records"]):
        raise C.L2Error(f"chunk mismatch: {stored['task']} against {fresh['task']}")
    merged = []
    for old, new in zip(stored["records"], fresh["records"]):
        for k in ("rep", "h", "readout", "T"):
            tally["fields"] += 1
            if not _same(old[k], new[k]):
                tally["mismatch"].append(f"{fresh['task']['design']}|{fresh['task']['chunk']}|{old['rep']}|{old['h']}|{old['readout']}|{k}")
        for ser in ("dtil", "f", "n"):
            for k, v in old[ser].items():
                if k in _STORED_NOB:
                    continue
                tally["fields"] += 1
                if not _same(v, new[ser][k]):
                    tally["mismatch"].append(f"{fresh['task']['design']}|{fresh['task']['chunk']}|{old['rep']}|{old['h']}|{old['readout']}|{ser}.{k}")
        if "e7" in old:
            for k, v in old["e7"].items():
                tally["fields"] += 1
                if not _same(v, new["e7"][k]):
                    tally["mismatch"].append(f"{fresh['task']['design']}|{fresh['task']['chunk']}|{old['rep']}|{old['h']}|e7.{k}")
        line_u1, old_u1 = new["u1"]["line"], old["u1"]
        for k_new, k_old in (("gross_mean", "gross_mean"), ("gross_se", "gross_se"), ("B", "B"), ("cv", "cv")):
            a, b = float(line_u1[k_new]), float(old_u1[k_old])
            rel = abs(a - b) / max(abs(b), 1e-300)
            tally["u1_line_max_rel"] = max(tally["u1_line_max_rel"], rel)
            if rel > 1e-12:
                tally["u1_line_mismatch"] += 1
        rec = dict(new)
        rec["dtil_boot"] = old["dtil_boot"]
        rec["f_boot"] = old["f_boot"]
        merged.append(rec)
    return {"task": fresh["task"], "records": merged}


def cmd_revise(args: argparse.Namespace) -> int:
    """The result review's revision of run A or B (decisions E3, E4, E6 and E7): re-make every chunk's paths from its
    own seed with the script as it stands, leave out only the two bootstraps the line stored (on the centered and
    Clark-West series; read from its raw records, whose sha256 is checked first), compare every other stored field
    exactly, and write the merged records beside the line's raw file; the run's summary replaces sims/returns_run<run>.
    ``returns`` as it stands writes the same merged records (repro_check recomputes chunk 0 of every design)."""
    import multiprocessing as mp

    prereg = C.check_prereg()
    old_summary = json.loads((SIM_OUT / f"returns_run{args.run}.json").read_text(encoding="utf-8"))
    src = old_summary.get("revision", {}).get("source_raw_records") or old_summary["raw_records"]
    src_sha = old_summary.get("revision", {}).get("source_raw_sha256") or old_summary["raw_sha256"]
    src_path = C.REPO / src
    if C.sha256_file(src_path) != src_sha:
        raise C.L2Error(f"{src} does not match the sha256 its summary records: refusing")
    tasks = returns_tasks(args.run, old_summary["reps"], old_summary["reps_t20"], old_summary["designs"], skip_stored_boot=True)
    started = time.time()
    tally: dict[str, Any] = {"fields": 0, "mismatch": [], "u1_line_max_rel": 0.0, "u1_line_mismatch": 0}
    merged_chunks: list[dict[str, Any]] = []
    stored_iter = _iter_json_array(src_path)
    ctx = mp.get_context("spawn")
    with ctx.Pool(processes=min(args.procs, 4), initializer=_pool_init) as pool:
        for fresh in pool.imap(run_returns_chunk, tasks, chunksize=1):
            merged_chunks.append(_merge_chunk(next(stored_iter), fresh, tally))
    if next(stored_iter, None) is not None:
        raise C.L2Error("the stored file holds more chunks than the tasks: refusing")
    raw_path = SIM_TMP / f"returns_run{args.run}_{RAW_REVISION}.json"
    raw_path.write_text(json.dumps(merged_chunks), encoding="utf-8")
    revision = {"source_raw_records": src, "source_raw_sha256": src_sha, "decisions": "the result review of 2026-12-05 (E3 in-fold R1 and U1 blocks; E4 U1's demeaning variants, drift and reversal checks; E6 PR-3.1's bootstrap on the forecast-level series and the L = 2h candidate; E7 c = 5 bp); Bartlett at b near 0.5 and 1 post hoc", "recomputed_and_compared_fields": tally["fields"], "mismatches": len(tally["mismatch"]), "mismatch_examples": tally["mismatch"][:20], "u1_line_geometry_vs_stored_max_rel_diff": tally["u1_line_max_rel"], "u1_line_geometry_vs_stored_beyond_1e-12": tally["u1_line_mismatch"], "carried_over_from_stored": ["dtil_boot", "f_boot"]}
    out = {"prereg": prereg, "activation": _activation_summary(), "scripts_sha256": _scripts_sha256(), "run": args.run, "seed_entropy": RUN_SEEDS.get(args.run), "designs": old_summary["designs"], "reps": old_summary["reps"], "reps_t20": old_summary["reps_t20"], "cost_round_trip": COST_ROUND_TRIP, "raw_records": C.rel(raw_path), "raw_sha256": C.sha256_file(raw_path), "revision": revision, "summary": summarize_returns(merged_chunks), "wall_seconds": time.time() - started, "cpu_seconds_parent": time.process_time()}
    sha = C.write_json(SIM_OUT / f"returns_run{args.run}.json", out)
    C.log_line(f"sims revise run {args.run}: {sum(len(c['records']) for c in merged_chunks)} records, {tally['fields']} stored fields recomputed, {len(tally['mismatch'])} mismatches, U1 line-geometry max rel diff {tally['u1_line_max_rel']:.2e}, sha256 {sha[:16]}")
    print(f"revise {args.run}: fields {tally['fields']}, mismatches {len(tally['mismatch'])}, u1 line max rel {tally['u1_line_max_rel']:.2e}")
    return 0 if not tally["mismatch"] and not tally["u1_line_mismatch"] else 1


def _rate(flags: list[bool]) -> dict[str, float]:
    n = len(flags)
    p = float(np.mean(flags)) if n else float("nan")
    return {"p": p, "n": n, "mc_se": math.sqrt(p * (1.0 - p) / n) if n else float("nan")}


def summarize_returns(results: list[dict[str, Any]]) -> dict[str, Any]:
    """Rejection rates per design, readout, horizon and route, under the null and at the local alternative."""
    grouped: dict[str, list[dict[str, Any]]] = {}
    for res in results:
        for rec in res["records"]:
            grouped.setdefault(f"{res['task']['design']}|{rec['readout']}|{rec['h']}", []).append(rec)
    summary: dict[str, Any] = {}
    for key, recs in grouped.items():
        cell: dict[str, Any] = {"reps": len(recs), "T_mean": float(np.mean([r["T"] for r in recs]))}
        for ser in ("dtil", "f", "n"):
            means = np.array([r[ser]["mean"] for r in recs])
            sd_true = float(means.std(ddof=1))
            shift = KAPPA * sd_true
            routes: dict[str, Any] = {"sd_true": sd_true}
            for name in ("L_2h", "L_A", "L_B"):
                t0 = np.array([r[ser]["mean"] / r[ser][f"se_{name}"] for r in recs])
                cv = np.array([r[ser][f"cv_{name}"] for r in recs])
                t1 = np.array([(r[ser]["mean"] + shift) / r[ser][f"se_{name}"] for r in recs])
                routes[f"R2_{name}"] = {"size": _rate(list(t0 > cv)), "power": _rate(list(t1 > cv)), "lag_mean": float(np.mean([r[ser][f"b_{name}"] * r["T"] - 1 for r in recs]))}
            for name in LARGE_B:
                if f"se_{name}" not in recs[0][ser]:
                    continue
                se = np.array([r[ser][f"se_{name}"] for r in recs])
                t0 = np.where(se > 0, means / np.where(se > 0, se, 1.0), -np.inf)
                t1 = np.where(se > 0, (means + shift) / np.where(se > 0, se, 1.0), -np.inf)
                cv_sim = np.array([r[ser][f"cv_{name}"] for r in recs])
                cv_kv = np.array([_kv_cv(r[ser][f"b_{name}"]) for r in recs])
                lag_mean = float(np.mean([r[ser][f"b_{name}"] * r["T"] - 1 for r in recs]))
                routes[f"R2_{name}"] = {"size": _rate(list(t0 > cv_sim)), "power": _rate(list(t1 > cv_sim)), "lag_mean": lag_mean, "cv_mean": float(cv_sim.mean()), "post_hoc": True}
                routes[f"R2_{name}_kv"] = {"size": _rate(list(t0 > cv_kv)), "power": _rate(list(t1 > cv_kv)), "lag_mean": lag_mean, "cv_mean": float(cv_kv.mean()), "post_hoc": True}
            for name in ("harness", "lag15", "lag_h", "L_A"):
                t0 = np.array([r[ser]["mean"] / r[ser][f"se_{name}"] for r in recs])
                routes[f"normal_{name}"] = {"size": _rate(list(t0 > 1.6449)), "size_dm_gt_2": _rate(list(t0 > 2.0))}
            nob_t0 = np.array([r[ser]["nob_mean"] / r[ser]["nob_se"] for r in recs])
            nob_t1 = np.array([(r[ser]["nob_mean"] + shift) / r[ser]["nob_se"] for r in recs])
            nob_cv = np.array([r[ser]["nob_cv"] for r in recs])
            routes["R1_nob"] = {"size": _rate(list(nob_t0 > nob_cv)), "power": _rate(list(nob_t1 > nob_cv)), "B_mean": float(np.mean([r[ser]["nob_B"] for r in recs]))}
            hln = np.array([r[ser]["hln_t"] for r in recs])
            hln_cv = np.array([r[ser]["hln_cv"] for r in recs])
            neg = np.array([r[ser]["hln_negative"] for r in recs])
            routes["HLN_rect"] = {"size_nonrejecting_negative": _rate(list(np.nan_to_num(hln, nan=-np.inf) > hln_cv)), "negative_rate": float(np.mean(neg))}
            if f"{ser}_boot" in recs[0]:
                lb = np.array([min(r[f"{ser}_boot"]["bound_b"], r[f"{ser}_boot"]["bound_2b"]) for r in recs])
                routes["R3_boot"] = {"size": _rate(list(lb > 0)), "power": _rate(list(lb + shift > 0)), "b_mean": float(np.mean([r[f"{ser}_boot"]["b"] for r in recs])), "b_pw_mean": float(np.mean([r[f"{ser}_boot"]["b_pw"] for r in recs]))}
            cell[ser] = routes
        u1 = [r["u1"] for r in recs]
        cell["u1"] = {"size_gross": _rate([u["gross_mean"] / u["gross_se"] > u["cv"] for u in u1]), "net_rejection": _rate([u["net_mean"] / u["net_se"] > u["cv"] for u in u1]), "B_mean": float(np.mean([u["B"] for u in u1]))}
        if "variants" in u1[0]:
            for how in U1_VARIANTS[1:]:
                cell["u1"][f"size_gross_{how}"] = _rate([_u1_reject({"mean": u["variants"][how]["gross_mean"], "se": u["variants"][how]["gross_se"], "cv": u["variants"][how]["cv"]}) for u in u1])
            cell["u1"]["net_rejection_forward_last_out"] = _rate([_u1_reject({"mean": u["variants"]["forward_last_out"]["net_mean"], "se": u["variants"]["forward_last_out"]["net_se"], "cv": u["variants"]["forward_last_out"]["cv"]}) for u in u1])
            cell["u1"]["B_mean_forward_last_out"] = float(np.mean([u["variants"]["forward_last_out"]["B"] for u in u1]))
            for how in U1_VARIANTS:
                cell["u1"][f"drift_{how}"] = _rate([_u1_reject(u["drift"][how]) for u in u1])
            cell["u1"]["line_size_gross"] = _rate([_u1_reject({"mean": u["line"]["gross_mean"], "se": u["line"]["gross_se"], "cv": u["line"]["cv"]}) for u in u1])
            cell["u1"]["line_net_rejection"] = _rate([_u1_reject({"mean": u["line"]["net_mean"], "se": u["line"]["net_se"], "cv": u["line"]["cv"]}) for u in u1])
            cell["u1"]["line_B_mean"] = float(np.mean([u["line"]["B"] for u in u1]))
            if "reversal" in u1[0]:
                for how in U1_VARIANTS:
                    cell["u1"][f"const_long_drift_{how}"] = _rate([_u1_reject(u["const_long_drift"][how]) for u in u1])
                    cell["u1"][f"reversal_{how}"] = _rate([_u1_reject(u["reversal"][how]) for u in u1])
        e7 = [r["e7"] for r in recs if "e7" in r]
        if e7:
            cell["e7"] = {"size_hc1": _rate([e["q_hc1"] > e["crit"] for e in e7]), "size_nw": _rate([e["q_nw"] > e["crit"] for e in e7])}
        summary[key] = cell
    return summary


# --- U3: the volatility target and the proxy's noise floor ----------------------------------------------------------


def simulate_sv(rng: np.random.Generator, reps: int, n_days: int) -> tuple[np.ndarray, np.ndarray]:
    """Log-normal stochastic volatility with unit-variance Student-t innovations: ln s2 an AR(1) whose stationary
    mean makes E s2 the GARCH design's daily variance. Returns r and s2 (s2[..., k] the variance of r[..., k])."""
    p = SV
    tot = n_days + p["burn"]
    var_h = p["sigma_eta"] ** 2 / (1.0 - p["phi"] ** 2)
    mu = math.log(p["daily_sd"] ** 2) - 0.5 * var_h
    eta = rng.standard_normal((reps, tot)) * p["sigma_eta"]
    lh = np.empty((reps, tot))
    lh[:, 0] = mu + rng.standard_normal(reps) * math.sqrt(var_h)
    for t in range(1, tot):
        lh[:, t] = mu + p["phi"] * (lh[:, t - 1] - mu) + eta[:, t]
    z = _std_t(rng, p["nu"], (reps, tot))
    s2 = np.exp(lh)
    r = np.sqrt(s2) * z
    b = p["burn"]
    return r[:, b:], s2[:, b:]


def _garch_et_rv(s2_next: np.ndarray, h: int) -> np.ndarray:
    """E_t RV_h under the GARCH design: h var + (s2_{t+1} - var) (1 - rho^h) / (1 - rho)."""
    var_u = GARCH["daily_sd"] ** 2
    rho = GARCH["alpha"] + GARCH["beta"]
    return h * var_u + (s2_next - var_u) * (1.0 - rho**h) / (1.0 - rho)


def _rv_iv(r: np.ndarray, s2: np.ndarray, rows: np.ndarray, h: int) -> tuple[np.ndarray, np.ndarray]:
    """RV_h and IV_h at window ends ``rows`` (days t + 1..t + h) for one path, as direct sums of positive terms over
    each window. (A difference of prefix sums cancels catastrophically for a tiny squared return: at h 1 a value near
    1e-16 against a cumulative sum near 1 can come out exactly 0, and QLIKE takes its logarithm.)"""
    win_r = np.lib.stride_tricks.sliding_window_view(r**2, h)
    win_s = np.lib.stride_tricks.sliding_window_view(s2, h)
    return win_r[rows + 1].sum(axis=1), win_s[rows + 1].sum(axis=1)


def cmd_voltruth(args: argparse.Namespace) -> int:
    """Population quantities for U3's designs by a large Monte Carlo of their own seeds: F_ret,h (the returns-
    information floor), F_proxy,h (the proxy's noise floor, E[-ln(RV_h / IV_h)]) under GARCH and SV, and the
    equal-weight floor table over the Student t's degrees of freedom."""
    prereg = C.check_prereg()
    started = time.time()
    rng = np.random.default_rng(_seed("C", "voltruth", 1))
    reps, n_days = args.reps, 4000
    r_g, s2_g, _f = simulate_garch(rng, reps, 1, n_days, 0.0)
    r_g, s2_g = r_g[:, 0, :], s2_g[:, 0, :]
    r_s, s2_s = simulate_sv(rng, reps, n_days)
    rows = np.arange(100, n_days - max(HORIZONS) - 2)
    truth: dict[str, Any] = {"garch": {}, "sv": {}}
    for h in HORIZONS:
        f_ret, f_proxy, f_proxy_sv = [], [], []
        for k in range(reps):
            rv, iv = _rv_iv(r_g[k], s2_g[k], rows, h)
            et = _garch_et_rv(s2_g[k, rows + 1], h)
            f_ret.append(float(np.mean(-np.log(rv / et))))
            f_proxy.append(float(np.mean(-np.log(rv / iv))))
            rv_s, iv_s = _rv_iv(r_s[k], s2_s[k], rows, h)
            f_proxy_sv.append(float(np.mean(-np.log(rv_s / iv_s))))
        truth["garch"][str(h)] = {"F_ret": float(np.mean(f_ret)), "F_ret_mc_se": float(np.std(f_ret, ddof=1) / math.sqrt(reps)), "F_proxy": float(np.mean(f_proxy)), "F_proxy_mc_se": float(np.std(f_proxy, ddof=1) / math.sqrt(reps))}
        truth["sv"][str(h)] = {"F_proxy": float(np.mean(f_proxy_sv)), "F_proxy_mc_se": float(np.std(f_proxy_sv, ddof=1) / math.sqrt(reps))}
    nus = np.array([2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0, 7.0, 8.0, 10.0, 15.0, 20.0, 30.0, 50.0, math.inf])
    table = S.floor_table(nus, HORIZONS, args.table_draws, rng)
    checks = {"F1_t5_closed_form": S.floor_h1(5.0), "F1_gauss_closed_form": S.floor_h1(math.inf), "Fh_gauss_closed_form": {str(h): S.floor_gauss(h) for h in HORIZONS}, "Fh_gauss_table": {str(h): table["floor"][str(h)][-1] for h in HORIZONS}, "F1_t5_table": table["floor"]["1"][list(nus).index(5.0)]}
    out = {"prereg": prereg, "activation": _activation_summary(), "seed": {"run": "C", "experiment": "voltruth"}, "reps": reps, "days": n_days, "garch": GARCH, "sv": SV, "truth": truth, "floor_table": table, "closed_form_checks": checks, "wall_seconds": time.time() - started}
    sha = C.write_json(SIM_OUT / "vol_truth.json", out)
    C.log_line(f"sims voltruth: {reps} paths of {n_days} days per DGP, sha256 {sha[:16]}")
    return 0


def _ar1_noise(rng: np.random.Generator, n: int, sd: float) -> np.ndarray:
    e = rng.standard_normal(n) * sd * math.sqrt(1.0 - LOG_ERR_PHI**2)
    u = np.empty(n)
    u[0] = rng.standard_normal() * sd
    for t in range(1, n):
        u[t] = LOG_ERR_PHI * u[t - 1] + e[t]
    return u


def run_vol_chunk(task: dict[str, Any]) -> dict[str, Any]:
    """U3's boundary design on GARCH paths (the test with the true floor, with M1's and M2's estimates, the raw ratio
    test as PR-1.3 wrote it before the amendment, routes R1 and R2 beside, and power at a noise-corrected ratio of 1),
    and the floor estimators' accuracy on GARCH and SV paths."""
    rng = np.random.default_rng(task["seed"])
    truth = task["truth"]
    table = task["floor_table"]
    fb_table = task["fb_table"]
    reps = task["reps"]
    pool, lookback = 1522, 64
    n_days = lookback + pool + max(HORIZONS) + 2
    rows_all = lookback + np.arange(pool)
    if task["dgp"] == "garch":
        r, s2, _f = simulate_garch(rng, reps, 1, n_days, 0.0)
        r, s2 = r[:, 0, :], s2[:, 0, :]
    else:
        r, s2 = simulate_sv(rng, reps, n_days)
    records = []
    for rep in range(reps):
        folds1 = fold_geometry(pool, lookback, 1)
        eval_rows = np.concatenate([rows_all[f["eval_start"] : f["eval_stop"]] for f in folds1])
        daily = r[rep, eval_rows + 1]
        m1 = S.floor_m1(daily)
        m2 = S.floor_m2(daily)
        rec: dict[str, Any] = {"rep": rep, "m1": {"nu": m1["nu"], "F1": m1["F1"], "var_ln": m1["var_ln_z2"], "phi": m1["phi"]}, "m2": {"nu": m2["nu"], "F1": m2["F1"], "alpha": m2["alpha"], "beta": m2["beta"]}, "h": {}}
        for h in HORIZONS:
            f_true = truth[task["dgp"]][str(h)]["F_proxy"]
            hrec: dict[str, Any] = {"F_true": f_true, "F_m1": S.floor_from_table(m1["nu"], h, table), "F_m2": S.floor_from_table(m2["nu"], h, table)}
            if task["dgp"] == "garch":
                folds = fold_geometry(pool, lookback, h)
                ev = np.concatenate([rows_all[f["eval_start"] : f["eval_stop"]] for f in folds])
                rv, _iv = _rv_iv(r[rep], s2[rep], ev, h)
                et = _garch_et_rv(s2[rep, ev + 1], h)
                g = truth["garch"][str(h)]["F_ret"] - f_true
                s_b = S_BASE
                s_a = math.sqrt(2.0 * math.log(1.0 + (1.0 + DELTA3) * (math.exp(s_b**2 / 2.0) - 1.0 + g) - g))
                n = ev.size
                l_a = S.qlike(rv, et * np.exp(_ar1_noise(rng, n, s_a)))
                l_b = S.qlike(rv, et * np.exp(_ar1_noise(rng, n, s_b)))
                l_c = S.qlike(rv, et * np.exp(_ar1_noise(rng, n, s_b)))
                d_true = l_a - (1.0 + DELTA3) * l_b + DELTA3 * f_true
                b_pw = S.pw_block_length(d_true)["b_sb"]
                b = max(2.0 * h, 15.0, b_pw)
                ub = {"true": [], "m1": [], "m2": [], "power": [], "raw_ratio": []}
                for mb in (b, 2.0 * b):
                    bm = S.stationary_bootstrap_means_fast(np.vstack([l_a, l_b, l_c]), mb, BOOT_B, int(rng.integers(1, 2**31 - 1)))
                    base = bm[:, 0] - (1.0 + DELTA3) * bm[:, 1]
                    ub["true"].append(float(np.quantile(base + DELTA3 * f_true, 0.95)))
                    ub["m1"].append(float(np.quantile(base + DELTA3 * hrec["F_m1"], 0.95)))
                    ub["m2"].append(float(np.quantile(base + DELTA3 * hrec["F_m2"], 0.95)))
                    ub["power"].append(float(np.quantile(bm[:, 2] - (1.0 + DELTA3) * bm[:, 1] + DELTA3 * f_true, 0.95)))
                    ub["raw_ratio"].append(float(np.quantile(bm[:, 0] / bm[:, 1], 0.95)))
                folds_nob = nob_positions(folds, h)
                an = analytic(d_true, n, h, fb_table, folds_nob)
                hrec.update({"s_a": s_a, "s_b": s_b, "g": g, "b": b, "b_pw": b_pw, "ub": ub, "mean_d": float(d_true.mean()), "r2_t": float(an["mean"] / an["se_L_A"]), "r2_cv": an["cv_L_A"], "r1_t": float(an["nob_mean"] / an["nob_se"]), "r1_cv": an["nob_cv"], "raw_ratio": float(l_a.mean() / l_b.mean()), "nc_ratio": float((l_a.mean() - f_true) / (l_b.mean() - f_true))})
            rec["h"][str(h)] = hrec
        records.append(rec)
    return {"task": {k: v for k, v in task.items() if k not in ("truth", "floor_table", "fb_table", "seed")}, "records": records}


def cmd_vol(args: argparse.Namespace) -> int:
    prereg = C.check_prereg()
    vt = json.loads((SIM_OUT / "vol_truth.json").read_text(encoding="utf-8"))
    fb = _fb_table()
    tasks = []
    for d_idx, (dgp, reps_total) in enumerate((("garch", args.reps), ("sv", args.reps_sv))):
        chunk = 25
        for c_idx in range(math.ceil(reps_total / chunk)):
            n = min(chunk, reps_total - c_idx * chunk)
            tasks.append({"dgp": dgp, "reps": n, "seed": _seed(args.run, "vol", d_idx, c_idx), "truth": vt["truth"], "floor_table": vt["floor_table"], "fb_table": fb, "run": args.run, "chunk": c_idx})
    started = time.time()
    results = _run_parallel(run_vol_chunk, tasks, args.procs)
    SIM_TMP.mkdir(parents=True, exist_ok=True)
    raw_path = SIM_TMP / f"vol_run{args.run}_{RAW_REVISION}.json"
    raw_path.write_text(json.dumps(results), encoding="utf-8")
    out = {"prereg": prereg, "activation": _activation_summary(), "scripts_sha256": _scripts_sha256(), "run": args.run, "seed_entropy": RUN_SEEDS.get(args.run), "reps_garch": args.reps, "reps_sv": args.reps_sv, "delta3": DELTA3, "s_base": S_BASE, "log_err_phi": LOG_ERR_PHI, "raw_records": C.rel(raw_path), "raw_sha256": C.sha256_file(raw_path), "summary": summarize_vol(results), "wall_seconds": time.time() - started}
    sha = C.write_json(SIM_OUT / f"vol_run{args.run}.json", out)
    C.log_line(f"sims vol run {args.run}: sha256 {sha[:16]}")
    return 0


def summarize_vol(results: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for dgp in ("garch", "sv"):
        recs = [rec for res in results if res["task"]["dgp"] == dgp for rec in res["records"]]
        if not recs:
            continue
        cell: dict[str, Any] = {"reps": len(recs)}
        for method in ("m1", "m2"):
            nus = np.array([rec[method]["nu"] for rec in recs])
            cell[f"{method}_nu_median"] = float(np.median(nus))
            cell[f"{method}_nu_infinite_rate"] = float(np.mean(~np.isfinite(nus)))
        per_h: dict[str, Any] = {}
        for h in HORIZONS:
            hk = str(h)
            f_true = recs[0]["h"][hk]["F_true"]
            row: dict[str, Any] = {"F_true": f_true}
            for method in ("m1", "m2"):
                est = np.array([rec["h"][hk][f"F_{method}"] for rec in recs])
                row[f"{method}_bias"] = float(est.mean() - f_true)
                row[f"{method}_rmse"] = float(math.sqrt(np.mean((est - f_true) ** 2)))
                row[f"{method}_sd"] = float(est.std(ddof=1))
            if dgp == "garch":
                hs = [rec["h"][hk] for rec in recs]
                for key in ("true", "m1", "m2", "power"):
                    row[f"claim_{key}"] = _rate([max(x["ub"][key]) < 0 for x in hs])
                row["claim_raw_ratio_pr13_as_written"] = _rate([max(x["ub"]["raw_ratio"]) < 1.0 + DELTA3 for x in hs])
                row["claim_R2_L_A"] = _rate([x["r2_t"] < -x["r2_cv"] for x in hs])
                row["claim_R1_nob"] = _rate([x["r1_t"] < -x["r1_cv"] for x in hs])
                row["b_mean"] = float(np.mean([x["b"] for x in hs]))
                row["s_a"] = hs[0]["s_a"]
                row["g"] = hs[0]["g"]
                row["raw_ratio_mean"] = float(np.mean([x["raw_ratio"] for x in hs]))
                row["nc_ratio_median"] = float(np.median([x["nc_ratio"] for x in hs]))
            per_h[hk] = row
        cell["per_h"] = per_h
        out[dgp] = cell
    return out


# --- U1's demeaning (a post hoc probe, DR-8) -------------------------------------------------------------------------


def _u1_stat(blocks: np.ndarray, pos: np.ndarray, how: str) -> np.ndarray:
    """Per-block gross returns of the book (tickers x blocks in, blocks out) under a demeaning rule: 'eval' (each
    ticker's mean over the fold's blocks: PR-1.3 as written), 'none', or 'forward' (the mean of the fold's later
    blocks, independent of the positions taken before them; the fold's last block keeps its raw return)."""
    if how == "eval":
        dm = blocks - blocks.mean(axis=1, keepdims=True)
    elif how == "none":
        dm = blocks
    else:
        n_b = blocks.shape[1]
        csum = np.cumsum(blocks[:, ::-1], axis=1)[:, ::-1]
        later = np.zeros_like(blocks)
        later[:, :-1] = csum[:, 1:] / np.arange(n_b - 1, 0, -1)
        dm = blocks - later
    return (pos * dm).mean(axis=0)


def run_u1_chunk(task: dict[str, Any]) -> dict[str, Any]:
    """U1's block t test at the gross no-skill boundary under three demeanings, on the return designs' simulated
    paths and readouts (the light readout); no bootstrap."""
    design = DESIGNS[task["design"]]
    rng = np.random.default_rng(task["seed"])
    reps = task["reps"]
    pool, lookback, n_tick = design["pool"], design["lookback"], design["tickers"]
    n_days = lookback + pool + max(HORIZONS) + 2
    r, _s2, feats = simulate_garch(rng, reps, n_tick, n_days, design["rho"])
    t_end = lookback + np.arange(pool)
    out: list[dict[str, Any]] = []
    for rep in range(reps):
        feats_rows = feats[rep][:, t_end, :]
        rec: dict[str, Any] = {}
        for h in HORIZONS:
            y = targets(r[rep], lookback, pool, h)
            folds = fold_geometry(pool, lookback, h)
            preds, means = readout_forecasts(feats_rows, y, folds, READOUTS["light"])
            stats_h = {}
            for how in ("eval", "none", "forward"):
                vals = []
                for fold, p, m in zip(folds, preds, means):
                    starts = np.arange(fold["eval_start"], fold["eval_stop"], h)
                    pos = np.sign(p[:, starts - fold["eval_start"]] - m)
                    pos[pos == 0] = 1.0
                    vals.append(_u1_stat(y[:, starts], pos, how))
                v = np.concatenate(vals)
                stats_h[how] = float(v.mean() / (v.std(ddof=1) / math.sqrt(v.size)) > stats.t.ppf(0.95, v.size - 1))
            rec[str(h)] = stats_h
        out.append(rec)
    return {"task": {k: v for k, v in task.items() if k != "seed"}, "records": out}


def cmd_u1(args: argparse.Namespace) -> int:
    """Post hoc (DR-8): U1's size under three demeanings, to locate the over-rejection runs A and B showed. The line's
    probe, kept as it ran (its first block geometry, the light readout, seeds of its own) so that its stored outputs
    stay reproducible; superseded by the U1 fields ``revise`` and ``returns`` now write (in-fold blocks, both
    readouts, runs A and B's paths, four demeanings, a drift and a reversal check)."""
    prereg = C.check_prereg()
    tasks = []
    for d_idx, name in enumerate(DESIGNS):
        reps_total = args.reps if DESIGNS[name]["tickers"] < 20 else args.reps // 2
        chunk = 50
        for c_idx in range(math.ceil(reps_total / chunk)):
            n = min(chunk, reps_total - c_idx * chunk)
            tasks.append({"design": name, "reps": n, "seed": _seed(args.run, "u1probe", d_idx, c_idx), "run": args.run, "chunk": c_idx})
    started = time.time()
    results = _run_parallel(run_u1_chunk, tasks, args.procs)
    summary: dict[str, Any] = {}
    for name in DESIGNS:
        recs = [rec for res in results if res["task"]["design"] == name for rec in res["records"]]
        summary[name] = {str(h): {how: _rate([bool(rec[str(h)][how]) for rec in recs]) for how in ("eval", "none", "forward")} for h in HORIZONS}
    out = {"prereg": prereg, "activation": _activation_summary(), "run": args.run, "post_hoc": "DR-8: written and run after reading runs A and B's U1 sizes", "readout": "light", "summary": summary, "wall_seconds": time.time() - started}
    sha = C.write_json(SIM_OUT / f"u1probe_run{args.run}.json", out)
    C.log_line(f"sims u1probe run {args.run}: sha256 {sha[:16]}")
    return 0


# --- the model confidence set ---------------------------------------------------------------------------------------


def run_mcs_chunk(task: dict[str, Any]) -> dict[str, Any]:
    """Four forecasts of equal expected squared-error loss (the fold train mean plus independent persistent noise of
    one scale), the target y_h on the one-ticker look-back-64 design; the MCS's first-step p-value per horizon."""
    rng = np.random.default_rng(task["seed"])
    reps = task["reps"]
    pool, lookback = 1522, 64
    n_days = lookback + pool + max(HORIZONS) + 2
    r, _s2, _f = simulate_garch(rng, reps, 1, n_days, 0.0)
    records = []
    for rep in range(reps):
        rec: dict[str, Any] = {"rep": rep}
        for h in HORIZONS:
            y = targets(r[rep], lookback, pool, h)[0]
            folds = fold_geometry(pool, lookback, h)
            ye = np.concatenate([y[f["eval_start"] : f["eval_stop"]] for f in folds])
            means = np.concatenate([np.full(f["eval_stop"] - f["eval_start"], y[: f["train_end"]].mean()) for f in folds])
            scale = 0.1 * float(np.std(y))
            losses = np.vstack([(ye - means - _ar1_noise(rng, ye.size, scale) * 1.0) ** 2 for _ in range(4)])
            rel = losses[0] - losses.mean(axis=0)
            b = max(2.0 * h, 15.0, S.pw_block_length(rel)["b_sb"])
            res = mcs_first_p(losses, b, rng)
            rec[str(h)] = {"b": b, "p_first": res}
        records.append(rec)
    return {"task": {k: v for k, v in task.items() if k != "seed"}, "records": records}


def mcs_first_p(losses: np.ndarray, mean_block: float, rng: np.random.Generator) -> float:
    """The MCS's first equivalence test's p-value (T_max), with the fast stationary bootstrap (B = 2,000)."""
    boot = S.stationary_bootstrap_means_fast(losses, mean_block, BOOT_B, int(rng.integers(1, 2**31 - 1)))
    means = losses.mean(axis=1)
    d_bar = means - means.mean()
    d_star = boot - boot.mean(axis=1, keepdims=True)
    var = np.mean((d_star - d_bar) ** 2, axis=0)
    t_stat = d_bar / np.sqrt(var)
    t_star = np.max((d_star - d_bar) / np.sqrt(var), axis=1)
    return float(np.mean(t_star >= np.max(t_stat)))


def cmd_mcs(args: argparse.Namespace) -> int:
    prereg = C.check_prereg()
    tasks = []
    chunk = 25
    for c_idx in range(math.ceil(args.reps / chunk)):
        n = min(chunk, args.reps - c_idx * chunk)
        tasks.append({"reps": n, "seed": _seed(args.run, "mcs", 0, c_idx), "run": args.run, "chunk": c_idx})
    started = time.time()
    results = _run_parallel(run_mcs_chunk, tasks, args.procs)
    recs = [rec for res in results for rec in res["records"]]
    summary = {str(h): {"alpha_0.10": _rate([rec[str(h)]["p_first"] < 0.10 for rec in recs]), "alpha_0.05": _rate([rec[str(h)]["p_first"] < 0.05 for rec in recs]), "b_mean": float(np.mean([rec[str(h)]["b"] for rec in recs]))} for h in HORIZONS}
    out = {"prereg": prereg, "activation": _activation_summary(), "run": args.run, "seed_entropy": RUN_SEEDS.get(args.run), "reps": args.reps, "models": 4, "statistic": "T_max (Hansen, Lunde and Nason 2011), stationary bootstrap at PR-3.1's b, B 2,000", "summary": summary, "wall_seconds": time.time() - started}
    sha = C.write_json(SIM_OUT / f"mcs_run{args.run}.json", out)
    C.log_line(f"sims mcs run {args.run}: sha256 {sha[:16]}")
    return 0


# --- pooling the two runs and applying the decision rules ------------------------------------------------------------


def _pool_rates(a: dict[str, Any], b: dict[str, Any], level: float = 0.05) -> dict[str, Any]:
    """Pool two runs' rates (DR-1); SIZE-OK at the test's own ``level`` (DR-6 reads the model confidence set's 90% set
    at 0.10: the result review's finding R-6)."""
    n = a["n"] + b["n"]
    p = (a["p"] * a["n"] + b["p"] * b["n"]) / n
    p_dup = 0.5 * (a["p"] + b["p"])
    tol = 3.0 * math.sqrt(2.0 * p_dup * (1.0 - p_dup) / min(a["n"], b["n"])) if 0 < p_dup < 1 else 0.0
    return {"p": p, "n": n, "mc_se": math.sqrt(p * (1.0 - p) / n), "p_A": a["p"], "p_B": b["p"], "duplicated": abs(a["p"] - b["p"]) <= tol or (a["p"] == b["p"]), "dup_tolerance": tol, "level": level, "size_ok": p <= level + 2.0 * math.sqrt(level * (1.0 - level) / n)}


# The routes the decision rules name (DR-2's tie order: R2 at L_A, at L_B and at L_2h, the order DECISION_RULES.md
# lists R2's candidates in, then R1, then R3). L_2h entered the selection after the result review (decision E6,
# finding R-3); the large-b routes do not: the decision rules did not name them (post hoc, reported beside).
ADMITTED_ROUTES = ("R2_L_A", "R2_L_B", "R2_L_2h", "R1_nob", "R3_boot")


def cmd_summarize(args: argparse.Namespace) -> int:
    """Pool runs A and B (DR-1), choose the route per horizon for return targets (DR-2, DR-3), and read U1, U3, the
    MCS and E7 by their rules; write sims/size_summary.json."""
    prereg = C.check_prereg()
    load = {k: json.loads((SIM_OUT / f"{k}.json").read_text(encoding="utf-8")) for k in ("returns_runA", "returns_runB", "vol_runA", "vol_runB", "mcs_runA", "mcs_runB")}
    ra, rb = load["returns_runA"]["summary"], load["returns_runB"]["summary"]
    pooled: dict[str, Any] = {}
    for key in ra:
        if key not in rb:
            continue
        cell: dict[str, Any] = {}
        for ser in ("dtil", "f", "n"):
            routes = {}
            for route, vals in ra[key][ser].items():
                if not isinstance(vals, dict):
                    continue
                routes[route] = {m: _pool_rates(vals[m], rb[key][ser][route][m]) for m in vals if isinstance(vals[m], dict) and "p" in vals[m]}
            cell[ser] = routes
        cell["u1"] = {m: _pool_rates(v, rb[key]["u1"][m]) for m, v in ra[key]["u1"].items() if isinstance(v, dict) and "p" in v}
        if "e7" in ra[key] and "e7" in rb[key]:
            cell["e7"] = {m: _pool_rates(ra[key]["e7"][m], rb[key]["e7"][m]) for m in ("size_hc1", "size_nw")}
        pooled[key] = cell
    admitted = ADMITTED_ROUTES
    rulings: dict[str, Any] = {}
    for ser in ("dtil", "n", "f"):
        for readout in READOUTS:
            for h in HORIZONS:
                cells = {d: pooled.get(f"{d}|{readout}|{h}") for d in DESIGNS}
                cells = {d: c for d, c in cells.items() if c is not None}
                candidates = []
                for route in admitted:
                    sizes = [c[ser][route]["size"] for c in cells.values() if route in c[ser]]
                    powers = [c[ser][route]["power"] for c in cells.values() if route in c[ser] and "power" in c[ser][route]]
                    if not sizes:
                        continue
                    candidates.append({"route": route, "size_ok_all": all(s["size_ok"] for s in sizes), "duplicated_all": all(s["duplicated"] for s in sizes), "max_size": max(s["p"] for s in sizes), "min_power": min(p["p"] for p in powers) if powers else None, "min_power_se": max(p["mc_se"] for p in powers) if powers else None})
                ok = [c for c in candidates if c["size_ok_all"] and c["duplicated_all"]]
                if ok:
                    best = max(ok, key=lambda c: c["min_power"])
                    ties = [c for c in ok if best["min_power"] - c["min_power"] <= 2.0 * math.sqrt(2.0) * (c["min_power_se"] or 0.0)]
                    choice = min(ties, key=lambda c: admitted.index(c["route"]))
                    rule = "DR-2"
                else:
                    choice = min(candidates, key=lambda c: c["max_size"])
                    rule = "DR-3"
                rulings[f"{ser}|{readout}|{h}"] = {"choice": choice["route"], "rule": rule, "candidates": candidates}
    vol = {dgp: {"A": load["vol_runA"]["summary"].get(dgp), "B": load["vol_runB"]["summary"].get(dgp)} for dgp in ("garch", "sv")}
    u3 = {}
    for h in HORIZONS:
        a = vol["garch"]["A"]["per_h"][str(h)]
        b = vol["garch"]["B"]["per_h"][str(h)]
        u3[str(h)] = {k: _pool_rates(a[k], b[k]) for k in a if isinstance(a[k], dict) and "p" in a[k]}
    floor_choice = {}
    for method in ("m1", "m2"):
        worst = 0.0
        for dgp in ("garch", "sv"):
            for run in ("A", "B"):
                worst = max(worst, vol[dgp][run]["per_h"]["1"][f"{method}_rmse"])
        floor_choice[method] = worst
    chosen_floor = min(floor_choice, key=floor_choice.get)
    mcs = {str(h): {lvl: _pool_rates(load["mcs_runA"]["summary"][str(h)][lvl], load["mcs_runB"]["summary"][str(h)][lvl], float(lvl.split("_")[1])) for lvl in ("alpha_0.10", "alpha_0.05")} for h in HORIZONS}
    out = {"prereg": prereg, "activation": _activation_summary(), "decision_rules": C.rel(C.L2_TMP / "DECISION_RULES.md"), "decision_rules_sha256": C.sha256_file(C.L2_TMP / "DECISION_RULES.md"), "inputs": {k: C.sha256_file(SIM_OUT / f"{k}.json") for k in load}, "returns_pooled": pooled, "route_rulings": rulings, "u3_pooled": u3, "floor_dr9": {"worst_rmse_F1": floor_choice, "chosen": chosen_floor}, "floor_accuracy": vol, "mcs_pooled": mcs}
    sha = C.write_json(SIM_OUT / "size_summary.json", out)
    C.log_line(f"sims summarize: sha256 {sha[:16]}")
    print(f"size_summary.json {sha[:16]}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_fb = sub.add_parser("fixedb")
    p_fb.add_argument("--draws", type=int, default=100000)
    p_fb.add_argument("--run", default="A")
    p_cal = sub.add_parser("calibrate")
    p_cal.add_argument("--reps", type=int, default=2000)
    p_cal.add_argument("--procs", type=int, default=3)
    p_ret = sub.add_parser("returns")
    p_ret.add_argument("--run", required=True, choices=sorted(RUN_SEEDS))
    p_ret.add_argument("--reps", type=int, default=2000)
    p_ret.add_argument("--reps-t20", type=int, default=1000)
    p_ret.add_argument("--procs", type=int, default=3)
    p_ret.add_argument("--designs", nargs="*")
    p_vt = sub.add_parser("voltruth")
    p_vt.add_argument("--reps", type=int, default=400)
    p_vt.add_argument("--table-draws", type=int, default=100000)
    p_vol = sub.add_parser("vol")
    p_vol.add_argument("--run", required=True, choices=sorted(RUN_SEEDS))
    p_vol.add_argument("--reps", type=int, default=1000)
    p_vol.add_argument("--reps-sv", type=int, default=500)
    p_vol.add_argument("--procs", type=int, default=3)
    p_mcs = sub.add_parser("mcs")
    p_mcs.add_argument("--run", required=True, choices=sorted(RUN_SEEDS))
    p_mcs.add_argument("--reps", type=int, default=1000)
    p_mcs.add_argument("--procs", type=int, default=3)
    sub.add_parser("summarize")
    p_u1 = sub.add_parser("u1")
    p_u1.add_argument("--run", required=True, choices=sorted(RUN_SEEDS))
    p_u1.add_argument("--reps", type=int, default=2000)
    p_u1.add_argument("--procs", type=int, default=2)
    p_rev = sub.add_parser("revise")
    p_rev.add_argument("--run", required=True, choices=("A", "B"))
    p_rev.add_argument("--procs", type=int, default=4)
    args = parser.parse_args(argv)
    commands = {"fixedb": cmd_fixedb, "calibrate": cmd_calibrate, "returns": cmd_returns, "voltruth": cmd_voltruth, "vol": cmd_vol, "mcs": cmd_mcs, "summarize": cmd_summarize, "u1": cmd_u1, "revise": cmd_revise}
    return commands[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
