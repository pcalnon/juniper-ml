"""Lane R (V4 result review): A's exact eigenvalues by methods the line did not use, numpy's error against them, the
C6 dead counts, and N7's stored per-gap summaries at every table.

Methods (the line used mpmath.eig at 50/100 digits and Faddeev-LeVerrier + mpmath.polyroots at 50 digits):
  * A from equation (2), written here from the paper's text (tmp/reeval/papers/lmu2019.txt lines 82-85).
  * A's characteristic polynomial three ways, compared exactly: (a) the closed-form denominator of the [d-1/d] Pade
    approximant of exp(-s), made monic; (b) sympy's exact charpoly; (c) det(xI - A) by fraction-free Bareiss
    elimination at x = 0..d, then exact Lagrange interpolation.
  * Its roots by an Aberth-Ehrlich iteration written here, at 60 digits from circle seeds, then Newton-polished at
    200 digits, and CERTIFIED exactly: p(z) and p'(z) evaluated in exact rational arithmetic at each root's decimal
    value; the disk |w - z| <= d |p(z)| / |p'(z)| holds a root of p; pairwise disjoint disks hold exactly one each.
  * numpy's eigenvalues: the pinned model's VariableStepLMUMemory(d, theta).lam after activate() (one BLAS thread).
  * numpy's error: by the min-sum assignment (as the line), by the bottleneck assignment (the smallest max error any
    one-to-one pairing achieves), and matching-free (each numpy value's nearest exact value; the Hausdorff distance).
Writes r3_eigen_and_counts.json beside this script. Read-only everywhere else.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import sys
import time
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
HELPER = REPO / "util" / "ad-hoc" / "2026-12-03_lmu_reeval_pinned_env.py"
PREREG = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "preregistration_phase1.md"
PREREG_SHA = "8f1612320afbaa089b0b53ef1fe1ab3e5683ddc86a1236b2d9f50483c57e44ba"
N7_PATH = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "l0" / "n7_operating_points.json"
N7_SHA = "a1c9775396787747184aed6d1ac3e5b7091896e3975511e25d7c90bde6de16b6"
V4_PATH = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "l3" / "v4_dead_mode_map.json"
V4_SHA = "5147f8d0ba49918f7e6ac6b04875a58ea6f28c93e712fb7442a77e98821c8e5c"
D_EXTRA = (5, 10, 14, 17, 18, 19, 20, 21, 22, 23, 28)  # context only: where numpy's error crosses 1e-12 and 1e-6
ROOT_DPS = 60
POLISH_DPS = 200


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_helper():
    spec = importlib.util.spec_from_file_location("lmu_reeval_pinned_env", HELPER)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


T0 = time.process_time()
for path, want in ((N7_PATH, N7_SHA), (V4_PATH, V4_SHA), (PREREG, PREREG_SHA)):
    if sha256(path) != want:
        raise SystemExit(f"{path} sha256 mismatch: refusing")
PINNED = load_helper()
ACT = PINNED.activate(prereg_path=str(PREREG), prereg_sha256=PREREG_SHA, blas_threads="1")

import mpmath  # noqa: E402
import numpy as np  # noqa: E402
import sympy  # noqa: E402
from juniper_recurrence_model.units.lmu_varstep import VariableStepLMUMemory, lmu_matrices  # noqa: E402
from scipy.optimize import linear_sum_assignment  # noqa: E402

DEAD = math.log(2.0**-53)


def a_paper(d: int) -> list[list[int]]:
    """Equation (2): a_ij = (2i + 1) * (-1 if i < j else (-1)^(i - j + 1)), i, j in [0, d - 1]."""
    out = []
    for i in range(d):
        row = []
        for j in range(d):
            sign = -1 if i < j else (1 if (i - j + 1) % 2 == 0 else -1)
            row.append((2 * i + 1) * sign)
        out.append(row)
    return out


def pade_denominator_monic(d: int) -> list[int]:
    """Monic denominator of the [d-1/d] Pade approximant of exp(-s), highest degree first:
    coefficient of s^j proportional to (2d-1-j)! / (j! (d-j)!)."""
    c = [Fraction(math.factorial(2 * d - 1 - j), math.factorial(j) * math.factorial(d - j)) for j in range(d + 1)]
    lead = c[d]
    mon = [x / lead for x in c]
    assert all(x.denominator == 1 for x in mon), "non-integer coefficient"
    return [int(x) for x in reversed(mon)]


def bareiss_det(m: list[list[int]]) -> int:
    m = [row[:] for row in m]
    n = len(m)
    sign, prev = 1, 1
    for k in range(n - 1):
        if m[k][k] == 0:
            for r in range(k + 1, n):
                if m[r][k] != 0:
                    m[k], m[r] = m[r], m[k]
                    sign = -sign
                    break
            else:
                return 0
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                num = m[i][j] * m[k][k] - m[i][k] * m[k][j]
                q, r = divmod(num, prev)
                assert r == 0, "Bareiss division not exact"
                m[i][j] = q
        prev = m[k][k]
    return sign * m[n - 1][n - 1]


def charpoly_bareiss(a: list[list[int]]) -> list[int]:
    """det(xI - A) at x = 0..d (Bareiss), then exact Lagrange interpolation; highest degree first."""
    d = len(a)
    xs = list(range(d + 1))
    ys = [bareiss_det([[(x if i == j else 0) - a[i][j] for j in range(d)] for i in range(d)]) for x in xs]
    coeffs = [Fraction(0)] * (d + 1)  # lowest first
    for k, xk in enumerate(xs):
        basis = [Fraction(1)]  # lowest first
        denom = 1
        for m, xm in enumerate(xs):
            if m == k:
                continue
            basis = [Fraction(0)] + basis  # times x
            for t in range(len(basis) - 1):
                basis[t] -= xm * basis[t + 1]
            denom *= xk - xm
        for t in range(d + 1):
            coeffs[t] += Fraction(ys[k], denom) * basis[t]
    assert all(c.denominator == 1 for c in coeffs)
    return [int(c) for c in reversed(coeffs)]


def charpoly_sympy(a: list[list[int]]) -> list[int]:
    x = sympy.Symbol("x")
    return [int(c) for c in sympy.Matrix(a).charpoly(x).all_coeffs()]


def horner(c, z):
    acc = 0
    for coef in c:
        acc = acc * z + coef
    return acc


def aberth(coeffs: list[int], dps: int, maxit: int = 3000, tol_digits: int = 40):
    """Stage 1 (seeds only; the certificate decides): Aberth-Ehrlich from circle seeds at ``dps`` digits, stopped at a
    relative correction below 10^-tol_digits (well above the attainable accuracy, so it cannot stagnate)."""
    n = len(coeffs) - 1
    with mpmath.workdps(dps):
        c = [mpmath.mpf(x) for x in coeffs]
        dc = [c[i] * (n - i) for i in range(n)]
        radius = abs(mpmath.mpf(coeffs[-1])) ** (mpmath.mpf(1) / n)
        z = [radius * mpmath.expj(2 * mpmath.pi * k / n + mpmath.mpf("0.4")) for k in range(n)]
        tol = mpmath.mpf(10) ** (-tol_digits)
        for it in range(1, maxit + 1):
            worst = mpmath.mpf(0)
            for k in range(n):  # Gauss-Seidel update
                ratio = horner(c, z[k]) / horner(dc, z[k])
                s = mpmath.fsum(1 / (z[k] - z[j]) for j in range(n) if j != k)
                w = ratio / (1 - ratio * s)
                z[k] -= w
                worst = max(worst, abs(w) / abs(z[k]))
            if worst < tol:
                return z, it
    raise SystemExit(f"Aberth did not converge at degree {n}")


def polish(coeffs: list[int], z, dps: int, steps: int = 5):
    """Stage 2: Newton steps at ``dps`` digits from the stage-1 values; returns the roots and the last step's largest
    relative size."""
    n = len(coeffs) - 1
    with mpmath.workdps(dps):
        c = [mpmath.mpf(x) for x in coeffs]
        dc = [c[i] * (n - i) for i in range(n)]
        out = []
        last = mpmath.mpf(0)
        for r in z:
            r = mpmath.mpc(r)
            for _ in range(steps):
                step = horner(c, r) / horner(dc, r)
                r -= step
            last = max(last, abs(step) / abs(r))
            out.append(r)
        return out, float(last)


def to_fraction(x) -> Fraction:
    """The exact value of an mpf: (-1)^sign * man * 2^exp from its raw tuple (man_exp drops the sign)."""
    sign, man, exp, _bc = mpmath.mpf(x)._mpf_
    man = -int(man) if sign else int(man)
    return Fraction(man * 2**exp) if exp >= 0 else Fraction(man, 2 ** (-exp))


def certify(coeffs: list[int], roots, dps: int):
    """Exact p(z), p'(z) at each root's exact binary value; radius_i = n |p| / |p'|; pairwise disjointness."""
    n = len(coeffs) - 1
    dcoeffs = [coeffs[i] * (n - i) for i in range(n)]
    radii = []
    with mpmath.workdps(dps):
        for r in roots:
            zr, zi = to_fraction(r.real), to_fraction(r.imag)
            pr, pi = Fraction(0), Fraction(0)
            for coef in coeffs:
                pr, pi = pr * zr - pi * zi + coef, pr * zi + pi * zr
            qr, qi = Fraction(0), Fraction(0)
            for coef in dcoeffs:
                qr, qi = qr * zr - qi * zi + coef, qr * zi + qi * zr
            p2, q2 = pr * pr + pi * pi, qr * qr + qi * qi
            # radius = n sqrt(p2 / q2), rounded up by a relative 1e-30 margin
            rad = n * mpmath.sqrt(mpmath.mpf(p2.numerator) / mpmath.mpf(p2.denominator) / (mpmath.mpf(q2.numerator) / mpmath.mpf(q2.denominator))) * (1 + mpmath.mpf("1e-30"))
            radii.append(rad)
        min_gap_ratio = mpmath.inf
        disjoint = True
        for i in range(n):
            for j in range(i + 1, n):
                dist = abs(mpmath.mpc(roots[i]) - mpmath.mpc(roots[j]))
                if dist <= radii[i] + radii[j]:
                    disjoint = False
                min_gap_ratio = min(min_gap_ratio, dist / (radii[i] + radii[j]))
        max_rel_radius = max(radii[i] / abs(mpmath.mpc(roots[i])) for i in range(n))
    return {"disjoint": disjoint, "max_rel_radius": float(max_rel_radius), "min_separation_over_radii": float(min_gap_ratio) if min_gap_ratio != mpmath.inf else None}


def bottleneck(cost):
    """min over permutations of max cost[i][perm[i]]: binary search on the sorted costs + Kuhn's augmenting paths."""
    n = len(cost)
    values = sorted({c for row in cost for c in row})

    def perfect(limit):
        match = [-1] * n

        def augment(i, seen):
            for j in range(n):
                if cost[i][j] <= limit and not seen[j]:
                    seen[j] = True
                    if match[j] < 0 or augment(match[j], seen):
                        match[j] = i
                        return True
            return False

        return all(augment(i, [False] * n) for i in range(n))

    lo, hi = 0, len(values) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if perfect(values[mid]):
            hi = mid
        else:
            lo = mid + 1
    return values[lo]


def main() -> int:
    n7 = json.loads(N7_PATH.read_text(encoding="utf-8"))["result"]
    v4 = json.loads(V4_PATH.read_text(encoding="utf-8"))
    tables = n7["tables"]
    datasets = n7["datasets"]
    d_study = sorted({t["d"] for t in tables})
    d_all = sorted(set(d_study) | set(D_EXTRA))
    out_eig = {}
    exact_c = {}
    lam_np = {}
    for d in d_all:
        t_d = time.process_time()
        a = a_paper(d)
        a_model = lmu_matrices(d)[0]
        a_equal = bool(np.array_equal(a_model, np.array(a, dtype=float)))
        cp_pade = pade_denominator_monic(d)
        cp_sym = charpoly_sympy(a)
        cp_bar = charpoly_bareiss(a)
        roots, iters = aberth(cp_pade, ROOT_DPS)
        roots, last_step = polish(cp_pade, roots, POLISH_DPS)
        cert = certify(cp_pade, roots, POLISH_DPS)
        cert["newton_last_step_rel"] = last_step
        lam = VariableStepLMUMemory(d, 1.0).lam
        lam_np[d] = lam
        with mpmath.workdps(POLISH_DPS):
            exact = [mpmath.mpc(r) for r in roots]
            ex_c = np.array([complex(r) for r in exact])
            exact_c[d] = exact
            # consistency: trace and determinant of A against the roots
            tr = sum(a[i][i] for i in range(d))
            trace_ok = abs(mpmath.fsum(exact) - tr) < mpmath.mpf(10) ** (-80) * max(1, abs(tr))
            prod = mpmath.fprod(exact)
            det_ok = abs(prod - (-1) ** d * cp_pade[-1]) < mpmath.mpf(10) ** (-80) * abs(cp_pade[-1])
            lam_c = np.asarray(lam, dtype=complex)
            rel = [[float(abs(mpmath.mpc(complex(x)) - e) / abs(e)) for e in exact] for x in lam_c]
        rows, cols = linear_sum_assignment(np.array(rel))
        minsum_max = max(rel[i][j] for i, j in zip(rows, cols))
        bott = bottleneck(rel)
        nearest = max(min(row) for row in rel)
        nearest_rev = max(min(rel[i][j] for i in range(d)) for j in range(d))
        rec = {
            "a_model_equals_paper": a_equal,
            "charpoly_pade_eq_sympy": cp_pade == cp_sym,
            "charpoly_pade_eq_bareiss": cp_pade == cp_bar,
            "charpoly_constant_digits": len(str(abs(cp_pade[-1]))),
            "aberth_iterations": iters,
            "certificate": cert,
            "roots_sum_equals_trace": bool(trace_ok),
            "roots_product_equals_det": bool(det_ok),
            "numpy_max_rel_err_minsum_matching": minsum_max,
            "numpy_max_rel_err_bottleneck_matching": bott,
            "numpy_max_rel_err_nearest_exact_per_numpy_value": nearest,
            "numpy_max_rel_err_nearest_numpy_per_exact_value": nearest_rev,
            "re_min": {"numpy": float(lam_c.real.min()), "exact": float(ex_c.real.min())},
            "re_max": {"numpy": float(lam_c.real.max()), "exact": float(ex_c.real.max())},
            "abs_im_max": {"numpy": float(np.abs(lam_c.imag).max()), "exact": float(np.abs(ex_c.imag).max())},
            "exact_re_sorted": sorted(float(x.real) for x in ex_c),
            "numpy_re_sorted": sorted(float(x.real) for x in lam_c),
            "cpu_seconds": round(time.process_time() - t_d, 2),
        }
        if str(d) in v4["eigenvalues"]:
            line = v4["eigenvalues"][str(d)]
            stored_np = np.array([complex(re, im) for re, im in line["numpy_eigenvalues"]])
            rec["line_numpy_eigenvalues_bit_equal"] = bool(stored_np.tobytes() == lam_c.tobytes())
            with mpmath.workdps(60):
                ln = [mpmath.mpc(mpmath.mpf(re), mpmath.mpf(im)) for re, im in line["exact_eigenvalues_50_digits"]]
                dev = max(min(float(abs(x - e) / abs(e)) for e in exact) for x in ln)
            rec["line_exact_vs_mine_max_rel_dev"] = dev
            rec["line_numpy_max_rel_err"] = line["numpy_max_rel_err"]
            rec["line_certification"] = line["certification"]
        out_eig[str(d)] = rec
        print(f"d {d}: charpoly eq {cp_pade == cp_sym and cp_pade == cp_bar}, cert {cert['disjoint']} {cert['max_rel_radius']:.1e}, numpy minsum {minsum_max:.3e} bottleneck {bott:.3e} nearest {nearest:.3e}; {rec['cpu_seconds']} s", flush=True)

    # ---- N7: per-gap summaries (C3), dead counts within one gap and across the span (C6), with numpy and exact ----
    n_pairs = 0
    c3_bad = []
    c3n_bad = []
    one_gap_diff = []
    span_rows = []
    re_z_min_rel_by_d = {}
    max_decades = {}
    for t in tables:
        d, th, lb = t["d"], t["theta"], t["lookback"]
        vs = VariableStepLMUMemory(d, th)
        lam = vs.lam
        assert lam.tobytes() == lam_np[d].tobytes()
        for z in t["z_per_mode"]:
            n_pairs += 1
            g = z["dt"]
            zz = vs.lam * (g / vs.theta)  # the expression of step_matrices
            mine = {"re_z_min": float(zz.real.min()), "re_z_max": float(zz.real.max()), "abs_im_z_max": float(np.abs(zz.imag).max())}
            if any(mine[k] != z[k] for k in mine) or z["dt_over_theta"] != g / th or z["n_modes"] != d:
                c3_bad.append({"key": [d, th, lb], "dt": g, "mine": mine, "n7": {k: z[k] for k in mine}})
            n_np = int(np.sum(zz.real < DEAD))
            if n_np != z["n_modes_decayed_within_step"]:
                c3n_bad.append({"key": [d, th, lb], "dt": g, "mine": n_np, "n7": z["n_modes_decayed_within_step"]})
            with mpmath.workdps(60):
                q_float = mpmath.mpf(g / th)
                q_exact = mpmath.mpf(g) / mpmath.mpf(th)
                dead_ex = -53 * mpmath.log(2)
                n_ex_f = sum(1 for e in exact_c[d] if e.real * q_float < dead_ex)
                n_ex_x = sum(1 for e in exact_c[d] if e.real * q_exact < dead_ex)
                ex_min = min(e.real for e in exact_c[d]) * q_float
                rel_re_min = float(abs(mpmath.mpf(mine["re_z_min"]) - ex_min) / abs(ex_min))
            re_z_min_rel_by_d[d] = max(re_z_min_rel_by_d.get(d, 0.0), rel_re_min)
            max_decades[d] = max(max_decades.get(d, 0.0), -mine["re_z_min"] / math.log(10))
            if n_ex_f != n_np or n_ex_x != n_np:
                one_gap_diff.append({"key": [d, th, lb], "dt": g, "numpy": n_np, "exact_float_ratio": n_ex_f, "exact_rational_ratio": n_ex_x})
        # the span: median over distinct (dataset, split) pairs of window_elapsed_days.median
        pairs = sorted({(r["dataset"], s) for r in t["rows"] for s in (("trainval",) if r["kind"] == "crossval" else ("train", "test"))})
        spans = [datasets[ds]["splits"][s]["window_elapsed_days"]["median"] for ds, s in pairs if s in datasets[ds]["splits"]]
        missing = [p for p in pairs if p[1] not in datasets[p[0]]["splits"]]
        T = float(np.median(spans))
        n_np_span = int(np.sum((lam * (T / th)).real < DEAD))
        with mpmath.workdps(60):
            n_ex_span = sum(1 for e in exact_c[d] if e.real * mpmath.mpf(T / th) < -53 * mpmath.log(2))
            thr_re_lambda = float(-53 * mpmath.log(2) * th / T)
        span_rows.append({"key": [d, th, lb], "T": T, "T_over_theta": T / th, "n_pairs": len(pairs), "missing": missing, "n_dead_numpy": n_np_span, "n_dead_exact": n_ex_span, "re_lambda_threshold": thr_re_lambda})
    span_diff = [r for r in span_rows if r["n_dead_numpy"] != r["n_dead_exact"]]
    # margins at the differing points: the exact and numpy real parts nearest the threshold
    margins = []
    for r in span_diff:
        d = r["key"][0]
        ex = sorted(float(e.real) for e in exact_c[d])
        nu = sorted(float(x.real) for x in lam_np[d])
        thr = r["re_lambda_threshold"]
        margins.append({"key": r["key"], "threshold_re_lambda": thr, "exact_nearest_below": max(x for x in ex if x < thr) if any(x < thr for x in ex) else None, "exact_nearest_above": min(x for x in ex if x >= thr), "numpy_nearest_below": max(x for x in nu if x < thr) if any(x < thr for x in nu) else None, "numpy_nearest_above": min(x for x in nu if x >= thr)})
    # compare the span records with the line's
    line_pts = {(p["d"], p["theta"], p["lookback"]): p for p in v4["operating_points"]}
    span_vs_line = []
    for r in span_rows:
        lp = line_pts[tuple(r["key"])]["span"]
        if lp["median_days"] != r["T"] or lp["n_dead"] != r["n_dead_numpy"] or lp["n_dead_exact_eigenvalues"] != r["n_dead_exact"]:
            span_vs_line.append({"key": r["key"], "mine": r, "line": {k: lp.get(k) for k in ("median_days", "n_dead", "n_dead_exact_eigenvalues")}})
    span_points_dead = {}
    for r in span_rows:
        if r["n_dead_numpy"] > 0:
            span_points_dead.setdefault(str(r["key"][0]), []).append(round(r["T_over_theta"], 4))
    ratio_ranges = {}
    for r in span_rows:
        slot = ratio_ranges.setdefault(str(r["key"][0]), {"dead": [], "alive": []})
        slot["dead" if r["n_dead_numpy"] > 0 else "alive"].append(r["T_over_theta"])
    ratio_summary = {d: {"n_dead_points": len(v["dead"]), "min_ratio_dead": min(v["dead"]) if v["dead"] else None, "max_ratio_alive": max(v["alive"]) if v["alive"] else None} for d, v in ratio_ranges.items()}
    report = {
        "inputs": {"n7_sha256": N7_SHA, "v4_json_sha256": V4_SHA, "prereg_sha256": PREREG_SHA},
        "activate": {k: ACT[k] for k in ("pins_verified", "packages", "blas") if k in ACT} | {"python": ACT["interpreter"]["python"], "executable": ACT["interpreter"]["executable"]},
        "versions": {"numpy": np.__version__, "mpmath": mpmath.__version__, "sympy": sympy.__version__},
        "eigen": out_eig,
        "n7_pairs": n_pairs,
        "c3_mismatch_bitwise": c3_bad,
        "c3n_mismatch": c3n_bad,
        "one_gap_count_numpy_vs_exact_diff": one_gap_diff,
        "span_count_numpy_vs_exact_diff": span_diff,
        "span_margins_at_differences": margins,
        "span_vs_line_disagreements": span_vs_line,
        "span_points_with_dead_mode_by_d": {d: len(v) for d, v in span_points_dead.items()},
        "span_ratio_summary_by_d": ratio_summary,
        "n7_re_z_min_rel_err_vs_exact_by_d": {str(k): v for k, v in sorted(re_z_min_rel_by_d.items())},
        "max_fastest_mode_decades_per_gap_by_d_numpy": {str(k): v for k, v in sorted(max_decades.items())},
        "cpu_seconds": round(time.process_time() - T0, 2),
    }
    (HERE / "r3_eigen_and_counts.json").write_text(json.dumps(report, indent=1, sort_keys=True, default=str) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("n7_pairs", "c3_mismatch_bitwise", "c3n_mismatch", "one_gap_count_numpy_vs_exact_diff", "span_count_numpy_vs_exact_diff", "span_margins_at_differences", "span_vs_line_disagreements", "span_points_with_dead_mode_by_d", "span_ratio_summary_by_d", "n7_re_z_min_rel_err_vs_exact_by_d", "max_fastest_mode_decades_per_gap_by_d_numpy", "cpu_seconds")}, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
