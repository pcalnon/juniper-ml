#!/usr/bin/env python3
"""
K5: an independent reference for the Legendre Memory Unit (LMU) memory, written from the 2019 NeurIPS paper alone.

Project: juniper-ml
Sub-Project: ad-hoc tooling (LMU skill reevaluation, layer L4, reference K5)
Author: Paul Calnon
Created: 2026-12-07
Status: ad-hoc — investigation
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: brief tmp/reeval/briefs/L4_K5.md; outputs in reports/2026-12-03_lmu-skill-reevaluation/l4/k5/

Source, and the only one consulted: A. R. Voelker, I. Kajic and C. Eliasmith, "Legendre Memory Units: Continuous-Time
Representation in Recurrent Neural Networks", NeurIPS 2019 (the unannotated PDF in papers/). Equation and page numbers
in this file are that PDF's.

Public functions (numpy and mpmath only; no scipy anywhere in this file):
    lmu_matrices(d)                  A (d x d) and B (d,) of eq. (2), p. 2, for theta dm/dt = A m + B u (eq. 1, p. 2)
    decoder(d, theta, theta_prime)   C with u(t - theta') ~ C @ m(t), C_i = P_i(theta'/theta), eq. (3), p. 2
    zoh_pair(d, theta, delta)        exact zero-order-hold pair (Abar, Bbar) for a step delta: the blocks of
                                     exp((delta/theta) [[A, B], [0, 0]]) by mpmath.expm at 60 digits, confirmed at 100
                                     digits, rounded to the nearest float64
    memory_trajectory(d, theta, gaps, inputs, convention)
                                     every state m_k for irregular gaps. Convention "a" (alias "end"): the sample at an
                                     interval's end holds over it, which is how eq. (4), p. 2, reads at a unit step.
                                     Convention "b" (alias "start"): the sample at its start holds (the last observed value)
    dc_group_delay(d, theta, delta, theta_prime, convention)
                                     exact DC group delay, in gaps, of the decoded window at a constant gap
Command line (interpreter: /opt/miniforge3/envs/JuniperCascor1/bin/python -I -B):
    selftest [--jobs N]              runs T01-T10 and writes reports/2026-12-03_lmu-skill-reevaluation/l4/k5/selftest.json
    pair D THETA DELTA               prints the float64 pair as JSON
"""

import argparse
import datetime
import functools
import hashlib
import json
import math
import multiprocessing
import os
import platform
import sys
import time
import traceback
from collections import namedtuple
from concurrent.futures import ProcessPoolExecutor, as_completed
from fractions import Fraction
from pathlib import Path

import mpmath
import numpy as np
from numpy.polynomial import legendre as np_legendre

MODULE_PATH = Path(__file__).resolve()
REPO_ROOT = MODULE_PATH.parents[2]
REPORT_DIR = REPO_ROOT / "reports" / "2026-12-03_lmu-skill-reevaluation" / "l4" / "k5"
SELFTEST_JSON = REPORT_DIR / "selftest.json"

BASE_DPS = 60  # significant decimal digits of the first expm run (the brief asks for >= 50)
CONFIRM_EXTRA_DPS = 40  # the confirming run is this many digits finer
AGREE_DIGITS = 20  # every entry of the two runs must agree to this many significant digits
MAX_DPS = 1000
MAX_JOBS = 4  # the brief caps the run at 4 CPU cores
CONVENTION_ALIASES = {"a": "a", "end": "a", "b": "b", "start": "b"}
THREAD_ENV_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")

# self-test parameters (stated in TEST_PLAN before the first run; see the statement document)
D_SWEEP = tuple(range(1, 65))
D_SWEEP_TAUS = (1e-3, 2.0**-9, 0.1, 2.0**-3, 1.0, 10.0)
SEMIGROUP_CHAIN = ((2.0**-9, 64, 2.0**-3), (2.0**-3, 8, 1.0), (1.0, 10, 10.0))
EIG_ABSCISSA_DS = tuple(range(1, 17)) + (24, 32, 48, 64)
T03A_DS = (1, 2, 3, 5, 8, 12, 16)
T03A_TAUS = (1e-3, 0.1, 1.0, 10.0)
T03B_DS = (24, 32, 64)
T03B_TAUS = (1e-3, 1.0, 10.0)
T03B_DPS = 120
T06_DS = (1, 4, 12)
T08_CONFIGS = {
    "A": {"d": 12, "theta": 1.5, "per_window": 400, "components": ((0.5, 0.7, 0.3), (0.3, 1.3, 1.1), (0.2, 2.0, 2.0))},
    "B": {"d": 24, "theta": 1.0, "per_window": 2000, "components": ((0.5, 1.0, 0.3), (0.3, 2.2, 1.1), (0.2, 3.1, 2.0))},
}
T08_RS = (0.0, 0.25, 0.5, 0.75, 1.0)
T09_DS = (1, 2, 3, 6, 12, 24)
T09_XS = (0.002, 0.01, 0.05)
T09_THETA = 1.3
T09_RS = (0.0, 0.3, 1.0)

PLAN_RECORD = {
    "file": "tmp/reeval/l4/k5/TEST_PLAN.txt",
    "written_utc": "2026-12-07T23:24:45Z",
    "sha256_prefix": "26f8fece5110933e",
    "changes_after_development_runs": [
        "T09 phase slope: the plan's float64 difference quotient at omega = 1e-4/max(1,tau) carries an error ~ omega^2 (theta/delta)^3 (0.14 gap at r = 0 in a development run); replaced by a 50-digit evaluation of the float64 pair's transfer function at omega = 1e-20; tolerance unchanged",
    ],
}

ZohPairMp = namedtuple("ZohPairMp", ["d", "tau", "dps_base", "dps_fine", "agree_digits", "abar", "bbar", "abar_base", "bbar_base", "corner_exact"])


# ----------------------------------------------------------------------------------------------------------------------
# argument checks
# ----------------------------------------------------------------------------------------------------------------------
def _order(d):
    if isinstance(d, bool) or not isinstance(d, (int, np.integer)):
        raise TypeError(f"d must be an integer, got {d!r}")
    if int(d) < 1:
        raise ValueError(f"d must be >= 1, got {d!r}")
    return int(d)


def _positive(name, value):
    x = float(value)
    if not (math.isfinite(x) and x > 0.0):
        raise ValueError(f"{name} must be finite and > 0, got {value!r}")
    return x


def _convention(convention):
    key = str(convention).strip().lower()
    if key not in CONVENTION_ALIASES:
        raise ValueError(f"convention must be one of {sorted(CONVENTION_ALIASES)}, got {convention!r}")
    return CONVENTION_ALIASES[key]


def _window_ratio(theta, theta_prime):
    """Exact r = theta'/theta of the two float64 inputs; eq. (3) holds for 0 <= theta' <= theta."""
    theta = _positive("theta", theta)
    tp = float(theta_prime)
    if not math.isfinite(tp):
        raise ValueError(f"theta_prime must be finite, got {theta_prime!r}")
    r = Fraction(tp) / Fraction(theta)
    if r < 0 or r > 1:
        raise ValueError(f"theta_prime must lie in [0, theta] (eq. 3, p. 2), got {theta_prime!r}")
    return r


def gap_ratio(theta, delta):
    """Exact rational delta/theta of the two float64 inputs: the dimensionless step of the ZOH pair."""
    return Fraction(_positive("delta", delta)) / Fraction(_positive("theta", theta))


# ----------------------------------------------------------------------------------------------------------------------
# item 1: the continuous-time memory, eq. (1)-(3), p. 2
# ----------------------------------------------------------------------------------------------------------------------
@functools.lru_cache(maxsize=None)
def lmu_matrices_int(d):
    """Eq. (2), p. 2, as exact integers: a_ij = (2i+1) * (-1 if i < j else (-1)**(i-j+1)), b_i = (2i+1) (-1)**i."""
    d = _order(d)
    a = tuple(tuple((2 * i + 1) * (-1 if i < j else (-1) ** (i - j + 1)) for j in range(d)) for i in range(d))
    b = tuple((2 * i + 1) * (-1) ** i for i in range(d))
    return a, b


def lmu_matrices(d):
    """A (d x d) and B (d,) of eq. (2), p. 2, as float64 (every entry is a small integer, so exact)."""
    a, b = lmu_matrices_int(d)
    return np.array(a, dtype=np.float64), np.array(b, dtype=np.float64)


def shifted_legendre_coefficients(i):
    """Integer coefficients of P_i(r) in powers r**0..r**i, eq. (3), p. 2: (-1)**i C(i, j) C(i+j, j) (-1)**j."""
    return tuple((-1) ** (i + j) * math.comb(i, j) * math.comb(i + j, j) for j in range(i + 1))


def decoder_exact(d, r):
    """[P_0(r), ..., P_{d-1}(r)] exactly (Fractions) from the explicit sum of eq. (3), p. 2."""
    d = _order(d)
    r = Fraction(r)
    powers = [Fraction(1)]
    while len(powers) < d:
        powers.append(powers[-1] * r)
    return [sum((c * powers[j] for j, c in enumerate(shifted_legendre_coefficients(i))), Fraction(0)) for i in range(d)]


def decoder(d, theta, theta_prime):
    """Row C (d,) with u(t - theta') ~ C @ m(t), eq. (3), p. 2; entries correctly rounded from exact rationals."""
    return np.array([float(p) for p in decoder_exact(d, _window_ratio(theta, theta_prime))], dtype=np.float64)


# ----------------------------------------------------------------------------------------------------------------------
# item 2: exact zero-order hold at an arbitrary step
# ----------------------------------------------------------------------------------------------------------------------
def _mpf_from_fraction(q):
    q = Fraction(q)
    return mpmath.mpf(q.numerator) / q.denominator


def _mpf_to_fraction(x):
    man, exp = x.man_exp  # unsigned mantissa: x = +-man * 2**exp exactly
    q = Fraction(man) * (Fraction(2) ** exp)
    return -q if x < 0 else q


def mp_to_float64(x):
    """The float64 nearest to the mpf x (ties to even), from x's exact binary value (Python's int division rounds correctly)."""
    if not isinstance(x, mpmath.mpf):
        raise TypeError("mp_to_float64 expects an mpmath.mpf")
    if not mpmath.isfinite(x):
        raise ValueError("non-finite value")
    return float(_mpf_to_fraction(x))


def _augmented_exponential(d, tau_q, dps):
    """exp(tau [[A, B], [0, 0]]) at dps digits: returns (Abar rows, Bbar, last row is exactly [0 .. 0 1])."""
    a, b = lmu_matrices_int(d)
    n = d + 1
    with mpmath.workdps(dps):
        tau = _mpf_from_fraction(tau_q)
        aug = mpmath.zeros(n, n)
        for i in range(d):
            for j in range(d):
                aug[i, j] = a[i][j] * tau
            aug[i, d] = b[i] * tau
        expo = mpmath.expm(aug)
        abar = tuple(tuple(+expo[i, j] for j in range(d)) for i in range(d))
        bbar = tuple(+expo[i, d] for i in range(d))
        corner = all(expo[d, j] == 0 for j in range(d)) and expo[d, d] == 1
    return abar, bbar, corner


def _flat(abar, bbar):
    return [v for row in abar for v in row] + list(bbar)


def _agreement_digits(xs, ys, dps):
    """Smallest number of significant digits to which the entries of xs agree with ys (inf when all are equal)."""
    worst = math.inf
    with mpmath.workdps(dps):
        for x, y in zip(xs, ys):
            diff = abs(x - y)
            if diff == 0:
                continue
            if y == 0:
                return 0.0
            worst = min(worst, float(-mpmath.log10(diff / abs(y))))
    return worst


@functools.lru_cache(maxsize=64)
def _zoh_pair_mp_cached(d, theta, delta, dps):
    tau_q = gap_ratio(theta, delta)
    dps_base = max(int(dps), 50)
    base = _augmented_exponential(d, tau_q, dps_base)
    coarse, dps_coarse = base, dps_base
    while True:
        dps_fine = dps_coarse + CONFIRM_EXTRA_DPS
        fine = _augmented_exponential(d, tau_q, dps_fine)
        digits = _agreement_digits(_flat(coarse[0], coarse[1]), _flat(fine[0], fine[1]), dps_fine + 10)
        if digits >= AGREE_DIGITS:
            return ZohPairMp(d, tau_q, dps_base, dps_fine, digits, fine[0], fine[1], base[0], base[1], bool(base[2] and fine[2]))
        if dps_fine >= MAX_DPS:
            raise ArithmeticError(f"ZOH pair for d={d}, delta/theta={float(tau_q)!r} did not settle by {MAX_DPS} digits")
        coarse, dps_coarse = fine, dps_fine


def zoh_pair_mp(d, theta, delta, dps=BASE_DPS):
    """High-precision ZOH pair: Abar = exp(tau A), Bbar = (integral_0^tau exp(s A) ds) B, tau = delta/theta.

    Computed as the blocks of exp(tau [[A, B], [0, 0]]) with mpmath.expm at `dps` digits and again at dps + 40; the finer
    values are returned once every entry agrees to >= AGREE_DIGITS digits (otherwise both precisions step up by 40)."""
    return _zoh_pair_mp_cached(_order(d), _positive("theta", theta), _positive("delta", delta), int(dps))


@functools.lru_cache(maxsize=4096)
def _zoh_pair_f64_cached(d, theta, delta, dps):
    pair = _zoh_pair_mp_cached(d, theta, delta, dps)
    abar = tuple(tuple(mp_to_float64(v) for v in row) for row in pair.abar)
    bbar = tuple(mp_to_float64(v) for v in pair.bbar)
    return abar, bbar


def zoh_pair(d, theta, delta, dps=BASE_DPS):
    """Float64 ZOH pair (Abar (d, d), Bbar (d,)) for the step delta (same units as theta), each entry correctly rounded."""
    abar, bbar = _zoh_pair_f64_cached(_order(d), _positive("theta", theta), _positive("delta", delta), int(dps))
    return np.array(abar, dtype=np.float64), np.array(bbar, dtype=np.float64)


# ----------------------------------------------------------------------------------------------------------------------
# items 3 and 4: the two drive conventions on irregular gaps, and the trajectory
# ----------------------------------------------------------------------------------------------------------------------
def memory_trajectory(d, theta, gaps, inputs, convention="a", m0=None, u_before=0.0, dps=BASE_DPS, pair_fn=None, return_info=False):
    """Every state m_1 .. m_K for samples (t_k, u_k), k = 1..K, with gaps[k-1] = t_k - t_{k-1} > 0 and inputs[k-1] = u_k.

    The state at t_0 is m0 (zeros by default); u(t) is piecewise constant between samples.
      convention "a" ("end"):   u = u_k     on (t_{k-1}, t_k]  ->  m_k = Abar(gap_k) m_{k-1} + Bbar(gap_k) u_k
      convention "b" ("start"): u = u_{k-1} on (t_{k-1}, t_k]  ->  m_k = Abar(gap_k) m_{k-1} + Bbar(gap_k) u_{k-1},
                                with u_0 = u_before (the value held before the first sample)
    Each distinct gap value's pair is requested once (a dict keyed by the float64 gap); pair_fn(d, theta, gap) may replace
    zoh_pair. Returns an array (K, d); with return_info=True also a dict with the number of distinct gaps."""
    d = _order(d)
    theta = _positive("theta", theta)
    conv = _convention(convention)
    gaps = np.asarray(gaps, dtype=np.float64)
    inputs = np.asarray(inputs, dtype=np.float64)
    if gaps.ndim != 1 or inputs.ndim != 1 or gaps.shape != inputs.shape:
        raise ValueError("gaps and inputs must be 1-D sequences of the same length (one feature)")
    if not (np.all(np.isfinite(gaps)) and np.all(gaps > 0.0)):
        raise ValueError("every gap must be finite and > 0 (strictly increasing sample times)")
    if not np.all(np.isfinite(inputs)):
        raise ValueError("inputs must be finite")
    held = float(u_before)
    if not math.isfinite(held):
        raise ValueError("u_before must be finite")
    state = np.zeros(d, dtype=np.float64) if m0 is None else np.array(m0, dtype=np.float64).reshape(d)
    source = pair_fn if pair_fn is not None else functools.partial(zoh_pair, dps=dps)
    pairs = {}
    states = np.empty((gaps.shape[0], d), dtype=np.float64)
    for k in range(gaps.shape[0]):
        gap = float(gaps[k])
        pair = pairs.get(gap)
        if pair is None:
            abar_k, bbar_k = source(d, theta, gap)
            pair = (np.asarray(abar_k, dtype=np.float64).reshape(d, d), np.asarray(bbar_k, dtype=np.float64).reshape(d))
            pairs[gap] = pair
        drive = inputs[k] if conv == "a" else held
        state = pair[0] @ state + pair[1] * drive
        states[k] = state
        held = float(inputs[k])
    if return_info:
        return states, {"samples": int(gaps.shape[0]), "distinct_gaps": len(pairs), "pair_requests": len(pairs)}
    return states


def _solve_exact(mat, rhs):
    """Gauss-Jordan elimination over the rationals."""
    n = len(rhs)
    rows = [[Fraction(v) for v in mat[i]] + [Fraction(rhs[i])] for i in range(n)]
    for col in range(n):
        piv = next(i for i in range(col, n) if rows[i][col] != 0)
        rows[col], rows[piv] = rows[piv], rows[col]
        pivot = rows[col][col]
        for i in range(n):
            if i != col and rows[i][col] != 0:
                f = rows[i][col] / pivot
                rows[i] = [vi - f * vc for vi, vc in zip(rows[i], rows[col])]
    return [rows[i][n] / rows[i][i] for i in range(n)]


@functools.lru_cache(maxsize=None)
def _a_inverse_e0(d):
    a = lmu_matrices_int(d)[0]
    return tuple(_solve_exact(a, [1] + [0] * (d - 1)))


def _int_matvec(mat, vec):
    return [sum(mij * vj for mij, vj in zip(row, vec)) for row in mat]


def dc_group_delay_mp(d, theta, delta, theta_prime, convention, dps=BASE_DPS):
    """Exact DC group delay (in gaps) of y_k = C(theta'/theta) m_k at the constant gap delta, and the DC gain.

    Convention b: H(z) = C (zI - Abar)^-1 Bbar, tau_b = -H'(1)/H(1) = C (I - Abar)^-1 e0 (because (I - Abar)^-1 Bbar = e0).
    Convention a: H(z) = z C (zI - Abar)^-1 Bbar = z H_b(z), so tau_a = tau_b - 1. Returns (delay, gain) as mpf."""
    d = _order(d)
    conv = _convention(convention)
    c = decoder_exact(d, _window_ratio(theta, theta_prime))
    pair = zoh_pair_mp(d, theta, delta, dps)
    with mpmath.workdps(pair.dps_fine):
        lhs = mpmath.matrix(d, d)
        for i in range(d):
            for j in range(d):
                lhs[i, j] = (1 if i == j else 0) - pair.abar[i][j]
        e0 = mpmath.matrix(d, 1)
        e0[0, 0] = 1
        x = mpmath.lu_solve(lhs, e0)
        y = mpmath.lu_solve(lhs, mpmath.matrix(list(pair.bbar)))
        cm = [_mpf_from_fraction(ci) for ci in c]
        tau_b = mpmath.fsum(cm[i] * x[i, 0] for i in range(d))
        gain = mpmath.fsum(cm[i] * y[i, 0] for i in range(d))
        delay = tau_b if conv == "b" else tau_b - 1
    return delay, gain


def dc_group_delay(d, theta, delta, theta_prime, convention, dps=BASE_DPS):
    """Float64 of dc_group_delay_mp's delay: units of the gap delta."""
    return mp_to_float64(dc_group_delay_mp(d, theta, delta, theta_prime, convention, dps)[0])


def dc_group_delay_series(d, theta, delta, theta_prime, convention):
    """Exact terms of the small-gap expansion (x = delta/theta, valid while x * spectral radius of A < 2 pi):

    tau = (1/x)(-C A^-1 e0) -+ 1/2 + x (C B)/12 + x**3 (C A^3 e0)/720 + O(x**5), with -C A^-1 e0 = theta'/theta for d >= 2
    and 1 for d = 1 ("+" for convention b, "-" for a). Returns Fractions."""
    d = _order(d)
    conv = _convention(convention)
    r = _window_ratio(theta, theta_prime)
    x = gap_ratio(theta, delta)
    a, b = lmu_matrices_int(d)
    c = decoder_exact(d, r)
    window = -sum(ci * yi for ci, yi in zip(c, _a_inverse_e0(d)))
    a2b = _int_matvec(a, _int_matvec(a, b))
    c_a3e0 = -sum(ci * v for ci, v in zip(c, a2b))
    return {
        "window_fraction": window,
        "leading": window / x + (Fraction(1, 2) if conv == "b" else Fraction(-1, 2)),
        "second_order": x * sum(ci * bi for ci, bi in zip(c, b)) / 12,
        "third_order": x**3 * c_a3e0 / 720,
    }


# ----------------------------------------------------------------------------------------------------------------------
# self-test helpers
# ----------------------------------------------------------------------------------------------------------------------
def _json_safe(obj):
    if isinstance(obj, dict):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    if isinstance(obj, (bool, np.bool_)):
        return bool(obj)
    if isinstance(obj, (int, np.integer)):
        return int(obj)
    if isinstance(obj, Fraction):
        obj = float(obj)
    if isinstance(obj, mpmath.mpf):
        if mpmath.isfinite(obj) and (obj == 0 or 1e-300 <= abs(obj) <= 1e300):
            return float(obj)
        return mpmath.nstr(obj, 17)
    if isinstance(obj, (float, np.floating)):
        return float(obj) if math.isfinite(float(obj)) else str(float(obj))
    return obj


def _crit(name, ok, value=None, bound=None):
    return {"name": name, "ok": bool(ok), "value": value, "bound": bound}


def _det_bareiss(mat):
    """Exact determinant of an integer matrix (fraction-free Bareiss elimination)."""
    m = [list(row) for row in mat]
    n = len(m)
    sign, prev = 1, 1
    for k in range(n - 1):
        if m[k][k] == 0:
            swap = next((i for i in range(k + 1, n) if m[i][k] != 0), None)
            if swap is None:
                return 0
            m[k], m[swap] = m[swap], m[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                m[i][j] = (m[i][j] * m[k][k] - m[i][k] * m[k][j]) // prev
        prev = m[k][k]
    return sign * m[n - 1][n - 1]


def _mp_max_abs(mat):
    return max(abs(mat[i, j]) for i in range(mat.rows) for j in range(mat.cols))


def _mp_matrix_int(rows):
    return mpmath.matrix([list(r) for r in rows])


def _spectral_abscissa_f64(d):
    return float(np.linalg.eigvals(lmu_matrices(d)[0]).real.max())


def _ulps(f, x_frac):
    """|f - x| in units of ulp(f), exactly."""
    return float(abs(Fraction(f) - x_frac) / Fraction(math.ulp(f)))


def _expm_float64_taylor(mat):
    """Plain float64 scaling-and-squaring Taylor exponential (numpy only); informational comparison in T04."""
    mat = np.asarray(mat, dtype=np.float64)
    n = mat.shape[0]
    norm = float(np.abs(mat).sum(axis=0).max())
    squarings = max(0, math.ceil(math.log2(norm / 0.5))) if norm > 0.5 else 0
    x = mat / (2.0**squarings)
    total, term = np.eye(n), np.eye(n)
    for k in range(1, 40):
        term = term @ x / k
        total = total + term
        if np.abs(term).max() <= 1e-18 * np.abs(total).max():
            break
    for _ in range(squarings):
        total = total @ total
    return total


class _EigenExp:
    """exp(A s) applied to vectors through an eigendecomposition of A at `dps` digits (independent of mpmath.expm)."""

    def __init__(self, d, dps):
        self.d = d
        self.dps = dps
        with mpmath.workdps(dps):
            vals, vecs = mpmath.eig(_mp_matrix_int(lmu_matrices_int(d)[0]), left=False, right=True)
            self.vals = list(vals)
            self.vecs = vecs
            self.inv = mpmath.inverse(vecs)
            self.cond = _mp_max_abs(vecs) * _mp_max_abs(self.inv) * d

    def abscissa(self):
        with mpmath.workdps(self.dps):
            return max(mpmath.re(v) for v in self.vals)

    def coeffs(self, vec):
        with mpmath.workdps(self.dps):
            w = self.inv * mpmath.matrix([_mpf_from_fraction(v) if isinstance(v, (int, Fraction)) else v for v in vec])
            return [w[i, 0] for i in range(self.d)]

    def combine(self, z):
        """Re(V z) and max |Im(V z)| for a coefficient list z."""
        with mpmath.workdps(self.dps):
            out = self.vecs * mpmath.matrix(z)
            re = [mpmath.re(out[i, 0]) for i in range(self.d)]
            im = max(abs(mpmath.im(out[i, 0])) for i in range(self.d))
        return re, im

    def apply(self, s, w):
        """Re(V diag(exp(lambda s)) w) for coefficients w = V^-1 x."""
        with mpmath.workdps(self.dps):
            z = [mpmath.exp(lam * s) * wl for lam, wl in zip(self.vals, w)]
        return self.combine(z)[0]


# ----------------------------------------------------------------------------------------------------------------------
# self-test tasks (module level so a spawn pool can run them)
# ----------------------------------------------------------------------------------------------------------------------
def _taylor_integrated(d, tau_q, dps):
    """Fixed-step Taylor integration of Phi' = M Phi, Phi(0) = I, to tau (no expm): steps with ||M h||_1 <= 2."""
    a, b = lmu_matrices_int(d)
    n = d + 1
    norm1 = max([sum(abs(a[i][j]) for i in range(d)) for j in range(d)] + [sum(abs(v) for v in b)])
    steps = max(1, math.ceil(Fraction(norm1) * tau_q / 2))
    with mpmath.workdps(dps):
        h = _mpf_from_fraction(tau_q / steps)
        mat = mpmath.zeros(n, n)
        for i in range(d):
            for j in range(d):
                mat[i, j] = a[i][j] * h
            mat[i, d] = b[i] * h
        tol = mpmath.mpf(10) ** (-(dps + 5))
        prop, term, order = mpmath.eye(n), mpmath.eye(n), 0
        while order < 3 or _mp_max_abs(term) >= tol:
            order += 1
            term = term * mat / order
            prop = prop + term
        phi = mpmath.eye(n)
        for _ in range(steps):
            phi = prop * phi
        abar = tuple(tuple(+phi[i, j] for j in range(d)) for i in range(d))
        bbar = tuple(+phi[i, d] for i in range(d))
    return abar, bbar, steps, order


def _mp_matpow(mat, k):
    result = None
    base = mat
    while k:
        if k & 1:
            result = base if result is None else result * base
        k >>= 1
        if k:
            base = base * base
    return result


def _rounding_row(d, tau, pair):
    fine = _flat(pair.abar, pair.bbar)
    base = _flat(pair.abar_base, pair.bbar_base)
    fine_q = [_mpf_to_fraction(v) for v in fine]
    f64 = [float(q) for q in fine_q]
    ulps_fine = max(_ulps(f, q) for f, q in zip(f64, fine_q))
    ulps_base = max(_ulps(f, _mpf_to_fraction(v)) for f, v in zip(f64, base))
    a, b = lmu_matrices(d)
    aug = np.zeros((d + 1, d + 1))
    aug[:d, :d] = a * tau
    aug[:d, d] = b * tau
    naive = _expm_float64_taylor(aug)
    naive_flat = list(naive[:d, :d].ravel()) + list(naive[:d, d])
    ref = np.array([float(q) for q in fine_q])
    err = np.abs(np.array(naive_flat) - ref)
    nz = ref != 0
    return {
        "d": d,
        "tau": tau,
        "dps_base": pair.dps_base,
        "dps_fine": pair.dps_fine,
        "agree_digits": pair.agree_digits,
        "corner_exact": pair.corner_exact,
        "max_ulps_vs_fine": ulps_fine,
        "max_ulps_vs_base": ulps_base,
        "max_abs_entry": float(np.abs(ref).max()),
        "min_abs_entry": float(np.abs(ref[nz]).min()) if nz.any() else 0.0,
        "naive_f64_err_over_max_entry": float(err.max() / np.abs(ref).max()),
        "naive_f64_max_entrywise_rel_err": float((err[nz] / np.abs(ref[nz])).max()) if nz.any() else 0.0,
    }


def _identity_checks(d, pairs):
    a_int, b_int = lmu_matrices_int(d)
    out = {"bbar_e0_max_rel": 0.0, "ab_rowwise_max_ratio": 0.0, "liouville": [], "semigroup": []}
    for tau, pair in pairs.items():
        with mpmath.workdps(pair.dps_fine + 10):
            for i in range(d):
                expect = (1 if i == 0 else 0) - pair.abar[i][0]
                got = pair.bbar[i]
                scale = max(abs(got), abs(expect))
                rel = abs(got - expect) / scale if scale != 0 else mpmath.mpf(0)
                out["bbar_e0_max_rel"] = max(out["bbar_e0_max_rel"], float(rel))
                lhs = mpmath.fsum(a_int[i][j] * pair.bbar[j] for j in range(d))
                rhs = mpmath.fsum(pair.abar[i][j] * b_int[j] for j in range(d)) - b_int[i]
                bound = mpmath.fsum(abs(a_int[i][j] * pair.bbar[j]) for j in range(d)) + mpmath.fsum(abs(pair.abar[i][j] * b_int[j]) for j in range(d)) + abs(b_int[i])
                out["ab_rowwise_max_ratio"] = max(out["ab_rowwise_max_ratio"], float(abs(lhs - rhs) / bound))
            if d * d * pair.tau <= 20:
                det = mpmath.det(mpmath.matrix([list(row) for row in pair.abar]))
                expect_det = mpmath.exp(-d * d * _mpf_from_fraction(pair.tau))
                out["liouville"].append({"tau": tau, "rel_err": float(abs(det - expect_det) / expect_det)})
    for tau_from, power, tau_to in SEMIGROUP_CHAIN:
        p_from, p_to = pairs[tau_from], pairs[tau_to]
        with mpmath.workdps(max(p_from.dps_fine, p_to.dps_fine) + 20):
            am = mpmath.matrix([list(row) for row in p_from.abar])
            prod = _mp_matpow(am, power)
            target = mpmath.matrix([list(row) for row in p_to.abar])
            a_rel = _mp_max_abs(prod - target) / _mp_max_abs(target)
            bm = mpmath.matrix(list(p_from.bbar))
            acc = bm
            for _ in range(power - 1):
                acc = am * acc + bm
            btarget = mpmath.matrix(list(p_to.bbar))
            b_rel = _mp_max_abs(acc - btarget) / _mp_max_abs(btarget)
        out["semigroup"].append({"from": tau_from, "power": power, "to": tau_to, "abar_rel": float(a_rel), "bbar_rel": float(b_rel)})
    return out


def _eig_pair_check(d, pairs, eig):
    b_int = lmu_matrices_int(d)[1]
    rows = []
    with mpmath.workdps(eig.dps):
        wb = eig.coeffs(b_int)
        for tau in T03B_TAUS:
            pair = pairs[tau]
            t = _mpf_from_fraction(pair.tau)
            ex = [mpmath.exp(lam * t) for lam in eig.vals]
            scaled = eig.vecs.copy()
            for i in range(d):
                for col in range(d):
                    scaled[i, col] = scaled[i, col] * ex[col]
            abar_c = scaled * eig.inv
            abar_e = tuple(tuple(mpmath.re(abar_c[i, j]) for j in range(d)) for i in range(d))
            imag = max(abs(mpmath.im(abar_c[i, j])) for i in range(d) for j in range(d))
            bbar_e, imag_b = eig.combine([(e - 1) / lam * w for e, lam, w in zip(ex, eig.vals, wb)])
            digits = _agreement_digits(_flat(abar_e, bbar_e), _flat(pair.abar, pair.bbar), eig.dps)
            rows.append({"tau": tau, "agree_digits": digits, "max_imag": float(max(imag, imag_b))})
    return {"d": d, "dps": eig.dps, "cond_estimate": float(eig.cond), "rows": rows}


def _task_d_sweep(d):
    """T01 (mp eigenvalues), T03a/T03b, T04 and T05 for one order d over D_SWEEP_TAUS."""
    out = {"d": d}
    pairs = {}
    rows = []
    for tau in D_SWEEP_TAUS:
        t0 = time.perf_counter()
        pair = zoh_pair_mp(d, 1.0, tau)
        pairs[tau] = pair
        row = _rounding_row(d, tau, pair)
        row["seconds"] = time.perf_counter() - t0
        rows.append(row)
    out["t04_rows"] = rows
    out["t05"] = _identity_checks(d, pairs)
    if d in T03A_DS:
        t03a = []
        for tau in T03A_TAUS:
            pair = pairs[tau]
            abar_t, bbar_t, steps, order = _taylor_integrated(d, pair.tau, BASE_DPS)
            with mpmath.workdps(pair.dps_fine):
                diff = max(abs(x - y) for x, y in zip(_flat(abar_t, bbar_t), _flat(pair.abar, pair.bbar)))
            digits = _agreement_digits(_flat(abar_t, bbar_t), _flat(pair.abar, pair.bbar), pair.dps_fine)
            t03a.append({"tau": tau, "steps": steps, "taylor_order": order, "max_abs_diff": float(diff), "min_agree_digits": digits})
        out["t03a"] = t03a
    eig = None
    if d in T03B_DS:
        eig = _EigenExp(d, T03B_DPS)
        out["t03b"] = _eig_pair_check(d, pairs, eig)
    elif d in EIG_ABSCISSA_DS:
        eig = _EigenExp(d, BASE_DPS)
    if eig is not None:
        out["t01_mp_abscissa"] = float(eig.abscissa())
        out["t01_mp_dps"] = eig.dps
    out["t01_f64_abscissa"] = _spectral_abscissa_f64(d)
    return out


def _task_t01_exact():
    lit_a = ((-1, -1, -1, -1), (3, -3, -3, -3), (-5, 5, -5, -5), (7, -7, 7, -7))
    lit_b = (1, -3, 5, -7)
    a4, b4 = lmu_matrices_int(4)
    failures = {"A e0 = -B": [], "A (e0 + e1) = -2 e0": [], "trace A = -d^2": [], "det A = (-1)^d 2^(d-1) prod(2i+1)": []}
    abscissae = {}
    for d in D_SWEEP:
        a, b = lmu_matrices_int(d)
        if any(a[i][0] != -b[i] for i in range(d)):
            failures["A e0 = -B"].append(d)
        if d >= 2 and any(a[i][0] + a[i][1] != (-2 if i == 0 else 0) for i in range(d)):
            failures["A (e0 + e1) = -2 e0"].append(d)
        if sum(a[i][i] for i in range(d)) != -d * d:
            failures["trace A = -d^2"].append(d)
        if _det_bareiss(a) != (-1) ** d * 2 ** (d - 1) * math.prod(2 * i + 1 for i in range(d)):
            failures["det A = (-1)^d 2^(d-1) prod(2i+1)"].append(d)
        abscissae[d] = _spectral_abscissa_f64(d)
    return {"literal_ok": a4 == lit_a and b4 == lit_b, "failures": failures, "f64_abscissa": abscissae}


def _inverse_exact(mat):
    n = len(mat)
    cols = [_solve_exact(mat, [1 if i == j else 0 for i in range(n)]) for j in range(n)]
    return [[cols[j][i] for j in range(n)] for i in range(n)]


def _task_t02():
    worst = 0.0
    for k in range(101):
        r = k / 100
        exact = decoder_exact(64, Fraction(r))
        x = 2.0 * r - 1.0
        for i in range(64):
            coef = np.zeros(i + 1)
            coef[i] = 1.0
            worst = max(worst, abs(float(np_legendre.legval(x, coef)) - float(exact[i])))
    p0, p1 = decoder_exact(64, 0), decoder_exact(64, 1)
    endpoints_ok = all(p0[i] == (-1) ** i and p1[i] == 1 for i in range(64))
    coeffs = [shifted_legendre_coefficients(i) for i in range(20)]
    orth_ok = True
    for i in range(20):
        for j in range(i + 1):
            val = sum(Fraction(ci * cj, p + q + 1) for p, ci in enumerate(coeffs[i]) for q, cj in enumerate(coeffs[j]))
            orth_ok = orth_ok and val == (Fraction(1, 2 * i + 1) if i == j else 0)
    moments = []
    for d in range(1, 11):
        a, b = lmu_matrices_int(d)
        ainv = _inverse_exact(a)
        for r in (Fraction(0), Fraction(1, 4), Fraction(1, 3), Fraction(1, 2), Fraction(2, 3), Fraction(1)):
            c = decoder_exact(d, r)
            v = [Fraction(x) for x in b]
            matches = []
            for n in range(2 * d + 2):
                v = [sum(aij * vj for aij, vj in zip(row, v)) for row in ainv]
                matches.append(-sum(ci * vi for ci, vi in zip(c, v)) == (-r) ** n / math.factorial(n))
            n_max = -1
            while n_max + 1 < len(matches) and matches[n_max + 1]:
                n_max += 1
            moments.append({"d": d, "r": str(r), "n_max": n_max})
    return {"legval_max_abs_diff": worst, "endpoints_ok": endpoints_ok, "orthogonality_ok": orth_ok, "moments": moments}


def _task_t03c():
    rows = []
    for d in (1, 4, 16):
        a_int, b_int = lmu_matrices_int(d)
        a_norm = max(sum(abs(v) for v in row) for row in a_int)
        b_norm = max(abs(v) for v in b_int)
        for tau in (1e-4, 1e-5):
            pair = zoh_pair_mp(d, 1.0, tau)
            with mpmath.workdps(pair.dps_fine):
                t = _mpf_from_fraction(pair.tau)
                am = _mp_matrix_int(a_int)
                bm = mpmath.matrix(list(b_int))
                a2 = am * am
                abar = mpmath.matrix([list(row) for row in pair.abar])
                bbar = mpmath.matrix(list(pair.bbar))
                res_a = abar - mpmath.eye(d) - t * am - (t * t / 2) * a2
                res_b = bbar - t * bm - (t * t / 2) * (am * bm)
                inf_a = max(mpmath.fsum(abs(res_a[i, j]) for j in range(d)) for i in range(d))
                inf_b = max(abs(res_b[i, 0]) for i in range(d))
                ta = t * a_norm
                bound_a = mpmath.exp(ta) * ta**3 / 6
                bound_b = mpmath.exp(ta) * ta**2 * t * b_norm / 6
                euler_gap = max(mpmath.fsum(abs((abar - mpmath.eye(d) - t * am)[i, j]) for j in range(d)) for i in range(d)) / (t * t)
                half_a2 = max(mpmath.fsum(abs(a2[i, j]) for j in range(d)) for i in range(d)) / 2
            rows.append({"d": d, "tau": tau, "res_a_inf": float(inf_a), "bound_a": float(bound_a), "res_b_inf": float(inf_b), "bound_b": float(bound_b), "euler_gap_over_tau2": float(euler_gap), "half_norm_a2": float(half_a2)})
    return {"rows": rows}


def _task_t06(d):
    theta = 1.7
    rng = np.random.default_rng(20261207 + d)
    gap_values = [f * theta for f in (0.003, 0.011, 0.05, 0.13, 0.4, 0.9)]
    gaps = [gap_values[i] for i in rng.integers(0, len(gap_values), size=64)]
    inputs = rng.uniform(-1.0, 1.0, size=64)
    u_before = 0.37
    eig = _EigenExp(d, BASE_DPS)
    w0 = eig.coeffs([1] + [0] * (d - 1))
    times = [Fraction(0)]
    for g in gaps:
        times.append(times[-1] + Fraction(g))
    theta_q = Fraction(theta)
    out = {"d": d, "theta": theta, "samples": len(gaps), "distinct_gaps": len(set(gaps))}
    for conv in ("a", "b"):
        states, info = memory_trajectory(d, theta, gaps, inputs, conv, u_before=u_before, return_info=True)
        held = [float(v) for v in inputs] if conv == "a" else [u_before] + [float(v) for v in inputs[:-1]]
        jumps = [held[0]] + [held[k] - held[k - 1] for k in range(1, len(held))]
        worst, scale = 0.0, 1.0
        with mpmath.workdps(BASE_DPS):
            for n in range(1, len(gaps) + 1):
                total = mpmath.fsum(jumps[:n])
                z = [mpmath.mpf(0)] * d
                for k in range(1, n + 1):
                    s = _mpf_from_fraction((times[n] - times[k - 1]) / theta_q)
                    z = [zl + jumps[k - 1] * mpmath.exp(lam * s) * wl for zl, lam, wl in zip(z, eig.vals, w0)]
                decayed = eig.combine(z)[0]
                exact = [(total if i == 0 else 0) - decayed[i] for i in range(d)]
                scale = max(scale, max(float(abs(v)) for v in exact))
                worst = max(worst, max(abs(states[n - 1][i] - float(exact[i])) for i in range(d)))
        out[conv] = {"max_abs_err": worst, "scale": scale, "distinct_gaps_requested": info["distinct_gaps"]}
    return out


def _task_t07():
    d, theta = 6, 1.0
    b_int = lmu_matrices_int(d)[1]
    eig = _EigenExp(d, 40)
    wb = eig.coeffs(b_int)
    out = {}
    for conv in ("a", "b"):
        res = {}
        for n in (100, 200, 400, 800):
            delta = 1.0 / n
            count = int(1.25 * n) + 3
            inputs = np.zeros(count)
            inputs[0] = 1.0 / delta
            states = memory_trajectory(d, theta, [delta] * count, inputs, conv)
            dq = Fraction(delta)
            shift = dq / 2 if conv == "a" else -dq / 2
            e_shift = e_unshift = g_max = 0.0
            for k in range(1, count + 1):
                s = (k - 1) * dq  # t_k - t_1
                if s < Fraction(1, 4) or s > Fraction(5, 4):
                    continue
                g_s = eig.apply(_mpf_from_fraction((s + shift) / Fraction(theta)), wb)
                g_u = eig.apply(_mpf_from_fraction(s / Fraction(theta)), wb)
                g_max = max(g_max, max(abs(float(v)) for v in g_u))
                e_shift = max(e_shift, max(abs(states[k - 1][i] - float(g_s[i]) / theta) for i in range(d)))
                e_unshift = max(e_unshift, max(abs(states[k - 1][i] - float(g_u[i]) / theta) for i in range(d)))
            res[n] = {"e_shift": e_shift / g_max, "e_unshift": e_unshift / g_max}
        res["order_shift"] = math.log2(res[400]["e_shift"] / res[800]["e_shift"])
        res["order_unshift"] = math.log2(res[400]["e_unshift"] / res[800]["e_unshift"])
        out[conv] = res
    return out


def _transfer_mp(abar, bbar, c_mp, z):
    """C (zI - Abar)^-1 Bbar at the complex point z (current mpmath precision)."""
    d = len(bbar)
    lhs = mpmath.matrix(d, d)
    for i in range(d):
        for j in range(d):
            lhs[i, j] = (z if i == j else 0) - abar[i][j]
    x = mpmath.lu_solve(lhs, mpmath.matrix(list(bbar)))
    return mpmath.fsum(c_mp[i] * x[i, 0] for i in range(d))


def _task_t08(name):
    cfg = T08_CONFIGS[name]
    d, theta, per_window = cfg["d"], cfg["theta"], cfg["per_window"]
    delta = theta / per_window
    comps = [(amp, wt / theta, ph) for amp, wt, ph in cfg["components"]]
    alpha = _spectral_abscissa_f64(d)
    burn = math.ceil(40.0 / abs(alpha))
    count = (burn + 2) * per_window
    t = np.arange(1, count + 1) * delta
    u = sum(amp * np.sin(w * t + ph) for amp, w, ph in comps)
    nominal = sum(amp * w * delta / 2 for amp, w, _ in comps)
    pair = zoh_pair_mp(d, theta, delta)
    a_int, b_int = lmu_matrices_int(d)
    out = {"d": d, "theta": theta, "delta": delta, "burn_windows": burn, "samples": count, "nominal_half_gap_shift": nominal, "rows": []}
    ev = slice(burn * per_window, count)
    for conv in ("a", "b"):
        states = memory_trajectory(d, theta, np.full(count, delta), u, conv)
        sign = 1.0 if conv == "a" else -1.0
        for r in T08_RS:
            tp = r * theta
            c_q = decoder_exact(d, _window_ratio(theta, tp))
            y = states @ np.array([float(v) for v in c_q])
            pred = np.zeros(count)
            cont_err = 0.0
            with mpmath.workdps(pair.dps_fine):
                c_mp = [_mpf_from_fraction(v) for v in c_q]
                for amp, w, ph in comps:
                    z = mpmath.expj(w * _mpf_from_fraction(Fraction(delta)))
                    h = _transfer_mp(pair.abar, pair.bbar, c_mp, z)
                    if conv == "a":
                        h = h * z
                    hc = complex(h)
                    pred += amp * np.imag(hc * np.exp(1j * (w * t + ph)))
                    lhs = mpmath.matrix(d, d)
                    for i in range(d):
                        for j in range(d):
                            lhs[i, j] = (1j * w * theta if i == j else 0) - a_int[i][j]
                    xg = mpmath.lu_solve(lhs, mpmath.matrix(list(b_int)))
                    g = mpmath.fsum(c_mp[i] * xg[i, 0] for i in range(d))
                    cont_err += amp * float(abs(g - mpmath.expj(-w * tp)))
            target_shift = sum(amp * np.sin(w * (t - tp + sign * delta / 2) + ph) for amp, w, ph in comps)
            target = sum(amp * np.sin(w * (t - tp) + ph) for amp, w, ph in comps)
            out["rows"].append(
                {
                    "convention": conv,
                    "r": r,
                    "pred_max_abs_diff": float(np.abs(y[ev] - pred[ev]).max()),
                    "err_shifted": float(np.abs(y[ev] - target_shift[ev]).max()),
                    "err_unshifted": float(np.abs(y[ev] - target[ev]).max()),
                    "continuous_err": cont_err,
                }
            )
    return out


def _task_t09(d):
    theta = T09_THETA
    alpha = _spectral_abscissa_f64(d)
    rows = []
    for x in T09_XS:
        delta = x * theta
        xq = gap_ratio(theta, delta)
        count = math.ceil(36.0 / (abs(alpha) * float(xq))) + 10
        abar, bbar = zoh_pair(d, theta, delta)
        for r in T09_RS:
            tp = r * theta
            c = decoder(d, theta, tp)
            for conv in ("a", "b"):
                exact, gain = dc_group_delay_mp(d, theta, delta, tp, conv)
                series = dc_group_delay_series(d, theta, delta, tp, conv)
                tau = float(exact)
                ramp = memory_trajectory(d, theta, np.full(count, delta), np.arange(1, count + 1, dtype=np.float64), conv) @ c
                lag = float(count - ramp[-1])
                imp_in = np.zeros(count)
                imp_in[0] = 1.0
                h = memory_trajectory(d, theta, np.full(count, delta), imp_in, conv) @ c
                centroid = float(np.dot(np.arange(count), h) / h.sum())
                # phase slope -d(arg H)/d(omega) at omega -> 0 of the float64 pair's own transfer function, evaluated in
                # 50-digit arithmetic at omega = 1e-20 (a float64 difference quotient carries an error ~ omega^2 (theta/delta)^3)
                with mpmath.workdps(50):
                    eps = mpmath.mpf("1e-20")
                    z = mpmath.expj(eps)
                    hz = _transfer_mp([[mpmath.mpf(float(v)) for v in row] for row in abar], [mpmath.mpf(float(v)) for v in bbar], [mpmath.mpf(float(v)) for v in c], z)
                    if conv == "a":
                        hz = hz * z
                    phase_delay = float(-mpmath.arg(hz) / eps)
                row = {
                    "x": x,
                    "r": r,
                    "convention": conv,
                    "tau_exact": tau,
                    "dc_gain_minus_1": float(abs(gain - 1)),
                    "ramp_lag": lag,
                    "impulse_centroid": centroid,
                    "phase_slope": phase_delay,
                    "leading": float(series["leading"]),
                    "second_order": float(series["second_order"]),
                    "third_order": float(series["third_order"]),
                    "window_fraction": float(series["window_fraction"]),
                    "samples": count,
                }
                if d == 1:
                    with mpmath.workdps(80):
                        closed = 1 / (1 - mpmath.exp(-_mpf_from_fraction(xq)))
                        closed = closed if conv == "b" else closed - 1
                        row["d1_closed_form_rel_err"] = float(abs(exact - closed) / abs(closed))
                rows.append(row)
    return {"d": d, "spectral_abscissa": alpha, "rows": rows}


def _task_t10():
    out = {}
    calls = []

    def counting_pair(d, theta, gap):
        calls.append(gap)
        return zoh_pair(d, theta, gap)

    rng = np.random.default_rng(7)
    values = [0.013, 0.021, 0.034, 0.055, 0.089]
    gaps = [values[i] for i in rng.integers(0, len(values), size=300)]
    inputs = rng.standard_normal(300)
    _, info = memory_trajectory(5, 0.8, gaps, inputs, "a", pair_fn=counting_pair, return_info=True)
    out["pair_requests"] = len(calls)
    out["distinct_gap_values"] = len(set(gaps))
    out["info"] = info
    const = [0.04] * 50
    ua = memory_trajectory(6, 1.0, const, inputs[:50], "a")
    ub = memory_trajectory(6, 1.0, const, inputs[:50], "b", u_before=0.0)
    out["b_first_state_zero"] = bool(np.all(ub[0] == 0.0))
    out["b_equals_a_shifted_bitwise"] = bool(np.array_equal(ub[1:], ua[:-1]))
    abar, bbar = zoh_pair(6, 1.0, 0.04)
    m = np.zeros(6)
    rec = []
    for u_t in inputs[:50]:
        m = abar @ m + bbar * u_t
        rec.append(m)
    out["a_equals_eq4_recursion_bitwise"] = bool(np.array_equal(np.array(rec), ua))
    bad_calls = {
        "zero gap": lambda: memory_trajectory(3, 1.0, [0.1, 0.0], [1.0, 1.0]),
        "negative gap": lambda: memory_trajectory(3, 1.0, [0.1, -0.1], [1.0, 1.0]),
        "NaN gap": lambda: memory_trajectory(3, 1.0, [0.1, float("nan")], [1.0, 1.0]),
        "length mismatch": lambda: memory_trajectory(3, 1.0, [0.1, 0.1], [1.0]),
        "unknown convention": lambda: memory_trajectory(3, 1.0, [0.1], [1.0], "c"),
        "d = 0": lambda: zoh_pair(0, 1.0, 0.1),
        "theta <= 0": lambda: zoh_pair(3, 0.0, 0.1),
    }
    raised = {}
    for label, call in bad_calls.items():
        try:
            call()
            raised[label] = False
        except ValueError:
            raised[label] = True
    out["value_errors"] = raised
    return out


def _guarded(fn, args):
    t0 = time.perf_counter()
    try:
        return {"ok": True, "value": fn(*args), "seconds": time.perf_counter() - t0}
    except Exception:  # report, do not abort the self-test
        return {"ok": False, "error": traceback.format_exc(), "seconds": time.perf_counter() - t0}


def _run_tasks(tasks, jobs):
    results = {}
    if jobs <= 1:
        for key, fn, args in tasks:
            results[key] = _guarded(fn, args)
        return results
    for var in THREAD_ENV_VARS:
        os.environ.setdefault(var, "1")
    # fork (where available) lets the workers inherit this module even when it was imported by path under any name;
    # with a fork context the executor starts every worker before its manager thread, while the parent is single-threaded
    method = "fork" if "fork" in multiprocessing.get_all_start_methods() else "spawn"
    with ProcessPoolExecutor(max_workers=min(jobs, MAX_JOBS), mp_context=multiprocessing.get_context(method)) as pool:
        futures = {pool.submit(_guarded, fn, args): key for key, fn, args in tasks}
        for fut in as_completed(futures):
            results[futures[fut]] = fut.result()
    return results


# ----------------------------------------------------------------------------------------------------------------------
# self-test assembly
# ----------------------------------------------------------------------------------------------------------------------
TOLERANCES = {
    "T01": "exact integer equality: the d=4 literal of eq. (2); for d=1..64 A e0 = -B, A(e0+e1) = -2 e0 (d>=2), trace A = -d^2, det A = (-1)^d 2^(d-1) prod(2i+1) (Bareiss); float64 spectral abscissa <= -0.5 for d=1..64; mpmath.eig abscissa < 0 for d in {1..16,24,32,48,64} and |float64 - mpmath| <= 1e-6 max(1,|mpmath|)",
    "T02": "eq. (3) exact vs numpy legval(2r-1): <= 1e-12 (i<64, 101 r); P_i(0) = (-1)^i and P_i(1) = 1 exactly; int_0^1 P_i P_j = delta_ij/(2i+1) exactly (i,j<20); -C(r) A^-(n+1) B = (-r)^n/n! exactly for n <= d-1 (all r) and for n <= 2d-1 but not 2d at r = 1 (d=1..10, r in {0,1/4,1/3,1/2,2/3,1})",
    "T03": "(a) fixed-step Taylor integration (no expm, 60 digits) vs the reference pair: max abs diff <= 1e-40, d in {1,2,3,5,8,12,16}, tau in {1e-3,0.1,1,10}; (b) eigendecomposition at 120 digits vs the pair: every entry agrees to >= 20 significant digits, d in {24,32,64}, tau in {1e-3,1,10}; (c) Euler limit, eq. (5): ||Abar - I - tau A - tau^2 A^2/2||_inf <= e^(tau a)(tau a)^3/6 and ||Bbar - tau B - tau^2 AB/2||_inf <= e^(tau a)(tau a)^2 tau b/6 (rigorous), d in {1,4,16}, tau in {1e-4,1e-5}",
    "T04": "d = 1..64, tau in {1e-3, 2^-9, 0.1, 2^-3, 1, 10}: every float64 entry within 0.5 ulp of the fine (>= 100-digit) value and within 0.501 ulp of the 60-digit value; 60/100-digit agreement >= 20 digits; last row of the augmented exponential exactly [0 .. 0 1]; plain float64 expm error reported only",
    "T05": "same pairs: Bbar = e0 - Abar[:,0] per entry within 1e-30 relative; A Bbar = (Abar - I) B row-wise within 1e-30 of sum|A_ij Bbar_j| + sum|Abar_ij B_j| + |B_i|; det Abar = exp(-d^2 tau) within 1e-25 relative where d^2 tau <= 20; Abar(2^-9)^64 = Abar(2^-3), Abar(2^-3)^8 = Abar(1), Abar(1)^10 = Abar(10), Bbar composed alike, max abs diff <= 1e-20 max|result|",
    "T06": "variable gaps (6 values, 64 samples, theta = 1.7), staircase input, both conventions, d in {1,4,12}: max_k ||m_k - m(t_k)||_inf <= 1e-10 max(1, max||m(t_k)||_inf), m(t) by superposed continuous step responses (I - e^(A t/theta)) e0 at exact cumulative times (eigendecomposition)",
    "T07": "d = 6, delta = 1/n, n in {100,200,400,800}, unit-area pulse at the first sample; observed order (n = 400 -> 800) of the error against g(t - t1 + delta/2) (a) or g(t - t1 - delta/2) (b) in [1.8, 2.2], and against g(t - t1) in [0.9, 1.1]",
    "T08": "(A1) decoded output vs the z-domain steady state of its convention: <= 1e-9; (A2) error vs u(t - theta' + delta/2) (a) or u(t - theta' - delta/2) (b) <= P + 0.25 S + 1e-9 (P continuous-time error, S = sum a_j w_j delta/2); (A3) error vs u(t - theta') >= 2 x (A2) error",
    "T09": "exact tau_b = C (I - Abar)^-1 e0, tau_a = tau_b - 1 vs ramp lag, impulse centroid and phase slope (of the float64 pair's transfer function, 50 digits, omega = 1e-20; the plan's float64 omega = 1e-4/max(1,tau) was replaced after a development run, tolerance unchanged): each within 1e-6 max(1,|tau|); DC gain within 1e-25 of 1; d = 1 closed form 1/(1 - e^-x) within 1e-25 relative; |tau - leading| <= d^2 x/6 where d^2 x <= 0.1",
    "T10": "300 samples over 5 distinct gaps -> exactly 5 pair requests; constant gap, u_before = 0: b state k == a state k-1 bitwise and b state 1 == 0; a == eq. (4) recursion bitwise; ValueError for zero/negative/NaN gap, length mismatch, unknown convention, d = 0, theta <= 0",
}

TITLES = {
    "T01": ("eq. (2) matrices: literal, structure, determinant, stability", "eq. (1), (2), p. 2"),
    "T02": ("eq. (3) decoder: values, endpoints, orthogonality, polynomial-window and Pade moments", "eq. (3), p. 2; Pade claim p. 2 and p. 6"),
    "T03": ("ZOH pair against independent integrators (Taylor stepping, eigendecomposition) and the Euler limit", "eq. (1) p. 2; eq. (5) p. 2; ZOH p. 2-3"),
    "T04": ("d = 1..64 sweep: float64 rounding of the pair against the 60- and 100-digit values", "ZOH p. 2-3"),
    "T05": ("high-precision identities: Bbar = (I - Abar) e0, A Bbar = (Abar - I) B, Liouville, semigroup", "eq. (1), (2) p. 2"),
    "T06": ("variable gaps: staircase response vs the exact continuous solution, both conventions", "eq. (1) p. 2; conventions (item 3)"),
    "T07": ("impulse response: the half-gap lead (a) and lag (b) by convergence order", "conventions (item 3)"),
    "T08": ("band-limited delay reconstruction at constant gaps", "eq. (3) p. 2; conventions (item 3)"),
    "T09": ("DC group delay of the reconstructed window at a constant gap", "eq. (3), (4) p. 2; conventions (item 3)"),
    "T10": ("trajectory mechanics: one pair per distinct gap, convention bookkeeping, eq. (4), validation", "eq. (4) p. 2"),
}


def _test(tid, criteria, details):
    return {"id": tid, "title": TITLES[tid][0], "paper": TITLES[tid][1], "tolerance": TOLERANCES[tid], "criteria": criteria, "passed": bool(criteria) and all(c["ok"] for c in criteria), "details": details}


def _value(results, key):
    res = results.get(key)
    if res is None or not res["ok"]:
        return None, (res or {}).get("error", "task missing")
    return res["value"], None


def _assemble(results):
    sweep = {d: _value(results, ("sweep", d)) for d in D_SWEEP}
    errors = {f"sweep d={d}": err for d, (val, err) in sweep.items() if err}
    sweep_ok = {d: val for d, (val, err) in sweep.items() if not err}
    tests = []

    t01, err = _value(results, ("t01",))
    crit = [_crit("task ran", err is None, err)]
    if t01:
        crit.append(_crit("d = 4 literal", t01["literal_ok"]))
        for name, bad in t01["failures"].items():
            crit.append(_crit(f"{name}, d = 1..64", not bad, bad))
        worst = max(t01["f64_abscissa"].values())
        crit.append(_crit("float64 spectral abscissa, d = 1..64", worst <= -0.5, worst, -0.5))
    mp_abs = {d: v["t01_mp_abscissa"] for d, v in sweep_ok.items() if "t01_mp_abscissa" in v}
    crit.append(_crit("mpmath.eig abscissa < 0, all listed d computed", set(mp_abs) == set(EIG_ABSCISSA_DS) and max(mp_abs.values()) < 0, max(mp_abs.values()) if mp_abs else None, 0))
    gaps = {d: abs(sweep_ok[d]["t01_f64_abscissa"] - v) / max(1.0, abs(v)) for d, v in mp_abs.items()}
    crit.append(_crit("float64 vs mpmath abscissa", bool(gaps) and max(gaps.values()) <= 1e-6, max(gaps.values()) if gaps else None, 1e-6))
    tests.append(_test("T01", crit, {"mp_abscissa": mp_abs, "f64_abscissa": (t01 or {}).get("f64_abscissa")}))

    t02, err = _value(results, ("t02",))
    crit = [_crit("task ran", err is None, err)]
    if t02:
        crit.append(_crit("eq. (3) vs numpy legval", t02["legval_max_abs_diff"] <= 1e-12, t02["legval_max_abs_diff"], 1e-12))
        crit.append(_crit("endpoints P_i(0) = (-1)^i, P_i(1) = 1", t02["endpoints_ok"]))
        crit.append(_crit("orthogonality, i, j < 20", t02["orthogonality_ok"]))
        low = [m for m in t02["moments"] if m["n_max"] < m["d"] - 1]
        crit.append(_crit("window exact for polynomials of degree <= d-1 (n_max >= d-1)", not low, low))
        pade = [m for m in t02["moments"] if m["r"] == "1" and m["n_max"] != 2 * m["d"] - 1]
        crit.append(_crit("r = 1: moments match through n = 2d-1 and not 2d (Pade [d-1/d])", not pade, pade))
    tests.append(_test("T02", crit, t02))

    crit = []
    t03a = [dict(row, d=d) for d, v in sweep_ok.items() for row in v.get("t03a", [])]
    worst = max((row["max_abs_diff"] for row in t03a), default=None)
    crit.append(_crit("(a) Taylor stepping vs pair, all cases ran", len(t03a) == len(T03A_DS) * len(T03A_TAUS), len(t03a), len(T03A_DS) * len(T03A_TAUS)))
    crit.append(_crit("(a) max abs diff", worst is not None and worst <= 1e-40, worst, 1e-40))
    t03b = [dict(row, d=d, cond_estimate=v["t03b"]["cond_estimate"]) for d, v in sweep_ok.items() if "t03b" in v for row in v["t03b"]["rows"]]
    least = min((row["agree_digits"] for row in t03b), default=None)
    crit.append(_crit("(b) eigendecomposition vs pair, all cases ran", len(t03b) == len(T03B_DS) * len(T03B_TAUS), len(t03b), len(T03B_DS) * len(T03B_TAUS)))
    crit.append(_crit("(b) min agreement digits", least is not None and least >= 20, least, 20))
    t03c, err = _value(results, ("t03c",))
    crit.append(_crit("(c) task ran", err is None, err))
    if t03c:
        crit.append(_crit("(c) Abar remainder within the series bound", all(r["res_a_inf"] <= r["bound_a"] for r in t03c["rows"]), max(r["res_a_inf"] / r["bound_a"] for r in t03c["rows"]), 1))
        crit.append(_crit("(c) Bbar remainder within the series bound", all(r["res_b_inf"] <= r["bound_b"] for r in t03c["rows"]), max(r["res_b_inf"] / r["bound_b"] for r in t03c["rows"]), 1))
    tests.append(_test("T03", crit, {"a": t03a, "b": t03b, "c": t03c}))

    rows = [row for d in sorted(sweep_ok) for row in sweep_ok[d]["t04_rows"]]
    crit = [_crit("every d computed", not errors, errors)]
    crit.append(_crit("rows", len(rows) == len(D_SWEEP) * len(D_SWEEP_TAUS), len(rows), len(D_SWEEP) * len(D_SWEEP_TAUS)))
    if rows:
        crit.append(_crit("max ulps vs fine", max(r["max_ulps_vs_fine"] for r in rows) <= 0.5, max(r["max_ulps_vs_fine"] for r in rows), 0.5))
        crit.append(_crit("max ulps vs 60-digit", max(r["max_ulps_vs_base"] for r in rows) <= 0.501, max(r["max_ulps_vs_base"] for r in rows), 0.501))
        crit.append(_crit("min 60/100-digit agreement", min(r["agree_digits"] for r in rows) >= AGREE_DIGITS, min(r["agree_digits"] for r in rows), AGREE_DIGITS))
        crit.append(_crit("augmented last row exactly [0 .. 0 1]", all(r["corner_exact"] for r in rows)))
    tests.append(_test("T04", crit, {"rows": rows}))

    t05 = {d: v["t05"] for d, v in sweep_ok.items()}
    crit = [_crit("every d computed", len(t05) == len(D_SWEEP), len(t05), len(D_SWEEP))]
    if t05:
        crit.append(_crit("Bbar = e0 - Abar[:,0]", max(v["bbar_e0_max_rel"] for v in t05.values()) <= 1e-30, max(v["bbar_e0_max_rel"] for v in t05.values()), 1e-30))
        crit.append(_crit("A Bbar = (Abar - I) B", max(v["ab_rowwise_max_ratio"] for v in t05.values()) <= 1e-30, max(v["ab_rowwise_max_ratio"] for v in t05.values()), 1e-30))
        liou = [x["rel_err"] for v in t05.values() for x in v["liouville"]]
        crit.append(_crit("Liouville det Abar = exp(-d^2 tau)", bool(liou) and max(liou) <= 1e-25, max(liou) if liou else None, 1e-25))
        semi = [max(x["abar_rel"], x["bbar_rel"]) for v in t05.values() for x in v["semigroup"]]
        crit.append(_crit("semigroup Abar, Bbar", len(semi) == len(D_SWEEP) * len(SEMIGROUP_CHAIN) and max(semi) <= 1e-20, max(semi), 1e-20))
    tests.append(_test("T05", crit, t05))

    crit, det06 = [], {}
    for d in T06_DS:
        val, err = _value(results, ("t06", d))
        crit.append(_crit(f"d = {d} task ran", err is None, err))
        if val:
            det06[d] = val
            for conv in ("a", "b"):
                crit.append(_crit(f"d = {d} convention {conv}", val[conv]["max_abs_err"] <= 1e-10 * val[conv]["scale"], val[conv]["max_abs_err"], 1e-10 * val[conv]["scale"]))
    tests.append(_test("T06", crit, det06))

    t07, err = _value(results, ("t07",))
    crit = [_crit("task ran", err is None, err)]
    if t07:
        for conv in ("a", "b"):
            crit.append(_crit(f"{conv}: order vs shifted target", 1.8 <= t07[conv]["order_shift"] <= 2.2, t07[conv]["order_shift"], [1.8, 2.2]))
            crit.append(_crit(f"{conv}: order vs unshifted target", 0.9 <= t07[conv]["order_unshift"] <= 1.1, t07[conv]["order_unshift"], [0.9, 1.1]))
    tests.append(_test("T07", crit, t07))

    crit, det08 = [], {}
    for name in T08_CONFIGS:
        val, err = _value(results, ("t08", name))
        crit.append(_crit(f"config {name} task ran", err is None, err))
        if val:
            det08[name] = val
            s = val["nominal_half_gap_shift"]
            for row in val["rows"]:
                tag = f"config {name} {row['convention']} r={row['r']}"
                crit.append(_crit(f"{tag} (A1) vs z-domain steady state", row["pred_max_abs_diff"] <= 1e-9, row["pred_max_abs_diff"], 1e-9))
                bound = row["continuous_err"] + 0.25 * s + 1e-9
                crit.append(_crit(f"{tag} (A2) vs half-gap-shifted delay", row["err_shifted"] <= bound, row["err_shifted"], bound))
                crit.append(_crit(f"{tag} (A3) unshifted error >= 2 x shifted", row["err_unshifted"] >= 2 * row["err_shifted"], row["err_unshifted"], 2 * row["err_shifted"]))
    tests.append(_test("T08", crit, det08))

    crit, det09 = [], {}
    for d in T09_DS:
        val, err = _value(results, ("t09", d))
        crit.append(_crit(f"d = {d} task ran", err is None, err))
        if not val:
            continue
        det09[d] = val
        for row in val["rows"]:
            tag = f"d={d} x={row['x']} r={row['r']} {row['convention']}"
            tol = 1e-6 * max(1.0, abs(row["tau_exact"]))
            for key in ("ramp_lag", "impulse_centroid", "phase_slope"):
                crit.append(_crit(f"{tag} {key}", abs(row[key] - row["tau_exact"]) <= tol, row[key] - row["tau_exact"], tol))
            crit.append(_crit(f"{tag} DC gain", row["dc_gain_minus_1"] <= 1e-25, row["dc_gain_minus_1"], 1e-25))
            if "d1_closed_form_rel_err" in row:
                crit.append(_crit(f"{tag} d = 1 closed form", row["d1_closed_form_rel_err"] <= 1e-25, row["d1_closed_form_rel_err"], 1e-25))
            if d * d * row["x"] <= 0.1:
                crit.append(_crit(f"{tag} leading order", abs(row["tau_exact"] - row["leading"]) <= d * d * row["x"] / 6, row["tau_exact"] - row["leading"], d * d * row["x"] / 6))
    tests.append(_test("T09", crit, det09))

    t10, err = _value(results, ("t10",))
    crit = [_crit("task ran", err is None, err)]
    if t10:
        crit.append(_crit("pair requests == distinct gaps == 5", t10["pair_requests"] == 5 and t10["distinct_gap_values"] == 5, t10["pair_requests"], 5))
        crit.append(_crit("b state 1 is zero", t10["b_first_state_zero"]))
        crit.append(_crit("b state k == a state k-1 (bitwise)", t10["b_equals_a_shifted_bitwise"]))
        crit.append(_crit("a == eq. (4) recursion (bitwise)", t10["a_equals_eq4_recursion_bitwise"]))
        for label, ok in t10["value_errors"].items():
            crit.append(_crit(f"ValueError: {label}", ok))
    tests.append(_test("T10", crit, t10))
    return tests


def _module_sha256():
    with open(MODULE_PATH, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _utc_now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def run_selftest(jobs=1, out_path=SELFTEST_JSON):
    """Run T01-T10 (tolerances in TOLERANCES, fixed before the first run) and write the JSON report."""
    jobs = max(1, min(int(jobs), MAX_JOBS))
    started, t0 = _utc_now(), time.perf_counter()
    heavy = [(("sweep", d), _task_d_sweep, (d,)) for d in D_SWEEP if d > 24]
    light = [(("t08", name), _task_t08, (name,)) for name in T08_CONFIGS]
    light += [(("t09", d), _task_t09, (d,)) for d in T09_DS]
    light += [(("t06", d), _task_t06, (d,)) for d in T06_DS]
    light += [(("t07",), _task_t07, ()), (("t03c",), _task_t03c, ()), (("t02",), _task_t02, ()), (("t01",), _task_t01_exact, ()), (("t10",), _task_t10, ())]
    rest = [(("sweep", d), _task_d_sweep, (d,)) for d in D_SWEEP if d <= 24]
    tasks = sorted(heavy, key=lambda t: -t[2][0]) + light + sorted(rest, key=lambda t: -t[2][0])
    results = _run_tasks(tasks, jobs)
    tests = _assemble(results)
    doc = {
        "schema": "k5-selftest/1",
        "module": str(MODULE_PATH.relative_to(REPO_ROOT)),
        "module_sha256": _module_sha256(),
        "paper": "Voelker, Kajic, Eliasmith, Legendre Memory Units, NeurIPS 2019 (unannotated PDF); eq. (1)-(5) p. 2, eq. (6)-(7) p. 3",
        "started_utc": started,
        "finished_utc": _utc_now(),
        "wall_seconds": time.perf_counter() - t0,
        "environment": {
            "python": sys.version,
            "executable": sys.executable,
            "platform": platform.platform(),
            "numpy": np.__version__,
            "mpmath": mpmath.__version__,
            "mpmath_backend": mpmath.libmp.BACKEND,
            "jobs": jobs,
            "thread_env": {var: os.environ.get(var) for var in THREAD_ENV_VARS},
        },
        "settings": {"base_dps": BASE_DPS, "confirm_extra_dps": CONFIRM_EXTRA_DPS, "agree_digits": AGREE_DIGITS, "d_sweep_taus": D_SWEEP_TAUS},
        "plan": PLAN_RECORD,
        "summary": {"tests": len(tests), "passed": sum(t["passed"] for t in tests), "failed": [t["id"] for t in tests if not t["passed"]]},
        "task_seconds": {" ".join(str(p) for p in key): round(res["seconds"], 2) for key, res in results.items()},
        "tests": tests,
    }
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(_json_safe(doc), fh, indent=1, allow_nan=False)
        fh.write("\n")
    return doc


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p_self = sub.add_parser("selftest", help="run T01-T10 and write selftest.json")
    p_self.add_argument("--jobs", type=int, default=1, help=f"worker processes (at most {MAX_JOBS})")
    p_self.add_argument("--out", default=str(SELFTEST_JSON), help="output JSON path")
    p_pair = sub.add_parser("pair", help="print the float64 ZOH pair as JSON")
    p_pair.add_argument("d", type=int)
    p_pair.add_argument("theta", type=float)
    p_pair.add_argument("delta", type=float)
    args = parser.parse_args(argv)
    if args.command == "selftest":
        doc = run_selftest(jobs=args.jobs, out_path=args.out)
        print(json.dumps(_json_safe(doc["summary"])))
        print(f"wrote {args.out}")
        return 0 if not doc["summary"]["failed"] else 1
    abar, bbar = zoh_pair(args.d, args.theta, args.delta)
    pair = zoh_pair_mp(args.d, args.theta, args.delta)
    print(json.dumps({"d": args.d, "theta": args.theta, "delta": args.delta, "dps_fine": pair.dps_fine, "agree_digits": _json_safe(pair.agree_digits), "Abar": abar.tolist(), "Bbar": bbar.tolist()}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
