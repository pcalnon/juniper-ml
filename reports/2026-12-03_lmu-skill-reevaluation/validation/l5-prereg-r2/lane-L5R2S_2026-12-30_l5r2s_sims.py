#!/usr/bin/env python
"""Lane L5R2S: synthetic checks of v0.5's changed rules. No L5 data is read.
Created: 2026-12-30. Status: single-use. Seeded; one process, one BLAS thread."""
import numpy as np
from scipy import stats

rng = np.random.default_rng(20261230)


def part1():
    print("PART 1 (R1-S6): level at the boundary, normal paired differences, e_E2 = 1; 400,000 reps")
    c = 2 * (stats.norm.ppf(.95) + stats.norm.ppf(.90)) ** 2
    for sd in (.25, .5, 1., 1.5, 2.):
        R = 400000
        x = rng.normal(1.0, sd, (R, 3))  # true D at +e_E2
        s1, m3 = x.std(1, ddof=1), x.mean(1)
        n = np.maximum(3, np.ceil(c * s1 ** 2)).astype(int)
        k = n - 3
        extra_mean = rng.normal(1.0, sd / np.sqrt(np.maximum(k, 1)))
        ss_extra = np.where(k > 1, sd ** 2 * rng.chisquare(np.maximum(k - 1, 1)), 0.0)
        mean = np.where(k > 0, (3 * m3 + k * extra_mean) / n, m3)
        ss = 2 * s1 ** 2 + np.where(k > 0, ss_extra + 3 * k / n * (m3 - extra_mean) ** 2, 0)
        t_all = (mean - 1) * np.sqrt(n) / np.sqrt(ss / (n - 1))
        t_st = (mean - 1) * np.sqrt(n) / s1
        q, q2 = stats.t.ppf(.95, n - 1), stats.t.ppf(.95, 2)
        print(f"  sd {sd}: median n {int(np.median(n))}; as ruled, lower {np.mean(t_all < -q):.4f} upper {np.mean(t_all > q):.4f};"
              f" two-stage, lower {np.mean(t_st < -q2):.4f} upper {np.mean(t_st > q2):.4f}")


def sboot(n, mean_block, R):
    idx = np.empty((R, n), int)
    idx[:, 0] = rng.integers(0, n, R)
    new = rng.random((R, n)) < 1 / mean_block
    st = rng.integers(0, n, (R, n))
    for t in range(1, n):
        idx[:, t] = np.where(new[:, t], st[:, t], (idx[:, t - 1] + 1) % n)
    return idx


def part2():
    print("PART 2 (R1-S5): block t (Student t on B - 1) on a centered iid sample; share of samples whose rate at b and at 2b lies in 0.05 +- 0.0207; 400 samples, R 1,000")
    for name, n, h in (("R1 h 63", 19, 63), ("U1 h 63", 14, 63), ("R1 h 42", 29, 42), ("R1 h 21", 59, 21), ("R1 h 10", 124, 10), ("R1 h 2", 630, 2)):
        b = max(2 * h, 15)
        out = {}
        for lab, mb in (("b/h", b / h), ("2b/h", 2 * b / h), ("b (as v0.4)", b)):
            rates = []
            for _ in range(400 if n < 200 else 60):
                x = rng.standard_t(5, n)
                x = x - x.mean()
                y = x[sboot(n, mb, 1000)]
                s = y.std(1, ddof=1)
                t = np.where(s > 0, y.mean(1) * np.sqrt(n) / np.where(s > 0, s, 1), 0)
                rates.append(np.mean(t > stats.t.ppf(.95, n - 1)))
            out[lab] = np.array(rates)
        ok = [np.abs(out[k] - .05) <= .0207 for k in ("b/h", "2b/h")]
        print(f"  {name}: mean block {b / h:.1f} and {2 * b / h:.1f} elements: mean rate {out['b/h'].mean():.3f}, {out['2b/h'].mean():.3f};"
              f" pass at b {ok[0].mean():.2f}, at 2b {ok[1].mean():.2f}, both {(ok[0] & ok[1]).mean():.2f}; at b elements: rate {out['b (as v0.4)'].mean():.3f}; no-restart share {(1 - 1 / b) ** (n - 1):.2f}")


def part3():
    print("PART 3 (R1-S4): the percentile bound at level a below 0 against share(D* >= 0) <= a; 20,000 synthetic D*, B 10,000")
    for a in (.05 / 16, .05 / 8, .05):
        dis = 0
        for _ in range(4000):
            d = rng.normal(-rng.uniform(1, 4), 1, 10000)
            dis += (np.quantile(d, 1 - a) < 0) != (np.mean(d >= 0) <= a)
        print(f"  a {a:.6f}: disagreements {dis} of 4000")


def nw_t(d, L):
    n = len(d)
    e = d - d.mean()
    v = e @ e / n
    for k in range(1, L + 1):
        v += 2 * (1 - k / (L + 1)) * (e[k:] @ e[:-k]) / n
    return d.mean() / np.sqrt(v / n) if v > 0 else 0.0


def part4():
    print("PART 4 (ruling L5R-Q2 with L5-4.9 (a)): one path, one signal; share of cells in which, at one or more levels, the fitted one-column model detects and the shrunk oracle does not")
    levels = [.0002, .0005, .001, .002, .005, .01, .02, .03, .05, .1, .15, .2]
    for rho in (0.0, .85):
        for crit in ("U2 (Bartlett 2, 1.65)", "A.6 (t > 2 at 7 and 15)"):
            anyv = 0
            nonmono = 0
            R = 400
            for _ in range(R):
                n = 1518
                e = rng.standard_t(5, n) / np.sqrt(5 / 3)
                u = rng.standard_normal(n)
                x = u.copy()
                for t in range(1, n):
                    x[t] = rho * x[t - 1] + np.sqrt(1 - rho ** 2) * u[t]
                x = (x - x.mean()) / x.std()
                m = n // 6
                bad = False
                det = []
                for r2 in levels:
                    s = x * np.sqrt(r2 / (1 - r2)) * e.std()
                    y = e + s
                    df, ds = [], []
                    for k in range(1, 6):
                        tr, ev = slice(0, k * m - 64 if k * m > 128 else k * m), slice(k * m, (k + 1) * m)
                        mu = y[tr].mean()
                        xb = x[tr].mean()
                        beta = ((x[tr] - xb) @ (y[tr] - mu)) / ((x[tr] - xb) @ (x[tr] - xb))
                        f = mu + beta * (x[ev] - xb)
                        g = mu + .01 * s[ev]
                        b0 = (y[ev] - mu) ** 2
                        df.append(b0 - (y[ev] - f) ** 2)
                        ds.append(b0 - (y[ev] - g) ** 2)
                    df, ds = np.concatenate(df), np.concatenate(ds)
                    if crit[0] == "U":
                        a, c = nw_t(df, 2) > 1.65, nw_t(ds, 2) > 1.65
                    else:
                        a, c = (min(nw_t(z, 7), nw_t(z, 15)) > 2 for z in (df, ds))
                    det.append(a)
                    bad |= a and not c
                anyv += bad
                first = det.index(True) if True in det else len(det)
                nonmono += not all(det[first:])
            print(f"  signal AR {rho}, {crit}: {anyv / R:.3f} of {R} paths fail the exact comparison at some level; {nonmono / R:.3f} have a non-monotone step")


def part5():
    print("PART 5 (ruling L5R-Q1, no multiplicity): P(at least one unit's one-sided 95% interval excludes 0, in the direction its point has, and its point is beyond the margin) with NO change anywhere")
    # 22 datasets (D 12, C1 to C3 8, pooled 2) x d 4, 8, 16 at one horizon, L5-7.2 on absret; one-factor correlations
    def draw(R, rg, rp, rd):
        # rg: common to all; rp: common to a period group; rd: common to a dataset; remainder own
        per = np.array([0, 0, 1, 1] * 3 + [0] * 4 + [2] * 4 + [0] * 2)
        own = 1 - rg - rp - rd
        z = np.sqrt(rg) * rng.standard_normal((R, 1, 1)) + np.sqrt(rp) * rng.standard_normal((R, 3))[:, per][:, :, None]
        return z + np.sqrt(rd) * rng.standard_normal((R, 22, 1)) + np.sqrt(own) * rng.standard_normal((R, 22, 3))
    for lab, a in (("low dependence", (0.0, .3, .5)), ("medium", (.1, .5, .3)), ("high", (.3, .5, .15))):
        z = draw(200000, *a)
        for r in (0.0, 1.0, 1.645, 2.5):
            p = np.mean((np.abs(z) > max(1.645, r)).any((1, 2)))
            print(f"  {lab}, margin at {r} standard errors: {p:.3f}")


for f in (part1, part2, part3, part4, part5):
    f()
