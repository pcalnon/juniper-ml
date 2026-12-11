#!/usr/bin/env python3
"""Every number the Phase-1 pre-registration's v1.1 changes, by two independent paths.

Project: juniper-ml
Sub-Project: LMU skill-study reevaluation arc -- Phase-1 pre-registration v1.1 (draft)
Application: scratch computation for the v1.1 drafter (tmp/reeval/v1_1/; not a util/ script)
Author: Paul Calnon
Version: 0.1.0
License: MIT License
Created: 2026-12-05
Status: DRAFT scratch, written under the brief tmp/reeval/briefs/PREREG_V1_1_DRAFT.md
Retire when: RETAINED (numbers.json is the record of the v1.1 text's moved numbers)
Related: reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md (v1.0, read only),
         reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1_log.md (the rulings of 2026-12-04),
         reports/2026-12-03_lmu-skill-reevaluation/l1/q6_values_check.md (the borrow fees),
         reports/2026-12-03_lmu-skill-reevaluation/l1/identity_check.json (L1's realized-Sharpe check)

Method. First every v1.0 number that depends on a value the rulings move is reproduced from v1.0's own values and
compared with the string v1.0 prints (each string is also checked to occur on its v1.0 line). Then the same numbers
are computed under the ruled values (c = 5 bp per round trip; U2's annualized market Sharpe ratio 0.40 rising to 0.45,
Delta S^2 = 0.0425 a year). Each number has two paths:

  path A  the closed form v1.0 states (PR-2.1, PR-2.3, PR-1.3's illustration);
  path B  a numerical derivation from the generative model that does not use the closed form's algebra:
          tensor Gauss-Legendre quadrature of the bivariate normal for the sign rule's gross return and the
          hit rate, Gauss-Hermite quadrature of the mean-variance investor's average conditional squared Sharpe
          ratio, each inverted by Brent's method; compound instead of simple accrual for the borrow fee.

The two paths are compared to a stated tolerance (relative 1e-9 for the deterministic quadratures; 1% relative for
the borrow fee's simple-against-compound accrual, whose difference is the compounding itself).

No study cell, dataset, model or harness is read or imported, so activate() is not called (COMMON_RULES: it gates
runs that import the model or the harness); one BLAS thread is set anyway. The brief names this file numbers.py,
which shadows the standard library's `numbers` module that numpy imports, so the script drops its own directory from
sys.path before importing numpy (`-P` does the same). Run:

    PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B -P tmp/reeval/v1_1/numbers.py
"""

from __future__ import annotations

import sys
from pathlib import Path

_OWN_DIR = Path(__file__).resolve().parent
sys.path[:] = [p for p in sys.path if Path(p or ".").resolve() != _OWN_DIR]

import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import os  # noqa: E402
import platform  # noqa: E402
import time  # noqa: E402

for _var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_var] = "1"

import numpy as np  # noqa: E402  (the thread variables are set first)
import scipy  # noqa: E402
from scipy import optimize  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PREREG_REL = "reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md"
PREREG_V10_SHA256 = "8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba"
OUT_JSON = HERE / "numbers.json"

# ----------------------------------------------------------------------------------------------------------------
# Inputs (each named with its source)
# ----------------------------------------------------------------------------------------------------------------
SESSIONS_A_YEAR = 252  # PR-1.2a: a month is 21 sessions, 252 / 12
GRID = (1, 2, 3, 5, 10, 21, 42, 63)  # PR-1.2a
TABLE_H = (1, 5, 21, 63)  # PR-1.3's magnitudes table
SIGMA_DAILY = 0.018  # PR-1.3's illustration: "Gaussian returns with a daily standard deviation of 1.8%"
P_H_ILLUSTRATION = 0.5  # the table's p_h = 1/2 (independent signs)

V10 = {
    "label": "v1.0 (as printed; ratified 2026-12-04T01:35:00Z)",
    "c": 0.0010,  # "c = 10 basis points per round trip (5 per side)"
    "sharpe_from": 0.50,  # "an annualised Sharpe ratio rising from 0.50 to 0.60"
    "sharpe_to": 0.60,
}
V11 = {
    "label": "v1.1 (the Overtoad's values of 2026-12-04T07:21:04Z)",
    "c": 0.0005,  # "c = 5 bp per round trip (small-trade spread plus zero commission, with margin)"
    "sharpe_from": 0.40,  # "U2: market Sharpe 0.40 rising to 0.45 (Delta S^2 = 0.0425 a year)"
    "sharpe_to": 0.45,
}
STUDY_NO_SKILL_HIT_RATE = 0.5261  # PR-2.3: "its no-skill train-mean predictor scored 0.5261 (its C.1)"
P_H_PERSISTENT_EXAMPLE = 0.144  # PR-2.1: "at p_h 0.144, (2 p_h)^2 = 0.083 of the independent-sign value"
FIVE_TICKER_ORACLE_FLOOR_LOW = 0.0013  # PR-1.3: "a five-ticker pool's (0.0013 to 0.006: its F.1 and I.1)" (cited, not recomputed)
HOLD_SESSIONS = 63  # PR-1.3's borrow remark: "a short held 63 sessions"
# Borrow fees, annual, in basis points (PR-1.3's reviewer estimate; the source check's realized and indicative fees:
# reports/2026-12-03_lmu-skill-reevaluation/l1/q6_values_check.md, short_borrow_fee).
FEES_BP = {
    "v1_0_reviewer_estimate_low": 25.0,  # "a typical 0.25% to 0.5% a year"
    "v1_0_reviewer_estimate_high": 50.0,
    "realized_dd2014_decile_1": 3.0,  # dd2014 Table 2 Panel A, deciles 1 to 8: 3 9 11 12 13 15 19 31
    "realized_dd2014_decile_2": 9.0,
    "realized_dd2014_decile_3": 11.0,
    "realized_dd2014_decile_4": 12.0,
    "realized_dd2014_decile_5": 13.0,
    "realized_dd2014_decile_6": 15.0,
    "realized_dd2014_decile_7": 19.0,
    "realized_dd2014_decile_8": 31.0,
    "realized_davolio2002_vw_mean": 17.0,
    "indicative_dkr2025_bucket_25": 25.0,
    "indicative_dkr2025_bucket_37_5": 37.5,
    "indicative_dkr2025_mode_2016": 50.0,
}

TOL_QUAD_REL = 1e-9
TOL_ACCRUAL_REL = 1e-2

# Each v1.0 string this script reproduces, with the line it is printed on (checked against the pinned file).
V10_PRINTED = {
    "table_u1_h1": (282, "0.0012"),
    "table_u1_h5": (282, "0.00024"),
    "table_u1_h21": (282, "0.000058"),
    "table_u1_h63": (282, "0.000019"),
    "table_u2_h1": (283, "0.00044"),
    "table_u2_h5": (283, "0.0022"),
    "table_u2_h21": (283, "0.0089"),
    "table_u2_h63": (283, "0.025"),
    "crossing": (286, "near h 1.7"),
    "u1_h1_text": (287, "(0.0012)"),
    "narrowly": (288, "narrowly, below a five-ticker pool's (0.0013 to 0.006"),
    "u1_h63_floor_text": (218, "about 0.00002 at h 63"),
    "pr23_hit_rate_r2": (382, "which would map to R2 0.0067, fifteen"),
    "pr23_times": (383, "times SESOI_U2,1;"),
    "pr34_u2_h1": (473, "(SESOI_U2,1 is 0.00044)"),
    "borrow": (213, "a short held 63 sessions pays 6 to 13 bp, about c"),
    "delta_s2": (215, "so Delta(S_a^2) = 0.11 a year"),
    "pr21_u2_formula": (326, "with S_h = 0.50 sqrt(h/252) and DeltaS2_h = 0.11 h/252"),
    "pr21_persistent": (323, "(2 p_h)^2 = 0.083"),
    "pr21_sheppard_064": (319, "0.64 of it"),
    "pr21_pi2_over_4": (319, "pi^2/4 = 2.47"),
    "u5_switch": (286, "SESOI_U5,h is U2's at h 1 and U1's from h 2"),
}

NUMBER_WORDS = {15: "fifteen", 16: "sixteen", 39: "thirty-nine", 40: "forty", 41: "forty-one"}


# ----------------------------------------------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------------------------------------------
def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sig(x: float, n: int = 2) -> str:
    """x rounded to n significant figures, printed in positional notation (as v1.0 prints them)."""
    if x == 0:
        return "0"
    exponent = math.floor(math.log10(abs(x)))
    decimals = max(n - 1 - exponent, 0)
    return f"{round(x, decimals):.{decimals}f}"


def half_up(x: float) -> int:
    return int(math.floor(x + 0.5))


def compare(name: str, a: float, b: float, tol_rel: float, **extra: object) -> dict:
    diff = abs(a - b)
    rel = diff / max(abs(a), abs(b), 1e-300)
    row = {"name": name, "path_a": a, "path_b": b, "abs_diff": diff, "rel_diff": rel, "tol_rel": tol_rel, "pass": rel <= tol_rel}
    row.update(extra)
    return row


# Path B machinery ------------------------------------------------------------------------------------------------
GL_N = 400
_GL_X, _GL_W = np.polynomial.legendre.leggauss(GL_N)
TRUNC = 12.0  # |z| > 12 carries < 1e-32 of a standard normal's mass


def gl(a: float, b: float) -> tuple[np.ndarray, np.ndarray]:
    return 0.5 * (b - a) * _GL_X + 0.5 * (b + a), 0.5 * (b - a) * _GL_W


def phi2(x: np.ndarray, y: np.ndarray, rho: float) -> np.ndarray:
    one = 1.0 - rho * rho
    return np.exp(-(x * x - 2.0 * rho * x * y + y * y) / (2.0 * one)) / (2.0 * math.pi * math.sqrt(one))


def quad_sign_x_times_y(rho: float) -> float:
    """E[sign(x) y] for a standard bivariate normal (x, y) with correlation rho: tensor Gauss-Legendre, each half-plane."""
    total = 0.0
    for lo, hi, sgn in ((0.0, TRUNC, 1.0), (-TRUNC, 0.0, -1.0)):
        xs, wx = gl(lo, hi)
        ys, wy = gl(-TRUNC, TRUNC)
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        total += sgn * float(np.einsum("i,j,ij->", wx, wy, Y * phi2(X, Y, rho)))
    return total


def quad_abs_z() -> float:
    """E|z| for a standard normal, by Gauss-Legendre on each half-line."""
    total = 0.0
    for lo, hi in ((-TRUNC, 0.0), (0.0, TRUNC)):
        zs, wz = gl(lo, hi)
        total += float(np.sum(wz * np.abs(zs) * np.exp(-zs * zs / 2.0) / math.sqrt(2.0 * math.pi)))
    return total


def quad_concordance(rho: float) -> float:
    """P(sign x = sign y) = 2 P(x > 0, y > 0), the positive quadrant by tensor Gauss-Legendre."""
    xs, wx = gl(0.0, TRUNC)
    X, Y = np.meshgrid(xs, xs, indexing="ij")
    return 2.0 * float(np.einsum("i,j,ij->", wx, wx, phi2(X, Y, rho)))


_HE_T, _HE_W = np.polynomial.hermite_e.hermegauss(40)
_HE_W = _HE_W / math.sqrt(2.0 * math.pi)  # weights of E[f(z)], z ~ N(0, 1)


def he_mean(f) -> float:
    return float(np.sum(_HE_W * f(_HE_T)))


def he_mean2(f) -> float:
    Z1, Z2 = np.meshgrid(_HE_T, _HE_T, indexing="ij")
    W = np.outer(_HE_W, _HE_W)
    return float(np.sum(W * f(Z1, Z2)))


# ----------------------------------------------------------------------------------------------------------------
# The quantities, path A (closed form) and path B (numerical)
# ----------------------------------------------------------------------------------------------------------------
def m_h_a(h: float) -> float:
    return SIGMA_DAILY * math.sqrt(2.0 * h / math.pi)


ABS_Z_B = quad_abs_z()


def m_h_b(h: float) -> float:
    return SIGMA_DAILY * math.sqrt(h) * ABS_Z_B


def sesoi_u1_a(c: float, h: float, p_h: float = P_H_ILLUSTRATION) -> float:
    return (c * p_h / m_h_a(h)) ** 2


def sesoi_u1_b(c: float, h: float, p_h: float = P_H_ILLUSTRATION) -> float:
    """rho at which the sign rule's gross return per block, E[sign(x) y] (quadrature), pays the cost c p_h; then rho^2."""
    sd_y = SIGMA_DAILY * math.sqrt(h)
    target = c * p_h
    rho = optimize.brentq(lambda r: sd_y * quad_sign_x_times_y(r) - target, 0.0, 0.9, xtol=1e-15, rtol=1e-15, maxiter=200)
    return rho * rho


def annual(values: dict) -> tuple[float, float]:
    s2 = values["sharpe_from"] ** 2
    ds2 = values["sharpe_to"] ** 2 - values["sharpe_from"] ** 2
    return s2, ds2


def sesoi_u2_a(values: dict, h: float) -> float:
    s2a, ds2a = annual(values)
    s2 = s2a * h / SESSIONS_A_YEAR
    ds2 = ds2a * h / SESSIONS_A_YEAR
    return ds2 / (1.0 + s2 + ds2)


def sesoi_u2_b(values: dict, h: float) -> float:
    """The generative model: r = mu + x + eps, x ~ N(0, v) the knowable mean, eps ~ N(0, 1). The unconditional Sharpe
    ratio S fixes mu^2 = S^2 (1 + v); the informed investor's average conditional squared Sharpe ratio is E[(mu + x)^2]
    (Gauss-Hermite); v solves E[(mu + x)^2] - S^2 = Delta S^2; R2 = v / (1 + v)."""
    s2a, ds2a = annual(values)
    s2 = s2a * h / SESSIONS_A_YEAR
    ds2 = ds2a * h / SESSIONS_A_YEAR

    def gap(v: float) -> float:
        mu = math.sqrt(s2 * (1.0 + v))
        return he_mean(lambda z: (mu + math.sqrt(v) * z) ** 2) - s2 - ds2

    v = optimize.brentq(gap, 0.0, 1.0, xtol=1e-18, rtol=1e-15, maxiter=300)
    return v / (1.0 + v)


def crossing_a(values: dict) -> float:
    k1 = sesoi_u1_a(values["c"], 1.0)  # SESOI_U1,h = k1 / h
    s2a, ds2a = annual(values)
    a = ds2a / SESSIONS_A_YEAR
    b = (s2a + ds2a) / SESSIONS_A_YEAR  # SESOI_U2,h = a h / (1 + b h)
    return (k1 * b + math.sqrt(k1 * k1 * b * b + 4.0 * a * k1)) / (2.0 * a)


def crossing_b(values: dict) -> float:
    return optimize.brentq(lambda h: sesoi_u1_b(values["c"], h) - sesoi_u2_b(values, h), 1.0, 2.0, xtol=1e-13, rtol=1e-15)


def hit_rate_r2_a(p: float) -> float:
    rho = math.sin(math.pi * (p - 0.5))
    return rho * abs(rho)  # ruling (a): the sign is kept


def hit_rate_r2_b(p: float) -> float:
    rho = optimize.brentq(lambda r: quad_concordance(r) - p, -0.9, 0.9, xtol=1e-15, rtol=1e-15)
    return rho * abs(rho)


def borrow_bp_a(fee_bp: float, sessions: int = HOLD_SESSIONS) -> float:
    return fee_bp * sessions / SESSIONS_A_YEAR


def borrow_bp_b(fee_bp: float, sessions: int = HOLD_SESSIONS) -> float:
    return ((1.0 + fee_bp / 1e4) ** (sessions / SESSIONS_A_YEAR) - 1.0) * 1e4


# Observation 2 (a slot): the realized squared Sharpe ratio of the timing strategy against the identity's ----------
def realized_increment_a(s2: float, r2: float) -> float:
    """Closed-form moments (L1's identity_check.json model): weights a = mu + x, return a (a + eps)."""
    v = r2 / (1.0 - r2)
    mu2 = s2 * (1.0 + v)
    num = (mu2 + v) ** 2
    den = 4.0 * mu2 * v + 2.0 * v * v + mu2 + v
    return num / den - s2


def realized_increment_b(s2: float, r2: float) -> float:
    v = r2 / (1.0 - r2)
    mu = math.sqrt(s2 * (1.0 + v))
    sv = math.sqrt(v)
    mean = he_mean2(lambda z1, z2: (mu + sv * z1) * (mu + sv * z1 + z2))
    second = he_mean2(lambda z1, z2: ((mu + sv * z1) * (mu + sv * z1 + z2)) ** 2)
    return mean * mean / (second - mean * mean) - s2


def identity_increment(s2: float, r2: float) -> float:
    return r2 * (1.0 + s2) / (1.0 - r2)


def realized_sesoi(values: dict, h: float, increment) -> float:
    s2a, ds2a = annual(values)
    s2 = s2a * h / SESSIONS_A_YEAR
    ds2 = ds2a * h / SESSIONS_A_YEAR
    return optimize.brentq(lambda r2: increment(s2, r2) - ds2, 1e-12, 0.5, xtol=1e-16, rtol=1e-15, maxiter=300)


# ----------------------------------------------------------------------------------------------------------------
def check_printed(prereg_lines: list[str]) -> list[dict]:
    rows = []
    for key, (line_no, text) in V10_PRINTED.items():
        line = prereg_lines[line_no - 1] if 0 < line_no <= len(prereg_lines) else ""
        rows.append({"string_id": key, "line": line_no, "text": text, "found_on_line": text in line})
    return rows


def compute(values: dict) -> dict:
    out: dict = {"label": values["label"], "inputs": dict(values)}
    s2a = annual(values)[0]
    out["delta_s2_a_year"] = compare("Delta S^2 a year", values["sharpe_to"] ** 2 - s2a, (values["sharpe_to"] - values["sharpe_from"]) * (values["sharpe_to"] + values["sharpe_from"]), TOL_QUAD_REL)
    out["c_per_side_bp"] = values["c"] * 1e4 / 2.0
    out["m_h"] = [compare(f"m_h at h {h}", m_h_a(h), m_h_b(h), TOL_QUAD_REL, h=h) for h in GRID]
    u1 = []
    u2 = []
    for h in GRID:
        a1, b1 = sesoi_u1_a(values["c"], h), sesoi_u1_b(values["c"], h)
        u1.append(compare(f"SESOI_U1,{h}", a1, b1, TOL_QUAD_REL, h=h, rounded=sig(a1)))
        a2, b2 = sesoi_u2_a(values, h), sesoi_u2_b(values, h)
        u2.append(compare(f"SESOI_U2,{h}", a2, b2, TOL_QUAD_REL, h=h, rounded=sig(a2)))
    out["sesoi_u1"] = u1
    out["sesoi_u2"] = u2
    out["sesoi_u5_takes"] = [{"h": h, "u1": r1["path_a"], "u2": r2["path_a"], "min_is": "U1" if r1["path_a"] < r2["path_a"] else "U2"} for h, r1, r2 in zip(GRID, u1, u2)]
    out["u1_h63_one_figure"] = sig(u1[GRID.index(63)]["path_a"], 1)
    xa, xb = crossing_a(values), crossing_b(values)
    out["crossing_h"] = compare("crossing of SESOI_U1,h and SESOI_U2,h", xa, xb, 1e-8, rounded=f"{xa:.1f}")
    ra, rb = hit_rate_r2_a(STUDY_NO_SKILL_HIT_RATE), hit_rate_r2_b(STUDY_NO_SKILL_HIT_RATE)
    out["hit_rate_r2"] = compare("PR-2.3's mapped R2 of the 0.5261 hit rate", ra, rb, TOL_QUAD_REL, rounded=sig(ra))
    u2_h1_a, u2_h1_b = u2[0]["path_a"], u2[0]["path_b"]
    times_a, times_b = ra / u2_h1_a, rb / u2_h1_b
    out["hit_rate_times_sesoi_u2_1"] = compare("mapped R2 over SESOI_U2,1", times_a, times_b, TOL_QUAD_REL, nearest_integer=half_up(times_a), word=NUMBER_WORDS.get(half_up(times_a)))
    out["five_ticker_floor_over_u1_h1"] = FIVE_TICKER_ORACLE_FLOOR_LOW / u1[0]["path_a"]
    return out


def borrow_table(c_bp: float) -> list[dict]:
    rows = []
    for name, fee in FEES_BP.items():
        a, b = borrow_bp_a(fee), borrow_bp_b(fee)
        rows.append(compare(f"{name}: {fee} bp a year over {HOLD_SESSIONS} sessions", a, b, TOL_ACCRUAL_REL, fee_bp_a_year=fee, bp_over_63_sessions=a, rounded_bp=half_up(a), times_c=a / c_bp))
    return rows


def unchanged_checks() -> list[dict]:
    rows = []
    # PR-2.1: Sheppard's (2/pi) arcsin(rho) m_h is about 0.64 of rho m_h at small rho; overstating R2 by pi^2/4.
    rho = 1e-4
    sheppard_b = (2.0 / math.pi) * math.asin(rho) / (quad_sign_x_times_y(rho) / ABS_Z_B)
    rows.append(compare("PR-2.1's 0.64 (Sheppard against exact, small rho)", 2.0 / math.pi, sheppard_b, 1e-6, rounded=sig(2.0 / math.pi)))
    rows.append(compare("PR-2.1's pi^2/4", math.pi ** 2 / 4.0, 1.0 / sheppard_b ** 2, 1e-6, rounded=f"{math.pi ** 2 / 4.0:.2f}"))
    p = P_H_PERSISTENT_EXAMPLE
    ratio_b = sesoi_u1_b(V11["c"], 1.0, p) / sesoi_u1_b(V11["c"], 1.0, 0.5)
    rows.append(compare("PR-2.1's (2 p_h)^2 at p_h 0.144 (independent of c)", (2.0 * p) ** 2, ratio_b, TOL_QUAD_REL, rounded=sig((2.0 * p) ** 2)))
    return rows


def observation_2() -> dict:
    out: dict = {"note": "Slot O2 only: computed so that the slot's candidate texts carry checked numbers; v1.1's body uses none of them."}
    # Reproduce L1's identity_check.json closed form at v1.0's illustration (h 63: S_h 0.25, R2 0.025 -> 0.01999158...).
    out["l1_reproduction_h63"] = compare("L1's realised_increment_closed_form at h 63 (v1.0)", realized_increment_a(0.0625, 0.025), 0.01999158249158249, 1e-12)
    limits = []
    for values in (V10, V11):
        s2a, _ = annual(values)
        for h in TABLE_H:
            s2 = s2a * h / SESSIONS_A_YEAR
            lim_a = (1.0 - 3.0 * s2) / (1.0 + s2)
            r2 = 1e-7
            lim_b = realized_increment_b(s2, r2) / identity_increment(s2, r2)
            limits.append(compare(f"{values['label'][:4]} ratio limit as R2 -> 0 at h {h}", lim_a, lim_b, 1e-5, h=h, version=values["label"][:4], rounded=f"{lim_a:.3f}"))
    out["ratio_limit"] = limits
    realized = []
    for h in TABLE_H:
        a = realized_sesoi(V11, h, realized_increment_a)
        b = realized_sesoi(V11, h, realized_increment_b)
        realized.append(compare(f"v1.1 SESOI_U2,{h} read on the realized squared Sharpe ratio", a, b, 1e-8, h=h, rounded=sig(a), identity_reading=sesoi_u2_a(V11, h)))
    out["realized_reading_sesoi_u2_v1_1"] = realized
    # What else the realized reading would move in v1.1's text: the crossing with SESOI_U1,h and PR-2.3's multiple.
    xa = optimize.brentq(lambda h: sesoi_u1_a(V11["c"], h) - realized_sesoi(V11, h, realized_increment_a), 1.0, 2.0, xtol=1e-13, rtol=1e-15)
    xb = optimize.brentq(lambda h: sesoi_u1_b(V11["c"], h) - realized_sesoi(V11, h, realized_increment_b), 1.0, 2.0, xtol=1e-13, rtol=1e-15)
    out["realized_reading_crossing_v1_1"] = compare("v1.1 crossing, SESOI_U2 read on the realized squared Sharpe ratio", xa, xb, 1e-8, rounded=f"{xa:.1f}")
    ta = hit_rate_r2_a(STUDY_NO_SKILL_HIT_RATE) / realized_sesoi(V11, 1.0, realized_increment_a)
    tb = hit_rate_r2_b(STUDY_NO_SKILL_HIT_RATE) / realized_sesoi(V11, 1.0, realized_increment_b)
    out["realized_reading_times_v1_1"] = compare("v1.1 mapped R2 of 0.5261 over the realized-reading SESOI_U2,1", ta, tb, TOL_QUAD_REL, nearest_integer=half_up(ta), word=NUMBER_WORDS.get(half_up(ta)))
    return out


def main() -> int:
    t0 = time.process_time()
    prereg = REPO / PREREG_REL
    digest = sha256_file(prereg)
    if digest != PREREG_V10_SHA256:
        raise SystemExit(f"{PREREG_REL} has sha256 {digest}, not v1.0's {PREREG_V10_SHA256}: refusing")
    lines = prereg.read_text(encoding="utf-8").splitlines()
    printed = check_printed(lines)

    v10 = compute(V10)
    v11 = compute(V11)

    reproduction = {
        "printed_strings_on_their_lines": printed,
        "table_u1": {f"h{h}": {"computed": v10["sesoi_u1"][GRID.index(h)]["rounded"], "printed": V10_PRINTED[f"table_u1_h{h}"][1]} for h in TABLE_H},
        "table_u2": {f"h{h}": {"computed": v10["sesoi_u2"][GRID.index(h)]["rounded"], "printed": V10_PRINTED[f"table_u2_h{h}"][1]} for h in TABLE_H},
        "crossing": {"computed": v10["crossing_h"]["rounded"], "printed": "1.7"},
        "u1_h63_one_figure": {"computed": v10["u1_h63_one_figure"], "printed": "0.00002"},
        "hit_rate_r2": {"computed": v10["hit_rate_r2"]["rounded"], "printed": "0.0067"},
        "times": {"computed": v10["hit_rate_times_sesoi_u2_1"]["word"], "printed": "fifteen"},
        "pr34": {"computed": v10["sesoi_u2"][0]["rounded"], "printed": "0.00044"},
        "delta_s2": {"computed": f"{v10['delta_s2_a_year']['path_a']:.2f}", "printed": "0.11"},
        "borrow_6_to_13": {"computed": f"{half_up(borrow_bp_a(25.0))} to {half_up(borrow_bp_a(50.0))}", "printed": "6 to 13"},
        "u5_switch": {"computed": [r["min_is"] for r in v10["sesoi_u5_takes"]], "printed": "U2 at h 1, U1 from h 2"},
    }
    for key in ("table_u1", "table_u2"):
        for cell in reproduction[key].values():
            cell["match"] = cell["computed"] == cell["printed"]
    for key in ("crossing", "u1_h63_one_figure", "hit_rate_r2", "times", "pr34", "delta_s2", "borrow_6_to_13"):
        reproduction[key]["match"] = reproduction[key]["computed"] == reproduction[key]["printed"]
    reproduction["u5_switch"]["match"] = reproduction["u5_switch"]["computed"] == ["U2"] + ["U1"] * (len(GRID) - 1)

    borrow_v10 = borrow_table(V10["c"] * 1e4)
    borrow_v11 = borrow_table(V11["c"] * 1e4)
    unchanged = unchanged_checks()
    obs2 = observation_2()

    every = []
    for block in (v10, v11):
        every += [block["delta_s2_a_year"], *block["m_h"], *block["sesoi_u1"], *block["sesoi_u2"], block["crossing_h"], block["hit_rate_r2"], block["hit_rate_times_sesoi_u2_1"]]
    every += borrow_v10 + borrow_v11 + unchanged + [obs2["l1_reproduction_h63"], *obs2["ratio_limit"], *obs2["realized_reading_sesoi_u2_v1_1"], obs2["realized_reading_crossing_v1_1"], obs2["realized_reading_times_v1_1"]]
    n_fail = sum(1 for r in every if not r["pass"])
    repro_ok = all(c["match"] for k in ("table_u1", "table_u2") for c in reproduction[k].values()) and all(reproduction[k]["match"] for k in ("crossing", "u1_h63_one_figure", "hit_rate_r2", "times", "pr34", "delta_s2", "borrow_6_to_13", "u5_switch")) and all(r["found_on_line"] for r in printed)

    v11_text = {
        "table_u1_row": " | ".join(v11["sesoi_u1"][GRID.index(h)]["rounded"] for h in TABLE_H),
        "table_u2_row": " | ".join(v11["sesoi_u2"][GRID.index(h)]["rounded"] for h in TABLE_H),
        "crossing": v11["crossing_h"]["rounded"],
        "u1_h1": v11["sesoi_u1"][0]["rounded"],
        "u1_h63_one_figure": v11["u1_h63_one_figure"],
        "u2_h1": v11["sesoi_u2"][0]["rounded"],
        "times_word": v11["hit_rate_times_sesoi_u2_1"]["word"],
        "times_value": v11["hit_rate_times_sesoi_u2_1"]["path_a"],
        "five_ticker_floor_over_u1_h1": v11["five_ticker_floor_over_u1_h1"],
        "u5_takes": [r["min_is"] for r in v11["sesoi_u5_takes"]],
        "c_per_side_bp": v11["c_per_side_bp"],
        "delta_s2": v11["delta_s2_a_year"]["path_a"],
        "borrow_realized_bp_range": [min(r["bp_over_63_sessions"] for r in borrow_v11 if r["name"].startswith("realized_dd2014_decile_") and not r["name"].startswith("realized_dd2014_decile_8")), max(r["bp_over_63_sessions"] for r in borrow_v11 if r["name"].startswith("realized_dd2014_decile_") and not r["name"].startswith("realized_dd2014_decile_8"))],
        "borrow_indicative_bp_range": [borrow_bp_a(25.0), borrow_bp_a(37.5)],
    }

    result = {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "script": {"path": str(Path(__file__).resolve().relative_to(REPO)), "sha256": sha256_file(Path(__file__))},
        "environment": {"python": sys.version, "executable": sys.executable, "platform": platform.platform(), "numpy": np.__version__, "scipy": scipy.__version__, "blas_threads_env": {v: os.environ.get(v) for v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS")}, "dont_write_bytecode": sys.dont_write_bytecode},
        "pin_check": "not applicable: no model, harness, archive or study data is imported or read (COMMON_RULES gate activate() on those)",
        "prereg_v1_0": {"path": PREREG_REL, "sha256_expected": PREREG_V10_SHA256, "sha256_actual": digest, "matches": digest == PREREG_V10_SHA256},
        "seeds": "none: both paths are deterministic (closed forms; Gauss-Legendre with 400 nodes per axis on [-12, 12] halves; Gauss-Hermite with 40 nodes; Brent's method)",
        "inputs": {"sessions_a_year": SESSIONS_A_YEAR, "grid": GRID, "table_h": TABLE_H, "sigma_daily": SIGMA_DAILY, "p_h_illustration": P_H_ILLUSTRATION, "v1_0": V10, "v1_1": V11, "study_no_skill_hit_rate": STUDY_NO_SKILL_HIT_RATE, "p_h_persistent_example": P_H_PERSISTENT_EXAMPLE, "five_ticker_oracle_floor_low_cited": FIVE_TICKER_ORACLE_FLOOR_LOW, "hold_sessions": HOLD_SESSIONS, "fees_bp_a_year": FEES_BP},
        "paths": {"A": "closed forms as v1.0 states them (PR-2.1, PR-2.3, PR-1.3's illustration); the crossing by the quadratic formula", "B": "numerical: the sign rule's gross return E[sign(x) y] and the hit rate's concordance by tensor Gauss-Legendre quadrature of the bivariate normal density, E|z| likewise, the informed investor's E[(mu + x)^2] by Gauss-Hermite, each inverted by Brent's method; the crossing by Brent's method on path B's functions; the borrow fee by compound accrual"},
        "tolerances": {"quadrature_relative": TOL_QUAD_REL, "crossing_relative": 1e-8, "accrual_relative": TOL_ACCRUAL_REL, "observation_2_limit_relative": 1e-5},
        "v1_0_reproduction": reproduction,
        "v1_0_values": v10,
        "v1_1_values": v11,
        "v1_1_text_values": v11_text,
        "borrow_fee_v1_0_c": borrow_v10,
        "borrow_fee_v1_1_c": borrow_v11,
        "unchanged_number_checks": unchanged,
        "observation_2_slot": obs2,
        "summary": {"comparisons": len(every), "failed": n_fail, "v1_0_reproduced": repro_ok, "cpu_seconds": round(time.process_time() - t0, 2)},
    }
    OUT_JSON.write_text(json.dumps(result, indent=1, sort_keys=False) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"]))
    print(json.dumps(v11_text, indent=1))
    return 0 if (n_fail == 0 and repro_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
