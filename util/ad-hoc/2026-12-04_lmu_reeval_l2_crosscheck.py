#!/usr/bin/env python3
"""
Line L2 part A (the D4 rulings): every statistic of 2026-12-04_lmu_reeval_l2_stats.py computed a second time by an
independent implementation, so the size simulations rest on checked machinery (plan Part 4.4's duplication rule).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-04
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L2 part A: plan Part 4.4)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-04_lmu_reeval_l2_stats.py; tmp/reeval/l2/venv_freeze.txt (the isolated environment)

Two parts, one per interpreter:

``env``   under /opt/miniforge3/envs/JuniperCascor1/bin/python -B (activate() first): the study harness's own
          ``newey_west_t`` against this line's Bartlett t; the numba stationary bootstrap against the numpy one; the
          noise-floor closed forms against Monte Carlo.
``venv``  under tmp/reeval/venvs/l2_check/bin/python -I -B (statsmodels and arch, never installed into a conda
          environment): the Bartlett long-run variance against statsmodels' ``cov_hac``; Politis and White's block
          length against arch's ``optimal_block_length``; the stationary bootstrap's variance against arch's
          ``StationaryBootstrap``; the model confidence set's first p-value against arch's ``MCS``; the GARCH(1,1)-t
          likelihood fit against arch's ``arch_model``.

Each part writes reports/2026-12-03_lmu-skill-reevaluation/l2/crosscheck_<part>.json with every comparison, its
tolerance and its verdict, and the pre-registration's sha256 (refusing on a mismatch).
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
for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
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


def _series_bank(np: Any, seed: int) -> dict[str, Any]:
    """Test series: white noise, AR(1) at 0.5 and 0.9, an MA(20) (an overlapping 21-session sum), a GARCH-like
    heteroskedastic series and a squared-error loss differential with a persistent forecast."""
    rng = np.random.default_rng(seed)
    n = 1265
    e = rng.standard_normal(n + 400)
    bank = {"white": e[:n].copy()}
    for phi in (0.5, 0.9):
        x = np.zeros(n + 400)
        for t in range(1, n + 400):
            x[t] = phi * x[t - 1] + e[t]
        bank[f"ar1_{phi}"] = x[400:]
    bank["ma20"] = np.convolve(e, np.ones(21), mode="valid")[:n]
    s2 = np.ones(n + 400)
    r = np.zeros(n + 400)
    z = rng.standard_t(5, n + 400) * math.sqrt(3.0 / 5.0)
    for t in range(1, n + 400):
        s2[t] = 0.02 + 0.08 * r[t - 1] ** 2 + 0.90 * s2[t - 1]
        r[t] = math.sqrt(s2[t]) * z[t]
    bank["garch"] = r[400:]
    f = np.zeros(n + 400)
    for t in range(1, n + 400):
        f[t] = 0.97 * f[t - 1] + 0.05 * rng.standard_normal()
    y = r[400:]
    bank["lossdiff"] = y**2 - (y - f[400:]) ** 2
    return bank


def part_env() -> dict[str, Any]:
    pinned = _load("lmu_reeval_pinned_env", "2026-12-03_lmu_reeval_pinned_env.py")
    activation = pinned.activate(prereg_path=str(C.PREREG_PATH), prereg_sha256=C.PREREG_SHA256, blas_threads="1")
    import numpy as np

    S = _load("lmu_reeval_l2_stats", "2026-12-04_lmu_reeval_l2_stats.py")
    harness = pinned.load_harness()
    bank = _series_bank(np, 20261204)
    checks: list[dict[str, Any]] = []
    for name, x in bank.items():
        t_h, lag_h = harness.newey_west_t(x)
        lrv = float(S.bartlett_lrv(S.acov(x, lag_h), lag_h))
        mine = float(x.mean() / math.sqrt(lrv / x.size))
        checks.append({"check": "harness newey_west_t vs this line's Bartlett t at the harness rule's lag", "series": name, "lag": lag_h, "harness": t_h, "mine": mine, "abs_diff": abs(t_h - mine), "tol": 1e-9, "pass": abs(t_h - mine) <= 1e-9 and lag_h == S.harness_rule_lag(x.size)})
        for lag in (15, 47):
            t_h2, _ = harness.newey_west_t(x, lag)
            mine2 = float(x.mean() / math.sqrt(float(S.bartlett_lrv(S.acov(x, lag), lag)) / x.size))
            checks.append({"check": "harness newey_west_t vs this line's Bartlett t", "series": name, "lag": lag, "harness": t_h2, "mine": mine2, "abs_diff": abs(t_h2 - mine2), "tol": 1e-9, "pass": abs(t_h2 - mine2) <= 1e-9})
    reps = 20000
    for name in ("white", "ar1_0.5", "ma20"):
        x = bank[name]
        for b in (15.0, 42.0):
            fast = S.stationary_bootstrap_means_fast(x, b, reps, 11)[:, 0]
            slow = S.stationary_bootstrap_means(x, b, reps, np.random.default_rng(12))[:, 0]
            ratio = float(fast.std() / slow.std())
            tol = 3.0 * math.sqrt(2.0) / math.sqrt(2.0 * reps) * 2.0
            checks.append({"check": "numba vs numpy stationary bootstrap: sd of resampled means", "series": name, "b": b, "sd_numba": float(fast.std()), "sd_numpy": float(slow.std()), "ratio": ratio, "tol_ratio": tol, "pass": abs(ratio - 1.0) <= tol, "mean_numba_minus_sample": float(fast.mean() - x.mean()), "mean_numpy_minus_sample": float(slow.mean() - x.mean())})
    rng = np.random.default_rng(5)
    for nu in (4.0, 5.0, 8.0, math.inf):
        z = rng.standard_normal(2_000_000) if not math.isfinite(nu) else rng.standard_t(nu, 2_000_000) * math.sqrt((nu - 2.0) / nu)
        mc = float(-np.mean(np.log(z**2)))
        se = float(np.std(np.log(z**2)) / math.sqrt(z.size))
        closed = S.floor_h1(nu)
        checks.append({"check": "F_1 closed form -E ln z^2 vs Monte Carlo", "nu": nu, "closed": closed, "mc": mc, "mc_se": se, "pass": abs(closed - mc) <= 4.0 * se})
        var_mc = float(np.var(np.log(z**2)))
        var_closed = S.std_t_log_sq_var(nu)
        checks.append({"check": "Var(ln z^2) closed form vs Monte Carlo", "nu": nu, "closed": var_closed, "mc": var_mc, "pass": abs(var_closed - var_mc) <= 0.02 * var_closed + 0.02})
        if math.isfinite(nu):
            back = S.nu_from_log_sq_var(var_closed)
            checks.append({"check": "nu round trip through Var(ln z^2)", "nu": nu, "back": back, "pass": abs(back - nu) <= 1e-6 * nu})
    for h in (1, 2, 5, 21, 63):
        z = rng.standard_normal((400_000, h))
        eta = np.mean(z**2, axis=1)
        mc = float(-np.mean(np.log(eta)))
        se = float(np.std(np.log(eta)) / math.sqrt(eta.size))
        checks.append({"check": "Gaussian floor ln(h/2) - psi(h/2) vs Monte Carlo", "h": h, "closed": S.floor_gauss(h), "mc": mc, "mc_se": se, "pass": abs(S.floor_gauss(h) - mc) <= 4.0 * se})
    t_len, h = 1207, 63
    direct = math.sqrt((t_len + 1 - 2 * h + h * (h - 1) / t_len) / t_len)
    checks.append({"check": "HLN factor", "value": S.hln_factor(t_len, h), "direct": direct, "pass": abs(S.hln_factor(t_len, h) - direct) < 1e-15})
    keep = ("activated_utc", "interpreter", "packages", "pins_verified", "prereg", "thread_env", "blas")
    return {"part": "env", "activation": {k: activation.get(k) for k in keep if k in activation}, "checks": checks}


def part_venv() -> dict[str, Any]:
    import numpy as np
    import statsmodels.api as sm
    from arch import arch_model
    from arch.bootstrap import MCS, StationaryBootstrap, optimal_block_length
    from statsmodels.stats.sandwich_covariance import cov_hac

    S = _load("lmu_reeval_l2_stats", "2026-12-04_lmu_reeval_l2_stats.py")
    bank = _series_bank(np, 20261204)
    checks: list[dict[str, Any]] = []
    for name, x in bank.items():
        res = sm.OLS(x, np.ones_like(x)).fit()
        for lag in (1, 7, 15, 47, 126):
            v_sm = float(cov_hac(res, nlags=lag, use_correction=False)[0, 0]) * x.size
            v_me = float(S.bartlett_lrv(S.acov(x, lag), lag))
            checks.append({"check": "Bartlett long-run variance vs statsmodels cov_hac", "series": name, "lag": lag, "statsmodels": v_sm, "mine": v_me, "rel_diff": abs(v_sm - v_me) / abs(v_sm), "tol": 1e-9, "pass": abs(v_sm - v_me) / abs(v_sm) <= 1e-9})
        b_arch = float(optimal_block_length(x)["stationary"].iloc[0])
        b_me = float(S.pw_block_length(x)["b_sb"])
        checks.append({"check": "Politis-White stationary block length vs arch optimal_block_length", "series": name, "arch": b_arch, "mine": b_me, "rel_diff": abs(b_arch - b_me) / b_arch, "tol": 0.10, "pass": abs(b_arch - b_me) / b_arch <= 0.10})
    reps = 20000
    for name in ("white", "ar1_0.5", "ma20"):
        x = bank[name]
        for b in (15.0, 42.0):
            bs = StationaryBootstrap(b, x, seed=np.random.default_rng(21))
            arch_means = np.asarray(bs.apply(np.mean, reps)).ravel()
            me = S.stationary_bootstrap_means(x, b, reps, np.random.default_rng(22))[:, 0]
            ratio = float(me.std() / arch_means.std())
            tol = 3.0 * math.sqrt(2.0) / math.sqrt(2.0 * reps) * 2.0
            checks.append({"check": "stationary bootstrap sd of resampled means vs arch StationaryBootstrap", "series": name, "b": b, "sd_arch": float(arch_means.std()), "sd_mine": float(me.std()), "ratio": ratio, "tol_ratio": tol, "pass": abs(ratio - 1.0) <= tol})
    rng = np.random.default_rng(31)
    for case, shift in (("equal", 0.0), ("one_worse", 0.15)):
        y = bank["garch"]
        losses = []
        for k in range(4):
            noise = np.zeros(y.size)
            e = rng.standard_normal(y.size)
            for t in range(1, y.size):
                noise[t] = 0.97 * noise[t - 1] + 0.05 * e[t]
            losses.append((y - noise) ** 2 + (shift if k == 3 else 0.0))
        loss_mat = np.vstack(losses)
        mine = S.mcs_tmax(loss_mat, 20.0, 5000, np.random.default_rng(32))
        mcs = MCS(loss_mat.T, size=0.10, reps=5000, block_size=20, method="max", bootstrap="stationary", seed=np.random.default_rng(33))
        mcs.compute()
        p_arch = mcs.pvalues.iloc[:, 0].sort_values()
        first_arch = float(p_arch.iloc[0])
        checks.append({"check": "MCS first p-value (T_max) vs arch MCS", "case": case, "mine": mine["first_pvalue"], "arch": first_arch, "abs_diff": abs(mine["first_pvalue"] - first_arch), "tol": 0.03, "pass": abs(mine["first_pvalue"] - first_arch) <= 0.03, "mine_first_eliminated": mine["elimination_order"][0], "arch_first_eliminated": str(p_arch.index[0])})
    r = bank["garch"] * 0.018
    fit = arch_model(r * 100.0, mean="Zero", vol="GARCH", p=1, q=1, dist="t").fit(disp="off")
    mine = S.floor_m2(r)
    checks.append({"check": "GARCH(1,1)-t ML fit vs arch arch_model", "arch_nu": float(fit.params["nu"]), "mine_nu": mine["nu"], "arch_alpha": float(fit.params["alpha[1]"]), "mine_alpha": mine["alpha"], "arch_beta": float(fit.params["beta[1]"]), "mine_beta": mine["beta"], "pass": abs(float(fit.params["nu"]) - mine["nu"]) <= 0.10 * float(fit.params["nu"]) and abs(float(fit.params["beta[1]"]) - mine["beta"]) <= 0.02})
    import arch
    import statsmodels

    return {"part": "venv", "packages": {"numpy": np.__version__, "statsmodels": statsmodels.__version__, "arch": arch.__version__}, "checks": checks}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="independent re-computation of the L2 statistics")
    parser.add_argument("part", choices=("env", "venv"))
    args = parser.parse_args(argv)
    prereg = C.check_prereg()
    started = time.time()
    out = part_env() if args.part == "env" else part_venv()
    out["prereg"] = prereg
    out["wall_seconds"] = time.time() - started
    out["all_pass"] = all(c["pass"] for c in out["checks"])
    sha = C.write_json(C.OUT / f"crosscheck_{args.part}.json", out)
    failed = [c for c in out["checks"] if not c["pass"]]
    C.log_line(f"crosscheck {args.part}: {len(out['checks'])} checks, {len(failed)} failed, sha256 {sha[:16]}")
    for c in failed:
        print("FAILED", json.dumps(c, default=str)[:400])
    print(f"crosscheck {args.part}: {len(out['checks'])} checks, {len(failed)} failed")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
