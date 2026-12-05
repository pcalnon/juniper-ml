#!/usr/bin/env python3
"""
Statistics for line L2 part A (the D4 rulings): the tests, HAC routes, bootstrap and noise-floor functions that the
size simulations exercise and that L5 will apply.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-04
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L2 part A: pre-registration PR-1.2e, PR-1.3,
        PR-3.1; plan Parts 7 and 10)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-04_lmu_reeval_l2_size_sims.py (the simulations);
         util/ad-hoc/2026-12-04_lmu_reeval_l2_crosscheck.py (every function here against an independent
         implementation); notes/JUNIPER_2026-12-04_JUNIPER-RECURRENCE_LMU-EQUITIES-BEST-PRACTICES-GAP-ANALYSIS.md (D4)

Conventions
-----------
- Autocovariances use divisor T and the full-sample mean, as the study harness's ``newey_west_t`` does
  (util/ad-hoc/2026-12-01_lmu_equities_harness.py lines 575 to 591).
- "Lag L" is Newey and West's convention: Bartlett weights 1 - j/(L + 1) for j = 1..L. Kiefer and Vogelsang's
  bandwidth M is L + 1, so b = (L + 1)/T.
- A one-sided test of a positive mean rejects when the statistic exceeds the critical value.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from scipy import optimize, special, stats

EULER_LOG2 = float(-special.digamma(0.5))  # -psi(1/2) = gamma + ln 4; F_1 for a Gaussian is -psi(1/2) - ln 2


def harness_rule_lag(t_len: int) -> int:
    """The study harness's lag, floor(4 (T/100)^(2/9)) (its A.6)."""
    return int(math.floor(4.0 * (t_len / 100.0) ** (2.0 / 9.0)))


def llsw_lag(t_len: int) -> int:
    """ceil(1.3 sqrt(T)) (Lazarus, Lewis, Stock and Watson 2018's Newey-West truncation, read as a lag count)."""
    return int(math.ceil(1.3 * math.sqrt(t_len)))


def acov(x: np.ndarray, max_lag: int) -> np.ndarray:
    """Autocovariances gamma_0..gamma_max_lag (demeaned by the full-sample mean, divisor T) along the last axis."""
    arr = np.asarray(x, dtype=float)
    xc = arr - arr.mean(axis=-1, keepdims=True)
    n = xc.shape[-1]
    nfft = 1 << int(math.ceil(math.log2(2 * n)))
    spec = np.fft.rfft(xc, nfft, axis=-1)
    ac = np.fft.irfft(spec * np.conj(spec), nfft, axis=-1)[..., : max_lag + 1] / n
    return ac


def bartlett_lrv(ac: np.ndarray, lag: int) -> np.ndarray:
    """Newey-West long-run variance at ``lag``: gamma_0 + 2 sum_{j<=lag} (1 - j/(lag+1)) gamma_j."""
    if lag <= 0:
        return np.asarray(ac[..., 0])
    j = np.arange(1, lag + 1, dtype=float)
    weights = 1.0 - j / (lag + 1.0)
    return ac[..., 0] + 2.0 * (ac[..., 1 : lag + 1] * weights).sum(axis=-1)


def rect_lrv(ac: np.ndarray, lag: int) -> np.ndarray:
    """Rectangular (truncated) long-run variance at ``lag``: gamma_0 + 2 sum_{j<=lag} gamma_j (can be negative)."""
    if lag <= 0:
        return np.asarray(ac[..., 0])
    return ac[..., 0] + 2.0 * ac[..., 1 : lag + 1].sum(axis=-1)


def t_from_lrv(mean: np.ndarray, lrv: np.ndarray, t_len: int) -> np.ndarray:
    """mean / sqrt(lrv / T), NaN where lrv <= 0 (an undefined statistic is never a rejection)."""
    lrv = np.asarray(lrv, dtype=float)
    with np.errstate(invalid="ignore", divide="ignore"):
        out = np.where(lrv > 0, np.asarray(mean) / np.sqrt(np.where(lrv > 0, lrv, 1.0) / t_len), np.nan)
    return out


def hln_factor(t_len: int, h: int) -> float:
    """Harvey, Leybourne and Newbold's (1997) small-sample factor for the Diebold-Mariano statistic with rectangular
    weights to lag h - 1: sqrt((T + 1 - 2h + h (h - 1) / T) / T)."""
    return math.sqrt((t_len + 1.0 - 2.0 * h + h * (h - 1.0) / t_len) / t_len)


def nob_t(values: np.ndarray) -> tuple[float, int]:
    """Student t of the mean of non-overlapping values and its block count B (compare with t on B - 1 df)."""
    v = np.asarray(values, dtype=float)
    count = v.shape[-1]
    sd = v.std(axis=-1, ddof=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        t = np.where(sd > 0, v.mean(axis=-1) / (np.where(sd > 0, sd, 1.0) / math.sqrt(count)), np.nan)
    return t, count


def flat_top(x: np.ndarray) -> np.ndarray:
    """Politis and Romano's trapezoidal flat-top window: 1 on [0, 1/2], 2 (1 - |x|) on [1/2, 1], 0 beyond."""
    ax = np.abs(x)
    return np.where(ax <= 0.5, 1.0, np.where(ax <= 1.0, 2.0 * (1.0 - ax), 0.0))


def pw_block_length(x: np.ndarray) -> dict[str, float]:
    """Politis and White's (2004) automatic block length for the stationary bootstrap, with Patton, Politis and
    White's (2009) correction (D_SB = 2 g(0)^2; the circular block bootstrap's D_CB = (4/3) g(0)^2).

    m_hat is the smallest m with |rho(m + k)| < 2 sqrt(log10(N) / N) for k = 1..K_N, K_N = max(5, sqrt(log10 N));
    M = 2 m_hat (at least 2, at most m_max = ceil(sqrt(N)) + K_N); the estimate is capped at ceil(min(3 sqrt(N), N/3))."""
    arr = np.asarray(x, dtype=float)
    n = arr.shape[0]
    k_n = max(5, int(math.ceil(math.sqrt(math.log10(n)))))
    m_max = int(math.ceil(math.sqrt(n))) + k_n
    crit = 2.0 * math.sqrt(math.log10(n) / n)
    ac = acov(arr, m_max + k_n)
    if ac[0] <= 0:
        return {"b_sb": 1.0, "b_cb": 1.0, "m_hat": 0, "M": 0}
    rho = ac / ac[0]
    m_hat = m_max
    for m in range(0, m_max + 1):
        if np.all(np.abs(rho[m + 1 : m + k_n + 1]) < crit):
            m_hat = m
            break
    big_m = min(max(2 * m_hat, 2), m_max)
    k = np.arange(1, big_m + 1, dtype=float)
    lam = flat_top(k / big_m)
    g_cap = 2.0 * float(np.sum(lam * k * ac[1 : big_m + 1]))
    g0 = float(ac[0] + 2.0 * np.sum(lam * ac[1 : big_m + 1]))
    b_max = math.ceil(min(3.0 * math.sqrt(n), n / 3.0))
    if g0 <= 0:
        return {"b_sb": float(b_max), "b_cb": float(b_max), "m_hat": m_hat, "M": big_m}
    d_sb = 2.0 * g0**2
    d_cb = (4.0 / 3.0) * g0**2
    b_sb = ((2.0 * g_cap**2) / d_sb) ** (1.0 / 3.0) * n ** (1.0 / 3.0)
    b_cb = ((2.0 * g_cap**2) / d_cb) ** (1.0 / 3.0) * n ** (1.0 / 3.0)
    return {"b_sb": float(min(b_sb, b_max)), "b_cb": float(min(b_cb, b_max)), "m_hat": m_hat, "M": big_m}


def stationary_bootstrap_means(series: np.ndarray, mean_block: float, reps: int, rng: np.random.Generator) -> np.ndarray:
    """Means of ``reps`` stationary-bootstrap resamples (Politis and Romano 1994; circular wrap, geometric block
    lengths of mean ``mean_block``), the same blocks for every row of ``series`` (shape (S, T) or (T,)).
    Returns shape (reps, S). Implemented by prefix sums: each block's sum is one subtraction."""
    x = np.atleast_2d(np.asarray(series, dtype=float))
    s_count, n = x.shape
    p = 1.0 / max(float(mean_block), 1.0)
    k = int(math.ceil(3.0 * n * p)) + 40
    starts = rng.integers(0, n, size=(reps, k))
    lens = np.minimum(rng.geometric(p, size=(reps, k)), n)
    cum = np.cumsum(lens, axis=1)
    while np.any(cum[:, -1] < n):
        extra_s = rng.integers(0, n, size=(reps, k))
        extra_l = np.minimum(rng.geometric(p, size=(reps, k)), n)
        starts = np.concatenate([starts, extra_s], axis=1)
        lens = np.concatenate([lens, extra_l], axis=1)
        cum = np.cumsum(lens, axis=1)
    prev = cum - lens
    use = np.clip(n - prev, 0, lens)
    doubled = np.concatenate([x, x], axis=1)
    prefix = np.concatenate([np.zeros((s_count, 1)), np.cumsum(doubled, axis=1)], axis=1)
    out = np.empty((reps, s_count))
    for i in range(s_count):
        block_sums = prefix[i][starts + use] - prefix[i][starts]
        out[:, i] = block_sums.sum(axis=1) / n
    return out


_SB_NUMBA: Any = None


def _sb_numba_kernel() -> Any:
    """The compiled sequential stationary-bootstrap kernel (numba, compiled once per process, no on-disk cache)."""
    global _SB_NUMBA
    if _SB_NUMBA is None:
        import numba

        @numba.njit(cache=False)
        def kernel(prefix: np.ndarray, n: int, p: float, reps: int, seed: int) -> np.ndarray:
            np.random.seed(seed)
            s_count = prefix.shape[0]
            out = np.empty((reps, s_count))
            for rep in range(reps):
                totals = np.zeros(s_count)
                filled = 0
                while filled < n:
                    start = np.random.randint(0, n)
                    length = np.random.geometric(p)
                    if length > n - filled:
                        length = n - filled
                    for i in range(s_count):
                        totals[i] += prefix[i, start + length] - prefix[i, start]
                    filled += length
                for i in range(s_count):
                    out[rep, i] = totals[i] / n
            return out

        _SB_NUMBA = kernel
    return _SB_NUMBA


def stationary_bootstrap_means_fast(series: np.ndarray, mean_block: float, reps: int, seed: int) -> np.ndarray:
    """The same resampling scheme as ``stationary_bootstrap_means`` (circular wrap, geometric block lengths of mean
    ``mean_block``, shared blocks across rows), drawn block by block in numba from its own generator seeded by
    ``seed``; the numpy version is the independent path the cross-check compares it with. Returns (reps, S)."""
    x = np.atleast_2d(np.asarray(series, dtype=float))
    n = x.shape[1]
    doubled = np.concatenate([x, x], axis=1)
    prefix = np.ascontiguousarray(np.concatenate([np.zeros((x.shape[0], 1)), np.cumsum(doubled, axis=1)], axis=1))
    p = 1.0 / max(float(mean_block), 1.0)
    return _sb_numba_kernel()(prefix, n, p, reps, int(seed))


def fixedb_cv_table(n: int, b_grid: np.ndarray, draws: int, rng: np.random.Generator, quantiles: tuple[float, ...] = (0.95, 0.97725), chunk: int = 4000) -> dict[str, Any]:
    """Fixed-b critical values of the Bartlett t statistic by simulation: i.i.d. N(0, 1) series of length n, the
    statistic sqrt(n) mean / sqrt(LRV) with Kiefer and Vogelsang's weights 1 - j/M (j < M, M = b n), for every b
    of the grid at once. Returns the upper quantiles (one-sided 5% and the study's dm_t > 2 level)."""
    m_values = np.maximum(np.rint(b_grid * n).astype(int), 1)
    max_m = int(m_values.max())
    stats_all = np.empty((draws, len(b_grid)))
    done = 0
    while done < draws:
        size = min(chunk, draws - done)
        x = rng.standard_normal((size, n))
        ac = acov(x, max_m)
        c0 = np.cumsum(ac[:, 1:], axis=1)
        c1 = np.cumsum(ac[:, 1:] * np.arange(1, max_m + 1), axis=1)
        mean = x.mean(axis=1)
        for idx, big_m in enumerate(m_values):
            if big_m <= 1:
                lrv = ac[:, 0]
            else:
                j_max = big_m - 1
                lrv = ac[:, 0] + 2.0 * (c0[:, j_max - 1] - c1[:, j_max - 1] / big_m)
            stats_all[done : done + size, idx] = mean / np.sqrt(np.maximum(lrv, 1e-300) / n)
        done += size
    table = {str(q): [float(v) for v in np.quantile(stats_all, q, axis=0)] for q in quantiles}
    return {"n": n, "b_grid": [float(v) for v in b_grid], "M": [int(v) for v in m_values], "draws": draws, "quantiles": table}


def fixedb_cv(b: float, table: dict[str, Any], q: float = 0.95) -> float:
    """Critical value at bandwidth fraction ``b`` by linear interpolation in the simulated table."""
    grid = np.asarray(table["b_grid"])
    values = np.asarray(table["quantiles"][str(q)])
    return float(np.interp(b, grid, values))


def kv_bartlett_cv_poly(b: float, coeffs: tuple[float, float, float, float]) -> float:
    """Kiefer and Vogelsang's (2005) cubic approximation cv(b) = a0 + a1 b + a2 b^2 + a3 b^3 for the Bartlett kernel
    (coefficients as read from the source, recorded with the claim that carries them)."""
    a0, a1, a2, a3 = coeffs
    return a0 + a1 * b + a2 * b**2 + a3 * b**3


def mcs_tmax(losses: np.ndarray, mean_block: float, reps: int, rng: np.random.Generator) -> dict[str, Any]:
    """Hansen, Lunde and Nason's (2011) model confidence set with the T_max statistic and its elimination rule,
    stationary bootstrap at ``mean_block`` (one set of resamples, reused at every step). ``losses`` has shape
    (M, T). Returns the elimination order and each model's MCS p-value (running maximum)."""
    loss = np.asarray(losses, dtype=float)
    m_count = loss.shape[0]
    boot = stationary_bootstrap_means(loss, mean_block, reps, rng)  # (reps, M)
    means = loss.mean(axis=1)
    alive = list(range(m_count))
    order: list[int] = []
    pvals: list[float] = []
    running = 0.0
    while len(alive) > 1:
        idx = np.asarray(alive)
        d_bar = means[idx] - means[idx].mean()
        d_star = boot[:, idx] - boot[:, idx].mean(axis=1, keepdims=True)
        var = np.mean((d_star - d_bar) ** 2, axis=0)
        t_stat = d_bar / np.sqrt(var)
        t_max = float(np.max(t_stat))
        t_star = np.max((d_star - d_bar) / np.sqrt(var), axis=1)
        p_value = float(np.mean(t_star >= t_max))
        running = max(running, p_value)
        worst = int(idx[int(np.argmax(t_stat))])
        order.append(worst)
        pvals.append(running)
        alive.remove(worst)
    order.append(alive[0])
    pvals.append(1.0)
    return {"elimination_order": order, "mcs_pvalues": pvals, "first_pvalue": pvals[0]}


# --- the proxy's noise floor (U3) -----------------------------------------------------------------------------------


def std_t_log_sq_mean(nu: float) -> float:
    """E[ln z^2] for z a Student t with nu degrees of freedom scaled to unit variance (nu > 2); the Gaussian limit is
    psi(1/2) + ln 2 = -1.2704."""
    if not math.isfinite(nu):
        return float(special.digamma(0.5) + math.log(2.0))
    return float(math.log(nu - 2.0) + special.digamma(0.5) - special.digamma(nu / 2.0))


def std_t_log_sq_var(nu: float) -> float:
    """Var(ln z^2) for the unit-variance Student t: psi'(1/2) + psi'(nu/2) (pi^2 / 2 for the Gaussian)."""
    if not math.isfinite(nu):
        return float(special.polygamma(1, 0.5))
    return float(special.polygamma(1, 0.5) + special.polygamma(1, nu / 2.0))


def floor_h1(nu: float) -> float:
    """The proxy's QLIKE noise floor at h 1: E[-ln z^2] (z the standardized innovation, E z^2 = 1)."""
    return -std_t_log_sq_mean(nu)


def floor_gauss(h: int) -> float:
    """The Gaussian floor at horizon h with equal within-block weights: E[-ln(chi2_h / h)] = ln(h/2) - psi(h/2)."""
    return float(math.log(h / 2.0) - special.digamma(h / 2.0))


def nu_from_log_sq_var(var_ln: float) -> float:
    """Invert Var(ln z^2) = psi'(1/2) + psi'(nu/2) for nu > 2; infinite (Gaussian) at or below pi^2/2."""
    base = float(special.polygamma(1, 0.5))
    if var_ln <= base + 1e-9:
        return math.inf
    target = var_ln - base
    lo, hi = 2.0 + 1e-6, 1e6
    if float(special.polygamma(1, lo / 2.0)) <= target:
        return lo
    return float(optimize.brentq(lambda nu: float(special.polygamma(1, nu / 2.0)) - target, lo, hi))


def floor_table(nus: np.ndarray, horizons: tuple[int, ...], draws: int, rng: np.random.Generator) -> dict[str, Any]:
    """E[-ln((1/h) sum_{j<=h} z_j^2)] for i.i.d. unit-variance Student t z, by Monte Carlo on a grid of nu (the
    closed form for h 1 and for the Gaussian are checked against it by the cross-check script)."""
    out: dict[str, Any] = {"nu": [float(v) for v in nus], "h": list(horizons), "draws": draws, "floor": {}}
    for h in horizons:
        row = []
        for nu in nus:
            if math.isfinite(nu):
                z = rng.standard_t(nu, size=(draws, h)) * math.sqrt((nu - 2.0) / nu)
            else:
                z = rng.standard_normal(size=(draws, h))
            row.append(float(-np.mean(np.log(np.mean(z**2, axis=1)))))
        out["floor"][str(h)] = row
    return out


def floor_from_table(nu: float, h: int, table: dict[str, Any]) -> float:
    """Interpolate the floor at (nu, h) in 1/nu (the Gaussian is 1/nu = 0)."""
    inv = np.array([0.0 if not math.isfinite(v) else 1.0 / v for v in table["nu"]])
    vals = np.asarray(table["floor"][str(h)])
    order = np.argsort(inv)
    x = 0.0 if not math.isfinite(nu) else 1.0 / nu
    return float(np.interp(x, inv[order], vals[order]))


def floor_m1(returns: np.ndarray, max_lag: int = 60) -> dict[str, Any]:
    """M1: the autocovariances of ln r^2 under a log-volatility AR(1) structure, gamma(k) = V phi^k for k >= 1 and
    gamma(0) = V + Var(ln z^2); Var(ln z^2) is mapped to the unit-variance Student t's nu, and F_1 = E[-ln z^2]."""
    r = np.asarray(returns, dtype=float)
    r = r[r != 0.0]
    x = np.log(r**2)
    ac = acov(x, max_lag)
    lags = np.arange(1, max_lag + 1, dtype=float)

    def resid(theta: np.ndarray) -> np.ndarray:
        return theta[0] * theta[1] ** lags - ac[1:]

    start = np.array([max(ac[1], 1e-3), 0.9])
    fit = optimize.least_squares(resid, start, bounds=([0.0, 0.0], [10.0 * ac[0], 0.9999]))
    v_hat, phi_hat = float(fit.x[0]), float(fit.x[1])
    var_ln = float(ac[0] - v_hat)
    nu = nu_from_log_sq_var(var_ln)
    return {"method": "M1", "n": int(x.size), "dropped_zero": int(np.asarray(returns).size - x.size), "gamma0": float(ac[0]), "V": v_hat, "phi": phi_hat, "var_ln_z2": var_ln, "nu": nu, "F1": floor_h1(nu)}


def garch_t_filter(params: np.ndarray, r: np.ndarray) -> np.ndarray:
    """Conditional variances of a GARCH(1,1), started at the sample variance."""
    omega, alpha, beta = params[0], params[1], params[2]
    n = r.shape[0]
    sig2 = np.empty(n)
    sig2[0] = float(np.var(r))
    r2 = r * r
    for t in range(1, n):
        sig2[t] = omega + alpha * r2[t - 1] + beta * sig2[t - 1]
    return sig2


_GARCH_NUMBA: Any = None


def _garch_filter_fast(omega: float, alpha: float, beta: float, r: np.ndarray) -> np.ndarray:
    """``garch_t_filter`` compiled with numba when available (the pure-numpy loop is the reference path)."""
    global _GARCH_NUMBA
    if _GARCH_NUMBA is None:
        try:
            import numba

            @numba.njit(cache=False)
            def kernel(omega_: float, alpha_: float, beta_: float, x: np.ndarray, start: float) -> np.ndarray:
                n = x.shape[0]
                out = np.empty(n)
                out[0] = start
                for t in range(1, n):
                    out[t] = omega_ + alpha_ * x[t - 1] * x[t - 1] + beta_ * out[t - 1]
                return out

            _GARCH_NUMBA = kernel
        except ImportError:
            _GARCH_NUMBA = False
    if _GARCH_NUMBA is False:
        return garch_t_filter(np.array([omega, alpha, beta]), r)
    return _GARCH_NUMBA(float(omega), float(alpha), float(beta), np.ascontiguousarray(r, dtype=float), float(np.var(r)))


def garch_t_negloglik(theta: np.ndarray, r: np.ndarray) -> float:
    """Negative log likelihood of a GARCH(1,1) with unit-variance Student t innovations (theta: omega scaled by the
    sample variance, alpha, beta, nu)."""
    scale = float(np.var(r))
    omega = theta[0] * scale
    alpha, beta, nu = theta[1], theta[2], theta[3]
    if alpha + beta >= 0.9999 or nu <= 2.05:
        return 1e12
    sig2 = _garch_filter_fast(omega, alpha, beta, r)
    if np.any(sig2 <= 0):
        return 1e12
    c = special.gammaln((nu + 1.0) / 2.0) - special.gammaln(nu / 2.0) - 0.5 * math.log(math.pi * (nu - 2.0))
    ll = c - 0.5 * np.log(sig2) - (nu + 1.0) / 2.0 * np.log1p(r * r / (sig2 * (nu - 2.0)))
    return float(-np.sum(ll))


def floor_m2(returns: np.ndarray) -> dict[str, Any]:
    """M2: a GARCH(1,1) with unit-variance Student t innovations fitted by maximum likelihood; F_1 from its nu."""
    r = np.asarray(returns, dtype=float)
    r = r - r.mean()
    best = None
    for start in (np.array([0.02, 0.08, 0.90, 6.0]), np.array([0.05, 0.05, 0.90, 10.0]), np.array([0.10, 0.10, 0.80, 4.5])):
        fit = optimize.minimize(garch_t_negloglik, start, args=(r,), method="L-BFGS-B", bounds=[(1e-6, 2.0), (1e-6, 0.5), (0.0, 0.9998), (2.1, 200.0)])
        if best is None or fit.fun < best.fun:
            best = fit
    assert best is not None
    nu = float(best.x[3])
    return {"method": "M2", "n": int(r.size), "omega_over_var": float(best.x[0]), "alpha": float(best.x[1]), "beta": float(best.x[2]), "nu": nu, "F1": floor_h1(nu), "converged": bool(best.success), "negloglik": float(best.fun)}


def qlike(proxy: np.ndarray, forecast: np.ndarray) -> np.ndarray:
    """Patton's normalized QLIKE, proxy/f - ln(proxy/f) - 1 (zero at a perfect forecast, never negative)."""
    ratio = np.asarray(proxy, dtype=float) / np.asarray(forecast, dtype=float)
    return ratio - np.log(ratio) - 1.0


def one_sided_p_normal(t_stat: float) -> float:
    """Upper-tail p-value of a standard normal statistic."""
    return float(stats.norm.sf(t_stat))
