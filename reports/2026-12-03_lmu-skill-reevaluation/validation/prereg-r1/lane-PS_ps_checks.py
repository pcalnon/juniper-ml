#!/usr/bin/env python3
"""
Lane PS numeric checks for the review of the Phase-1 pre-registration (prereg_v0_1_frozen.md).

Project: juniper-ml
Sub-Project: LMU skill-study reevaluation arc -- pre-registration review round 1, lane PS
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- review evidence (re-derivations of Part 1.3 / Part 2 formulas and of Part 3's inference rules)

Reads no LD, L0 or L1 result and no study data: every input is a number already printed in the frozen file, the plan
(notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md, Part 3.3) or the study
(notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md), or a seeded simulation.

Run:  PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B ps_checks.py
Writes ps_checks_out.json beside this file.
"""

from __future__ import annotations

import json
import math
import os

import numpy as np
from scipy import stats

OUT: dict = {}
HERE = os.path.dirname(os.path.abspath(__file__))
SIG = 0.018  # the frozen file's illustrative daily sd (1.8%)
C = 0.0010  # 10 bp per round trip
GRID = [1, 2, 3, 5, 10, 21, 42, 63]


def section(name: str) -> None:
    print("\n" + "=" * 100 + "\n" + name + "\n" + "=" * 100)


# ---------------------------------------------------------------------------------------------------------------------
# A. U1's SESOI: the frozen formula, the exact elliptical gross P&L, the flip rate, the corrected table
# ---------------------------------------------------------------------------------------------------------------------
section("A. SESOI_U1: frozen formula vs exact gross P&L of a sign rule")


def m_h(h: int) -> float:
    return SIG * math.sqrt(h) * math.sqrt(2.0 / math.pi)  # E|y_h| for a zero-mean normal y_h


rows = []
for h in GRID:
    m = m_h(h)
    doc = math.sin(math.pi * C / (2 * m)) ** 2  # PR-2.1 as written
    exact_q1 = (C / m) ** 2  # exact elliptical gross rho*m_h, one position change per block
    exact_q05 = (C / (2 * m)) ** 2  # exact gross, signs independent across blocks (flip rate 1/2)
    rows.append({"h": h, "m_h": m, "doc": doc, "exact_one_change_per_block": exact_q1, "exact_flip_rate_half": exact_q05, "doc_over_exact_q1": doc / exact_q1, "doc_over_exact_q05": doc / exact_q05})
    print(f"h={h:3d} m_h={m:.5f}  doc sin^2={doc:.6f}  exact(q=1)={exact_q1:.6f}  exact(q=1/2)={exact_q05:.7f}  doc/exact(q=1)={doc / exact_q1:.3f}  doc/exact(q=1/2)={doc / exact_q05:.2f}")
OUT["A_u1_table"] = rows

# Monte Carlo: E[sign(x) y] / E|y| = rho for bivariate normal AND for an elliptical t(5) pair; compare with (2/pi) arcsin(rho)
rng = np.random.default_rng(20261203)
mc = []
for rho in (0.02, 0.05, 0.10, 0.20):
    n = 4_000_000
    z1 = rng.standard_normal(n)
    z2 = rho * z1 + math.sqrt(1 - rho**2) * rng.standard_normal(n)
    gross_n = float(np.mean(np.sign(z1) * z2) / np.mean(np.abs(z2)))
    w = np.sqrt(5.0 / rng.chisquare(5, n))  # common mixing variable: an elliptical bivariate t(5)
    t1, t2 = z1 * w, z2 * w
    gross_t = float(np.mean(np.sign(t1) * t2) / np.mean(np.abs(t2)))
    agree = float(np.mean(np.sign(z1) == np.sign(z2)))
    approx = 2 * agree - 1  # the frozen file's m_h (2p - 1) / m_h
    mc.append({"rho": rho, "gross_over_m_normal": gross_n, "gross_over_m_t5": gross_t, "two_p_minus_1": approx, "two_over_pi_arcsin": 2 / math.pi * math.asin(rho)})
    print(f"rho={rho:.2f}: E[sign(x)y]/E|y| normal={gross_n:.4f} t5={gross_t:.4f} (exact rho);  2p-1={approx:.4f} (frozen file's approximation, ~(2/pi) rho)")
OUT["A_gross_mc"] = mc

# Flip rate of an i.i.d. sign: 1/2. Break-even simulation of a long/short sign rule at h=1 with costs on every change
n = 2_000_000
for rho in (C / m_h(1), C / (2 * m_h(1)), math.sin(math.pi * C / (2 * m_h(1)))):
    x = rng.standard_normal(n)
    y = (rho * x + math.sqrt(1 - rho**2) * rng.standard_normal(n)) * SIG
    s = np.sign(x)
    changes = np.concatenate([[1.0], (s[1:] != s[:-1]).astype(float)])
    net = s * y - C * changes
    print(f"  h=1 sim: rho={rho:.4f} (R2 {rho * rho:.5f}) flip rate={changes.mean():.3f} net mean per block={net.mean() * 1e4:+.3f} bp (se {net.std() / math.sqrt(n) * 1e4:.3f} bp)")
    OUT.setdefault("A_breakeven_sim", []).append({"rho": rho, "R2": rho * rho, "flip_rate": float(changes.mean()), "net_mean_bp": float(net.mean() * 1e4), "se_bp": float(net.std() / math.sqrt(n) * 1e4)})

# where U1 and U2 cross, under each U1 formula
section("B. SESOI_U2: the identity and the table; where U1 and U2 cross")


def u2(h: int) -> float:
    s2 = 0.25 * h / 252
    ds2 = 0.11 * h / 252
    return ds2 / (1 + s2 + ds2)


for h in GRID:
    r2 = u2(h)
    s2 = 0.25 * h / 252
    back = r2 * (1 + s2) / (1 - r2)  # the plan's identity, DeltaS2 = R2 (1 + S^2) / (1 - R2)
    print(f"h={h:3d} SESOI_U2={r2:.6f}  identity gives DeltaS2={back:.7f} (target {0.11 * h / 252:.7f})")
    OUT.setdefault("B_u2", []).append({"h": h, "sesoi_u2": r2, "identity_back": back})
for name, f in (("doc", lambda h: math.sin(math.pi * C / (2 * m_h(h))) ** 2), ("exact q=1", lambda h: (C / m_h(h)) ** 2), ("exact q=1/2", lambda h: (C / (2 * m_h(h))) ** 2)):
    hs = np.linspace(1, 63, 6201)
    diff = np.array([f(h) - u2(h) for h in hs])
    cross = hs[np.argmax(diff < 0)] if (diff < 0).any() else None
    print(f"U1 ({name}) falls below U2 at h ~ {cross:.2f}" if cross is not None else f"U1 ({name}) never below U2")
    OUT.setdefault("B_cross", {})[name] = None if cross is None else float(cross)

# ---------------------------------------------------------------------------------------------------------------------
# C. PR-1.2e: Newey-West (Bartlett) at lag h on an h-overlapping target
# ---------------------------------------------------------------------------------------------------------------------
section("C. Bartlett HAC at the PR-1.2e floor (lag = h) on an MA(h-1) overlapping sum")


def bartlett_ratio(h: int, lag: int) -> float:
    g = np.array([h - k for k in range(h)], dtype=float)  # autocovariances of a sum of h iid unit variables
    est = g[0] + 2 * sum((1 - k / (lag + 1)) * g[k] for k in range(1, min(h, lag + 1)))
    return est / (h * h)


for h in (5, 21, 63):
    for lag in (h, 2 * h, 3 * h):
        r = bartlett_ratio(h, lag)
        print(f"h={h:3d} lag={lag:3d}: plim(Bartlett LRV)/LRV={r:.3f}  -> t inflated x{1 / math.sqrt(r):.3f}; one-sided nominal 5% -> asymptotic size {1 - stats.norm.cdf(1.645 * math.sqrt(r)):.3f}")
        OUT.setdefault("C_bartlett_plim", []).append({"h": h, "lag": lag, "ratio": r, "asym_size": float(1 - stats.norm.cdf(1.645 * math.sqrt(r)))})


def nw_t(x: np.ndarray, lag: int) -> np.ndarray:
    """Row-wise Newey-West t of the mean (x: reps x T), the harness's newey_west_t formula vectorised."""
    t_len = x.shape[1]
    xc = x - x.mean(axis=1, keepdims=True)
    var = np.einsum("ij,ij->i", xc, xc) / t_len
    for k in range(1, lag + 1):
        w = 1.0 - k / (lag + 1.0)
        var = var + 2.0 * w * np.einsum("ij,ij->i", xc[:, k:], xc[:, :-k]) / t_len
    return x.mean(axis=1) / np.sqrt(np.maximum(var, 1e-300) / t_len)


T = 1080
reps = 4000
for h in (21, 63):
    e = rng.standard_normal((reps, T + h - 1))
    cs = np.cumsum(np.concatenate([np.zeros((reps, 1)), e], axis=1), axis=1)
    y = cs[:, h:] - cs[:, :-h]  # overlapping h-sums, mean 0 (the null)
    res = {"h": h, "T": T, "reps": reps}
    for lag in (h, 2 * h):
        t = nw_t(y, lag)
        res[f"size_nw_lag{lag}"] = float(np.mean(t > 1.645))
    nono = y[:, ::h]
    n_blocks = nono.shape[1]
    tt = nono.mean(axis=1) / (nono.std(axis=1, ddof=1) / math.sqrt(n_blocks))
    res["n_nonoverlap_blocks"] = n_blocks
    res["size_nonoverlap_t_crit"] = float(np.mean(tt > stats.t.ppf(0.95, n_blocks - 1)))
    res["size_nonoverlap_normal_crit"] = float(np.mean(tt > 1.645))
    print(f"h={h}: one-sided nominal 0.05 null rejection: NW lag h {res[f'size_nw_lag{h}']:.3f}, NW lag 2h {res[f'size_nw_lag{2 * h}']:.3f}; non-overlapping ({n_blocks} blocks) t-crit {res['size_nonoverlap_t_crit']:.3f}, normal-crit {res['size_nonoverlap_normal_crit']:.3f}  (MC se ~{math.sqrt(0.05 * 0.95 / reps):.3f})")
    OUT.setdefault("C_mc_size", []).append(res)

# ---------------------------------------------------------------------------------------------------------------------
# D. PR-3.1: stationary block bootstrap with mean block length h (and 7) on an h-overlapping / persistent series
# ---------------------------------------------------------------------------------------------------------------------
section("D. Stationary bootstrap: share of the long-run variance it captures; one-sided 95% bound's false-positive rate")


def sb_ratio_from_acf(acf: np.ndarray, b: float) -> float:
    """Politis-Romano: the stationary bootstrap's variance of the mean ~ sum_k (1 - 1/b)^|k| gamma_k (k << n)."""
    k = np.arange(len(acf))
    w = (1 - 1 / b) ** k
    return float((acf[0] + 2 * np.sum(w[1:] * acf[1:])) / (acf[0] + 2 * np.sum(acf[1:])))


for h in (5, 21, 63):
    acf = np.array([h - k for k in range(h)], dtype=float)
    for b in (h, 2 * h, 4 * h):
        r = sb_ratio_from_acf(acf, b)
        print(f"h={h:3d} mean block {b:3d}: SB variance / LRV = {r:.3f} (t inflated x{1 / math.sqrt(r):.3f})")
        OUT.setdefault("D_sb_ratio_overlap", []).append({"h": h, "b": b, "ratio": r})

# a persistent loss differential like the study's volatility control (F.1: ACF(1) up to 0.68, ACF(20) 0.06 to 0.13):
# two AR(1) components fitted to ACF(1) = 0.68 and ACF(20) = 0.10 with the slow root 0.95
a_slow = 0.10 / 0.95**20
phi_fast = (0.68 - a_slow * 0.95) / (1 - a_slow)
kk = np.arange(0, 4000)
acf_v = (1 - a_slow) * phi_fast**kk + a_slow * 0.95**kk
acf_v[0] = 1.0
lrv = acf_v[0] + 2 * acf_v[1:].sum()
bart7 = (acf_v[0] + 2 * sum((1 - k / 8) * acf_v[k] for k in range(1, 8))) / lrv
bart15 = (acf_v[0] + 2 * sum((1 - k / 16) * acf_v[k] for k in range(1, 16))) / lrv
bart30 = (acf_v[0] + 2 * sum((1 - k / 31) * acf_v[k] for k in range(1, 31))) / lrv
sb7 = sb_ratio_from_acf(acf_v, 7)
sb30 = sb_ratio_from_acf(acf_v, 30)
print(f"volatility-like loss differential (ACF1 {acf_v[1]:.2f}, ACF20 {acf_v[20]:.2f}): Bartlett lag 7 captures {bart7:.2f} of the LRV, lag 15 {bart15:.2f}, lag 30 {bart30:.2f}; stationary bootstrap block 7 {sb7:.2f}, block 30 {sb30:.2f}")
OUT["D_vol_like"] = {"acf1": float(acf_v[1]), "acf20": float(acf_v[20]), "bartlett7": bart7, "bartlett15": bart15, "bartlett30": bart30, "sb7": sb7, "sb30": sb30}


def sb_indices(rng_: np.random.Generator, n: int, b: float, n_boot: int) -> np.ndarray:
    p = 1.0 / b
    idx = np.empty((n_boot, n), dtype=np.int64)
    idx[:, 0] = rng_.integers(0, n, n_boot)
    new = rng_.random((n_boot, n)) < p
    starts = rng_.integers(0, n, (n_boot, n))
    for t in range(1, n):
        idx[:, t] = np.where(new[:, t], starts[:, t], (idx[:, t - 1] + 1) % n)
    return idx


# false-positive rate of the percentile one-sided 95% lower bound on a mean-zero h-overlapping series
fp = {}
h = 21
T2 = 1080
n_rep, n_boot = 300, 400
for b in (h, 2 * h):
    hits = 0
    for _ in range(n_rep):
        e = rng.standard_normal(T2 + h - 1)
        cs = np.concatenate([[0.0], np.cumsum(e)])
        y = cs[h:] - cs[:-h]
        idx = sb_indices(rng, T2, b, n_boot)
        bm = y[idx].mean(axis=1)
        if np.quantile(bm, 0.05) > 0:
            hits += 1
    fp[f"b={b}"] = hits / n_rep
print(f"h=21, T=1080: P(one-sided 95% percentile lower bound > 0 | true mean 0): {fp}  (nominal 0.05; MC se ~{math.sqrt(0.05 * 0.95 / n_rep):.3f})")
OUT["D_sb_false_positive_h21"] = fp

# ---------------------------------------------------------------------------------------------------------------------
# E. PR-3.3: a variance-only correction reaches SUPPORTED
# ---------------------------------------------------------------------------------------------------------------------
section("E. Variance removal read as 'restoring skill' (PR-3.3 SUPPORTED)")
n_dates = 1265
y = stats.t.rvs(df=5, size=n_dates, random_state=rng) * SIG / math.sqrt(5 / 3)  # heavy-tailed, no signal
m = float(np.mean(stats.t.rvs(df=5, size=1000, random_state=rng) * SIG / math.sqrt(5 / 3)))  # a train mean
pred_asrun = m + rng.standard_normal(n_dates) * SIG * 0.40  # variance only: R2 vs train mean ~ -0.16 (row (d)'s level)
pred_corr = m + rng.standard_normal(n_dates) * SIG * 0.12  # less variance, still no signal: R2 ~ -0.014


def r2_vs_train_mean(yv, pv, mv):
    return 1 - np.sum((yv - pv) ** 2, axis=-1) / np.sum((yv - mv) ** 2, axis=-1)


r2a = float(r2_vs_train_mean(y, pred_asrun, m))
r2c = float(r2_vs_train_mean(y, pred_corr, m))
idx = sb_indices(rng, n_dates, 7, 2000)
dboot = r2_vs_train_mean(y[idx], pred_corr[idx], m) - r2_vs_train_mean(y[idx], pred_asrun[idx], m)
dplus = np.maximum(r2_vs_train_mean(y[idx], pred_corr[idx], m), 0) - np.maximum(r2_vs_train_mean(y[idx], pred_asrun[idx], m), 0)
res_e = {"r2_asrun": r2a, "r2_corrected": r2c, "delta": r2c - r2a, "delta_lb95": float(np.quantile(dboot, 0.05)), "delta_plus": max(r2c, 0) - max(r2a, 0), "delta_plus_90ci": [float(np.quantile(dplus, 0.05)), float(np.quantile(dplus, 0.95))]}
print(json.dumps(res_e, indent=1))
print("-> PR-3.3 as written: lower bound > 0 and Delta >> any m_u (m_u <= SESOI <= 0.0119): SUPPORTED, though neither forecast has any skill.")
OUT["E_variance_only"] = res_e

# ---------------------------------------------------------------------------------------------------------------------
# F. U1: demeaning by the fold's TRAIN mean credits drift; size of the U1 test for a no-skill, sign-biased rule
# ---------------------------------------------------------------------------------------------------------------------
section("F. U1 metric: a constant long position, stationary returns, five expanding folds over six blocks")
P = 1296  # pool rows per ticker ~ the study's 1,265 to 1,295 eval dates / (5/6) is larger; any P gives the same ratio
blk = P // 6
n_rep = 20000
rej_train, rej_both = 0, 0
rej_eval = 0
rho_pool = 0.44
for r in range(n_rep):
    # two disjoint five-ticker pools over the same dates (C1 and C2 share 2015-2022): equal-weight portfolios
    mkt = rng.standard_normal(P)
    pools = []
    for _ in range(2):
        idio = rng.standard_normal((5, P))
        ret = (math.sqrt(rho_pool) * mkt[None, :] + math.sqrt(1 - rho_pool) * idio) * SIG
        pools.append(ret.mean(axis=0))
    passed = []
    for port in pools:
        pnl_t, pnl_e = [], []
        for k in range(5):
            train = port[: (k + 1) * blk]
            ev = port[(k + 1) * blk : (k + 2) * blk]
            pnl_t.append(ev - train.mean())  # PR-1.3 as written: returns demeaned by the fold's train mean, s = +1
            pnl_e.append(ev - ev.mean())  # demeaned by the eval block's own mean
        pt = np.concatenate(pnl_t)
        pe = np.concatenate(pnl_e)
        tstat = pt.mean() / (pt.std(ddof=1) / math.sqrt(len(pt)))
        te = pe.mean() / (pe.std(ddof=1) / math.sqrt(len(pe)))
        passed.append(tstat > 1.645)
        rej_eval += te > 1.645
    rej_train += passed[0]
    rej_both += passed[0] and passed[1]
res_f = {"size_single_pool_train_mean_demeaned": rej_train / n_rep, "p_both_C1_C2_pass": rej_both / n_rep, "independent_would_be": (rej_train / n_rep) ** 2, "size_eval_mean_demeaned": rej_eval / (2 * n_rep), "theory_t_sd": math.sqrt((5 / 6) * (6 / 5 + (6 / 25) * sum(1 / k for k in range(1, 6))))}
print(json.dumps(res_f, indent=1))
OUT["F_u1_drift"] = res_f

# ---------------------------------------------------------------------------------------------------------------------
# G. QLIKE forms
# ---------------------------------------------------------------------------------------------------------------------
section("G. QLIKE: the ratio needs a positive loss; a zero proxy breaks the normalised form")
r2_proxy = np.array([4e-4, 1e-4, 9e-4, 2.5e-4])
f_model = np.array([3.5e-4, 3.0e-4, 3.0e-4, 3.0e-4])
f_base = np.array([3.0e-4, 3.0e-4, 3.0e-4, 3.0e-4])
unnorm = lambda f, r: np.log(f) + r / f  # noqa: E731 - the common "log h + r/h" form
norm = lambda f, r: r / f - np.log(r / f) - 1  # noqa: E731 - Patton's normalised form, >= 0
um, ub = unnorm(f_model, r2_proxy).mean(), unnorm(f_base, r2_proxy).mean()
nm, nb = norm(f_model, r2_proxy).mean(), norm(f_base, r2_proxy).mean()
print(f"unnormalised: model {um:.4f} base {ub:.4f} ratio {um / ub:.4f} (model better? {um < ub}; ratio < 1? {um / ub < 1})")
print(f"normalised:   model {nm:.4f} base {nb:.4f} ratio {nm / nb:.4f}; difference identical in both forms: {um - ub:.6f} vs {nm - nb:.6f}")
with np.errstate(divide="ignore"):
    print(f"normalised QLIKE at a zero proxy (y_1 = 0, a flat close): {norm(np.array([3e-4]), np.array([0.0]))[0]}")
OUT["G_qlike"] = {"unnorm_model": float(um), "unnorm_base": float(ub), "unnorm_ratio": float(um / ub), "norm_ratio": float(nm / nb), "diff_unnorm": float(um - ub), "diff_norm": float(nm - nb)}

# ---------------------------------------------------------------------------------------------------------------------
# H. PR-2.3 mappings: fitted-model statistics vs the population R2 that SESOI and T1.2 use; the hit-rate map on drift
# ---------------------------------------------------------------------------------------------------------------------
section("H. Mapped statistics of a FITTED forecast vs the population R2")
p, n_tr, n_ev, r2_pop = 15, 1000, 1000, 0.01
beta = np.zeros(p)
beta[0] = math.sqrt(r2_pop / (1 - r2_pop))
oos, ic2, hit_map = [], [], []
for _ in range(2000):
    Xtr = rng.standard_normal((n_tr, p))
    Xev = rng.standard_normal((n_ev, p))
    ytr = Xtr @ beta + rng.standard_normal(n_tr)
    yev = Xev @ beta + rng.standard_normal(n_ev)
    A = np.column_stack([np.ones(n_tr), Xtr])
    coef, *_ = np.linalg.lstsq(A, ytr, rcond=None)
    pred = np.column_stack([np.ones(n_ev), Xev]) @ coef
    oos.append(1 - np.sum((yev - pred) ** 2) / np.sum((yev - ytr.mean()) ** 2))
    ic = np.corrcoef(pred, yev)[0, 1]
    ic2.append(ic * abs(ic))
    hp = np.mean(np.sign(pred - ytr.mean()) == np.sign(yev - ytr.mean()))
    hit_map.append(math.sin(math.pi * (hp - 0.5)) * abs(math.sin(math.pi * (hp - 0.5))))
res_h = {"population_R2": r2_pop, "mean_fitted_oos_R2": float(np.mean(oos)), "mean_signed_IC2": float(np.mean(ic2)), "mean_hit_rate_mapped_R2": float(np.mean(hit_map))}
print(json.dumps(res_h, indent=1))
p_tm = 0.5261  # the study's train-mean predictor's hit rate on D (C.1), a no-skill forecast on a drifting target
print(f"hit-rate map applied to the study's NO-SKILL train-mean predictor (p {p_tm}): rho {math.sin(math.pi * (p_tm - 0.5)):.4f}, R2 {math.sin(math.pi * (p_tm - 0.5)) ** 2:.5f}  (vs SESOI_U2,1 {u2(1):.5f})")
res_h["hit_map_trainmean_R2"] = math.sin(math.pi * (p_tm - 0.5)) ** 2
OUT["H_mapping"] = res_h

# ---------------------------------------------------------------------------------------------------------------------
# I. PR-4.2 LD1: the 5% split-factor tolerance against the plan's Part 3.3 steps
# ---------------------------------------------------------------------------------------------------------------------
section("I. LD1 against the known juniper-data#562 steps (plan Part 3.3)")
steps = [("AAPL 2020-10-30", 4, 3.976, 3.754), ("NEE 2021-02-12", 4, 4.002, 3.963), ("NVDA 2021-08-20", 4, 4.013, 4.219), ("NVDA 2024-08-28", 10, 9.972, 9.762), ("AMZN 2022-07-29", 20, 20.026, 22.101), ("GOOGL 2022-07-27", 20, 19.852, 21.372)]
ld1 = []
for name, split, shares, mcap in steps:
    es, em = abs(shares / split - 1), abs(mcap / split - 1)
    implied = mcap / (mcap / shares)  # market_cap / close factor == the shares factor when close is split-adjusted
    ld1.append({"step": name, "split": split, "shares_factor": shares, "shares_dev": es, "shares_flagged": es <= 0.05, "mcap_factor": mcap, "mcap_dev": em, "mcap_flagged": em <= 0.05, "mcap_over_close_factor": implied, "same_day_close_ratio": mcap / shares})
    print(f"{name:18s} split {split:2d}: total_shares x{shares:.3f} dev {es:.3%} -> {'DEFECT' if es <= 0.05 else 'listed only'};  market_cap x{mcap:.3f} dev {em:.3%} -> {'DEFECT' if em <= 0.05 else 'listed only (missed)'}; implied close move {mcap / shares - 1:+.2%}")
OUT["I_ld1"] = ld1

with open(os.path.join(HERE, "ps_checks_out.json"), "w", encoding="utf-8") as fh:
    json.dump(OUT, fh, indent=1, default=float)
print("\nwrote ps_checks_out.json")
