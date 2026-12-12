#!/usr/bin/env python3
"""
Line L0's numeric checks N1 to N7 (LMU skill-study reevaluation arc): is the model's memory numerically what the paper's mathematics says?

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L0, numeric half L0-N: checks N1 to N7 and the cell grades)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md (Part 5, Method 2; Parts 4.3, 4.4);
         reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md (v1.4: Part 6, PR-6.3 gates; PR-0.7; PR-8.1, PR-8.2; written against v1.0; v1.1 to v1.4 change none of these rules, but v1.1 adds PR-0.7 (18) to (20), v1.2 adds PR-0.7 (21) and v1.3 adds PR-0.7 (22));
         util/ad-hoc/2026-12-03_lmu_reeval_l0_n8_recompute.py (N8); juniper-recurrence#248

What it checks (the plan's Part 5 table; the gates are the pre-registration's PR-6.3, fixed before any run)
-------------------------------------------------------------------------------------------------------
N1  ``lmu_matrices`` A, B against equation (2) written independently, d 1 to 64: exact equality.
N2  the transfer function of (A, B) with the theta' = theta decoder against the [d-1/d] Pade approximant of
    exp(-theta s) (classical closed form, derived independently of the paper's A and B), in exact rational
    arithmetic, d 1 to 64; with the paper's decoder and with the model's ``decode_weights(1.0)``; the theta' = 0
    decoder (paper's and ``decode_weights(0.0)``) against 1 at every order 0 to d.
N3  ``step_matrices`` against mpmath 1.3.0 ``expm`` of the augmented system ``[[A, B], [0, 0]] dt/theta`` (zero-order
    hold of equation (1)), at a working precision of 36 + |log10 ||expm(A dt/theta)||_F| decimal digits (20 digits
    beyond the cancellation, plus the 16 of float64); ``scipy.linalg.expm`` as a second leg; cond(V); the imaginary
    residue ``.real`` discards. d 1 to 32, 48, 64, 100 on the dt/theta grid 10**(-4 + k/2), k = 0..10, plus every
    (d, dt, theta) the study ran.
N4  ``rollout_batch`` against a step-by-step reference built from N3's per-gap reference matrices, rolled out in
    fixed-point integer arithmetic (2**-240 resolution: exact to far below float64), and against ``rollout``.
N5  drive timing through ``LMURegressor._memory_block`` / ``_readout_index``; the gather against an independent
    indexing; DC group delays.
N6  delay reconstruction by equation (3) on band-limited white noise.
N7  the study's operating points (dt distributions, theta, d, input scales, z per mode, N4's error measure at every
    (d, theta, dataset, input set) the study ran); writes the cell grades (gate G1's input).

Every check's code that states the paper's mathematics (equation (2)'s A and B, equation (3)'s shifted Legendre
polynomials, the zero-order hold of equation (1), the Pade closed form) is written from the paper, never copied
from the model. No tolerance is taken from the errors of the system under test.

Usage (the pinned interpreter; ``-B`` and PYTHONDONTWRITEBYTECODE=1 always)::

    PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -I -B \\
        util/ad-hoc/2026-12-03_lmu_reeval_l0_checks.py {budget,n1,n2,n3,n4,n5,n6,n7-scan,n7,summary} [--workers N]

Outputs: reports/2026-12-03_lmu-skill-reevaluation/l0/<check>.json (+ cell_grades.json, n7_operating_points.json,
checks_summary.md); scratch under tmp/reeval/l0n/.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import gzip
import hashlib
import importlib.util
import json
import math
import resource
import sys
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

import mpmath

REPO = Path(__file__).resolve().parents[2]
HELPER = REPO / "util" / "ad-hoc" / "2026-12-03_lmu_reeval_pinned_env.py"
PREREG_REL = "reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md"
PREREG_SHA256 = "03cfac6505d317ad080b85c3726694509e43f56f7d5bafd4e8f21ff0239414ed"
PREREG_VERSION = "v1.4"
OUT = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "l0"
SCRATCH = REPO / "tmp" / "reeval" / "l0n"
STUDY = REPO / "reports" / "2026-12-01_lmu-equities-skill-study"
MAX_WORKERS = 4

# PR-6.3 (the plan's Part 5, ratified): fixed before any run, never derived from the system under test.
GATE_FAITHFUL = 1e-12
GATE_ADEQUATE = 1e-6
CONST_COL_TOL = 1e-8  # a column whose reference cross-window std is below this times its feature's mean |level| is numerically constant
GRADE_ORDER = {"FAITHFUL": 0, "ADEQUATE": 1, "DEFECT": 2}

N3_R_GRID = [10.0 ** (-4 + k / 2) for k in range(11)]  # 1e-4 .. 10, half-decade steps
N3_D_LIST = list(range(1, 33)) + [48, 64, 100]
N3_EXTRA_DIGITS = 36  # 16 (float64) + 20 beyond |log10 ||expm|| |

np: Any = None  # numpy, imported only after activate()
_ENV: dict[str, Any] = {}
# the code that runs: hashed when the module loads (an edit made while a run is in flight cannot change what it records)
SCRIPT_SHA256_AT_LOAD = hashlib.sha256(Path(__file__).resolve().read_bytes()).hexdigest()


# --------------------------------------------------------------------------------------------------------------------
# environment, outputs, grading
# --------------------------------------------------------------------------------------------------------------------


def sha256_file(path: Path | str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rel(path: Path | str) -> str:
    try:
        return str(Path(path).resolve().relative_to(REPO))
    except ValueError:
        return str(path)


def utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def cpu_seconds() -> float:
    own = resource.getrusage(resource.RUSAGE_SELF)
    kids = resource.getrusage(resource.RUSAGE_CHILDREN)
    return own.ru_utime + own.ru_stime + kids.ru_utime + kids.ru_stime


def env() -> dict[str, Any]:
    """activate() the pinned environment (refusing on any pin or pre-registration mismatch), then import numpy."""
    global np
    if "record" in _ENV:
        return _ENV["record"]
    spec = importlib.util.spec_from_file_location("lmu_reeval_pinned_env", HELPER)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {HELPER}")
    pinned = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = pinned
    spec.loader.exec_module(pinned)
    record = pinned.activate(prereg_path=PREREG_REL, prereg_sha256=PREREG_SHA256, blas_threads="1")
    import numpy

    np = numpy
    _ENV.update(record=record, pinned=pinned)
    return record


def worker_init() -> None:
    env()


def grade(value: float | None) -> str | None:
    if value is None or not math.isfinite(value):
        return None
    if value <= GATE_FAITHFUL:
        return "FAITHFUL"
    if value <= GATE_ADEQUATE:
        return "ADEQUATE"
    return "DEFECT"


def worst(grades: list[str | None]) -> str | None:
    present = [g for g in grades if g is not None]
    return max(present, key=lambda g: GRADE_ORDER[g]) if present else None


def clean(obj: Any) -> Any:
    """JSON-safe: numpy scalars to Python, NaN / inf to None (strict JSON)."""
    if isinstance(obj, dict):
        return {str(k): clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [clean(v) for v in obj]
    if np is not None and isinstance(obj, np.ndarray):
        return clean(obj.tolist())
    if np is not None and isinstance(obj, np.generic):
        return clean(obj.item())
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    if isinstance(obj, Fraction):
        return str(obj)
    if isinstance(obj, mpmath.mpf):
        return clean(float(obj))
    return obj


def header(check: str, what: str, decision_rules: list[str]) -> dict[str, Any]:
    return {
        "check": check,
        "what": what,
        "gates": {"FAITHFUL": f"<= {GATE_FAITHFUL:g}", "ADEQUATE": f"<= {GATE_ADEQUATE:g}", "DEFECT": f"> {GATE_ADEQUATE:g}", "constant_column": f"reference cross-window std < {CONST_COL_TOL:g} x the feature's mean |level| (reported, not graded)", "source": "pre-registration PR-6.3 (the plan's Part 5)"},
        "decision_rules": decision_rules,
        "prereg": {"path": PREREG_REL, "sha256": PREREG_SHA256, "version": PREREG_VERSION},
        "script": {"path": rel(__file__), "sha256": SCRIPT_SHA256_AT_LOAD, "hashed": "at module load (the code that ran)"},
        "environment": env(),
        "packages_extra": {"mpmath": mpmath.__version__, "mpmath_backend": mpmath.libmp.BACKEND},
        "created_utc": utc(),
    }


def columns_by_feature(cols: Any) -> dict[str, str]:
    """{'feature[order]', ...} -> {feature: 'orders as ranges'} (compact; the repository refuses files over 1,000 KB)."""
    by: dict[str, list[int]] = {}
    for c in cols:
        f, o = c.rsplit("[", 1)
        by.setdefault(f, []).append(int(o.rstrip("]")))
    out = {}
    for f, orders in sorted(by.items()):
        orders.sort()
        parts, start, prev = [], orders[0], orders[0]
        for o in orders[1:] + [None]:
            if o is not None and o == prev + 1:
                prev = o
                continue
            parts.append(f"{start}" if start == prev else f"{start}-{prev}")
            if o is not None:
                start = prev = o
        out[f] = ",".join(parts)
    return out


def write_output(name: str, doc: dict[str, Any], compact: bool = False) -> dict[str, str]:
    """Write an output JSON (sorted keys, strict JSON); compact separators for the large ones (the repository's
    pre-commit refuses files over 1,000 KB)."""
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    if compact:
        text = json.dumps(clean(doc), separators=(",", ":"), sort_keys=True, allow_nan=False) + "\n"
    else:
        text = json.dumps(clean(doc), indent=1, sort_keys=True, allow_nan=False) + "\n"
    path.write_text(text, encoding="utf-8")
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    with open(SCRATCH / "outputs_sha256.txt", "a", encoding="utf-8") as fh:
        fh.write(f"{utc()} {digest} {rel(path)}\n")
    print(f"wrote {rel(path)} sha256 {digest}", flush=True)
    return {"path": rel(path), "sha256": digest}


def save_scratch(name: str, doc: Any) -> Path:
    SCRATCH.mkdir(parents=True, exist_ok=True)
    path = SCRATCH / name
    path.write_text(json.dumps(clean(doc), indent=1, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    return path


def model_modules() -> tuple[Any, Any]:
    env()
    from juniper_recurrence_model.model import LMURegressor
    from juniper_recurrence_model.units import lmu_varstep

    return lmu_varstep, LMURegressor


# --------------------------------------------------------------------------------------------------------------------
# the paper's mathematics, written from the paper (Voelker, Kajic & Eliasmith 2019, equations (1) to (3) and (5))
# --------------------------------------------------------------------------------------------------------------------


def paper_A(d: int) -> list[list[int]]:
    """Equation (2): a_ij = (2i + 1) * (-1 if i < j else (-1)**(i - j + 1)), i, j in [0, d - 1]."""
    return [[(2 * i + 1) * (-1 if i < j else (-1) ** (i - j + 1)) for j in range(d)] for i in range(d)]


def paper_B(d: int) -> list[int]:
    """Equation (2): b_i = (2i + 1) * (-1)**i."""
    return [(2 * i + 1) * (-1) ** i for i in range(d)]


def paper_P(i: int, r: Fraction) -> Fraction:
    """Equation (3): the i-th shifted Legendre polynomial, P_i(r) = (-1)**i * sum_j C(i, j) C(i + j, j) (-r)**j."""
    return (-1) ** i * sum((math.comb(i, j) * math.comb(i + j, j) * (-r) ** j for j in range(i + 1)), Fraction(0))


def paper_decoder(d: int, r: Fraction) -> list[Fraction]:
    """Equation (3)'s decoder for u(t - theta'), r = theta' / theta."""
    return [paper_P(i, Fraction(r)) for i in range(d)]


def legendre_bonnet(i: int, x: Fraction) -> Fraction:
    """P_i(x) by Bonnet's recursion (an independent route to the shifted polynomial: P~_i(r) = P_i(2r - 1))."""
    p0, p1 = Fraction(1), Fraction(x)
    if i == 0:
        return p0
    for n in range(1, i):
        p0, p1 = p1, ((2 * n + 1) * x * p1 - n * p0) / (n + 1)
    return p1


def pade_exp_neg(m: int, n: int) -> tuple[list[Fraction], list[Fraction]]:
    """The [m/n] Pade approximant of exp(-x), classical closed form (independent of the LMU paper's A and B).

    For exp(z): P(z) = sum_{j<=m} (m+n-j)! m! / ((m+n)! j! (m-j)!) z^j, Q(z) = sum_{j<=n} (m+n-j)! n! / ((m+n)! j! (n-j)!) (-z)^j;
    exp(-x) substitutes z = -x. Returns the coefficient lists of numerator and denominator in powers of x."""
    num = [Fraction(math.factorial(m + n - j) * math.factorial(m), math.factorial(m + n) * math.factorial(j) * math.factorial(m - j)) * (-1) ** j for j in range(m + 1)]
    den = [Fraction(math.factorial(m + n - j) * math.factorial(n), math.factorial(m + n) * math.factorial(j) * math.factorial(n - j)) for j in range(n + 1)]
    return num, den


def series_div(num: list[Fraction], den: list[Fraction], order: int) -> list[Fraction]:
    """Taylor coefficients 0..order of num(x) / den(x), den(0) != 0, exact."""
    out: list[Fraction] = []
    for k in range(order + 1):
        acc = num[k] if k < len(num) else Fraction(0)
        for j in range(1, min(k, len(den) - 1) + 1):
            acc -= den[j] * out[k - j]
        out.append(acc / den[0])
    return out


def exp_neg_taylor(k: int) -> Fraction:
    return Fraction((-1) ** k, math.factorial(k))


class ExactLU:
    """Exact LU (Fractions, partial pivoting on non-zero) of an integer or rational matrix; solve() is exact."""

    def __init__(self, M: list[list[Any]]) -> None:
        n = len(M)
        a = [[Fraction(v) for v in row] for row in M]
        perm = list(range(n))
        for c in range(n):
            p = next(r for r in range(c, n) if a[r][c] != 0)
            if p != c:
                a[c], a[p] = a[p], a[c]
                perm[c], perm[p] = perm[p], perm[c]
            piv = a[c][c]
            for r in range(c + 1, n):
                if a[r][c] != 0:
                    f = a[r][c] / piv
                    a[r][c] = f
                    row_r, row_c = a[r], a[c]
                    for k in range(c + 1, n):
                        if row_c[k] != 0:
                            row_r[k] -= f * row_c[k]
        self.a, self.perm, self.n = a, perm, n

    def solve(self, b: list[Any]) -> list[Fraction]:
        a, n = self.a, self.n
        y = [Fraction(b[self.perm[i]]) for i in range(n)]
        for i in range(n):
            row = a[i]
            for k in range(i):
                if row[k] != 0:
                    y[i] -= row[k] * y[k]
        for i in range(n - 1, -1, -1):
            row = a[i]
            acc = y[i]
            for k in range(i + 1, n):
                if row[k] != 0:
                    acc -= row[k] * y[k]
            y[i] = acc / row[i]
        return y


def aug_mp(d: int, r: Any) -> Any:
    """The augmented generator [[A, B], [0, 0]] * r of equation (1) (theta m' = A m + B u, u held: zero-order hold)."""
    A, B = paper_A(d), paper_B(d)
    M = mpmath.zeros(d + 1, d + 1)
    for i in range(d):
        M[i, d] = B[i] * r
        for j in range(d):
            M[i, j] = A[i][j] * r
    return M


def zoh_reference(d: int, r_float: float, dps: int) -> tuple[Any, Any]:
    """(Abar, Bbar) = blocks of expm([[A, B], [0, 0]] r) at ``dps`` digits; r = the float's exact value."""
    with mpmath.workdps(dps):
        r = mpmath.mpf(r_float)
        E = mpmath.expm(aug_mp(d, r))
        return E[:d, :d], E[:d, d]


def spectral_abscissa(d: int) -> float:
    vals = np.linalg.eigvals(np.array(paper_A(d), dtype=float))
    return float(np.max(vals.real))


def mp_from_np(arr: Any) -> Any:
    """An exact mpmath copy of a float64 array (vector -> column matrix)."""
    a = np.asarray(arr, dtype=float)
    if a.ndim == 1:
        a = a[:, None]
    return mpmath.matrix([[mpmath.mpf(float(v)) for v in row] for row in a])


def fnorm(M: Any) -> Any:
    return mpmath.mnorm(M, "f")


# --------------------------------------------------------------------------------------------------------------------
# N1
# --------------------------------------------------------------------------------------------------------------------


def run_n1(_: argparse.Namespace) -> int:
    lmu_varstep, _reg = model_modules()
    t0 = cpu_seconds()
    rows = []
    for d in range(1, 65):
        A_model, B_model = lmu_varstep.lmu_matrices(d)
        A_ref, B_ref = paper_A(d), paper_B(d)
        exact_A = A_model.shape == (d, d) and all(Fraction(float(A_model[i, j])) == A_ref[i][j] for i in range(d) for j in range(d))
        exact_B = B_model.shape == (d, 1) and all(Fraction(float(B_model[i, 0])) == B_ref[i] for i in range(d))
        # second, independent path: equation (2) as index-grid arithmetic (vectorised, no loop shared with paper_A)
        ii, jj = np.meshgrid(np.arange(d), np.arange(d), indexing="ij")
        sign = np.where(ii < jj, -1.0, np.where((ii - jj) % 2 == 0, -1.0, 1.0))  # (-1)**(i-j+1): -1 when i-j even
        A_vec = (2 * ii + 1) * sign
        B_vec = ((2 * np.arange(d) + 1) * np.where(np.arange(d) % 2 == 0, 1.0, -1.0))[:, None]
        rows.append({"d": d, "A_exact_equal": exact_A, "B_exact_equal": exact_B, "second_path_equal": bool(np.array_equal(A_vec, A_model) and np.array_equal(B_vec, B_model)), "paths_agree": bool(np.array_equal(A_vec, np.array(A_ref, dtype=float)) and np.array_equal(B_vec[:, 0], np.array(B_ref, dtype=float))), "dtype": str(A_model.dtype)})
    passed = all(r["A_exact_equal"] and r["B_exact_equal"] and r["second_path_equal"] and r["paths_agree"] for r in rows)
    doc = header("N1", "lmu_matrices(d) against equation (2) written independently, d 1 to 64 (P2, O1)", ["exact equality of every entry (PR-6.3); the paper's integers compared with the model's float64 entries as exact rationals", "second path: the same equation as vectorised index-grid arithmetic, compared exactly with the model and with the first path"])
    doc.update(result={"pass": passed, "grade": "FAITHFUL" if passed else "DEFECT", "d_range": [1, 64], "rows": rows}, cpu_seconds=cpu_seconds() - t0)
    write_output("n1_matrices.json", doc)
    print(f"N1 {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


# --------------------------------------------------------------------------------------------------------------------
# N2
# --------------------------------------------------------------------------------------------------------------------


def n2_one(d: int) -> dict[str, Any]:
    """Transfer-function checks at one d, exact."""
    lmu_varstep, _reg = model_modules()
    t0 = time.perf_counter()
    A, B = paper_A(d), paper_B(d)
    lu = ExactLU(A)
    order = 2 * d + 1  # orders 0..2d+1: the 2d Pade-matching orders and two beyond them
    v = B
    moments_vecs = []
    for _k in range(order + 1):
        v = lu.solve(v)  # A^-(k+1) B
        moments_vecs.append(v)
    C1_paper = paper_decoder(d, Fraction(1))
    C0_paper = paper_decoder(d, Fraction(0))
    mem = lmu_varstep.VariableStepLMUMemory(d, 1.0)
    C1_model = [Fraction(float(x)) for x in mem.decode_weights(1.0)]
    C0_model = [Fraction(float(x)) for x in mem.decode_weights(0.0)]

    def h(C: list[Fraction]) -> list[Fraction]:
        return [-sum((c * x for c, x in zip(C, vk)), Fraction(0)) for vk in moments_vecs]

    num, den = pade_exp_neg(d - 1, d)
    pade_series = series_div(num, den, order)
    h1p, h1m, h0p, h0m = h(C1_paper), h(C1_model), h(C0_paper), h(C0_model)
    taylor = [exp_neg_taylor(k) for k in range(order + 1)]
    pade_self = all(pade_series[k] == taylor[k] for k in range(2 * d)) and pade_series[2 * d] != taylor[2 * d]

    def rel_err(a: Fraction, b: Fraction) -> float:
        if b == 0:
            return 0.0 if a == 0 else math.inf
        return abs(float((a - b) / b))

    one = [Fraction(1)] + [Fraction(0)] * order
    row = {
        "d": d,
        "pade_closed_form_matches_exp_to_order_2d_minus_1_and_not_2d": pade_self,
        "paper_decoder_equals_pade_all_orders_0_to_2d_plus_1": h1p == pade_series,
        "paper_decoder_moments_equal_exp_taylor_orders_0_to_2d_minus_1": h1p[: 2 * d] == taylor[: 2 * d],
        "model_decoder_1_exact_ones": C1_model == [Fraction(1)] * d,
        "model_decoder_1_equals_pade_exactly": h1m == pade_series,
        "model_decoder_1_max_rel_coeff_error": max(rel_err(a, b) for a, b in zip(h1m, pade_series)),
        "model_decoder_1_max_abs_weight_error": max(abs(float(c - 1)) for c in C1_model),
        "theta0_paper_orders_0_to_d_minus_1_equal_1": h0p[:d] == one[:d],
        "theta0_paper_order_d_differs": h0p[d] != 0,
        "theta0_paper_order_d_coefficient": str(h0p[d]),
        "theta0_model_decoder_exact": C0_model == C0_paper,
        "theta0_model_orders_0_to_d_minus_1_equal_1": h0m[:d] == one[:d],
        "theta0_model_order_d_differs": h0m[d] != 0,
        # POST HOC (added after the first run showed decode_weights(0.0) is not exactly (-1)**i for d >= 5): the float
        # decoder's per-weight relative error against equation (3), and the theta' = 0 transfer function's coefficient
        # errors -- relative where the target is non-zero (orders 0 and d), absolute where it is 0 (orders 1 to d-1)
        "posthoc_theta0_model_max_rel_weight_error": max(abs(float((m - p) / p)) for m, p in zip(C0_model, C0_paper)),
        "posthoc_theta1_model_max_rel_weight_error": max(abs(float((m - p) / p)) for m, p in zip(C1_model, C1_paper)),
        "posthoc_theta0_model_order0_rel_error": abs(float(h0m[0] - 1)),
        "posthoc_theta0_model_order_d_rel_error": abs(float((h0m[d] - h0p[d]) / h0p[d])),
        "posthoc_theta0_model_orders_1_to_d_minus_1_max_abs": max((abs(float(h0m[k])) for k in range(1, d)), default=0.0),
        "seconds": time.perf_counter() - t0,
    }
    # second, independent path (point evaluation): H(x) = C (xI - A)^-1 B at x = 1..2d (exact solves) against the closed
    # form P(x)/Q(x); equality at 2d distinct points makes the two type-(d-1, d) rational functions identical.
    if d <= 40:
        t1 = time.perf_counter()
        ok = True
        for x in range(1, 2 * d + 1):
            M = [[(x if i == j else 0) - A[i][j] for j in range(d)] for i in range(d)]
            sol = ExactLU(M).solve(B)
            Hx = sum((c * s for c, s in zip(C1_paper, sol)), Fraction(0))
            Rx = sum((c * Fraction(x) ** j for j, c in enumerate(num)), Fraction(0)) / sum((c * Fraction(x) ** j for j, c in enumerate(den)), Fraction(0))
            ok = ok and Hx == Rx
        row["point_evaluation_equal_at_2d_points"] = ok
        row["point_evaluation_seconds"] = time.perf_counter() - t1
    else:
        row["point_evaluation_equal_at_2d_points"] = None
    # float64 leg (PR-6.3's alternative): the moments of the model's float A, B, decoder in float64
    Am, Bm = lmu_varstep.lmu_matrices(d)
    vf = Bm[:, 0].copy()
    errs = []
    for k in range(2 * d):
        vf = np.linalg.solve(Am, vf)
        hk = -float(np.dot(mem.decode_weights(1.0), vf))
        errs.append(abs(hk - float(taylor[k])) / abs(float(taylor[k])) if float(taylor[k]) != 0 else abs(hk))
    row["float64_leg_max_rel_coeff_error"] = max(errs)
    row["float64_leg_first_order_above_1e-12"] = next((k for k, e in enumerate(errs) if e > 1e-12), None)
    return row


def run_n2(args: argparse.Namespace) -> int:
    env()
    t0 = cpu_seconds()
    ds = list(range(1, 65))
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers, initializer=worker_init) as ex:
        rows = sorted(ex.map(n2_one, sorted(ds, reverse=True)), key=lambda r: r["d"])
    passed_exact = all(r["paper_decoder_equals_pade_all_orders_0_to_2d_plus_1"] and r["pade_closed_form_matches_exp_to_order_2d_minus_1_and_not_2d"] for r in rows)
    model_exact = all(r["model_decoder_1_equals_pade_exactly"] for r in rows)
    model_rel = max(r["model_decoder_1_max_rel_coeff_error"] for r in rows)
    theta0 = all(r["theta0_paper_orders_0_to_d_minus_1_equal_1"] and r["theta0_paper_order_d_differs"] and r["theta0_model_decoder_exact"] and r["theta0_model_orders_0_to_d_minus_1_equal_1"] and r["theta0_model_order_d_differs"] for r in rows)
    points = all(r["point_evaluation_equal_at_2d_points"] in (True, None) for r in rows)
    model_pass = model_exact or model_rel <= GATE_FAITHFUL
    passed = passed_exact and model_pass and theta0 and points
    theta0_paper = all(r["theta0_paper_orders_0_to_d_minus_1_equal_1"] and r["theta0_paper_order_d_differs"] for r in rows)
    posthoc = {
        "label": "POST HOC: decided after the first N2 run showed the model's decode_weights(0.0) is not exactly (-1)**i for d >= 5 (numpy's Legendre evaluation rounds); the pre-stated exactness criterion's result stands in `pass` and is not changed",
        "theta0_paper_decoder_exact_all_d": theta0_paper,
        "theta0_model_max_rel_weight_error": max(r["posthoc_theta0_model_max_rel_weight_error"] for r in rows),
        "theta1_model_max_rel_weight_error": max(r["posthoc_theta1_model_max_rel_weight_error"] for r in rows),
        "theta0_model_order0_max_rel_error": max(r["posthoc_theta0_model_order0_rel_error"] for r in rows),
        "theta0_model_order_d_max_rel_error": max(r["posthoc_theta0_model_order_d_rel_error"] for r in rows),
        "theta0_model_orders_1_to_d_minus_1_max_abs": max(r["posthoc_theta0_model_orders_1_to_d_minus_1_max_abs"] for r in rows),
        "theta0_model_first_d_not_exact": next((r["d"] for r in rows if not r["theta0_model_decoder_exact"]), None),
    }
    posthoc["model_decoder_per_weight_grade"] = grade(max(posthoc["theta0_model_max_rel_weight_error"], posthoc["theta1_model_max_rel_weight_error"]))
    doc = header(
        "N2",
        "transfer function of (A, B) with the theta' = theta decoder against the [d-1/d] Pade approximant of exp(-theta s); the theta' = 0 decoder against 1 (P2 and P3 together)",
        [
            "exact rational arithmetic, d 1 to 64 (PR-6.3): H(x) = C (x I - A)^-1 B, x = theta s, has Taylor coefficients h_k = -C A^-(k+1) B; equality with the Pade closed form's series at orders 0 to 2d+1 (the 2d orders a type-(d-1, d) rational function is determined by, and two beyond) is equality of the two rational functions",
            "the model's decode_weights(1.0): exact equality, or a per-coefficient relative error <= 1e-12 (PR-6.3's float64 alternative)",
            "theta' = 0: orders 0 to d-1 equal 1 exactly (1 + 0 x + ...) and order d does not, every d (PR-6.3: every order 0 to d)",
            "second path: exact point evaluation of C (xI - A)^-1 B against P(x)/Q(x) at x = 1..2d (d <= 40; above, the moment proof stands alone); a float64 moment leg is reported beside, not graded",
            "K3's PadeDelay leg not attempted here: K3 (nengolib 0.5.2) has no supported Python and is line L4's to try (plan Part 9)",
        ],
    )
    paper_grade = "FAITHFUL" if (passed_exact and theta0_paper and points) else "DEFECT"
    doc.update(result={"pass": passed, "pass_note": "`pass` applies every pre-stated criterion, including exactness of the model's float theta' = 0 decoder; see `paper_mathematics_grade`, `model_theta1_grade` and `posthoc` for the parts", "paper_mathematics_grade": paper_grade, "model_theta1_grade": "FAITHFUL" if model_pass else "DEFECT", "exact_paper_decoder_all_d": passed_exact, "model_decoder_exact_all_d": model_exact, "model_decoder_max_rel_coeff_error": model_rel, "theta0_all_d": theta0, "point_evaluation_all_d_le_40": points, "posthoc": posthoc, "rows": rows}, cpu_seconds=cpu_seconds() - t0)
    write_output("n2_transfer_function.json", doc)
    print(f"N2 {'PASS' if passed else 'FAIL'} exact={passed_exact} model_exact={model_exact} model_rel={model_rel:.3g} theta0={theta0} points={points} paper={paper_grade} posthoc={posthoc}")
    return 0 if passed else 1


# --------------------------------------------------------------------------------------------------------------------
# N3
# --------------------------------------------------------------------------------------------------------------------


def n3_point(task: dict[str, Any]) -> dict[str, Any]:
    """One (d, dt, theta) point: the model's step matrices against the extended-precision ZOH reference."""
    lmu_varstep, _reg = model_modules()
    from scipy.linalg import expm as scipy_expm

    d, dt, theta = int(task["d"]), float(task["dt"]), float(task["theta"])
    t0 = time.perf_counter()
    r_model = dt / theta  # the float the model forms (z = lam * (dt / theta))
    alpha = spectral_abscissa(d)
    est = max(0.0, -alpha * r_model / math.log(10))
    dps = N3_EXTRA_DIGITS + int(math.ceil(est)) + 3
    with mpmath.workdps(dps):
        r_exact = mpmath.mpf(dt) / mpmath.mpf(theta)
        E = mpmath.expm(aug_mp(d, r_exact))
        Aref, Bref = E[:d, :d], E[:d, d]
        nA = fnorm(Aref)
        need = N3_EXTRA_DIGITS + max(0, int(math.ceil(-float(mpmath.log10(nA))))) if nA > 0 else dps + 40
    redone = False
    if dps < need:
        dps = need + 3
        redone = True
        with mpmath.workdps(dps):
            r_exact = mpmath.mpf(dt) / mpmath.mpf(theta)
            E = mpmath.expm(aug_mp(d, r_exact))
            Aref, Bref = E[:d, :d], E[:d, d]
            nA = fnorm(Aref)
    conv = None
    if task.get("converge"):
        with mpmath.workdps(dps + 20):
            r_exact = mpmath.mpf(dt) / mpmath.mpf(theta)
            E2 = mpmath.expm(aug_mp(d, r_exact))
            dA = fnorm(E2[:d, :d] - Aref) / fnorm(E2[:d, :d])
            dB = fnorm(E2[:d, d] - Bref) / fnorm(E2[:d, d])
            conv = {"dps_check": dps + 20, "rel_change_Abar": float(dA), "rel_change_Bbar": float(dB)}
    mem = lmu_varstep.VariableStepLMUMemory(d, theta)
    Am, Bm = mem.step_matrices(dt)
    aug = np.zeros((d + 1, d + 1))
    Ai, Bi = np.array(paper_A(d), dtype=float), np.array(paper_B(d), dtype=float)
    aug[:d, :d] = Ai * r_model
    aug[:d, d] = Bi * r_model
    Es = scipy_expm(aug)
    As, Bs = Es[:d, :d], Es[:d, d]
    with mpmath.workdps(dps):
        nB = fnorm(Bref)
        nAB = mpmath.sqrt(nA**2 + nB**2)

        def errs(Ax: Any, Bx: Any) -> dict[str, float]:
            dA = fnorm(mp_from_np(Ax) - Aref)
            dB = fnorm(mp_from_np(Bx) - Bref)
            return {"rel_Abar": float(dA / nA), "rel_Bbar": float(dB / nB), "rel_action": float(mpmath.sqrt(dA**2 + dB**2) / nAB)}

        e_model = errs(Am, Bm)
        e_scipy = errs(As, Bs)
        underflow = bool(nA < mpmath.mpf(2) ** -53 * nB)
    graded_model = e_model["rel_action"] if underflow else max(e_model["rel_Abar"], e_model["rel_Bbar"])
    graded_scipy = e_scipy["rel_action"] if underflow else max(e_scipy["rel_Abar"], e_scipy["rel_Bbar"])
    # instrumentation of the model's own expressions (lines 122, 124, 126): the imaginary part .real discards
    z = mem.lam * (dt / mem.theta)
    Ac = (mem.V * np.exp(z)) @ mem.Vinv
    with np.errstate(divide="ignore", invalid="ignore"):
        fac = np.expm1(z) / mem.lam
    Bc = (mem.V * fac) @ mem.VinvB
    imag = {"Abar": float(np.linalg.norm(Ac.imag) / np.linalg.norm(Ac.real)), "Bbar": float(np.linalg.norm(Bc.imag) / np.linalg.norm(Bc.real))}
    return {
        **{k: task[k] for k in ("d", "dt", "theta", "kind")},
        "r": r_model,
        "dps": dps,
        "dps_redone": redone,
        "norm_F_Abar_ref": float(nA),
        "norm_F_Bbar_ref": float(nB),
        "log10_norm_Abar": float(mpmath.log10(nA)),
        "abar_underflows": underflow,
        "model": e_model,
        "model_graded_error": graded_model,
        "model_grade": grade(graded_model),
        "scipy": e_scipy,
        "scipy_graded_error": graded_scipy,
        "scipy_grade": grade(graded_scipy),
        "imag_residue_rel": imag,
        "convergence": conv,
        "seconds": time.perf_counter() - t0,
        **({"ref_f64": {"A": mp_to_f64(Aref, d, d).tolist(), "B": mp_to_f64(Bref, d, 1)[:, 0].tolist()}} if task["kind"] == "study" else {}),
    }


def n3_cond(d: int) -> dict[str, Any]:
    lmu_varstep, _reg = model_modules()
    mem = lmu_varstep.VariableStepLMUMemory(d, 1.0)
    lam = mem.lam
    return {"d": d, "cond2_V_svd": float(np.linalg.cond(mem.V)), "normV_x_normVinv": float(np.linalg.norm(mem.V, 2) * np.linalg.norm(mem.Vinv, 2)), "spectral_abscissa": float(np.max(lam.real)), "min_abs_eig": float(np.min(np.abs(lam))), "max_abs_eig": float(np.max(np.abs(lam))), "n_real_eig": int(np.sum(np.abs(lam.imag) == 0))}


def run_n3(args: argparse.Namespace) -> int:
    env()
    t0 = cpu_seconds()
    tasks = []
    conv_d = {1, 8, 16, 24, 32, 48, 64, 100}
    conv_r = {N3_R_GRID[0], N3_R_GRID[8], N3_R_GRID[10]}
    for d in N3_D_LIST:
        for r in N3_R_GRID:
            tasks.append({"d": d, "dt": r, "theta": 1.0, "kind": "grid", "converge": d in conv_d and r in conv_r})
    study_points = SCRATCH / "n7_study_points.json"
    n_study = 0
    if study_points.is_file() and not args.grid_only:
        pts = json.loads(study_points.read_text(encoding="utf-8"))["points"]
        for p in pts:
            tasks.append({"d": int(p["d"]), "dt": float(p["dt"]), "theta": float(p["theta"]), "kind": "study", "converge": False})
        n_study = len(pts)
    elif not args.grid_only:
        print("no tmp/reeval/l0n/n7_study_points.json: run n7-scan first (or pass --grid-only)")
        return 2
    tasks.sort(key=lambda t: (-t["d"], -(t["dt"] / t["theta"])))
    rows = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers, initializer=worker_init) as ex:
        futs = [ex.submit(n3_point, t) for t in tasks]
        for i, f in enumerate(concurrent.futures.as_completed(futs)):
            rows.append(f.result())
            if (i + 1) % 50 == 0:
                print(f"  n3 {i + 1}/{len(tasks)}", flush=True)
                save_scratch("n3_partial.json", rows)
        conds = list(ex.map(n3_cond, N3_D_LIST))
    rows.sort(key=lambda r: (r["kind"], r["d"], r["dt"] / r["theta"], r["theta"]))
    ref_store = {f"{r['d']}|{r['dt']!r}|{r['theta']!r}": r.pop("ref_f64") for r in rows if "ref_f64" in r}
    if ref_store:
        save_scratch("n3_ref_f64.json", {"created_utc": utc(), "what": "N3's reference (Abar, Bbar) at every study point, each entry correctly rounded to float64; key d|dt|theta (Python float reprs)", "mats": ref_store})
    by_d: dict[int, dict[str, Any]] = {}
    for r in rows:
        s = by_d.setdefault(r["d"], {"d": r["d"], "grid_worst_error": 0.0, "grid_worst_grade": None, "study_worst_error": None, "study_worst_grade": None, "scipy_grid_worst_error_r_le_1": 0.0})
        if r["kind"] == "grid":
            if r["model_graded_error"] >= s["grid_worst_error"]:
                s["grid_worst_error"], s["grid_worst_r"] = r["model_graded_error"], r["r"]
            s["grid_worst_grade"] = worst([s["grid_worst_grade"], r["model_grade"]])
            if r["r"] <= 1.0:
                s["scipy_grid_worst_error_r_le_1"] = max(s["scipy_grid_worst_error_r_le_1"], r["scipy_graded_error"])
        else:
            if s["study_worst_error"] is None or r["model_graded_error"] >= s["study_worst_error"]:
                s["study_worst_error"], s["study_worst_point"] = r["model_graded_error"], {"dt": r["dt"], "theta": r["theta"]}
            s["study_worst_grade"] = worst([s["study_worst_grade"], r["model_grade"]])
    for c in conds:
        by_d[c["d"]]["cond"] = c
    summary = [by_d[d] for d in sorted(by_d)]
    first_defect = next((s["d"] for s in summary if s["grid_worst_grade"] == "DEFECT"), None)
    last_faithful = max((s["d"] for s in summary if s["grid_worst_grade"] == "FAITHFUL"), default=None)
    study_defect_d = sorted({r["d"] for r in rows if r["kind"] == "study" and r["model_grade"] == "DEFECT"})
    practical = [s["d"] for s in summary if 4 <= s["d"] <= 64 and s["grid_worst_grade"] == "DEFECT"]
    conv_rows = [r for r in rows if r["convergence"]]
    conv_ok = all(r["convergence"]["rel_change_Abar"] < 1e-25 and r["convergence"]["rel_change_Bbar"] < 1e-25 for r in conv_rows)
    doc = header(
        "N3",
        "step_matrices (the eigen route, juniper-recurrence#248) against an extended-precision zero-order-hold reference (P5, J1, J2)",
        [
            "reference: mpmath.expm of [[A, B], [0, 0]] * dt/theta (A, B from equation (2), written from the paper) at dps = 36 + ceil(|log10 ||Abar_ref||_F|) (+3), raised and recomputed when the first pass shows the norm needs more; the reference's convergence is checked at dps + 20 on d {1, 8, 16, 24, 32, 48, 64, 100} x dt/theta {1e-4, 1, 10} (must change by < 1e-25 relative)",
            "error: normwise relative error in the Frobenius norm, computed in extended precision from the model's float64 matrices taken exactly; graded quantity = max(rel(Abar), rel(Bbar)), except where Abar underflows (||Abar||_F < 2^-53 ||Bbar||_F, i.e. Abar contributes nothing to the step's action at float64), where the step's action ||[dAbar dBbar]||_F / ||[Abar Bbar]||_F is graded (PR-6.3)",
            "gates PR-6.3: <= 1e-12 FAITHFUL, <= 1e-6 ADEQUATE, > 1e-6 DEFECT; scipy.linalg.expm (float64) graded the same way as a second leg; cond(V) as numpy's SVD condition number and as ||V||_2 ||Vinv||_2 of the model's own inverse",
            "study points: every (d, dt, theta) of the study's cells (n7-scan: each dataset's distinct dt values, each cell's per-fold theta times its multipliers)",
            "the docstring's 'Practical range ~4..64' (J11) is tested on the grid: every d in 4..64 graded DEFECT on the grid is listed",
        ],
    )
    doc.update(
        result={
            "grid": {"d": N3_D_LIST, "dt_over_theta": N3_R_GRID},
            "n_points": len(rows),
            "n_study_points": n_study,
            "first_d_grid_defect": first_defect,
            "last_d_grid_faithful": last_faithful,
            "study_d_with_defect": study_defect_d,
            "practical_range_4_64_defect_d": practical,
            "reference_convergence_ok": conv_ok,
            "per_d": summary,
            "points": rows,
        },
        cpu_seconds=cpu_seconds() - t0,
    )
    write_output("n3_step_matrices.json", doc)
    print(f"N3 first grid DEFECT d={first_defect} last FAITHFUL d={last_faithful} study DEFECT d={study_defect_d} conv_ok={conv_ok}")
    for s in summary:
        print(f"  d={s['d']:3d} grid worst {s['grid_worst_error']:.3g} {s['grid_worst_grade']} study worst {s['study_worst_error']} {s['study_worst_grade']} cond {s['cond']['cond2_V_svd']:.3g}")
    return 0


# --------------------------------------------------------------------------------------------------------------------
# reference roll-outs (the model's drive convention: u[k-1] held over (t[k-1], t[k]]; dt == 0 is a zero-length hold)
# --------------------------------------------------------------------------------------------------------------------

FP_BITS = 240
FP_ONE = 1 << FP_BITS


def ref_dps(d: int, r: float) -> int:
    """N3's precision rule for one step: 36 digits plus the cancellation digits, at least 60."""
    est = max(0.0, -spectral_abscissa(d) * r / math.log(10))
    return max(60, N3_EXTRA_DIGITS + int(math.ceil(est)) + 3)


def ref_step_mp(d: int, gap: float, theta: float) -> tuple[Any, Any, int]:
    """N3's reference (Abar, Bbar) for one gap, at N3's precision rule (re-raised when the norm demands it)."""
    r = gap / theta
    dps = ref_dps(d, r)
    while True:
        with mpmath.workdps(dps):
            rr = mpmath.mpf(gap) / mpmath.mpf(theta)
            E = mpmath.expm(aug_mp(d, rr))
            Aref, Bref = E[:d, :d], E[:d, d]
            need = N3_EXTRA_DIGITS + max(0, int(math.ceil(-float(mpmath.log10(fnorm(Aref))))))
        if dps >= need:
            return Aref, Bref, dps
        dps = need + 3


def mp_to_f64(M: Any, rows: int, cols: int) -> Any:
    return np.array([[float(M[i, j]) for j in range(cols)] for i in range(rows)])


def ref_mats_f64(d: int, gaps: list[float], theta: float, cache: dict[str, Any] | None = None) -> dict[float, tuple[Any, Any]]:
    """{gap: (Abar, Bbar)} as float64 (each entry correctly rounded from N3's reference); gap 0 -> (I, 0) exactly."""
    out = {}
    for g in gaps:
        if g == 0.0:
            out[g] = (np.eye(d), np.zeros(d))
            continue
        key = f"{d}|{g!r}|{theta!r}"
        if cache is not None and key in cache:
            out[g] = cache[key]
            continue
        Aref, Bref, _dps = ref_step_mp(d, g, theta)
        mats = (mp_to_f64(Aref, d, d), mp_to_f64(Bref, d, 1)[:, 0])
        if cache is not None:
            cache[key] = mats
        out[g] = mats
    return out


def scipy_mats_f64(d: int, gaps: list[float], theta: float) -> dict[float, tuple[Any, Any]]:
    from scipy.linalg import expm as scipy_expm

    out = {}
    Ai, Bi = np.array(paper_A(d), dtype=float), np.array(paper_B(d), dtype=float)
    for g in gaps:
        if g == 0.0:
            out[g] = (np.eye(d), np.zeros(d))
            continue
        r = g / theta
        aug = np.zeros((d + 1, d + 1))
        aug[:d, :d] = Ai * r
        aug[:d, d] = Bi * r
        E = scipy_expm(aug)
        out[g] = (E[:d, :d], E[:d, d])
    return out


def _f64_step(S: Any, u: Any, mats: tuple[Any, Any], order: str) -> Any:
    A, B = mats
    if order == "A":  # row form: S @ Abar^T
        return S @ A.T + u[:, :, None] * B[None, None, :]
    return np.matmul(A, S.transpose(0, 2, 1)).transpose(0, 2, 1) + u[:, :, None] * B[None, None, :]  # column form


def f64_rollout_final(U: Any, dt: Any, mats: dict[float, tuple[Any, Any]], order: str) -> Any:
    """Step-by-step float64 reference; the state at the last step, (n, F, d). Rows whose gap is the step's most common
    one are updated in place together; the others are recomputed from their saved previous state."""
    n, L, F = U.shape
    d = next(iter(m for g, m in mats.items() if g != 0.0))[0].shape[0] if any(g != 0.0 for g in mats) else 1
    S = np.zeros((n, F, d))
    for k in range(1, L):
        vals, inv = np.unique(dt[:, k], return_inverse=True)
        uk = U[:, k - 1, :]
        main = int(np.argmax(np.bincount(inv)))
        rest = [(float(vals[j]), np.nonzero(inv == j)[0]) for j in range(len(vals)) if j != main]
        saved = [(g, idx, S[idx].copy()) for g, idx in rest]
        gmain = float(vals[main])
        if gmain != 0.0:
            S = _f64_step(S, uk, mats[gmain], order)
        for g, idx, old in saved:
            S[idx] = old if g == 0.0 else _f64_step(old, uk[idx], mats[g], order)
    return S


# --------------------------------------------------------------------------------------------------------------------
# N4
# --------------------------------------------------------------------------------------------------------------------

N4_SEED = 20261203
N4_THETAS = (5.0, 21.0, 44.0, 91.0, 365.0)
N4_DS = (1, 2, 3, 4, 6, 8, 12, 16, 17, 18, 19, 20, 21, 22, 24, 28, 32)
N4_L = 64
N4_W = 48
N4_PAD_LEN = 40
N4_FEATURES = ("level_150", "constant_28.69", "mcap_3.1e12", "mcap_5.0e12", "returns")
N4_IRREGULAR_GAPS = (0.5, 0.75, 1.25, 2.5, 3.7)


def n4_inputs() -> dict[str, dict[str, Any]]:
    """Five gap patterns, 48 windows each, L 64, F 5 float32-rounded channels at the study's scales (seed 20261203)."""
    rng = np.random.default_rng(N4_SEED)
    days, t = [], 0
    while len(days) < 3000:
        t += 1
        if t % 7 in (5, 6) or rng.random() < 9 / 252:  # weekends; about 9 holidays a year
            continue
        days.append(t)
    days_a = np.array(days, dtype=float)
    n_series = len(days_a)

    def walk(start: float) -> Any:
        return start * np.exp(np.cumsum(0.02 * rng.standard_normal(n_series)))

    series = np.stack([walk(150.0), np.full(n_series, 28.69), walk(3.1e12), walk(5.0e12), 0.02 * rng.standard_normal(n_series)], axis=1).astype(np.float32).astype(np.float64)

    def windows() -> tuple[Any, Any]:
        starts = rng.integers(0, n_series - N4_L, size=N4_W)
        idx = starts[:, None] + np.arange(N4_L)[None, :]
        dt = np.zeros((N4_W, N4_L))
        dt[:, 1:] = np.diff(days_a[idx], axis=1)
        return series[idx], dt

    out = {}
    U, dt = windows()
    out["trading"] = {"U": U, "dt": dt, "readout": np.full(N4_W, N4_L - 1)}
    U, _dt = windows()
    dt = np.zeros((N4_W, N4_L))
    dt[:, 1:] = 1.0
    out["unit"] = {"U": U, "dt": dt, "readout": np.full(N4_W, N4_L - 1)}
    U, _dt = windows()
    dt = np.zeros((N4_W, N4_L))
    dt[:, 1:] = rng.choice(N4_IRREGULAR_GAPS, size=(N4_W, N4_L - 1))
    out["irregular"] = {"U": U, "dt": dt, "readout": np.full(N4_W, N4_L - 1)}
    U, dt = windows()
    for w in range(N4_W):
        dt[w, rng.choice(np.arange(5, 59), size=3, replace=False)] = 0.0
    out["zero_interior"] = {"U": U, "dt": dt, "readout": np.full(N4_W, N4_L - 1)}
    U, dt = windows()
    dt[:, N4_PAD_LEN:] = 0.0
    out["zero_padding"] = {"U": U, "dt": dt, "readout": np.full(N4_W, N4_PAD_LEN - 1), "seq_lengths": N4_PAD_LEN}
    return out


def _to_fp(x: float) -> int:
    f = Fraction(x)
    return (f.numerator << FP_BITS) // f.denominator


_TO_FP = None
_FP_TO_F = None


def fp_vec() -> tuple[Any, Any]:
    global _TO_FP, _FP_TO_F
    if _TO_FP is None:
        _TO_FP = np.frompyfunc(_to_fp, 1, 1)
        _FP_TO_F = np.frompyfunc(lambda v: v / FP_ONE, 1, 1)
    return _TO_FP, _FP_TO_F


def column_stats(err: Any, ref_dev: Any, scale: Any) -> dict[str, Any]:
    """Per-column signal-relative error: std(err) / std(ref) (deviations given), constant-column rule against scale."""
    s_ref = np.sqrt(np.mean(ref_dev**2, axis=0))
    s_err = np.std(err, axis=0)
    const = (s_ref < CONST_COL_TOL * scale) | (scale == 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(const, np.nan, s_err / np.where(s_ref > 0, s_ref, 1.0))
    return {"ratio": ratio, "const": const, "s_ref": s_ref}


def n4_task(task: dict[str, Any]) -> dict[str, Any]:
    lmu_varstep, _reg = model_modules()
    to_fp, fp_to_f = fp_vec()
    d, theta = int(task["d"]), float(task["theta"])
    t0 = time.perf_counter()
    inputs = n4_inputs()
    mem = lmu_varstep.VariableStepLMUMemory(d, theta)
    gaps = sorted({float(g) for p in inputs.values() for g in np.unique(p["dt"][:, 1:])})
    mp_mats, dps_used = {}, []
    for g in gaps:
        if g == 0.0:
            continue
        Aref, Bref, dps = ref_step_mp(d, g, theta)
        dps_used.append(dps)
        with mpmath.workdps(dps + 10):
            two = mpmath.mpf(2) ** FP_BITS
            A_fp = np.array([[int(mpmath.nint(Aref[i, j] * two)) for j in range(d)] for i in range(d)], dtype=object)
            B_fp = np.array([int(mpmath.nint(Bref[i] * two)) for i in range(d)], dtype=object)
        mp_mats[g] = (A_fp.T.copy(), B_fp, mp_to_f64(Aref, d, d), mp_to_f64(Bref, d, 1)[:, 0])
    f64_A = {g: (m[2], m[3]) for g, m in mp_mats.items()}
    f64_A[0.0] = (np.eye(d), np.zeros(d))
    sp = scipy_mats_f64(d, gaps, theta)
    f64_B = {g: (sp[g] if g / theta <= 1.0 else f64_A[g]) for g in gaps}
    f64_B[0.0] = (np.eye(d), np.zeros(d))
    out_patterns = {}
    for name, p in inputs.items():
        U, dt, ro = p["U"], p["dt"], p["readout"]
        W, L, F = U.shape
        traj = mem.rollout_batch(U, dt)  # the code under test, (W, L, F, d)
        U_fp = to_fp(U).astype(object)
        S = np.full((W, F, d), 0, dtype=object)
        norm_max, norm_vals = 0.0, []
        R_ro = np.empty((W, F, d), dtype=object)
        for k in range(1, L):
            for g in np.unique(dt[:, k]):
                g = float(g)
                if g == 0.0:
                    continue
                idx = np.nonzero(dt[:, k] == g)[0]
                A_fpT, B_fp = mp_mats[g][0], mp_mats[g][1]
                prod = np.dot(S[idx].reshape(-1, d), A_fpT).reshape(len(idx), F, d)
                S[idx] = (prod + U_fp[idx, k - 1, :][:, :, None] * B_fp[None, None, :]) >> FP_BITS
            ref_f = fp_to_f(S).astype(float)
            diff = np.linalg.norm(traj[:, k] - ref_f, axis=2)
            den = np.linalg.norm(ref_f, axis=2)
            ok = den > 0
            if ok.any():
                rel_k = diff[ok] / den[ok]
                norm_max = max(norm_max, float(rel_k.max()))
                norm_vals.append(rel_k)
            for w in np.nonzero(ro == k)[0]:
                R_ro[w] = S[w]
        # readout step: exact deviations
        M_ro = traj[np.arange(W), ro]  # (W, F, d)
        M_fp = to_fp(M_ro).astype(object)
        err_model = fp_to_f(M_fp - R_ro).astype(float).reshape(W, F * d)
        mean_R = np.array([sum(R_ro[:, f, i]) // W for f in range(F) for i in range(d)], dtype=object).reshape(F, d)
        dev = fp_to_f(R_ro - mean_R[None]).astype(float).reshape(W, F * d)
        valid = np.arange(L)[None, :] < (ro[:, None] + 1)
        scale_f = np.array([np.mean(np.abs(U[:, :, f][valid])) for f in range(F)])
        scale = np.repeat(scale_f, d)
        cs_model = column_stats(err_model, dev, scale)
        ref_f_ro = fp_to_f(R_ro).astype(float)
        legs = {}
        for leg, mats, order in (("f64_order_A", f64_A, "A"), ("f64_order_B", f64_B, "B")):
            Sf = f64_rollout_final(U, dt, mats, order) if name != "zero_padding" else f64_rollout_final(U[:, : ro[0] + 1], dt[:, : ro[0] + 1], mats, order)
            err_leg = fp_to_f(to_fp(Sf).astype(object) - R_ro).astype(float).reshape(W, F * d)
            cs_leg = column_stats(err_leg, dev, scale)
            nrm = np.linalg.norm(Sf - ref_f_ro, axis=2) / np.where(np.linalg.norm(ref_f_ro, axis=2) > 0, np.linalg.norm(ref_f_ro, axis=2), np.inf)
            legs[leg] = {"normwise_max": float(nrm.max()), "per_column_worst": float(np.nanmax(cs_leg["ratio"])) if np.any(~cs_leg["const"]) else None}
        # the N7 procedure (model against the float64 order-A leg) on the same windows: does it reproduce the exact grading?
        SfA = f64_rollout_final(U, dt, f64_A, "A") if name != "zero_padding" else f64_rollout_final(U[:, : ro[0] + 1], dt[:, : ro[0] + 1], f64_A, "A")
        errA = (M_ro - SfA).reshape(W, F * d)
        devA = (SfA - SfA.mean(axis=0)).reshape(W, F * d)
        cs_viaA = column_stats(errA, devA, scale)
        graded = ~cs_model["const"]
        worst_col = int(np.nanargmax(np.where(graded, cs_model["ratio"], -1.0))) if graded.any() else None
        per_feature = {}
        for f, fname in enumerate(N4_FEATURES):
            sl = slice(f * d, (f + 1) * d)
            g = graded[sl]
            per_feature[fname] = {"n_graded": int(g.sum()), "n_constant": int((~g).sum()), "worst_ratio": float(np.nanmax(cs_model["ratio"][sl])) if g.any() else None, "worst_grade": grade(float(np.nanmax(cs_model["ratio"][sl]))) if g.any() else None}
        all_norm = np.concatenate(norm_vals) if norm_vals else np.array([0.0])
        rollout_leg: dict[str, Any] = {}
        if name in ("trading", "unit", "irregular"):
            mx = 0.0
            for w in range(W):
                for f in range(F):
                    tr = mem.rollout(U[w, :, f], dt[w])
                    den = np.linalg.norm(traj[w, :, f], axis=1)
                    ok = den > 0
                    mx = max(mx, float(np.max(np.linalg.norm(tr - traj[w, :, f], axis=1)[ok] / den[ok])))
            rollout_leg = {"max_normwise_rel_diff_rollout_vs_rollout_batch": mx}
        elif name == "zero_interior":
            w = 0
            k = int(np.nonzero(dt[w, 1:] == 0.0)[0][0]) + 1
            U2 = U.copy()
            U2[w, k - 1, :] += 1000.0
            dropped = bool(np.array_equal(mem.rollout_batch(U2, dt), traj))
            try:
                mem.rollout(U[w, :, 0], dt[w])
                refused = False
            except ValueError as exc:
                refused = str(exc)
            rollout_leg = {"interior_zero_gap_observation_dropped_by_rollout_batch": dropped, "perturbed_step": k - 1, "rollout_refuses": refused}
        elif name == "zero_padding":
            rollout_leg = {"state_held_through_padding_exactly": bool(np.array_equal(traj[:, N4_PAD_LEN - 1], traj[:, -1]))}
        out_patterns[name] = {
            "normwise_max_all_steps": norm_max,
            "normwise_median_all_steps": float(np.median(all_norm)),
            "normwise_max_readout": float(np.max(np.linalg.norm(M_ro - ref_f_ro, axis=2)[np.linalg.norm(ref_f_ro, axis=2) > 0] / np.linalg.norm(ref_f_ro, axis=2)[np.linalg.norm(ref_f_ro, axis=2) > 0])),
            "per_column_worst_ratio": float(cs_model["ratio"][worst_col]) if worst_col is not None else None,
            "per_column_worst_column": None if worst_col is None else {"feature": N4_FEATURES[worst_col // d], "order": worst_col % d},
            "per_column_n_graded": int(graded.sum()),
            "per_column_n_constant": int((~graded).sum()),
            "per_column_n_defect": int(np.sum(cs_model["ratio"][graded] > GATE_ADEQUATE)),
            "per_feature": per_feature,
            "float64_reference_legs_vs_exact": legs,
            "n7_procedure_worst_ratio_vs_exact": {"via_order_A": float(np.nanmax(cs_viaA["ratio"])) if np.any(~cs_viaA["const"]) else None, "exact": float(np.nanmax(cs_model["ratio"])) if graded.any() else None, "same_constant_set": bool(np.array_equal(cs_viaA["const"], cs_model["const"]))},
            "rollout_consistency": rollout_leg,
        }
    normwise = max(p["normwise_max_all_steps"] for p in out_patterns.values())
    col = max((p["per_column_worst_ratio"] for p in out_patterns.values() if p["per_column_worst_ratio"] is not None), default=None)
    return {"d": d, "theta": theta, "gaps": gaps, "dps": [min(dps_used), max(dps_used)] if dps_used else None, "normwise_max": normwise, "normwise_grade": grade(normwise), "per_column_worst": col, "per_column_grade": grade(col) if col is not None else None, "grade": worst([grade(normwise), grade(col) if col is not None else None]), "patterns": out_patterns, "seconds": time.perf_counter() - t0}


def run_n4(args: argparse.Namespace) -> int:
    env()
    t0 = cpu_seconds()
    tasks = [{"d": d, "theta": th} for d in sorted(N4_DS, reverse=True) for th in N4_THETAS]
    rows = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers, initializer=worker_init) as ex:
        for i, r in enumerate(ex.map(n4_task, tasks)):
            rows.append(r)
            print(f"  n4 d={r['d']} theta={r['theta']} normwise={r['normwise_max']:.3g} col={r['per_column_worst']} {r['grade']} {r['seconds']:.0f}s", flush=True)
            if (i + 1) % 10 == 0:
                save_scratch("n4_partial.json", rows)
    rows.sort(key=lambda r: (r["d"], r["theta"]))
    per_d = []
    for d in N4_DS:
        rs = [r for r in rows if r["d"] == d]
        per_d.append({"d": d, "normwise_max": max(r["normwise_max"] for r in rs), "per_column_worst": max((r["per_column_worst"] for r in rs if r["per_column_worst"] is not None), default=None), "grade": worst([r["grade"] for r in rs]), "normwise_grade": worst([r["normwise_grade"] for r in rs]), "per_column_grade": worst([r["per_column_grade"] for r in rs])})
    calib = {leg: {"normwise_max": max(p["float64_reference_legs_vs_exact"][leg]["normwise_max"] for r in rows for p in r["patterns"].values()), "per_column_worst": max((p["float64_reference_legs_vs_exact"][leg]["per_column_worst"] or 0.0) for r in rows for p in r["patterns"].values())} for leg in ("f64_order_A", "f64_order_B")}
    doc = header(
        "N4",
        "rollout_batch (the model's path) against a step-by-step reference from N3's per-gap matrices, and against rollout (J2, J10)",
        [
            "reference: the model's drive convention, Abar and Bbar per distinct gap from mpmath expm of the augmented system (N3's precision rule, at least 60 digits), rolled out in fixed-point integers at 2^-240 resolution; errors and the reference's deviations from its window mean computed exactly before rounding",
            "normwise: per (window, feature, step >= 1) ||m_model - m_ref||_2 / ||m_ref||_2, MAX over all (zero reference states skipped); per column at the readout step (the last valid step): std over the pattern's 48 windows of the error over std of the reference, constant when the reference std is below 1e-8 x the feature's mean |input| over the windows' valid steps (PR-6.3)",
            "grade per (d, theta) = worst of normwise and per-column over the five patterns; per d = worst over theta",
            "float64 legs (order A: row form with N3's matrices rounded; order B: column form with scipy.linalg.expm matrices where dt/theta <= 1) are scored against the exact reference: they calibrate N7, which uses them on the study's data; N7's procedure (model against order A, float64) is also scored against the exact grading on the same windows",
            "rollout is a consistency leg only (it shares V and Vinv); the interior zero gap's handling is recorded, not graded",
        ],
    )
    doc.update(result={"thetas": N4_THETAS, "ds": N4_DS, "windows_per_pattern": N4_W, "steps": N4_L, "features": N4_FEATURES, "seed": N4_SEED, "per_d": per_d, "first_d_normwise_defect": next((p["d"] for p in per_d if p["normwise_grade"] == "DEFECT"), None), "first_d_per_column_defect": next((p["d"] for p in per_d if p["per_column_grade"] == "DEFECT"), None), "float64_reference_calibration": calib, "rows": rows}, cpu_seconds=cpu_seconds() - t0)
    write_output("n4_rollout.json", doc)
    for p in per_d:
        print(f"  d={p['d']:2d} normwise {p['normwise_max']:.3g} per-column {p['per_column_worst']} -> {p['grade']}")
    print(f"  float64 reference calibration {calib}")
    return 0


# --------------------------------------------------------------------------------------------------------------------
# N5
# --------------------------------------------------------------------------------------------------------------------


def group_delay_mp(Aref: Any, Bref: Any, d: int) -> Any:
    """C (I - Abar)^-2 Bbar / C (I - Abar)^-1 Bbar with C = the theta' = theta decoder (P_i(1) = 1): the model's drive."""
    I_minus = mpmath.eye(d) - Aref
    x1 = mpmath.lu_solve(I_minus, Bref)
    x2 = mpmath.lu_solve(I_minus, x1)
    C = [paper_P(i, Fraction(1)) for i in range(d)]
    s1 = mpmath.fsum(mpmath.mpf(C[i].numerator) / C[i].denominator * x1[i] for i in range(d))
    s2 = mpmath.fsum(mpmath.mpf(C[i].numerator) / C[i].denominator * x2[i] for i in range(d))
    return s2 / s1


def run_n5(_: argparse.Namespace) -> int:
    lmu_varstep, LMURegressor = model_modules()
    t0 = cpu_seconds()
    rng = np.random.default_rng(N4_SEED + 5)
    d, theta, L, F, n = 8, 10.0, 16, 2, 6
    reg = LMURegressor(d=d, theta=theta)
    dt = np.zeros((n, L))
    dt[:, 1:] = rng.choice([1.0, 3.0], size=(n, L - 1), p=[0.8, 0.2])
    cases = {}

    def impulse(step: Any) -> Any:
        X = np.zeros((n, L, F))
        X[np.arange(n), step, 0] = 1.0
        return X

    # (a) no seq_lengths, no mask: readout at L-1
    last = np.full(n, L - 1)
    M_at = reg._memory_block(impulse(last), dt, None, None)
    M_before = reg._memory_block(impulse(last - 1), dt, None, None)
    cases["no_seq_lengths"] = {"readout_index": int(L - 1), "impulse_at_readout_state_exactly_zero": bool(np.all(M_at == 0.0)), "impulse_one_step_before_nonzero_every_window": bool(np.all(np.any(M_before[:, :d] != 0.0, axis=1))), "other_feature_untouched": bool(np.all(M_before[:, d:] == 0.0)), "dt_at_readout_positive": bool(np.all(dt[:, L - 1] > 0))}
    # (b) seq_lengths shorter than L, zero-gap padding after them
    seq = rng.integers(5, L - 1, size=n)
    dt_pad = dt.copy()
    for i in range(n):
        dt_pad[i, seq[i]:] = 0.0
    M_at = reg._memory_block(impulse(seq - 1), dt_pad, None, seq)
    M_before = reg._memory_block(impulse(seq - 2), dt_pad, None, seq)
    cases["seq_lengths_padding"] = {"seq_lengths": seq.tolist(), "impulse_at_readout_state_exactly_zero": bool(np.all(M_at == 0.0)), "impulse_one_step_before_nonzero_every_window": bool(np.all(np.any(M_before[:, :d] != 0.0, axis=1))), "dt_at_readout_positive": bool(np.all(dt_pad[np.arange(n), seq - 1] > 0))}
    # (c) a readout mask (no seq_lengths): readout at the last True step
    last_true = rng.integers(3, L - 1, size=n)
    mask = np.arange(L)[None, :] <= last_true[:, None]
    M_at = reg._memory_block(impulse(last_true), dt, mask, None)
    M_before = reg._memory_block(impulse(last_true - 1), dt, mask, None)
    cases["readout_mask"] = {"last_true": last_true.tolist(), "impulse_at_readout_state_exactly_zero": bool(np.all(M_at == 0.0)), "impulse_one_step_before_nonzero_every_window": bool(np.all(np.any(M_before[:, :d] != 0.0, axis=1))), "dt_at_readout_positive": bool(np.all(dt[np.arange(n), last_true] > 0))}
    timing_ok = all(c["impulse_at_readout_state_exactly_zero"] and c["impulse_one_step_before_nonzero_every_window"] for c in cases.values())
    # the gather against an independent per-window, per-feature indexing of the same rollout_batch trajectory
    gathers = {}
    X = rng.standard_normal((n, L, F)) * np.array([150.0, 0.02])
    for label, m_, s_ in (("none", None, None), ("seq_lengths", None, seq), ("mask", mask, None), ("mask_with_empty_row", np.where(np.arange(n)[:, None] == 0, False, mask), None)):
        dt_use = dt_pad if s_ is not None else dt
        M = reg._memory_block(X, dt_use, m_, s_)
        traj = reg._memory.rollout_batch(X, dt_use)
        expected = np.empty((n, F * d))
        for i in range(n):
            if s_ is not None:
                idx = int(min(max(int(s_[i]) - 1, 0), L - 1))
            elif m_ is not None:
                true_steps = [k for k in range(L) if m_[i, k]]
                idx = true_steps[-1] if true_steps else L - 1
            else:
                idx = L - 1
            for f in range(F):
                expected[i, f * d : (f + 1) * d] = traj[i, idx, f, :]
        gathers[label] = bool(np.array_equal(M, expected))
    gather_ok = all(gathers.values())
    # DC group delays of the theta' = theta decoder at constant unit gaps (theta in steps)
    delays = []
    for th in (5.0, 10.0, 21.5, 44.0, 91.0):
        for dd in (1, 2, 4, 8, 16):
            Aref, Bref, dps = ref_step_mp(dd, 1.0, th)
            with mpmath.workdps(dps):
                tau = group_delay_mp(Aref, Bref, dd)
            Af, Bf = mp_to_f64(Aref, dd, dd), mp_to_f64(Bref, dd, 1)[:, 0]
            C = np.ones(dd)
            s0, s1, k, M_ = 0.0, 0.0, 1, Bf.copy()
            while k < 400 * th:
                hk = float(C @ M_)
                s0 += hk
                s1 += k * hk
                M_ = Af @ M_
                k += 1
            tau_sum = s1 / s0
            mem = lmu_varstep.VariableStepLMUMemory(dd, th)
            Am, Bm = mem.step_matrices(1.0)
            I_m = np.eye(dd) - Am
            x1 = np.linalg.solve(I_m, Bm[:, 0])
            tau_model = float(C @ np.linalg.solve(I_m, x1) / (C @ x1))
            delays.append({"theta_steps": th, "d": dd, "tau_model_drive_reference": float(tau), "tau_model_drive_minus_theta": float(tau) - th, "tau_eq4_drive_reference": float(tau) - 1.0, "tau_eq4_drive_minus_theta": float(tau) - 1.0 - th, "tau_by_summation": tau_sum, "paths_agree_1e-9": abs(tau_sum - float(tau)) < 1e-9, "tau_model_step_matrices": tau_model})
    delays_ok = all(r["paths_agree_1e-9"] for r in delays)
    passed = timing_ok and gather_ok
    doc = header(
        "N5",
        "the drive's timing through LMURegressor._memory_block and _readout_index; the gather; DC group delays (P4, O3, J4)",
        [
            "PR-6.3 N5 (exact): the state at the readout is exactly zero for a unit impulse at the readout step and non-zero for one at the step before; the gather equals an independent per-window, per-feature indexing of the same rollout_batch trajectory exactly (array_equal)",
            "group delay of the theta' = theta decoder at constant unit gaps, theta in steps: closed form C (I - Abar)^-2 Bbar / C (I - Abar)^-1 Bbar under the model's drive (u[k-1] drives step k); equation (4)'s drive (u_t drives step t) is one step earlier; second path: direct summation of the impulse response (agreement within 1e-9 steps required); tabulated, not graded",
        ],
    )
    doc.update(result={"pass": passed, "grade": "FAITHFUL" if passed else "DEFECT", "timing_cases": cases, "timing_pass": timing_ok, "gather": gathers, "gather_pass": gather_ok, "group_delays": delays, "group_delay_paths_agree": delays_ok, "setup": {"d": d, "theta": theta, "L": L, "F": F, "n": n, "seed": N4_SEED + 5}}, cpu_seconds=cpu_seconds() - t0)
    write_output("n5_drive_timing.json", doc)
    print(f"N5 timing={timing_ok} gather={gather_ok} delays_agree={delays_ok}")
    for r in delays:
        print(f"  theta={r['theta_steps']:5g} d={r['d']:2d} tau_model-theta={r['tau_model_drive_minus_theta']:+.6f} tau_eq4-theta={r['tau_eq4_drive_minus_theta']:+.6f}")
    return 0 if passed else 1


# --------------------------------------------------------------------------------------------------------------------
# N6
# --------------------------------------------------------------------------------------------------------------------

N6_DS = (4, 8, 12, 16, 20, 24, 28, 32)
N6_THETA_OMEGA = (1.0, 2.0, 4.0, 8.0)
N6_RHOS = (0.0, 0.25, 0.5, 0.75, 1.0)


def n6_task(d: int) -> dict[str, Any]:
    lmu_varstep, _reg = model_modules()
    theta, dt_step, K = 1.0, 1e-3, 4000
    scored = np.arange(2000, K)
    rng = np.random.default_rng(N4_SEED + 6)
    white = rng.standard_normal(K)
    freqs = np.fft.rfftfreq(K, dt_step)
    Aref, Bref, dps = ref_step_mp(d, dt_step, theta)
    Af, Bf = mp_to_f64(Aref, d, d), mp_to_f64(Bref, d, 1)[:, 0]
    mem = lmu_varstep.VariableStepLMUMemory(d, theta)
    dt = np.full(K, dt_step)
    dt[0] = 0.0
    rows = []
    for tw in N6_THETA_OMEGA:
        spec = np.fft.rfft(white)
        spec[freqs > tw / theta] = 0.0
        u = np.fft.irfft(spec, n=K)
        u = u / np.sqrt(np.mean(u**2))
        traj = mem.rollout_batch(u[None, :, None], dt[None, :])[0, :, 0, :]
        ref = np.zeros((K, d))
        m = np.zeros(d)
        for k in range(1, K):
            m = Af @ m + Bf * u[k - 1]
            ref[k] = m
        for rho in N6_RHOS:
            C = np.array([float(c) for c in paper_decoder(d, Fraction(rho).limit_denominator(1000))])
            nd = int(round(rho * theta / dt_step))
            truth = u[scored - 1 - nd]
            y_model, y_ref = traj[scored] @ C, ref[scored] @ C
            rms_t = float(np.sqrt(np.mean(truth**2)))
            floor = float(np.sqrt(np.mean(((u[scored - nd] - u[scored - 1 - nd]) / 2) ** 2))) / rms_t
            rel = float(np.linalg.norm(y_model - y_ref) / np.linalg.norm(y_ref))
            rows.append({"d": d, "theta_omega": tw, "rho": rho, "nrmse_reference": float(np.sqrt(np.mean((y_ref - truth) ** 2))) / rms_t, "nrmse_model": float(np.sqrt(np.mean((y_model - truth) ** 2))) / rms_t, "sampling_floor": floor, "model_vs_reference_rel": rel, "model_vs_reference_grade": grade(rel)})
    return {"d": d, "dps": dps, "rows": rows}


def run_n6(args: argparse.Namespace) -> int:
    lmu_varstep, _reg = model_modules()
    t0 = cpu_seconds()
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers, initializer=worker_init) as ex:
        res = list(ex.map(n6_task, N6_DS))
    rows = sorted((r for x in res for r in x["rows"]), key=lambda r: (r["theta_omega"], r["rho"], r["d"]))
    falls, violations = True, []
    for tw in N6_THETA_OMEGA:
        for rho in N6_RHOS:
            seq_ = [r for r in rows if r["theta_omega"] == tw and r["rho"] == rho]
            for a, b in zip(seq_, seq_[1:]):
                if b["nrmse_reference"] > a["nrmse_reference"] and a["nrmse_reference"] > 1.5 * a["sampling_floor"]:
                    falls = False
                    violations.append({"theta_omega": tw, "rho": rho, "d_from": a["d"], "d_to": b["d"], "from": a["nrmse_reference"], "to": b["nrmse_reference"]})
    reported = {}
    for gate_name, gate_value in (("ADEQUATE", GATE_ADEQUATE), ("FAITHFUL", GATE_FAITHFUL)):
        dmax = None
        for d in N6_DS:
            if all(r["model_vs_reference_rel"] <= gate_value for r in rows if r["d"] == d):
                dmax = d
            else:
                break
        reported[gate_name] = dmax
    # the docstring's figures (lmu_varstep.py lines 26 to 29): a delayed sinusoid, theta 1, omega 2 rad/s, the grid
    # linspace(0, 12, 240), rho in {0.5, 0.8, 1.0}, warm-up theta, through rollout; e_reg against its sampling floor
    doc_rows = []
    times = np.linspace(0, 12, 240)
    dtt = np.empty_like(times)
    dtt[0] = 0.0
    dtt[1:] = np.diff(times)
    u = np.sin(2.0 * times)
    warm = times >= times[0] + 1.0
    for d in (4, 8, 12, 16, 20, 24):
        mem = lmu_varstep.VariableStepLMUMemory(d, 1.0)
        m = mem.rollout(u, dtt)
        for rho in (0.5, 0.8, 1.0):
            w = np.array([float(c) for c in paper_decoder(d, Fraction(rho).limit_denominator(1000))])
            recon = m @ w
            truth = np.sin(2.0 * (times - rho))
            shifted = np.sin(2.0 * (times - rho - dtt[1] / 2 - dtt[1] / 2))  # the held sample's own time: one step back
            floor = float(np.sqrt(np.mean((np.sin(2.0 * (times - rho - dtt[1])) - truth)[warm] ** 2)))
            doc_rows.append({"d": d, "rho": rho, "e_reg_as_docstring": float(np.sqrt(np.mean((recon[warm] - truth[warm]) ** 2))), "e_against_one_step_earlier_truth": float(np.sqrt(np.mean((recon[warm] - shifted[warm]) ** 2))), "half_sample_floor_estimate": floor / 2})
    passed = falls and reported["ADEQUATE"] is not None
    doc = header(
        "N6",
        "delay reconstruction by equation (3) on band-limited white noise: the reference's error against d and the model's against the reference (P3, P6)",
        [
            "theta 1, dt 1e-3 (dt/theta 1e-3), 4,000 steps, scored on steps 2,000 to 3,999; band-limited white noise (FFT low-pass at omega cycles per unit time, unit RMS, seed 20261203+6); theta*omega in {1, 2, 4, 8}; d in {4, ..., 32}; theta'/theta in {0, 0.25, 0.5, 0.75, 1}",
            "truth under the model's drive: u[k - 1 - n], n = theta'/dt; the reference: N3's matrices rounded to float64, rolled out step by step; decoder: equation (3) written from the paper",
            "falls with d: every consecutive d pair at fixed (theta*omega, theta'), except where the larger error is already within 1.5x the sampling floor; the model equals the reference: ||y_model - y_ref|| / ||y_ref|| graded by N3's gates, the reported d is the largest with every d' <= d inside the gate",
            "the docstring case (delayed sinusoid, omega 2 rad/s, linspace(0, 12, 240), rho 0.5 / 0.8 / 1.0) re-run only to confirm its e_reg equals the grid's sampling floor",
        ],
    )
    doc.update(result={"pass": passed, "reference_falls_with_d": falls, "violations": violations, "model_equals_reference_up_to_d": reported, "rows": rows, "docstring_case": doc_rows}, cpu_seconds=cpu_seconds() - t0)
    write_output("n6_delay_reconstruction.json", doc)
    print(f"N6 falls={falls} reported={reported} violations={len(violations)}")
    return 0


# --------------------------------------------------------------------------------------------------------------------
# N7: the study's operating points, and the cell grades (gate G1's input)
# --------------------------------------------------------------------------------------------------------------------

RESULT_FILES = ("s1_ofat", "g02_prototypes", "g03_volatility_control_trends", "g04_std_guard_abstain", "g05_clamp", "g06_confirmation", "g07_holdout_dev", "g10_posthoc_dev", "g10_posthoc_confirm")
TRANSFORM_NAMES = {"returns_min": ("ret",), "ret_range": ("ret", "range"), "absret": ("absret",), "absret_range": ("absret", "range"), "returns": ("ret", "range", "body", "lvol", "to_hi", "to_lo", "dsh_252", "dsl_252")}


def harness_and_archive() -> tuple[Any, dict[str, Any]]:
    env()
    if "harness" not in _ENV:
        _ENV["harness"] = _ENV["pinned"].load_harness()
        _ENV["archive"] = _ENV["pinned"].archive_paths()
    return _ENV["harness"], _ENV["archive"]


def study_registry() -> dict[str, dict[str, Any]]:
    _h, arch = harness_and_archive()
    reg: dict[str, dict[str, Any]] = {}
    for key in ("datasets_registry", "confirmation_registry"):
        with open(arch[key], encoding="utf-8") as fh:
            reg.update(json.load(fh))
    return reg


def feature_names(harness: Any, features: str, subset: Any) -> list[str]:
    names = list(TRANSFORM_NAMES.get(features, harness.FEATURE_NAMES))
    return [names[i] for i in subset] if subset is not None else names


def cell_key(dataset: str, kind: str, iset: dict[str, Any], d: int, theta_cfg: Any) -> str:
    return json.dumps({"dataset": dataset, "kind": kind, "input_set": iset, "d": d, "theta_cfg": theta_cfg}, sort_keys=True)


def run_n7_scan(_: argparse.Namespace) -> int:
    harness, _arch = harness_and_archive()
    reg = study_registry()
    t0 = cpu_seconds()
    cells: dict[str, dict[str, Any]] = {}
    conflicts = []
    for name in RESULT_FILES:
        with gzip.open(STUDY / "results" / f"{name}.jsonl.gz", "rt", encoding="utf-8") as fh:
            for line_no, line in enumerate(fh):
                if not line.strip():
                    continue
                rec = json.loads(line)
                if rec.get("ok") is False:
                    continue
                cfg = rec["cfg"]
                proto = {**harness.PROTO_DEFAULTS, **(cfg.get("proto") or {})}
                iset = {"features": proto["features"], "feature_subset": proto["feature_subset"], "alignment": proto["alignment"], "theta_multipliers": proto["theta_multipliers"]}
                kind = "holdout" if name == "g07_holdout_dev" else "crossval"
                res = rec["result"]
                thetas = [res["diagnostics"]["theta"]] if kind == "holdout" else [f["diagnostics"]["theta"] for f in res["folds"]]
                key = cell_key(rec["dataset"], kind, iset, int(cfg["d"]), cfg.get("theta"))
                cell = cells.setdefault(key, {"dataset": rec["dataset"], "kind": kind, "input_set": iset, "d": int(cfg["d"]), "theta_cfg": cfg.get("theta"), "thetas_per_fold": thetas, "records": []})
                if cell["thetas_per_fold"] != thetas:
                    conflicts.append({"cell": key, "stored": cell["thetas_per_fold"], "other": thetas, "file": name, "line": line_no})
                cell["records"].append({"file": f"results/{name}.jsonl.gz", "line": line_no, "task_id": rec.get("task_id"), "block": (rec.get("tags") or {}).get("block"), "readout": {k: cfg.get(k) for k in ("readout", "ridge", "rff_features", "rff_gamma") if k in cfg}, "proto_other": {k: v for k, v in (cfg.get("proto") or {}).items() if k not in ("features", "feature_subset", "alignment", "theta_multipliers")}})
    datasets = {}
    points = set()
    for ds in sorted({c["dataset"] for c in cells.values()}):
        entry = reg[ds]
        arrays = harness.load_arrays(entry["path"])
        kinds = {c["kind"] for c in cells.values() if c["dataset"] == ds}
        info: dict[str, Any] = {"npz": rel(entry["path"]), "npz_sha256_registry": entry.get("npz_sha256"), "checksum": entry.get("checksum"), "splits": {}}
        for split in (["trainval"] if "crossval" in kinds else []) + (["train", "test"] if "holdout" in kinds else []):
            seq, X, _y = harness.prepare_pool(arrays, {**harness.PROTO_DEFAULTS, "features": "raw"}, split=split)
            dt = np.asarray(seq.dt, dtype=float)
            vals, counts = np.unique(dt[:, 1:], return_counts=True)
            T = dt.sum(axis=1)
            Xr = np.asarray(X, dtype=float)
            info["splits"][split] = {
                "shape": list(Xr.shape),
                "dt_values": vals.tolist(),
                "dt_counts": counts.tolist(),
                "n_interior_zero_gaps": int(np.sum(dt[:, 1:] == 0.0)),
                "window_elapsed_days": {"min": float(T.min()), "median": float(np.median(T)), "max": float(T.max())},
                "n_tickers": int(len(np.unique(seq.ticker_code))) if seq.ticker_code is not None else 1,
                "has_seq_lengths": seq.seq_lengths is not None,
                "raw_input_scales": [{"feature": harness.FEATURE_NAMES[f], "mean_abs": float(np.mean(np.abs(Xr[:, :, f]))), "max_abs": float(np.max(np.abs(Xr[:, :, f]))), "min": float(np.min(Xr[:, :, f])), "max": float(np.max(Xr[:, :, f])), "frac_zero": float(np.mean(Xr[:, :, f] == 0.0)), "float32_exact": bool(np.array_equal(Xr[:, :, f], Xr[:, :, f].astype(np.float32).astype(float)))} for f in range(Xr.shape[2])],
            }
        datasets[ds] = info
        for c in (c for c in cells.values() if c["dataset"] == ds):
            splits = ["trainval"] if c["kind"] == "crossval" else ["train", "test"]
            dts = sorted({v for s in splits for v in info["splits"][s]["dt_values"] if v > 0})
            for th in sorted(set(c["thetas_per_fold"])):
                for m in c["input_set"]["theta_multipliers"] or [1.0]:
                    th_eff = th * m if c["input_set"]["theta_multipliers"] is not None else th
                    for g in dts:
                        points.add((c["d"], g, th_eff))
    cells_list = sorted(cells.values(), key=lambda c: (c["dataset"], c["kind"], json.dumps(c["input_set"], sort_keys=True), c["d"], str(c["theta_cfg"])))
    save_scratch("n7_cells.json", {"created_utc": utc(), "n_cells": len(cells_list), "conflicts": conflicts, "cells": cells_list})
    save_scratch("n7_datasets.json", {"created_utc": utc(), "datasets": datasets})
    save_scratch("n7_study_points.json", {"created_utc": utc(), "points": [{"d": d, "dt": g, "theta": th} for d, g, th in sorted(points)]})
    print(f"n7-scan: {len(cells_list)} cells, {sum(len(c['records']) for c in cells_list)} records, {len(datasets)} datasets, {len(points)} (d, dt, theta) points, {len(conflicts)} theta conflicts; {cpu_seconds() - t0:.0f} s")
    return 0


def _cell_window_sets(harness: Any, arrays: dict[str, Any], cell: dict[str, Any], seq_cache: dict[str, Any]) -> list[dict[str, Any]]:
    """The window sets a cell is graded on (DECISION_RULES.md): (split, theta, row indices, label)."""
    if cell["kind"] == "holdout":
        th = float(cell["thetas_per_fold"][0])
        return [{"split": "train", "theta": th, "rows": None, "label": "holdout_train"}, {"split": "test", "theta": th, "rows": None, "label": "holdout_test"}]
    sets = [{"split": "trainval", "theta": float(th), "rows": None, "label": f"pool@theta={th:g}"} for th in sorted(set(cell["thetas_per_fold"]))]
    folds = seq_cache["folds"]
    for f, fold in enumerate(folds):
        sets.append({"split": "trainval", "theta": float(cell["thetas_per_fold"][f]), "rows": np.asarray(fold.train_idx), "label": f"fold{f}_train"})
    return sets


def n7_group(task: dict[str, Any]) -> dict[str, Any]:
    """Grade every cell of one (dataset, kind, input set): eigen block (the study's own final_memory_block), float64
    reference blocks (order A: N3's matrices, row form; order B: scipy matrices where dt/theta <= 1, column form)."""
    harness, _arch = harness_and_archive()
    t0 = time.perf_counter()
    cells = task["cells"]
    reg = study_registry()
    ds = cells[0]["dataset"]
    arrays = harness.load_arrays(reg[ds]["path"])
    iset = cells[0]["input_set"]
    proto = {**harness.PROTO_DEFAULTS, "features": iset["features"], "feature_subset": iset["feature_subset"]}
    mats_cache: dict[str, Any] = {}
    store = SCRATCH / "n3_ref_f64.json"
    if store.is_file():
        for key, m in json.loads(store.read_text(encoding="utf-8"))["mats"].items():
            mats_cache[key] = (np.array(m["A"], dtype=float), np.array(m["B"], dtype=float))
    n_preloaded = len(mats_cache)
    pools: dict[str, Any] = {}
    for split in sorted({ws_split for c in cells for ws_split in (["trainval"] if c["kind"] == "crossval" else ["train", "test"])}):
        seq, X, _y = harness.prepare_pool(arrays, proto, split=split)
        U = harness.aligned_input(np.asarray(X, dtype=float), iset["alignment"])
        dt = np.asarray(seq.dt, dtype=float)
        entry = {"U": U, "dt": dt, "seq": seq}
        if split == "trainval":
            entry["folds"], _spec = harness.build_folds(seq, n_folds=harness.PROTOCOL_DEFAULTS["n_folds"], scheme=harness.PROTOCOL_DEFAULTS["scheme"], embargo=harness.PROTOCOL_DEFAULTS["embargo"], min_train=harness.PROTOCOL_DEFAULTS["min_train"], embargo_days=harness.PROTOCOL_DEFAULTS["embargo_days"])
        pools[split] = entry
    names = feature_names(harness, iset["features"], iset["feature_subset"])
    blocks: dict[tuple, Any] = {}

    def get_blocks(split: str, d: int, th_eff: float) -> tuple[Any, Any, Any]:
        key = (split, d, th_eff)
        if key not in blocks:
            P = pools[split]
            U, dt = P["U"], P["dt"]
            gaps = sorted({float(g) for g in np.unique(dt[:, 1:])})
            E = harness.final_memory_block(U, dt, d, th_eff)
            mA = ref_mats_f64(d, gaps, th_eff, mats_cache)
            sp = scipy_mats_f64(d, gaps, th_eff)
            mB = {g: (sp[g] if (g == 0.0 or g / th_eff <= 1.0) else mA[g]) for g in gaps}
            RA = f64_rollout_final(U, dt, mA, "A").reshape(U.shape[0], -1)
            RB = f64_rollout_final(U, dt, mB, "B").reshape(U.shape[0], -1)
            blocks[key] = (E, RA, RB)
        return blocks[key]

    out_cells = []
    for cell in cells:
        d = cell["d"]
        mults = iset["theta_multipliers"] or [1.0]
        sets = _cell_window_sets(harness, arrays, cell, pools.get("trainval", {}))
        if cell["kind"] == "crossval":
            P = pools["trainval"]
            recomputed = []
            for f, fold in enumerate(P["folds"]):
                th = float(np.median(np.sum(P["dt"][np.asarray(fold.train_idx)], axis=1)))
                recomputed.append(th if th > 0 else float(P["U"].shape[1]))
            theta_check = recomputed == [float(t) for t in cell["thetas_per_fold"]] if cell["theta_cfg"] is None else all(float(t) == float(cell["theta_cfg"]) for t in cell["thetas_per_fold"])
        else:
            theta_check = None
        worst_norm, worst_col, entries, ref_unc_max = 0.0, None, [], 0.0
        n_graded = n_const = n_def = n_adeq = n_faith = 0
        limited_worst = False
        for ws in sets:
            P = pools[ws["split"]]
            rows = ws["rows"] if ws["rows"] is not None else np.arange(P["U"].shape[0])
            Uw = P["U"][rows]
            for m in mults:
                th_eff = ws["theta"] * m if iset["theta_multipliers"] is not None else ws["theta"]
                E, RA, RB = get_blocks(ws["split"], d, th_eff)
                E, RA, RB = E[rows], RA[rows], RB[rows]
                F = Uw.shape[2]
                diff = (E - RA).reshape(len(rows), F, d)
                refn = np.linalg.norm(RA.reshape(len(rows), F, d), axis=2)
                okn = refn > 0
                nrm = np.linalg.norm(diff, axis=2)[okn] / refn[okn]
                unc_n = np.linalg.norm((RB - RA).reshape(len(rows), F, d), axis=2)[okn] / refn[okn]
                nmax = float(nrm.max()) if nrm.size else 0.0
                worst_norm = max(worst_norm, nmax)
                scale_f = np.mean(np.abs(Uw), axis=(0, 1))
                scale = np.repeat(scale_f, d)
                cs = column_stats(E - RA, RA - RA.mean(axis=0), scale)
                unc = np.std(RB - RA, axis=0) / np.where(cs["s_ref"] > 0, cs["s_ref"], np.inf)
                graded = ~cs["const"]
                r = cs["ratio"]
                n_graded += int(graded.sum())
                n_const += int((~graded).sum())
                n_def += int(np.sum(r[graded] > GATE_ADEQUATE))
                n_adeq += int(np.sum((r[graded] > GATE_FAITHFUL) & (r[graded] <= GATE_ADEQUATE)))
                n_faith += int(np.sum(r[graded] <= GATE_FAITHFUL))
                ref_unc_max = max(ref_unc_max, float(np.max(unc[graded])) if graded.any() else 0.0, float(unc_n.max()) if unc_n.size else 0.0)
                defect_cols = [{"feature": names[j // d], "order": j % d, "ratio": float(r[j])} for j in np.nonzero(graded & (r > GATE_ADEQUATE))[0]]
                if graded.any():
                    j = int(np.nanargmax(np.where(graded, r, -1.0)))
                    x = float(r[j])
                    above = GATE_FAITHFUL if x <= GATE_FAITHFUL else GATE_ADEQUATE
                    lim = bool(unc[j] > above / 10)
                    if worst_col is None or x > worst_col["ratio"]:
                        worst_col = {"ratio": x, "feature": names[j // d], "order": j % d, "window_set": ws["label"], "theta_eff": th_eff, "reference_uncertainty": float(unc[j]), "reference_limited": lim}
                        limited_worst = lim
                entries.append({"window_set": ws["label"], "theta_eff": th_eff, "n_windows": int(len(rows)), "normwise_max": nmax, "normwise_median": float(np.median(nrm)) if nrm.size else 0.0, "normwise_reference_uncertainty_max": float(unc_n.max()) if unc_n.size else 0.0, "per_column_worst": float(np.nanmax(np.where(graded, r, np.nan))) if graded.any() else None, "n_graded": int(graded.sum()), "n_constant": int((~graded).sum()), "constant_columns": [f"{names[j // d]}[{j % d}]" for j in np.nonzero(~graded)[0]][:60], "defect_columns": defect_cols[:40], "n_defect_columns": len(defect_cols)})
        g_norm = grade(worst_norm)
        g_col = grade(worst_col["ratio"]) if worst_col is not None else None
        blocks.clear()  # a block is shared only by one cell's window sets; free it before the next cell
        out_cells.append({**{k: cell[k] for k in ("dataset", "kind", "input_set", "d", "theta_cfg", "thetas_per_fold")}, "theta_resolution_check": theta_check, "grade": worst([g_norm, g_col]), "normwise_worst": worst_norm, "normwise_grade": g_norm, "per_column_worst": worst_col, "per_column_grade": g_col, "worst_reference_limited": limited_worst, "reference_uncertainty_max": ref_unc_max, "counts": {"graded": n_graded, "constant": n_const, "faithful": n_faith, "adequate": n_adeq, "defect": n_def}, "window_sets": entries, "records": cell["records"]})
    return {"dataset": ds, "input_set": iset, "cells": out_cells, "seconds": time.perf_counter() - t0, "reference_matrices": {"from_n3": n_preloaded, "computed_here": len(mats_cache) - n_preloaded}}


def run_n7(args: argparse.Namespace) -> int:
    env()
    t0 = cpu_seconds()
    cells_doc = json.loads((SCRATCH / "n7_cells.json").read_text(encoding="utf-8"))
    groups: dict[str, list[dict[str, Any]]] = {}
    for c in cells_doc["cells"]:
        if args.only_d and c["d"] not in args.only_d:
            continue
        groups.setdefault(json.dumps([c["dataset"], c["input_set"]], sort_keys=True), []).append(c)
    ds_doc = json.loads((SCRATCH / "n7_datasets.json").read_text(encoding="utf-8"))["datasets"]

    def cost(cs: list[dict[str, Any]]) -> float:
        shp = ds_doc[cs[0]["dataset"]]["splits"].get("trainval", ds_doc[cs[0]["dataset"]]["splits"].get("train"))["shape"]
        return sum(shp[0] * shp[1] * shp[2] * c["d"] ** 2 * len(set(c["thetas_per_fold"])) for c in cs)

    tasks = sorted(({"cells": cs} for cs in groups.values()), key=lambda t: -cost(t["cells"]))
    print(f"n7: {len(tasks)} groups, {sum(len(t['cells']) for t in tasks)} cells", flush=True)
    results = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers, initializer=worker_init) as ex:
        futs = [ex.submit(n7_group, t) for t in tasks]
        for i, f in enumerate(concurrent.futures.as_completed(futs)):
            r = f.result()
            results.append(r)
            gs = sorted({c["grade"] for c in r["cells"]}, key=lambda g: GRADE_ORDER.get(g, -1))
            print(f"  n7 {i + 1}/{len(tasks)} {r['dataset']} {r['input_set']['features']}/{r['input_set']['alignment']} cells={len(r['cells'])} grades={gs} {r['seconds']:.0f}s", flush=True)
            if (i + 1) % 20 == 0:
                save_scratch("n7_partial.json", results)
    save_scratch(f"n7_graded{'_d' + '_'.join(map(str, args.only_d)) if args.only_d else ''}.json", {"created_utc": utc(), "cpu_seconds": cpu_seconds() - t0, "groups": results})
    print(f"n7 done: {cpu_seconds() - t0:.0f} CPU s")
    return 0


def run_contraction(_: argparse.Namespace) -> int:
    """The docstring's "Abar is a contraction" (lmu_varstep.py lines 94 to 95; J11), re-derived: the numerical abscissa
    of A (largest eigenvalue of its symmetric part) and max over h of ||expm(A h)||_2, in exact-enough arithmetic."""
    env()
    from scipy.linalg import expm as scipy_expm

    t0 = cpu_seconds()
    rows = []
    hs = [10.0 ** (-4 + k / 20) for k in range(101)]  # 1e-4 .. 10, 20 points a decade
    for d in list(range(1, 33)) + [48, 64]:
        A = np.array(paper_A(d), dtype=float)
        sym = (A + A.T) / 2
        omega = float(np.max(np.linalg.eigvalsh(sym)))
        with mpmath.workdps(40):
            omega_mp = max(mpmath.eigsy(mpmath.matrix([[mpmath.mpf(x) for x in row] for row in sym.tolist()]))[0])
        norms = [float(np.linalg.norm(scipy_expm(A * h), 2)) for h in hs]
        k = int(np.argmax(norms))
        h_star = hs[k]
        with mpmath.workdps(40):  # second path at the maximiser: the reference exponential's 2-norm
            E = mpmath.expm(mpmath.matrix(paper_A(d)) * mpmath.mpf(h_star))
            n_mp = float(mpmath.sqrt(max(mpmath.eigsy(E.T * E)[0])))
        spec = float(np.max(np.linalg.eigvals(A).real))
        rows.append({"d": d, "numerical_abscissa": omega, "numerical_abscissa_mp": float(omega_mp), "spectral_abscissa": spec, "max_norm2_expm_Ah": norms[k], "argmax_h": h_star, "max_norm2_expm_Ah_mp_at_argmax": n_mp, "contraction_in_2norm": bool(norms[k] <= 1.0 and omega <= 0)})
    first = next((r["d"] for r in rows if not r["contraction_in_2norm"]), None)
    doc = header("N3-contraction", "the docstring's 'Abar is a contraction' (lmu_varstep.py lines 94 to 95; J11) in the 2-norm, against the numerical abscissa of A and max over h of ||expm(A h)||_2", ["a contraction in the 2-norm needs ||Abar(h)||_2 <= 1 for every h > 0, i.e. a non-positive numerical abscissa (the largest eigenvalue of (A + A^T) / 2); the stability claim (every eigenvalue's real part negative) is reported beside", "h on the grid 10^(-4 + k/20), k = 0..100 (scipy.linalg.expm, which N3 verified to <= 7e-13 for h <= 1); the maximiser re-evaluated with mpmath at 40 digits"])
    doc.update(result={"first_d_not_a_contraction": first, "all_stable": all(r["spectral_abscissa"] < 0 for r in rows), "rows": rows}, cpu_seconds=cpu_seconds() - t0)
    write_output("n3_contraction.json", doc)
    print(f"contraction: first d not a contraction in the 2-norm: {first}")
    for r in rows:
        if r["d"] in (1, 2, 3, 4, 8, 16, 32, 64):
            print(f"  d={r['d']:2d} omega={r['numerical_abscissa']:+.3f} (mp {r['numerical_abscissa_mp']:+.3f}) max||e^Ah||={r['max_norm2_expm_Ah']:.4f} (mp {r['max_norm2_expm_Ah_mp_at_argmax']:.4f}) at h={r['argmax_h']:.3g} spectral={r['spectral_abscissa']:+.3f}")
    return 0


def run_grades(_: argparse.Namespace) -> int:
    """cell_grades.json (gate G1's input) and n7_operating_points.json (line L3's figure V4) from the N7 grading."""
    lmu_varstep, _reg = model_modules()
    t0 = cpu_seconds()
    graded = json.loads((SCRATCH / "n7_graded.json").read_text(encoding="utf-8"))
    ds_doc = json.loads((SCRATCH / "n7_datasets.json").read_text(encoding="utf-8"))["datasets"]
    n3 = json.loads((OUT / "n3_step_matrices.json").read_text(encoding="utf-8"))["result"]["points"]
    n3_study = {(p["d"], p["dt"], p["theta"]): p for p in n3 if p["kind"] == "study"}
    cells = [c for g in graded["groups"] for c in g["cells"]]
    checks_acc = {"theta_resolution_false": 0, "n3_points_missing": 0, "what": "cells whose per-fold theta did not match a re-derivation from the fold's dt (median of window sums), and (d, dt, theta) points of a cell N3 did not evaluate: both must be 0"}
    out_cells = []
    for c in cells:
        dsi = ds_doc[c["dataset"]]
        splits = ["trainval"] if c["kind"] == "crossval" else ["train", "test"]
        dts = sorted({v for s in splits for v in dsi["splits"][s]["dt_values"] if v > 0})
        mults = c["input_set"]["theta_multipliers"]
        th_effs = sorted({th * m if mults is not None else th for th in set(c["thetas_per_fold"]) for m in (mults or [1.0])})
        pts = [n3_study.get((c["d"], g, th)) for g in dts for th in th_effs]
        n3_grade = worst([p["model_grade"] for p in pts if p is not None])
        n3_err = max((p["model_graded_error"] for p in pts if p is not None), default=None)
        # theta_eff, the theta re-derivation check and N3's point coverage are reported once, in result.checks
        checks_acc["theta_resolution_false"] += int(c["theta_resolution_check"] is False)
        checks_acc["n3_points_missing"] += sum(p is None for p in pts)
        out_cells.append({"dataset": c["dataset"], "kind": c["kind"], "input_set": c["input_set"], "d": c["d"], "theta_cfg": c["theta_cfg"], "thetas_per_fold": c["thetas_per_fold"], "lookback": dsi["splits"][splits[0]]["shape"][1], "grade": c["grade"], "normwise_worst": c["normwise_worst"], "normwise_grade": c["normwise_grade"], "per_column_worst": c["per_column_worst"], "per_column_grade": c["per_column_grade"], "reference_uncertainty_max": c["reference_uncertainty_max"], "counts": c["counts"], "n3_grade_at_points": n3_grade, "n3_worst_error": n3_err, "records": [[r["file"].split("/")[-1].removesuffix(".jsonl.gz"), r["line"], r["block"]] for r in c["records"]]})
    out_cells.sort(key=lambda c: (c["dataset"], c["kind"], json.dumps(c["input_set"], sort_keys=True), c["d"], str(c["theta_cfg"])))
    counts: dict[str, Any] = {"cells": len(out_cells), "records": sum(len(c["records"]) for c in out_cells), "by_grade": {}, "by_d": {}, "records_by_grade": {}}
    for c in out_cells:
        counts["by_grade"][c["grade"]] = counts["by_grade"].get(c["grade"], 0) + 1
        counts["records_by_grade"][c["grade"]] = counts["records_by_grade"].get(c["grade"], 0) + len(c["records"])
        slot = counts["by_d"].setdefault(str(c["d"]), {})
        slot[c["grade"]] = slot.get(c["grade"], 0) + 1
    doc = header(
        "G1-cell-grades",
        "every (d, theta, dataset, input set) the study ran, with its cell grade (PR-6.3 N4: the worst of its normwise and per-column grades over its inputs' columns), from N7's grading on the study's own data",
        [
            "a cell = (dataset, kind (crossval / holdout), input set (features, feature_subset, alignment, theta_multipliers), d, theta as configured); its records are every stored study result at that cell (the readout does not enter the memory)",
            "measured on the cell's own inputs: the eigen route (the harness's final_memory_block, which the study's sweep used and which equals rollout_batch's readout step) against the float64 step-by-step reference (order A, N3's matrices; N4 calibrated it within 4e-15 normwise of an exact reference), at every theta the cell resolved, over the pool and each fold's training rows (holdout: the train and test partitions); see tmp/reeval/l0n/DECISION_RULES.md",
            "reference_limited marks a worst column whose order-A / order-B reference difference exceeds one tenth of the gate above it (for a DEFECT, of the ADEQUATE gate): the grade stands but is not certified at that resolution",
            "N3's step-matrix grade at the cell's (d, dt, theta) points is reported beside the cell grade (not merged into it)",
        ],
    )
    shape = "cells: list of {dataset, kind (crossval / holdout), input_set {features, feature_subset, alignment, theta_multipliers}, d, theta_cfg (null = data-driven), thetas_per_fold (theta_eff = each times every multiplier), lookback, grade (FAITHFUL / ADEQUATE / DEFECT: G1's input), normwise_worst, normwise_grade, per_column_worst {ratio, feature, order, window_set, theta_eff, reference_uncertainty, reference_limited}, per_column_grade, reference_uncertainty_max, counts {graded, constant, faithful, adequate, defect} (column x window-set instances), n3_grade_at_points (N3's step-matrix grade at the cell's (d, dt, theta) points), n3_worst_error, records: [[results file stem under reports/2026-12-01_lmu-equities-skill-study/results/, 0-based line, block]]}; checks: corpus-wide theta and N3-coverage checks"
    doc.update(result={"shape": shape, "counts": counts, "checks": checks_acc, "cells": out_cells}, cpu_seconds=cpu_seconds() - t0)
    write_output("cell_grades.json", doc, compact=True)
    # n7_operating_points.json: one table per (d, theta_eff, look-back)
    lam_cache: dict[int, Any] = {}
    tables: dict[tuple, dict[str, Any]] = {}
    for c in cells:
        dsi = ds_doc[c["dataset"]]
        splits = ["trainval"] if c["kind"] == "crossval" else ["train", "test"]
        lb = dsi["splits"][splits[0]]["shape"][1]
        for ws in c["window_sets"]:
            key = (c["d"], ws["theta_eff"], lb)
            tab = tables.setdefault(key, {"d": c["d"], "theta": ws["theta_eff"], "lookback": lb, "rows": {}})
            rk = json.dumps([c["dataset"], c["kind"], c["input_set"]], sort_keys=True)
            row = tab["rows"].setdefault(rk, {"dataset": c["dataset"], "kind": c["kind"], "input_set": c["input_set"], "cell_grade": c["grade"], "normwise_max": 0.0, "per_column_worst": None, "per_column_worst_set": None, "n_windows_pool": None, "constant_columns": set(), "defect_columns": set()})
            row["normwise_max"] = max(row["normwise_max"], ws["normwise_max"])
            if ws["per_column_worst"] is not None and (row["per_column_worst"] is None or ws["per_column_worst"] > row["per_column_worst"]):
                row["per_column_worst"], row["per_column_worst_set"] = ws["per_column_worst"], ws["window_set"]
            if ws["window_set"].startswith("pool") or ws["window_set"].startswith("holdout"):
                row["n_windows_pool"] = ws["n_windows"]
            row["constant_columns"].update(ws["constant_columns"])
            row["defect_columns"].update(f"{x['feature']}[{x['order']}]" for x in ws["defect_columns"])
    harness, _arch = harness_and_archive()
    from juniper_recurrence import _readout as app_readout

    app_dir = Path(app_readout.__file__).resolve().parent
    time_unit_check = {
        "service_model_time_unit": harness.make_model({"readout": "linear", "ridge": "gcv", "d": 16, "theta": None}).time_unit,
        "service_model_built_by": "the harness's make_model -> juniper_recurrence._readout.build_lmu_regressor (the route's factory)",
        "app_py_files_mentioning_time_unit": sorted(str(q.relative_to(app_dir)) for q in app_dir.rglob("*.py") if "time_unit" in q.read_text(encoding="utf-8")),
    }
    out_tables = []
    for (d, th, lb), tab in sorted(tables.items()):
        if d not in lam_cache:
            lam_cache[d] = lmu_varstep.VariableStepLMUMemory(d, 1.0).lam
        lam = lam_cache[d]
        dts = sorted({v for r in tab["rows"].values() for s in ds_doc[r["dataset"]]["splits"].values() for v in s["dt_values"] if v > 0})
        z = []
        for g in dts:
            zz = lam * (g / th)
            z.append({"dt": g, "dt_over_theta": g / th, "re_z_min": float(zz.real.min()), "re_z_max": float(zz.real.max()), "abs_im_z_max": float(np.abs(zz.imag).max()), "n_modes_decayed_within_step": int(np.sum(zz.real < math.log(2.0**-53))), "n_modes": int(d)})
        rows = []
        for r in tab["rows"].values():
            rows.append({**{k: r[k] for k in ("dataset", "kind", "input_set", "cell_grade", "normwise_max", "per_column_worst", "per_column_worst_set", "n_windows_pool")}, "normwise_grade": grade(r["normwise_max"]), "per_column_grade": grade(r["per_column_worst"]) if r["per_column_worst"] is not None else None, "n_constant_columns": len(r["constant_columns"]), "constant_columns": columns_by_feature(r["constant_columns"]), "n_defect_columns": len(r["defect_columns"]), "defect_columns": columns_by_feature(r["defect_columns"])})
        rows.sort(key=lambda r: (r["dataset"], r["kind"], json.dumps(r["input_set"], sort_keys=True)))
        out_tables.append({"d": d, "theta": th, "lookback": lb, "time_unit_declared": "steps", "time_unit_of_dt_and_theta": "calendar days", "z_per_mode": z, "rows": rows})
    datasets = {name: {"lookback": info["splits"].get("trainval", info["splits"].get("train"))["shape"][1], "splits": {s: {k: v[k] for k in ("shape", "dt_values", "dt_counts", "n_interior_zero_gaps", "window_elapsed_days", "n_tickers", "raw_input_scales")} for s, v in info["splits"].items()}} for name, info in ds_doc.items()}
    doc = header(
        "N7",
        "the study's operating points: dt distributions, theta, d, input scales, z = lambda dt/theta per mode, N4's error measure at each, constant and corrupted columns, the declared time_unit (one table per (d, theta, look-back) the study used; line L3's figure V4 is drawn from it)",
        [
            "PR-6.3 N7: descriptive tables; the per-cell grades they summarise are in cell_grades.json",
            "time_unit_declared: LMURegressor's default 'steps' (model.py line 93), which the app's build_lmu_regressor (juniper-recurrence 0.8.1 _readout.py) does not pass; dt and theta are calendar days in every study dataset",
            "z per mode: lambda (numpy's eigenvalues of A, the model's own) times dt/theta for each dt value present; a mode is 'decayed within a step' when Re z < ln(2^-53)",
        ],
    )
    doc.update(result={"shape": {"tables": "list of {d, theta, lookback, time_unit_declared, time_unit_of_dt_and_theta, z_per_mode: [{dt, dt_over_theta, re_z_min, re_z_max, abs_im_z_max, n_modes_decayed_within_step, n_modes}], rows: [{dataset, kind, input_set, cell_grade, normwise_max, normwise_grade, per_column_worst, per_column_grade, per_column_worst_set, n_windows_pool, n_constant_columns, constant_columns {feature: orders as ranges}, n_defect_columns, defect_columns {feature: orders as ranges}}]}", "datasets": "{name: {lookback, splits: {split: {shape [n, L, F], dt_values, dt_counts, n_interior_zero_gaps, window_elapsed_days {min, median, max}, n_tickers, raw_input_scales [{feature, mean_abs, max_abs, min, max, frac_zero, float32_exact}]}}}"}, "time_unit_check": time_unit_check, "n_tables": len(out_tables), "tables": out_tables, "datasets": datasets}, cpu_seconds=cpu_seconds() - t0)
    write_output("n7_operating_points.json", doc, compact=True)
    print(f"grades: {counts['by_grade']} records {counts['records_by_grade']}")
    for d, s in sorted(counts["by_d"].items(), key=lambda x: int(x[0])):
        print(f"  d={d:>3}: {s}")
    return 0


SUMMARY_OUTPUTS = ("n1_matrices.json", "n2_transfer_function.json", "n3_step_matrices.json", "n3_contraction.json", "n4_rollout.json", "n5_drive_timing.json", "n6_delay_reconstruction.json", "n7_operating_points.json", "cell_grades.json", "n8_recompute.json")


def _load(name: str) -> dict[str, Any] | None:
    path = OUT / name
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def _e(x: Any) -> str:
    return "n/a" if x is None else (f"{x:.2g}" if isinstance(x, float) else str(x))


def run_summary(_: argparse.Namespace) -> int:
    """checks_summary.md: each check's result against its PR-6.3 gate, its output file and sha256."""
    docs = {n: _load(n) for n in SUMMARY_OUTPUTS}
    sha = {n: sha256_file(OUT / n) for n, d in docs.items() if d is not None}
    rules = SCRATCH / "DECISION_RULES.md"
    lines = [
        "# L0-N numeric checks N1 to N8: results against the pre-registered gates",
        "",
        "**Project**: juniper-ml (LMU skill-study reevaluation arc, line L0, numeric half L0-N)",
        "**Author**: Paul Calnon",
        f"**Created**: {utc()[:10]} (UTC)",
        "**Status**: line output, awaiting the L0 result review (plan Part 5: three lanes); not reviewed",
        f"**Pre-registration**: `{PREREG_REL}` {PREREG_VERSION}, sha256 `{PREREG_SHA256}` (every script refuses on a mismatch and every output records it)",
        f"**Scripts**: `{rel(__file__)}` (sha256 `{sha256_file(Path(__file__).resolve())}`), `util/ad-hoc/2026-12-03_lmu_reeval_l0_n8_recompute.py` (sha256 `{sha256_file(REPO / 'util/ad-hoc/2026-12-03_lmu_reeval_l0_n8_recompute.py')}`)",
        f"**Decision rules written before any result was read**: `tmp/reeval/l0n/DECISION_RULES.md` (sha256 `{sha256_file(rules) if rules.is_file() else 'missing'}`; gitignored scratch, copied into the N8 output's record)",
        "",
        "Gates (PR-6.3): normwise or signal-relative error <= 1e-12 FAITHFUL, <= 1e-6 ADEQUATE, > 1e-6 DEFECT; a column whose reference cross-window std is below 1e-8 of its feature's mean |level| is numerically constant (reported, not graded). No tolerance here is taken from the errors of the system under test.",
        "",
        "## Results against the gates",
        "",
        "| Check | What | Gate (PR-6.3) | Result | Output | sha256 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]

    def row(check: str, what: str, gate: str, result: str, name: str) -> None:
        lines.append(f"| {check} | {what} | {gate} | {result} | `{OUT.relative_to(REPO)}/{name}` | `{sha.get(name, 'missing')}` |")

    n1, n2, n3, n3c, n4, n5, n6, n7, cg, n8 = (docs[n] for n in SUMMARY_OUTPUTS)
    if n1:
        row("N1", "A, B against equation (2), d 1 to 64", "exact", f"{'PASS' if n1['result']['pass'] else 'FAIL'}: every entry equal, both paths ({n1['result']['grade']})", "n1_matrices.json")
    if n2:
        r = n2["result"]
        ph = r["posthoc"]
        row("N2", "transfer function against the [d-1/d] Pade of exp(-theta s); theta' = 0 against 1", "exact rational, or per-coefficient relative <= 1e-12", f"paper's mathematics {r['paper_mathematics_grade']} (exact, d 1 to 64; point evaluation agrees d <= 40); model decode_weights(1.0) {r['model_theta1_grade']} (max {_e(r['model_decoder_max_rel_coeff_error'])} per coefficient); pre-stated exactness of the model's float decode_weights(0.0) FAILS from d {ph['theta0_model_first_d_not_exact']} (POST HOC: per weight {_e(ph['theta0_model_max_rel_weight_error'])}, {ph['model_decoder_per_weight_grade']})", "n2_transfer_function.json")
    if n3:
        r = n3["result"]
        pd = {p["d"]: p for p in r["per_d"]}
        row("N3", "step_matrices against mpmath expm of the augmented system", "normwise relative", f"FAITHFUL to d {r['last_d_grid_faithful']}; DEFECT from d {r['first_d_grid_defect']} ({_e(pd[r['first_d_grid_defect']]['grid_worst_error'])}); study points: d 24 {_e(pd[24]['study_worst_error'])}, d 32 {_e(pd[32]['study_worst_error'])} (DEFECT), d 16 {_e(pd[16]['study_worst_error'])} (ADEQUATE); 'Practical range ~4..64' fails at d {r['practical_range_4_64_defect_d'][0]} to 64", "n3_step_matrices.json")
    if n3c:
        r = n3c["result"]
        row("N3-c", "'Abar is a contraction' (J11)", "descriptive (docstring claim)", f"false in the 2-norm from d {r['first_d_not_a_contraction']}; every eigenvalue's real part negative: {r['all_stable']}", "n3_contraction.json")
    if n4:
        r = n4["result"]
        pd = {p["d"]: p for p in r["per_d"]}
        row("N4", "rollout_batch against an exact fixed-point reference", "N3's gates, normwise and per column", f"normwise DEFECT from d {r['first_d_normwise_defect']}; per column DEFECT from d {r['first_d_per_column_defect']}; d 16: normwise {_e(pd[16]['normwise_max'])}, per column {_e(pd[16]['per_column_worst'])} ({pd[16]['grade']})", "n4_rollout.json")
    if n5:
        r = n5["result"]
        row("N5", "drive timing, gather, DC group delays", "exact", f"{'PASS' if r['pass'] else 'FAIL'}: impulse at the readout step leaves the state exactly 0, the step before does not (every case); gather exact; group delays tabulated", "n5_drive_timing.json")
    if n6:
        r = n6["result"]
        row("N6", "delay reconstruction, band-limited white noise", "reference falls with d; model = reference within N3's gates to a reported d", f"falls with d: {r['reference_falls_with_d']} ({len(r['violations'])} pair); model within ADEQUATE to d {r['model_equals_reference_up_to_d']['ADEQUATE']}, FAITHFUL to d {r['model_equals_reference_up_to_d']['FAITHFUL']}", "n6_delay_reconstruction.json")
    if n7:
        row("N7", "the study's operating points", "descriptive", f"{n7['result']['n_tables']} tables (d, theta, look-back); declared time_unit {n7['result']['time_unit_check']['service_model_time_unit']!r}, dt and theta in calendar days", "n7_operating_points.json")
    if cg:
        c = cg["result"]["counts"]
        row("G1 input", "cell grade per (d, theta, dataset, input set)", "N4's rule on the cell's inputs", f"{c['cells']} cells ({c['records']} records): {c['by_grade']}", "cell_grades.json")
    if n8:
        r = n8["result"]
        row("N8", "recompute DEFECT cells with the reference memory", "PR-6.5", f"{r['status_counts']}; study statements changed: {r['any_study_statement_changes']} (cells by (c): {r['n_cells_changed_c']}; trends: {len(r['changed_trends'])}; stated comparisons: {len(r['changed_statements'])})", "n8_recompute.json")
    lines += ["", "Each output JSON records the environment (activate()'s record: the pins, interpreter, BLAS threads), the pre-registration's path, sha256 and version, the script's sha256, the decision rules and its CPU seconds.", ""]
    path = OUT / "checks_summary.md"
    extra = SCRATCH / "checks_summary_body.md"
    if extra.is_file():
        lines += [extra.read_text(encoding="utf-8").rstrip(), ""]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {rel(path)} sha256 {sha256_file(path)}")
    return 0


# --------------------------------------------------------------------------------------------------------------------
# budget
# --------------------------------------------------------------------------------------------------------------------


def run_budget(_: argparse.Namespace) -> int:
    """Time the expensive pieces before running them (the plan's Part 4.8; the brief: budget the mpmath sweep first)."""
    env()
    out = {}
    for d, r in ((32, 10.0), (64, 1.0), (100, 1e-4), (100, 10.0)):
        t = time.perf_counter()
        n3_point({"d": d, "dt": r, "theta": 1.0, "kind": "budget", "converge": False})
        out[f"n3_d{d}_r{r:g}"] = time.perf_counter() - t
        print(f"n3 point d={d} r={r:g}: {out[f'n3_d{d}_r{r:g}']:.1f} s", flush=True)
    for d in (32, 64):
        t = time.perf_counter()
        n2_one(d)
        out[f"n2_d{d}"] = time.perf_counter() - t
        print(f"n2 d={d}: {out[f'n2_d{d}']:.1f} s", flush=True)
    save_scratch("budget.json", {"created_utc": utc(), "seconds": out})
    return 0


# --------------------------------------------------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------------------------------------------------


COMMANDS = {"budget": run_budget, "n1": run_n1, "n2": run_n2, "n3": run_n3, "n4": run_n4, "n5": run_n5, "n6": run_n6, "n7-scan": run_n7_scan, "n7": run_n7, "grades": run_grades, "contraction": run_contraction, "summary": run_summary}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").strip().split("\n")[0])
    parser.add_argument("command", choices=sorted(COMMANDS))
    parser.add_argument("--workers", type=int, default=MAX_WORKERS, help=f"worker processes (at most {MAX_WORKERS})")
    parser.add_argument("--grid-only", action="store_true", help="n3: the grid only (no study points)")
    parser.add_argument("--only-d", type=int, nargs="*", default=None, help="n7: grade only the cells at these d (a partial run, to scratch)")
    args = parser.parse_args(argv)
    if not 1 <= args.workers <= MAX_WORKERS:
        parser.error(f"--workers must be 1..{MAX_WORKERS}")
    return COMMANDS[args.command](args)


if __name__ == "__main__":
    raise SystemExit(main())
