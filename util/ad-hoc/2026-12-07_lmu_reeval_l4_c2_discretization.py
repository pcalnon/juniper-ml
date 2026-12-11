#!/usr/bin/env python3
"""
Line L4, comparison C2: the model's Abar and Bbar at fixed steps against K1's discretization (keras-lmu 0.9.0, float64)
and K4's (scipy), at N3's 661 (d, dt, theta) points, graded by N3's quantity and gates.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-07
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L4: comparison C2 of plan Part 9)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: reports/2026-12-03_lmu-skill-reevaluation/l4/comparisons/decision_rules.md ("C2");
         reports/2026-12-03_lmu-skill-reevaluation/l0/n3_step_matrices.json (the points; K4's accuracy against the
         extended-precision reference); util/ad-hoc/2026-12-07_lmu_reeval_l4_compare_common.py;
         notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md

Legs: the model (``VariableStepLMUMemory(d, theta).step_matrices(dt)``, the eigen route, pinned); K1 (``cell.A`` and
``cell.B`` of a built ``LMUCell(memory_d=1, order=d, theta=theta/dt, hidden_cell=None, kernel_initializer=None,
dtype="float64")``, K1 discretizing at a unit step; a second read path from the cell's response to a unit impulse);
K4a (``scipy.signal.cont2discrete``, ZOH) and K4b (``scipy.linalg.expm`` of the augmented system), equation (2)
written independently. Output: ``c2_discretization.json``.

Usage: ``/opt/miniforge3/envs/JuniperCascor1/bin/python -I -B`` with PYTHONDONTWRITEBYTECODE=1, no arguments.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

_COMMON_PATH = Path(__file__).resolve().parent / "2026-12-07_lmu_reeval_l4_compare_common.py"
_SPEC = importlib.util.spec_from_file_location("lmu_reeval_l4_compare_common", _COMMON_PATH)
if _SPEC is None or _SPEC.loader is None:
    raise SystemExit(f"cannot load {_COMMON_PATH}")
common = importlib.util.module_from_spec(_SPEC)
sys.modules[_SPEC.name] = common
_SPEC.loader.exec_module(common)

OUT_JSON = common.OUT / "c2_discretization.json"
XFER = common.XFER / "c2"

# Run under K1's own interpreter (tmp/reeval/venvs/l4-k1): argv = input npz, output npz.
K1_SNIPPET = """
import importlib.metadata as md, json, sys
import numpy as np
import tensorflow as tf
tf.config.threading.set_intra_op_parallelism_threads(1)
tf.config.threading.set_inter_op_parallelism_threads(1)
import keras
import keras_lmu
src, dst = sys.argv[1], sys.argv[2]
with np.load(src, allow_pickle=False) as z:
    orders = z["d"].astype(int)
    thetas = z["theta_steps"].astype(np.float64)
arrays = {}
impulse = np.zeros((1, 2, 1), dtype=np.float64)
impulse[0, 0, 0] = 1.0
for i, (order, theta) in enumerate(zip(orders.tolist(), thetas.tolist())):
    cell = keras_lmu.LMUCell(memory_d=1, order=order, theta=theta, hidden_cell=None, kernel_initializer=None, dtype="float64")
    rnn = keras.layers.RNN(cell, return_sequences=True, dtype="float64")
    y = rnn(tf.constant(impulse)).numpy()
    arrays[f"A_{i}"] = cell.A.numpy().T
    arrays[f"B_{i}"] = cell.B.numpy().T
    arrays[f"y0_{i}"] = y[0, 0, :]
    arrays[f"y1_{i}"] = y[0, 1, :]
    arrays[f"theta_{i}"] = np.float64(cell.theta)
with open(dst, "wb") as fh:
    np.savez(fh, **arrays)
out = {"n": int(len(orders)), "versions": {n: md.version(n) for n in ("keras-lmu", "tensorflow", "keras", "numpy", "scipy")},
       "keras_backend": keras.backend.backend(), "floatx": keras.backend.floatx(), "cell_dtype": "float64",
       "devices": [d.device_type for d in tf.config.list_physical_devices()], "discretizer": cell.discretizer,
       "intra_op_threads": tf.config.threading.get_intra_op_parallelism_threads(),
       "inter_op_threads": tf.config.threading.get_inter_op_parallelism_threads()}
print(json.dumps(out))
"""


def load_points() -> list[dict[str, Any]]:
    digest = common.sha256_file(common.N3_FILE)
    if digest != common.N3_FILE_SHA256:
        raise common.CompareError(f"{common.rel(common.N3_FILE)} has sha256 {digest}, not {common.N3_FILE_SHA256}")
    points = common.read_json(common.N3_FILE)["result"]["points"]
    return [{"kind": p["kind"], "d": int(p["d"]), "dt": float(p["dt"]), "theta": float(p["theta"]), "n3_k4_vs_mpmath": float(p["scipy_graded_error"]), "n3_k4_grade": p["scipy_grade"]} for p in points]


def flag_limited(model_err: float, ref_uncertainty: float) -> bool:
    """reference_limited: the references' own disagreement exceeds one tenth of the gate just above the model's value
    (for a DEFECT, of the ADEQUATE gate it exceeds)."""
    gate = common.gate_above(model_err)
    return ref_uncertainty > 0.1 * (gate if gate is not None else common.GATE_ADEQUATE)


def agreeing_digits(a: float, b: float) -> int:
    """How many leading significant digits two positive numbers share (0 when they differ in the first)."""
    if a == b:
        return 17
    if a <= 0.0 or b <= 0.0:
        return 0
    n = 0
    for k in range(1, 17):
        if f"{a:.{k}e}" == f"{b:.{k}e}":
            n = k + 1
        else:
            break
    return n


def main() -> int:
    started = common.cpu_seconds()
    record = common.activate_pinned()
    import numpy as np
    import scipy
    import scipy.linalg
    import scipy.signal
    from juniper_recurrence_model.units.lmu_varstep import VariableStepLMUMemory, lmu_matrices

    points = load_points()
    orders = sorted({p["d"] for p in points})
    for d in orders:  # N1 again, a precondition only
        a_model, b_model = lmu_matrices(d)
        a_eq2, b_eq2 = common.eq2_matrices(d)
        if not (np.array_equal(a_model, a_eq2) and np.array_equal(b_model, b_eq2)):
            raise common.CompareError(f"lmu_matrices({d}) differs from equation (2) written independently")

    # K1 in its own environment
    XFER.mkdir(parents=True, exist_ok=True)
    k1_in = XFER / "k1_points.npz"
    k1_out = XFER / "k1_matrices.npz"
    in_sha = common.save_npz(k1_in, d=np.array([p["d"] for p in points]), theta_steps=np.array([p["theta"] / p["dt"] for p in points]))
    k1_meta = common.run_reference("l4-k1", K1_SNIPPET, [str(k1_in), str(k1_out)], timeout=3600)
    k1 = common.load_npz(k1_out)
    k1_ref = common.reference_record("l4-k1", ["keras-lmu", "tensorflow", "keras", "numpy", "scipy"])

    memories: dict[tuple[int, float], Any] = {}
    results = []
    second_path_worst = 0.0
    for i, p in enumerate(points):
        d, dt, theta = p["d"], p["dt"], p["theta"]
        key = (d, theta)
        if key not in memories:
            memories[key] = VariableStepLMUMemory(d, theta)
        ab_m, bb_m = memories[key].step_matrices(dt)
        a_eq2, b_eq2 = common.eq2_matrices(d)
        c_out = np.ones((1, d))
        d_out = np.zeros((1, 1))
        ab_4a, bb_4a, _, _, _ = scipy.signal.cont2discrete((a_eq2 / theta, b_eq2 / theta, c_out, d_out), dt, method="zoh")
        r = dt / theta
        aug = np.zeros((d + 1, d + 1))
        aug[:d, :d] = a_eq2 * r
        aug[:d, d:] = b_eq2 * r
        expo = scipy.linalg.expm(aug)
        ab_4b, bb_4b = expo[:d, :d], expo[:d, d:]
        ab_1, bb_1 = k1[f"A_{i}"], k1[f"B_{i}"].reshape(d, 1)
        y0, y1 = k1[f"y0_{i}"], k1[f"y1_{i}"]
        second = max(common.rel_fro(y0, bb_1[:, 0]), common.rel_fro(y1, (ab_1 @ bb_1)[:, 0]))
        second_path_worst = max(second_path_worst, second)
        m1 = common.n3_quantity(ab_m, bb_m, ab_1, bb_1)
        m4 = common.n3_quantity(ab_m, bb_m, ab_4a, bb_4a)
        r14 = common.n3_quantity(ab_1, bb_1, ab_4a, bb_4a)
        r44 = common.n3_quantity(ab_4b, bb_4b, ab_4a, bb_4a)
        results.append({
            **p, "r": r, "k1_theta_steps": float(k1[f"theta_{i}"]),
            "model_vs_K1": m1, "model_vs_K4": m4, "K1_vs_K4": r14, "K4b_vs_K4a": r44,
            "k1_second_read_path": second, "k1_second_read_path_y0_exact": bool(np.array_equal(y0, bb_1[:, 0])),
            "reference_limited_K1": flag_limited(m1["graded"], max(r14["graded"], p["n3_k4_vs_mpmath"])),
            "reference_limited_K4": flag_limited(m4["graded"], max(r14["graded"], p["n3_k4_vs_mpmath"])),
        })

    study = [x for x in results if x["kind"] == "study"]
    grid = [x for x in results if x["kind"] == "grid"]
    study_defects = [{"d": x["d"], "dt": x["dt"], "theta": x["theta"], "vs_K1": x["model_vs_K1"]["graded"], "vs_K4": x["model_vs_K4"]["graded"]} for x in study if x["model_vs_K1"]["grade"] == "DEFECT" or x["model_vs_K4"]["grade"] == "DEFECT"]
    per_study_d = {}
    for d in sorted({x["d"] for x in study}):
        rows = [x for x in study if x["d"] == d]
        w1 = max(x["model_vs_K1"]["graded"] for x in rows)
        w4 = max(x["model_vs_K4"]["graded"] for x in rows)
        per_study_d[str(d)] = {"n_points": len(rows), "worst_vs_K1": w1, "grade_vs_K1": common.grade(w1), "worst_vs_K4": w4, "grade_vs_K4": common.grade(w4), "agreeing_digits_K1_K4": agreeing_digits(w1, w4), "worst_K1_vs_K4": max(x["K1_vs_K4"]["graded"] for x in rows), "reference_limited_points": sum(1 for x in rows if x["reference_limited_K1"] or x["reference_limited_K4"])}
    per_grid_d = {}
    for d in sorted({x["d"] for x in grid}):
        rows = [x for x in grid if x["d"] == d]
        per_grid_d[str(d)] = {
            "worst_vs_K1": max(x["model_vs_K1"]["graded"] for x in rows), "worst_vs_K4": max(x["model_vs_K4"]["graded"] for x in rows),
            "grade_vs_K1": common.grade(max(x["model_vs_K1"]["graded"] for x in rows)), "grade_vs_K4": common.grade(max(x["model_vs_K4"]["graded"] for x in rows)),
            "worst_K1_vs_K4": max(x["K1_vs_K4"]["graded"] for x in rows),
            "by_r": {f"{x['r']:.6g}": {"vs_K1": x["model_vs_K1"]["graded"], "vs_K4": x["model_vs_K4"]["graded"], "K1_vs_K4": x["K1_vs_K4"]["graded"], "K4_vs_mpmath_N3": x["n3_k4_vs_mpmath"]} for x in rows},
        }
    first_defect_grid = next((d for d in sorted(int(k) for k in per_grid_d) if per_grid_d[str(d)]["grade_vs_K1"] == "DEFECT" or per_grid_d[str(d)]["grade_vs_K4"] == "DEFECT"), None)
    passed = not study_defects
    out = {
        "comparison": "C2",
        "what": "Abar, Bbar at fixed steps: the model (eigen route) against K1's discretization (float64) and K4's, at N3's 661 points (plan Part 9, C2)",
        "provenance": common.provenance(__file__, record, [k1_ref]),
        "inputs": {"n3_points_file": {"path": common.rel(common.N3_FILE), "sha256": common.N3_FILE_SHA256}, "n_points": len(points), "n_study": len(study), "n_grid": len(grid), "k1_points_npz_sha256": in_sha, "k1_matrices_npz_sha256": common.sha256_file(k1_out)},
        "references": {
            "K1": {"configuration": "LMUCell(memory_d=1, order=d, theta=theta/dt, hidden_cell=None, kernel_initializer=None, dtype='float64') in keras.layers.RNN(return_sequences=True, dtype='float64'); discretizer 'zoh' (the default): tf.linalg.expm of the augmented system at a unit step (keras_lmu/layers.py, _gen_AB and _cont2discrete_zoh)", "run_meta": k1_meta, "second_read_path_worst_rel": second_path_worst, "second_read_path_rule": "<= 1e-15 relative (decision_rules.md, C2)", "second_read_path_ok": second_path_worst <= 1e-15},
            "K4a": {"configuration": "scipy.signal.cont2discrete((A/theta, B/theta, ones, 0), dt, method='zoh'), equation (2) written independently", "scipy": scipy.__version__},
            "K4b": {"configuration": "scipy.linalg.expm([[A r, B r], [0, 0]]), r = dt/theta", "scipy": scipy.__version__},
            "K4_vs_extended_precision": "cited per point from N3's file (scipy_graded_error: scipy's expm route against mpmath)",
        },
        "gates": {"FAITHFUL": common.GATE_FAITHFUL, "ADEQUATE": common.GATE_ADEQUATE, "quantity": "N3's: Frobenius, max(rel(Abar), rel(Bbar)); the action where Abar underflows"},
        "per_study_d": per_study_d,
        "per_grid_d": per_grid_d,
        "first_grid_d_defect": first_defect_grid,
        "study_points_defect": study_defects,
        "n_study_points_defect": len(study_defects),
        "worst_reference_disagreement": {"K1_vs_K4_study": max(x["K1_vs_K4"]["graded"] for x in study), "K1_vs_K4_grid": max(x["K1_vs_K4"]["graded"] for x in grid), "K4b_vs_K4a_all": max(x["K4b_vs_K4a"]["graded"] for x in results)},
        "pass_rule": "every one of the 276 study points graded FAITHFUL or ADEQUATE against K1 and against K4a (decision_rules.md, C2)",
        "outcome": "PASS" if passed else "FAIL",
        "pr_6_4": ("C2 disagrees beyond N3's gates at operating points the study ran: " + ", ".join(f"d {d}" for d in sorted({x['d'] for x in study_defects}))) if study_defects else "C2 agrees within N3's gates at every operating point the study ran",
        "points": results,
    }
    out["cpu_seconds"] = {k: v - started[k] for k, v in common.cpu_seconds().items()}
    digest = common.write_json(OUT_JSON, out)
    common.log_step(f"C2: {out['outcome']} ({len(study_defects)} of {len(study)} study points DEFECT; first grid d DEFECT {first_defect_grid}); {common.rel(OUT_JSON)} sha256 {digest[:12]}; cpu {out['cpu_seconds']['total']:.1f} s")
    summary = {"outcome": out["outcome"], "per_study_d": {d: {k: v for k, v in s.items() if k in ("worst_vs_K1", "worst_vs_K4", "grade_vs_K1", "agreeing_digits_K1_K4", "worst_K1_vs_K4")} for d, s in per_study_d.items()}, "first_grid_d_defect": first_defect_grid, "second_path_worst": second_path_worst, "worst_reference_disagreement": out["worst_reference_disagreement"], "cpu": out["cpu_seconds"]}
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
