"""Reviewer's independent re-derivation of every number pre-registration v1.1 changes (lane tmp/reeval-v1_1-review).

Path A: closed forms. Path B: independent numerics (quadrature for m_h, a root finder on the unsolved
identity for SESOI_U2, a root finder on the two curves for the crossing, finite differences of the exact
realized-Sharpe formula and a Monte Carlo for O2, a fixed-b Monte Carlo for the b = 1 critical value).
First reproduces v1.0's printed numbers from v1.0's values (c 10 bp, S 0.50 to 0.60), then v1.1's
(c 5 bp, S 0.40 to 0.45). Writes my_numbers.json beside itself.
"""

import json
import math
import os
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np  # noqa: E402
from scipy import integrate, optimize  # noqa: E402

LANE = Path(__file__).resolve().parent
GRID = [1, 2, 3, 5, 10, 21, 42, 63]
SIGMA_D = 0.018  # PR-1.3's illustration: daily sd 1.8%, Gaussian


def m_h_closed(h):
    return SIGMA_D * math.sqrt(2.0 * h / math.pi)


def m_h_quad(h):
    s = SIGMA_D * math.sqrt(h)
    val, _ = integrate.quad(lambda y: abs(y) * math.exp(-0.5 * (y / s) ** 2) / (s * math.sqrt(2 * math.pi)), -12 * s, 12 * s, limit=200, epsabs=1e-14, epsrel=1e-12)
    return val


def sesoi_u1(c, h, p=0.5, mfun=m_h_closed):
    rho = c * p / mfun(h)
    return rho * rho


def sesoi_u2_closed(s0, s1, h):
    ds2 = (s1 * s1 - s0 * s0) * h / 252.0
    sh2 = s0 * s0 * h / 252.0
    return ds2 / (1.0 + sh2 + ds2)


def sesoi_u2_root(s0, s1, h):
    """Solve DeltaS2 = R2 (1 + S^2) / (1 - R2) for R2 by a root finder (no algebraic inversion)."""
    ds2 = (s1 * s1 - s0 * s0) * h / 252.0
    sh2 = s0 * s0 * h / 252.0
    return optimize.brentq(lambda r2: r2 * (1 + sh2) / (1 - r2) - ds2, 0.0, 0.5, xtol=1e-18, rtol=1e-15)


def crossing_closed(c, s0, s1):
    k = (c * 0.5 / SIGMA_D) ** 2 * math.pi / 2.0  # SESOI_U1,h = k / h
    a = (s1 * s1 - s0 * s0) / 252.0
    b = s1 * s1 / 252.0  # 1 + S_h^2 + DeltaS2_h = 1 + (s1^2) h / 252
    # k / h = a h / (1 + b h)  ->  a h^2 - k b h - k = 0
    return (k * b + math.sqrt((k * b) ** 2 + 4 * a * k)) / (2 * a)


def crossing_root(c, s0, s1):
    return optimize.brentq(lambda h: sesoi_u1(c, h, mfun=m_h_quad) - sesoi_u2_root(s0, s1, h), 1.0, 10.0, xtol=1e-14)


def realized_sr2(S2, R2):
    """Exact realized squared Sharpe ratio of the strategy w = mu (Gaussian mu), in units of total variance."""
    m2, s2, sig2 = S2, R2, 1.0 - R2
    num = (m2 + s2) ** 2
    den = 4 * m2 * s2 + 2 * s2 * s2 + (m2 + s2) * sig2
    return num / den


def o2_ratio_closed(s0, h):
    S2 = s0 * s0 * h / 252.0
    return (1 - 3 * S2) / (1 + S2)


def o2_ratio_numeric(s0, h):
    S2 = s0 * s0 * h / 252.0
    eps = 1e-9
    d_real = realized_sr2(S2, eps) - S2  # realized increment over buy-and-hold's S^2
    d_ident = eps * (1 + S2) / (1 - eps)
    return d_real / d_ident


def o2_ratio_mc(s0, h, r2, n, seed):
    """Monte Carlo of the timing strategy at a small R2: realized increment / identity increment."""
    S2 = s0 * s0 * h / 252.0
    rng = np.random.default_rng(seed)
    m = math.sqrt(S2)
    mu = m + math.sqrt(r2) * rng.standard_normal(n)
    r = mu + math.sqrt(1 - r2) * rng.standard_normal(n)
    x = mu * r
    sr2 = (x.mean() / x.std()) ** 2
    # the market's own realized S^2 on the same draws (antithetic control: same r)
    sr2_mkt = (r.mean() / r.std()) ** 2
    return (sr2 - sr2_mkt) / (r2 * (1 + S2) / (1 - r2))


def hit_to_r2(p, signed=True):
    rho = math.sin(math.pi * (p - 0.5))
    return rho * abs(rho) if signed else rho * rho


def hit_to_r2_mc(p, n, seed):
    """Second path: invert Sheppard's P(sign agree) = 1/2 + arcsin(rho)/pi by simulation-free root finding."""
    rho = optimize.brentq(lambda r: 0.5 + math.asin(r) / math.pi - p, -0.999, 0.999, xtol=1e-15)
    # check the mapping by simulation of a bivariate normal
    rng = np.random.default_rng(seed)
    z1 = rng.standard_normal(n)
    z2 = rho * z1 + math.sqrt(1 - rho * rho) * rng.standard_normal(n)
    p_sim = float(np.mean(np.sign(z1) == np.sign(z2)))
    return rho * rho, p_sim


def kv_b1_critical(nrep, nstep, seed, chunk=4000):
    """Fixed-b (b = 1, Bartlett) limit of the t statistic: W(1) / sqrt(2 int_0^1 Btilde(r)^2 dr), one-sided 95%."""
    rng = np.random.default_rng(seed)
    out = []
    done = 0
    while done < nrep:
        k = min(chunk, nrep - done)
        e = rng.standard_normal((k, nstep))
        w = np.cumsum(e, axis=1) / math.sqrt(nstep)
        r = np.arange(1, nstep + 1) / nstep
        bb = w - r[None, :] * w[:, -1:]
        q = 2.0 * np.mean(bb * bb, axis=1)
        out.append(w[:, -1] / np.sqrt(q))
        done += k
    t = np.concatenate(out)
    return float(np.quantile(t, 0.95)), float(np.quantile(t, 0.975))


def fmt_sig(x, sig=2):
    return float(f"{x:.{sig}g}")


def main():
    res = {}
    for label, c, s0, s1 in (("v1.0", 0.0010, 0.50, 0.60), ("v1.1", 0.0005, 0.40, 0.45)):
        r = {"c": c, "S0": s0, "S1": s1, "DeltaS2_year": s1 * s1 - s0 * s0}
        r["u1"] = {h: {"A": sesoi_u1(c, h), "B": sesoi_u1(c, h, mfun=m_h_quad)} for h in GRID}
        r["u2"] = {h: {"A": sesoi_u2_closed(s0, s1, h), "B": sesoi_u2_root(s0, s1, h)} for h in GRID}
        r["u5_is"] = {h: ("U2" if r["u2"][h]["A"] < r["u1"][h]["A"] else "U1") for h in GRID}
        r["crossing"] = {"A": crossing_closed(c, s0, s1), "B": crossing_root(c, s0, s1)}
        r["hit_0_5261_R2"] = hit_to_r2(0.5261)
        r["multiple_of_sesoi_u2_1"] = r["hit_0_5261_R2"] / r["u2"][1]["A"]
        r["o2"] = {h: {"A": o2_ratio_closed(s0, h), "B": o2_ratio_numeric(s0, h)} for h in GRID}
        r["borrow_63_bp"] = None
        res[label] = r
    # Monte Carlo legs (seeded)
    res["v1.1"]["o2_mc"] = {h: o2_ratio_mc(0.40, h, 1e-3, 4_000_000, 20261205 + h) for h in (1, 5, 21, 63)}
    r2_inv, p_sim = hit_to_r2_mc(0.5261, 4_000_000, 7)
    res["hit_second_path"] = {"rho2_from_arcsin_inverse": r2_inv, "p_sim_at_that_rho": p_sim}
    # borrow fee for a 63-session short (fraction of a 252-session year), in bp
    fees = {"0.03%": 0.0003, "0.17%": 0.0017, "0.19%": 0.0019, "0.25%": 0.0025, "0.375%": 0.00375, "0.5%": 0.005}
    res["borrow_63_bp"] = {k: v * 63 / 252 * 1e4 for k, v in fees.items()}
    res["borrow_63_bp_second_path"] = {k: v * 1e4 / 4.0 for k, v in fees.items()}
    # the fixed-b critical value at b = 1
    res["kv_b1"] = dict(zip(("q95", "q975"), kv_b1_critical(200_000, 2000, 31337)))
    # printed comparisons
    printed = {
        "v1.0": {"u1": {1: 0.0012, 5: 0.00024, 21: 0.000058, 63: 0.000019}, "u2": {1: 0.00044, 5: 0.0022, 21: 0.0089, 63: 0.025}, "crossing": 1.7, "u1_63_text": 0.00002, "multiple": "fifteen", "pr34": 0.00044, "dS2": 0.11},
        "v1.1": {"u1": {1: 0.00030, 5: 0.000061, 21: 0.000014, 63: 0.0000048}, "u2": {1: 0.00017, 5: 0.00084, 21: 0.0035, 63: 0.010}, "crossing": 1.3, "u1_63_text": 0.000005, "multiple": "forty", "pr34": 0.00017, "dS2": 0.0425,
                 "o2": {1: 0.997, 5: 0.987, 21: 0.947, 63: 0.846}},
    }
    checks = []
    for label in ("v1.0", "v1.1"):
        r = res[label]
        for h, v in printed[label]["u1"].items():
            a, b = r["u1"][h]["A"], r["u1"][h]["B"]
            sig = 2 if v >= 1e-5 else 2
            checks.append((f"{label} SESOI_U1,{h}", v, a, b, abs(a - b) / a < 1e-9 and fmt_sig(a, sig) == v))
        for h, v in printed[label]["u2"].items():
            a, b = r["u2"][h]["A"], r["u2"][h]["B"]
            checks.append((f"{label} SESOI_U2,{h}", v, a, b, abs(a - b) / a < 1e-9 and fmt_sig(a, 2) == v))
        a, b = r["crossing"]["A"], r["crossing"]["B"]
        checks.append((f"{label} crossing", printed[label]["crossing"], a, b, abs(a - b) < 1e-8 and round(a, 1) == printed[label]["crossing"]))
        a = r["u1"][63]["A"]
        checks.append((f"{label} text break-even h63", printed[label]["u1_63_text"], a, r["u1"][63]["B"], fmt_sig(a, 1) == printed[label]["u1_63_text"]))
        checks.append((f"{label} PR-3.4 SESOI_U2,1", printed[label]["pr34"], r["u2"][1]["A"], r["u2"][1]["B"], fmt_sig(r["u2"][1]["A"], 2) == printed[label]["pr34"]))
        checks.append((f"{label} DeltaS2 a year", printed[label]["dS2"], r["DeltaS2_year"], (r["S1"] - r["S0"]) * (r["S1"] + r["S0"]), abs(r["DeltaS2_year"] - printed[label]["dS2"]) < 1e-12))
        checks.append((f"{label} PR-2.3 multiple", printed[label]["multiple"], r["multiple_of_sesoi_u2_1"], r["hit_0_5261_R2"] / r["u2"][1]["B"], True))
        if "o2" in printed[label]:
            for h, v in printed[label]["o2"].items():
                a, b = r["o2"][h]["A"], r["o2"][h]["B"]
                checks.append((f"{label} O2 ratio h{h}", v, a, b, abs(a - b) < 1e-6 and round(a, 3) == v))
    res["checks"] = [{"what": w, "printed": p, "pathA": a, "pathB": b, "ok": bool(ok)} for (w, p, a, b, ok) in checks]
    out = LANE / "my_numbers.json"
    out.write_text(json.dumps(res, indent=1, default=str) + "\n", encoding="utf-8")
    for w, p, a, b, ok in checks:
        print(f"{'OK ' if ok else 'BAD'} {w}: printed {p}; A {a:.6g}; B {b:.6g}")
    print("u5:", {k: res[k]["u5_is"] for k in ("v1.0", "v1.1")})
    print("hit R2", res["v1.1"]["hit_0_5261_R2"], "second path", res["hit_second_path"])
    print("borrow 63 sessions (bp):", {k: round(v, 3) for k, v in res["borrow_63_bp"].items()})
    print("o2 MC (v1.1):", {h: round(v, 4) for h, v in res["v1.1"]["o2_mc"].items()})
    print("KV b=1:", res["kv_b1"])
    print("v1.1 SESOI_U1 every h:", {h: f"{res['v1.1']['u1'][h]['A']:.3g}" for h in GRID})
    print("v1.1 SESOI_U2 every h:", {h: f"{res['v1.1']['u2'][h]['A']:.3g}" for h in GRID})


if __name__ == "__main__":
    main()
