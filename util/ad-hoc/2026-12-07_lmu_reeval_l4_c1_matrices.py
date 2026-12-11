#!/usr/bin/env python3
"""
Line L4, comparison C1: the model's A and B, d 1 to 64, against K2's 'legt' through the exact transform of the plan's
K2 row, against K3's PadeDelay through its transfer function (exact rational arithmetic), and against K5 when it is
available; with the transcription checks (K1's _gen_AB, K2's 'lmu', K3's LegendreDelay) reported as such.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-07
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L4: comparison C1 of plan Part 9)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: reports/2026-12-03_lmu-skill-reevaluation/l4/comparisons/decision_rules.md ("C1");
         util/ad-hoc/2026-12-07_lmu_reeval_l4_compare_common.py;
         notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md

Legs: K2 (``transition('legt', d)`` of the fetched hippo.py, in its own environment) against A_t = 1/2 S A S^-1,
B_t = 1/2 S B, S = diag((-1)^i / sqrt(2i + 1)), in float64 (path 1) and in mpmath at 40 digits (path 2); K3
(``PadeDelay(1, d)``, d 2 to 64) against the model's (A, B) with C = 1^T through their transfer functions, computed in
exact rational arithmetic (path 1) and evaluated at five points in mpmath at 60 digits (path 2), the exact machinery
checked against the closed-form [d-1/d] Pade approximant of exp(-s); K5 when its SHA256SUMS checks (an addendum to
decision_rules.md maps its entry points first). Output: ``c1_matrices.json``.

Usage: ``/opt/miniforge3/envs/JuniperCascor1/bin/python -I -B`` with PYTHONDONTWRITEBYTECODE=1, no arguments.
"""

from __future__ import annotations

import importlib.util
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

_COMMON_PATH = Path(__file__).resolve().parent / "2026-12-07_lmu_reeval_l4_compare_common.py"
_SPEC = importlib.util.spec_from_file_location("lmu_reeval_l4_compare_common", _COMMON_PATH)
if _SPEC is None or _SPEC.loader is None:
    raise SystemExit(f"cannot load {_COMMON_PATH}")
common = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = common
_SPEC.loader.exec_module(common)

REPO = common.REPO
OUT_JSON = common.OUT / "c1_matrices.json"
XFER = common.XFER / "c1"
D_MAX = 64
GATE_MATRIX = 1e-15
GATE_TF = 1e-12
HIPPO = REPO / "tmp" / "reeval" / "l4" / "sources" / "state-spaces_s4" / "e757cef57d89e448c413de7325ed5601aceaac13" / "src" / "models" / "hippo" / "hippo.py"
HIPPO_SHA256 = "d947076e3bc29d4c72c159c235eeacb76eb7daad03cd6571b632d9ab502500ed"
S_POINTS = ("0.25", "1", "4", "1j", "4j")

K2_SNIPPET = """
import hashlib, importlib.metadata as md, importlib.util, json, sys
import numpy as np
import torch
torch.set_num_threads(1)
path, dst, dmax = sys.argv[1], sys.argv[2], int(sys.argv[3])
spec = importlib.util.spec_from_file_location("s4_hippo_e757cef5", path)
hippo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hippo)
arrays = {}
for n in range(1, dmax + 1):
    for measure in ("legt", "lmu"):
        a, b = hippo.transition(measure, n)
        arrays[f"{measure}_A_{n}"] = np.asarray(a, dtype=np.float64)
        arrays[f"{measure}_B_{n}"] = np.asarray(b, dtype=np.float64)
with open(dst, "wb") as fh:
    np.savez(fh, **arrays)
print(json.dumps({"versions": {n: md.version(n) for n in ("torch", "einops", "numpy", "scipy")}, "dtype": str(arrays["legt_A_8"].dtype)}))
"""

K1_SNIPPET = """
import importlib.metadata as md, json, sys
import numpy as np
import tensorflow as tf
tf.config.threading.set_intra_op_parallelism_threads(1)
tf.config.threading.set_inter_op_parallelism_threads(1)
import keras
import keras_lmu
dst, dmax = sys.argv[1], int(sys.argv[2])
arrays = {}
for n in range(1, dmax + 1):
    cell = keras_lmu.LMUCell(memory_d=1, order=n, theta=1.0, hidden_cell=None, kernel_initializer=None, dtype="float64")
    keras.layers.RNN(cell, return_sequences=True, dtype="float64")(tf.zeros((1, 1, 1), dtype=tf.float64))
    arrays[f"A_{n}"] = cell._base_A.numpy().T
    arrays[f"B_{n}"] = cell._base_B.numpy().T
with open(dst, "wb") as fh:
    np.savez(fh, **arrays)
print(json.dumps({"versions": {n: md.version(n) for n in ("keras-lmu", "tensorflow", "keras", "numpy")}}))
"""

K3_SNIPPET = """
import importlib.metadata as md, json, sys, traceback
import numpy as np
from nengolib.synapses import LegendreDelay, PadeDelay
dst, dmax = sys.argv[1], int(sys.argv[2])
arrays = {}
refused = {}
for n in range(1, dmax + 1):
    try:
        a, b, c, d = PadeDelay(1.0, order=n).ss
        arrays[f"pade_A_{n}"], arrays[f"pade_B_{n}"], arrays[f"pade_C_{n}"], arrays[f"pade_D_{n}"] = (np.asarray(v, dtype=np.float64) for v in (a, b, c, d))
    except Exception as exc:
        refused[str(n)] = type(exc).__name__ + ": " + str(exc)
    a, b, c, d = LegendreDelay(1.0, order=n).ss
    arrays[f"leg_A_{n}"], arrays[f"leg_B_{n}"], arrays[f"leg_C_{n}"] = (np.asarray(v, dtype=np.float64) for v in (a, b, c))
with open(dst, "wb") as fh:
    np.savez(fh, **arrays)
print(json.dumps({"versions": {n: md.version(n) for n in ("nengolib", "nengo", "numpy", "scipy")}, "pade_refused": refused}))
"""


# --------------------------------------------------------------------------------------------------------------------
# exact rational transfer functions
# --------------------------------------------------------------------------------------------------------------------


def to_fractions(matrix: Any) -> list[list[Fraction]]:
    return [[Fraction(float(v)) for v in row] for row in matrix]


def hessenberg(m: list[list[Fraction]]) -> list[list[Fraction]]:
    """Reduce to upper Hessenberg form by exact similarity (Gaussian elimination with row and column swaps)."""
    n = len(m)
    h = [row[:] for row in m]
    for k in range(n - 2):
        pivot = next((p for p in range(k + 1, n) if h[p][k] != 0), None)
        if pivot is None:
            continue
        if pivot != k + 1:
            h[k + 1], h[pivot] = h[pivot], h[k + 1]
            for row in h:
                row[k + 1], row[pivot] = row[pivot], row[k + 1]
        for i in range(k + 2, n):
            if h[i][k] == 0:
                continue
            factor = h[i][k] / h[k + 1][k]
            ri, rk = h[i], h[k + 1]
            for j in range(k, n):
                ri[j] -= factor * rk[j]
            for row in h:
                row[k + 1] += factor * row[i]
    return h


def charpoly(m: list[list[Fraction]]) -> list[Fraction]:
    """Coefficients (index = power of s) of det(sI - m), monic, through the Hessenberg recurrence."""
    h = hessenberg(m)
    n = len(h)
    polys: list[list[Fraction]] = [[Fraction(1)]]
    for size in range(1, n + 1):
        r = size - 1
        prev = polys[size - 1]
        new = [Fraction(0)] * (size + 1)
        for k, coef in enumerate(prev):
            new[k + 1] += coef
            new[k] -= h[r][r] * coef
        product = Fraction(1)
        for i in range(1, size):
            product *= h[r - i + 1][r - i]
            if product == 0:
                break
            scale = h[r - i][r] * product
            if scale == 0:
                continue
            for k, coef in enumerate(polys[size - 1 - i]):
                new[k] -= scale * coef
        polys.append(new)
    return polys[n]


def transfer_function(a: list[list[Fraction]], b: list[Fraction], c: list[Fraction]) -> tuple[list[Fraction], list[Fraction]]:
    """C (sI - A)^-1 B = (det(sI - A + B C) - det(sI - A)) / det(sI - A) (the matrix determinant lemma); returns the
    numerator (degree <= n - 1) and the monic denominator, index = power of s."""
    n = len(a)
    shifted = [[a[i][j] - b[i] * c[j] for j in range(n)] for i in range(n)]
    den = charpoly(a)
    num_full = charpoly(shifted)
    num = [num_full[k] - den[k] for k in range(n)]
    if num_full[n] != den[n]:
        raise common.CompareError("leading coefficients differ")
    return num, den


def pade_exp_minus_s(d: int) -> tuple[list[Fraction], list[Fraction]]:
    """The [d-1/d] Pade approximant of exp(-s) in closed form, scaled to a monic denominator."""
    p, q = d - 1, d
    num = [Fraction(math.factorial(p + q - k) * math.factorial(p), math.factorial(p + q) * math.factorial(k) * math.factorial(p - k)) * (-1) ** k for k in range(p + 1)]
    den = [Fraction(math.factorial(p + q - k) * math.factorial(q), math.factorial(p + q) * math.factorial(k) * math.factorial(q - k)) for k in range(q + 1)]
    lead = den[-1]
    return [v / lead for v in num], [v / lead for v in den]


def coefficient_errors(test: tuple[list[Fraction], list[Fraction]], ref: tuple[list[Fraction], list[Fraction]]) -> dict[str, Any]:
    worst = Fraction(0)
    where = None
    for label, xs, ys in (("num", test[0], ref[0]), ("den", test[1][:-1], ref[1][:-1])):
        for k, (x, y) in enumerate(zip(xs, ys)):
            if y == 0:
                err = Fraction(0) if x == 0 else Fraction(10**9)
            else:
                err = abs(x - y) / abs(y)
            if err > worst:
                worst, where = err, f"{label}[{k}]"
    return {"max_rel": float(worst), "at": where, "exact": worst == 0}


def h_values(a: Any, b: Any, c: Any, dterm: float, points: tuple[str, ...]) -> list[Any]:
    import mpmath

    n = a.shape[0]
    am = mpmath.matrix([[mpmath.mpf(float(v)) for v in row] for row in a])
    bm = mpmath.matrix([mpmath.mpf(float(v)) for v in b.reshape(-1)])
    cm = [mpmath.mpf(float(v)) for v in c.reshape(-1)]
    out = []
    for s_text in points:
        s = mpmath.mpc(complex(s_text))
        x = mpmath.lu_solve(s * mpmath.eye(n) - am, bm)
        out.append(mpmath.fsum(cm[i] * x[i] for i in range(n)) + dterm)
    return out


# --------------------------------------------------------------------------------------------------------------------
# K2's transform
# --------------------------------------------------------------------------------------------------------------------


def legt_path1(a: Any, b: Any) -> tuple[Any, Any]:
    import numpy as np

    d = a.shape[0]
    s = np.array([(-1.0) ** i / math.sqrt(2 * i + 1) for i in range(d)])
    return 0.5 * (s[:, None] * a / s[None, :]), 0.5 * s[:, None] * b


def legt_path2_error(a: Any, b: Any, a_legt: Any, b_legt: Any) -> float:
    """max(rel(A), rel(B)) of K2's float64 matrices against the exact transform of the integer A, B (mpmath 40 digits)."""
    import mpmath

    mpmath.mp.dps = 40
    d = a.shape[0]
    s = [(-1) ** i / mpmath.sqrt(2 * i + 1) for i in range(d)]
    num_a = mpmath.mpf(0)
    den_a = mpmath.mpf(0)
    for i in range(d):
        for j in range(d):
            exact = mpmath.mpf(1) / 2 * s[i] * int(a[i, j]) / s[j]
            num_a += (mpmath.mpf(float(a_legt[i, j])) - exact) ** 2
            den_a += exact**2
    num_b = mpmath.mpf(0)
    den_b = mpmath.mpf(0)
    for i in range(d):
        exact = mpmath.mpf(1) / 2 * s[i] * int(b[i, 0])
        num_b += (mpmath.mpf(float(b_legt[i, 0])) - exact) ** 2
        den_b += exact**2
    return float(max(mpmath.sqrt(num_a / den_a), mpmath.sqrt(num_b / den_b)))


def main() -> int:
    started = common.cpu_seconds()
    record = common.activate_pinned()
    import mpmath
    import numpy as np
    from juniper_recurrence_model.units.lmu_varstep import lmu_matrices

    if common.sha256_file(HIPPO) != HIPPO_SHA256:
        raise common.CompareError(f"{common.rel(HIPPO)} differs from the environment record's sha256")
    XFER.mkdir(parents=True, exist_ok=True)
    k2_npz, k1_npz, k3_npz = XFER / "k2_transition.npz", XFER / "k1_gen_ab.npz", XFER / "k3_delays.npz"
    k2_meta = common.run_reference("l4-k2", K2_SNIPPET, [str(HIPPO), str(k2_npz), str(D_MAX)])
    k1_meta = common.run_reference("l4-k1", K1_SNIPPET, [str(k1_npz), str(D_MAX)])
    k3_meta = common.run_reference("l4-k3", K3_SNIPPET, [str(k3_npz), str(D_MAX)])
    k2, k1, k3 = common.load_npz(k2_npz), common.load_npz(k1_npz), common.load_npz(k3_npz)
    refs = [common.reference_record("l4-k2", ["torch", "einops", "numpy", "scipy"]), common.reference_record("l4-k1", ["keras-lmu", "tensorflow", "keras", "numpy"]), common.reference_record("l4-k3", ["nengolib", "nengo", "numpy", "scipy"])]
    common.log_step(f"C1: references ran (K2, K1, K3); PadeDelay refused orders {sorted(k3_meta['pade_refused'])}")

    rows = []
    for d in range(1, D_MAX + 1):
        a, b = lmu_matrices(d)
        a_eq2, b_eq2 = common.eq2_matrices(d)
        if not (np.array_equal(a, a_eq2) and np.array_equal(b, b_eq2)):
            raise common.CompareError(f"lmu_matrices({d}) differs from equation (2) written independently")
        row: dict[str, Any] = {"d": d}
        a_t, b_t = legt_path1(a, b)
        p1 = max(common.rel_fro(a_t, k2[f"legt_A_{d}"]), common.rel_fro(b_t, k2[f"legt_B_{d}"]))
        p2 = legt_path2_error(a, b, k2[f"legt_A_{d}"], k2[f"legt_B_{d}"])
        elementwise = float(np.max(np.abs(a_t - k2[f"legt_A_{d}"]) / np.abs(k2[f"legt_A_{d}"])))
        row["K2_legt"] = {"path1_float64": p1, "path2_mpmath": p2, "max_elementwise_rel_path1": elementwise, "pass": p1 <= GATE_MATRIX}
        row["transcription"] = {
            "K1_gen_AB": bool(np.array_equal(k1[f"A_{d}"], a) and np.array_equal(k1[f"B_{d}"], b)),
            "K2_lmu": bool(np.array_equal(k2[f"lmu_A_{d}"], a) and np.array_equal(k2[f"lmu_B_{d}"], b)),
            "K3_LegendreDelay": bool(np.array_equal(k3[f"leg_A_{d}"], a) and np.array_equal(k3[f"leg_B_{d}"], b) and np.array_equal(k3[f"leg_C_{d}"], np.ones((1, d)))),
        }
        if f"pade_A_{d}" in k3:
            pa, pb, pc, pd = k3[f"pade_A_{d}"], k3[f"pade_B_{d}"], k3[f"pade_C_{d}"], k3[f"pade_D_{d}"]
            if np.any(pd != 0):
                raise common.CompareError(f"PadeDelay({d}) has a passthrough")
            tf_model = transfer_function(to_fractions(a), [Fraction(int(v)) for v in b[:, 0]], [Fraction(1)] * d)
            tf_k3 = transfer_function(to_fractions(pa), [Fraction(float(v)) for v in pb[:, 0]], [Fraction(float(v)) for v in pc[0, :]])
            pade = pade_exp_minus_s(d)
            machinery = tf_model[0] == pade[0] and tf_model[1] == pade[1]
            err = coefficient_errors(tf_k3, tf_model)
            mpmath.mp.dps = 60
            h_m = h_values(a, b, np.ones((1, d)), 0.0, S_POINTS)
            h_k = h_values(pa, pb, pc, float(pd.reshape(-1)[0]), S_POINTS)
            p2_tf = max(float(abs(x - y) / abs(y)) for x, y in zip(h_k, h_m))
            row["K3_PadeDelay"] = {"coefficient_max_rel": err["max_rel"], "at": err["at"], "exact": err["exact"], "pass_1e-12": err["max_rel"] <= GATE_TF, "within_1e-15": err["max_rel"] <= GATE_MATRIX, "machinery_model_equals_closed_form_pade": machinery, "path2_H_max_rel": p2_tf}
            if not machinery:
                raise common.CompareError(f"d {d}: the model's exact transfer function differs from the closed-form Pade approximant (the exact machinery is void)")
        else:
            row["K3_PadeDelay"] = {"refused": k3_meta["pade_refused"].get(str(d))}
        rows.append(row)
        if d % 16 == 0:
            common.log_step(f"C1: d 1..{d} done (cpu {common.cpu_seconds()['self']:.0f} s)")

    k2_worst = max(r["K2_legt"]["path1_float64"] for r in rows)
    k2_worst2 = max(r["K2_legt"]["path2_mpmath"] for r in rows)
    k3_rows = [r for r in rows if "coefficient_max_rel" in r["K3_PadeDelay"]]
    k3_worst = max(r["K3_PadeDelay"]["coefficient_max_rel"] for r in k3_rows)
    k3_worst2 = max(r["K3_PadeDelay"]["path2_H_max_rel"] for r in k3_rows)
    transcription_ok = all(all(r["transcription"].values()) for r in rows)
    k2_pass = all(r["K2_legt"]["pass"] for r in rows)
    k3_pass = all(r["K3_PadeDelay"]["pass_1e-12"] for r in k3_rows)
    k5 = common.k5_status()
    study_d = (1, 2, 3, 4, 6, 8, 12, 16, 24, 32)
    disagree = [r["d"] for r in rows if r["d"] in study_d and (not r["K2_legt"]["pass"] or (r in k3_rows and not r["K3_PadeDelay"]["pass_1e-12"]))]
    out = {
        "comparison": "C1",
        "what": "the model's A and B, d 1 to 64, against K2's 'legt' through the exact transform, K3's PadeDelay through its transfer function, and K5 (pending); transcription checks reported as such (plan Part 9, C1)",
        "provenance": common.provenance(__file__, record, refs),
        "references": {"K2": {"source": {"path": common.rel(HIPPO), "sha256": HIPPO_SHA256}, "call": "transition('legt', d) and transition('lmu', d)", "run_meta": k2_meta}, "K1": {"call": "LMUCell(memory_d=1, order=d, theta=1.0, hidden_cell=None, kernel_initializer=None, dtype='float64'), built by one RNN call; _base_A, _base_B transposed", "run_meta": k1_meta}, "K3": {"call": "PadeDelay(1.0, order=d).ss (default p = d - 1) and LegendreDelay(1.0, order=d).ss", "run_meta": k3_meta}},
        "rules": {"K2": f"path 1 (float64 transform) <= {GATE_MATRIX} at every d 1..{D_MAX}; path 2 (mpmath 40 digits) reported", "K3": f"per-coefficient relative error <= {GATE_TF} (PR-6.3's N2 float gate; the plan's 1e-15 matrix gate reported beside), d 2..{D_MAX}; path 2: H(s) at {list(S_POINTS)} in mpmath 60 digits", "transcription": "exact equality (N1 again, not independent agreement)", "K5": "pending until its SHA256SUMS checks"},
        "summary": {
            "K2_legt": {"worst_path1": k2_worst, "worst_path2": k2_worst2, "pass": k2_pass, "worst_d_path1": max(rows, key=lambda r: r["K2_legt"]["path1_float64"])["d"]},
            "K3_PadeDelay": {"d_range": [k3_rows[0]["d"], k3_rows[-1]["d"]], "worst_coefficient_rel": k3_worst, "worst_at_d": max(k3_rows, key=lambda r: r["K3_PadeDelay"]["coefficient_max_rel"])["d"], "worst_path2_H": k3_worst2, "pass": k3_pass, "within_1e-15_all": all(r["K3_PadeDelay"]["within_1e-15"] for r in k3_rows), "refused": k3_meta["pade_refused"]},
            "transcription_all_exact": transcription_ok,
            "K5": {"status": k5, "legs_run": False},
        },
        "outcome": "PASS" if (k2_pass and k3_pass) else "FAIL",
        "outcome_scope": "K2 and K3 legs; the K5 leg is pending" if not k5["usable"] else "K2 and K3 legs; the K5 leg runs in an addendum",
        "pr_6_4": "C1 agrees within its gates at every d 1..64, the study's d included (K2 and K3 legs; K5 pending)" if not disagree else f"C1 disagrees beyond its gates at the study's d {disagree}",
        "rows": rows,
    }
    out["cpu_seconds"] = {k: v - started[k] for k, v in common.cpu_seconds().items()}
    digest = common.write_json(OUT_JSON, out)
    common.log_step(f"C1: {out['outcome']} (K2 worst {k2_worst:.2e} / mpmath {k2_worst2:.2e}; K3 worst coefficient {k3_worst:.2e}, H(s) {k3_worst2:.2e}; transcription exact {transcription_ok}; K5 usable {k5['usable']}); {common.rel(OUT_JSON)} sha256 {digest[:12]}; cpu {out['cpu_seconds']['total']:.0f} s")
    print(json.dumps({k: out[k] for k in ("summary", "outcome", "pr_6_4", "cpu_seconds")}, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
