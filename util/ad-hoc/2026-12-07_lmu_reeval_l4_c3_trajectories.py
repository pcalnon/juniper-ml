#!/usr/bin/env python3
"""
Line L4, comparison C3: memory trajectories on identical inputs (band-limited noise, steps, impulses, one real equities
window per feature) -- at constant gaps against K1 (keras-lmu 0.9.0, float64, memory_d = F, no input kernel, no hidden
cell), at the real gaps against K4 (and K5 when available), each reference under both drive conventions; with the
difference between the conventions reported as the DC group delay and as the change in the readout state.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-07
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L4: comparison C3 of plan Part 9)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: reports/2026-12-03_lmu-skill-reevaluation/l4/comparisons/decision_rules.md ("C3" and its addendum);
         reports/2026-12-03_lmu-skill-reevaluation/ld/rulings_and_corrections.json (gate G2: the window's dataset);
         util/ad-hoc/2026-12-07_lmu_reeval_l4_compare_common.py;
         notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md

Conventions: "prev", the model's (u[k-1] over (t[k-1], t[k]] with gap dt[k]); "curr", equation (4) as the study
harness's ``alignment: current`` implements it (u[k] over that interval; u[0] drops out; the model runs it through the
pinned harness's ``aligned_input``); at constant gaps also "eq4", equation (4) proper (u_0 included), K1's natural
feed. Legs: the model (``rollout_batch``); K1 at G0 (fed the input delayed one step for prev, with u_0 := 0 for curr,
as is for eq4); K4 (scipy expm per distinct gap, float64 recurrence) and K4mp (mpmath expm at 40 digits per distinct
gap, rounded to float64, the same recurrence: the second path at the real gaps until K5 is available). No value of the
equities window is written to reports/ or notes/: only its sha256, shape, ticker, dates and gaps.

Addendum 3 of decision_rules.md (2026-12-08, after the result review; post hoc): every entry carries a study-point flag
(N3's study points), and a window-set leg grades the model per memory column (PR-6.3's N4: the cross-window standard
deviation of the readout state's error over the reference's, per feature and order) and normwise, on every training
window of the equities dataset at its own gaps, against K4 and K4mp; PR-6.4 reads DEFECT grades at study points only.
These computations follow every earlier one and change none of them.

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

REPO = common.REPO
OUT_JSON = common.OUT / "c3_trajectories.json"
XFER = common.XFER / "c3"
L = 64
DS = (1, 2, 3, 4, 6, 8, 12, 16, 24, 32)
THETAS = (5.0, 21.0, 91.0)
GD_DS = (4, 8, 16)
GD_THETAS = (5.0, 21.0)
SEED = 20261207
DATASET = "sector5_2015-2022_lb64"
RULINGS = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "ld" / "rulings_and_corrections.json"
INPUT_SETS = ("noise", "steps", "impulses", "equities")
WINDOW_CHUNK = 500  # addendum 3: windows per rollout_batch call in the window-set leg
CONSTANT_FRACTION = 1e-8  # PR-6.3's numerically-constant column: reference cross-window std below this x the mean |input|

K1_SNIPPET = """
import importlib.metadata as md, json, sys
import numpy as np
import tensorflow as tf
tf.config.threading.set_intra_op_parallelism_threads(1)
tf.config.threading.set_inter_op_parallelism_threads(1)
import keras
import keras_lmu
src, cfg_path, dst = sys.argv[1:4]
with np.load(src, allow_pickle=False) as z:
    feeds = {k: z[k].astype(np.float64) for k in z.files}
with open(cfg_path) as fh:
    cfgs = json.load(fh)
arrays = {}
for cfg in cfgs:
    v = feeds[cfg["feed"]]
    channels = v.shape[-1]
    cell = keras_lmu.LMUCell(memory_d=channels, order=cfg["d"], theta=cfg["theta"], hidden_cell=None, kernel_initializer=None, dtype="float64")
    rnn = keras.layers.RNN(cell, return_sequences=True, dtype="float64")
    y = rnn(tf.constant(v[None])).numpy()[0]
    arrays[cfg["name"]] = y.reshape(v.shape[0], channels, cfg["d"])
with open(dst, "wb") as fh:
    np.savez(fh, **arrays)
print(json.dumps({"n": len(cfgs), "versions": {n: md.version(n) for n in ("keras-lmu", "tensorflow", "keras", "numpy")}}))
"""


# --------------------------------------------------------------------------------------------------------------------
# inputs
# --------------------------------------------------------------------------------------------------------------------


def synthetic_inputs() -> dict[str, Any]:
    import numpy as np

    rng = np.random.default_rng(SEED)
    white = rng.standard_normal((L, 3))
    spectrum = np.fft.rfft(white, axis=0)
    spectrum[np.fft.rfftfreq(L) >= 0.1, :] = 0.0
    noise = np.fft.irfft(spectrum, n=L, axis=0)
    noise /= np.sqrt(np.mean(noise**2, axis=0))
    steps = np.zeros((L, 2))
    steps[:, 0] = 1.0
    steps[16:, 1] = 1.0
    impulses = np.zeros((L, 4))
    for c, k in enumerate((0, 31, 62, 63)):
        impulses[k, c] = 1.0
    return {"noise": noise, "steps": steps, "impulses": impulses}


def equities_window(paths: dict[str, Any]) -> dict[str, Any]:
    import numpy as np

    registry = common.read_json(Path(paths["datasets_registry"]))
    entry = registry[DATASET]
    rulings = common.read_json(RULINGS)["rulings"][DATASET]
    usable = sorted({c["ruling"] for c in rulings["columns"].values()})
    if usable != ["USABLE"]:
        raise common.CompareError(f"{DATASET}: LD's rulings are {usable}, not all USABLE")
    with np.load(entry["path"], allow_pickle=False) as z:
        x0 = z["X_train"][0]
        dt0 = z["dt_train"][0].astype(np.float64)
        dts = z["dt_train"].astype(np.float64)
        dates = z["date_train"][0]
        ticker = str(z["ticker_vocab"][int(z["ticker_code_train"][0])])
        g2_index = next(i for i in range(dts.shape[0]) if {1.0, 2.0, 3.0, 4.0} <= set(dts[i, 1:].tolist()))
        g2 = dts[g2_index]
        g2_dates = z["date_train"][g2_index]
        g2_ticker = str(z["ticker_vocab"][int(z["ticker_code_train"][g2_index])])
    gaps0 = {str(int(g)): int(n) for g, n in zip(*np.unique(dt0[1:], return_counts=True))}
    gaps2 = {str(int(g)): int(n) for g, n in zip(*np.unique(g2[1:], return_counts=True))}
    meta = {
        "dataset": DATASET, "npz": common.rel(entry["path"]), "npz_sha256": common.sha256_file(entry["path"]), "registry_npz_sha256": entry["npz_sha256"],
        "ld_rulings": {"file": common.rel(RULINGS), "sha256": common.sha256_file(RULINGS), "columns": "all 15 USABLE", "dataset_ruling": rulings["dataset_ruling"]},
        "window": {"split": "train", "index": 0, "shape": list(x0.shape), "dtype": str(x0.dtype), "values_sha256": common.sha256_bytes(np.ascontiguousarray(x0).tobytes()), "ticker": ticker, "first_date": int(dates[0]), "last_date": int(dates[-1]), "gap_counts": gaps0, "dt0": float(dt0[0])},
        "G2": {"index": int(g2_index), "ticker": g2_ticker, "first_date": int(g2_dates[0]), "last_date": int(g2_dates[-1]), "gap_counts": gaps2},
        "columns": list(rulings["columns"]),
    }
    return {"x": x0.astype(np.float64), "dt_g1": dt0, "dt_g2": g2, "meta": meta}


# --------------------------------------------------------------------------------------------------------------------
# references
# --------------------------------------------------------------------------------------------------------------------


def step_pair_scipy(d: int, theta: float, gap: float) -> tuple[Any, Any]:
    import numpy as np
    import scipy.linalg

    a, b = common.eq2_matrices(d)
    aug = np.zeros((d + 1, d + 1))
    aug[:d, :d] = a * (gap / theta)
    aug[:d, d:] = b * (gap / theta)
    e = scipy.linalg.expm(aug)
    return e[:d, :d], e[:d, d:]


def step_pair_mpmath(d: int, theta: float, gap: float) -> tuple[Any, Any]:
    import mpmath
    import numpy as np

    mpmath.mp.dps = 40
    a, b = common.eq2_integer(d)
    r = mpmath.mpf(gap) / mpmath.mpf(theta)
    aug = mpmath.zeros(d + 1, d + 1)
    for i in range(d):
        for j in range(d):
            aug[i, j] = a[i][j] * r
        aug[i, d] = b[i] * r
    e = mpmath.expm(aug)
    abar = np.array([[float(e[i, j]) for j in range(d)] for i in range(d)])
    bbar = np.array([[float(e[i, d])] for i in range(d)])
    return abar, bbar


def rollout_reference(u: Any, dt: Any, d: int, theta: float, convention: str, pairs: dict[float, tuple[Any, Any]]) -> Any:
    """m_k = Abar(dt_k) m_(k-1) + Bbar(dt_k) v_k, m_0 = 0 (k >= 1): v = u[k-1] for prev, u[k] for curr; (L, F, d)."""
    import numpy as np

    n_steps, channels = u.shape
    m = np.zeros((channels, d))
    out = np.zeros((n_steps, channels, d))
    for k in range(1, n_steps):
        abar, bbar = pairs[float(dt[k])]
        drive = u[k - 1] if convention == "prev" else u[k]
        m = m @ abar.T + drive[:, None] * bbar[:, 0][None, :]
        out[k] = m
    return out


def rollout_eq4_proper(u: Any, d: int, theta: float, pair: tuple[Any, Any]) -> Any:
    """Equation (4) proper at constant unit gaps: m_k = Abar m_(k-1) + Bbar u_k from m_(-1) = 0 (u_0 included)."""
    import numpy as np

    abar, bbar = pair
    n_steps, channels = u.shape
    m = np.zeros((channels, d))
    out = np.zeros((n_steps, channels, d))
    for k in range(n_steps):
        m = m @ abar.T + u[k][:, None] * bbar[:, 0][None, :]
        out[k] = m
    return out


# --------------------------------------------------------------------------------------------------------------------
# metrics
# --------------------------------------------------------------------------------------------------------------------


def compare(test: Any, ref: Any, channel_sets: dict[str, list[int]]) -> dict[str, Any]:
    """Per channel: trajectory (Frobenius over steps x d) and readout-state (2-norm at the last step) relative errors;
    a channel whose reference is exactly 0 must be exactly 0 in the test."""
    import numpy as np

    out: dict[str, Any] = {}
    worst_all = 0.0
    zero_violations = 0
    for name, chans in channel_sets.items():
        worst = 0.0
        for c in chans:
            traj = common.rel_fro(test[:, c, :], ref[:, c, :])
            if np.linalg.norm(ref[:, c, :]) == 0.0:
                zero_violations += int(np.any(test[:, c, :] != 0.0))
                continue
            ref_last = ref[-1, c, :]
            if np.linalg.norm(ref_last) == 0.0:
                zero_violations += int(np.any(test[-1, c, :] != 0.0))
                readout = 0.0
            else:
                readout = common.rel_fro(test[-1, c, :], ref_last)
            worst = max(worst, traj, readout)
        out[name] = worst
        worst_all = max(worst_all, worst)
    out["all"] = worst_all
    out["grade"] = common.grade(worst_all) if zero_violations == 0 else "DEFECT"
    out["zero_violations"] = zero_violations
    return out


def limited(model_err: float, ref_uncertainty: float) -> bool:
    """reference_limited (as C2): the references' disagreement exceeds one tenth of the gate just above the model's
    value (for a DEFECT, of the ADEQUATE gate it exceeds)."""
    gate = common.gate_above(model_err)
    return ref_uncertainty > 0.1 * (gate if gate is not None else common.GATE_ADEQUATE)


def group_delay(y: Any, k_impulse: int) -> float:
    import numpy as np

    k = np.arange(y.shape[0]) - k_impulse
    return float(np.sum(k * y) / np.sum(y))


# --------------------------------------------------------------------------------------------------------------------
# addendum 3 (decision_rules.md, written 2026-12-08 after the result review): study points; the per-column window-set leg
# --------------------------------------------------------------------------------------------------------------------


def study_points() -> dict[tuple[int, float], set[float]]:
    """N3's study points (decision_rules.md, section 0): (d, theta) -> the dt values the study ran there."""
    digest = common.sha256_file(common.N3_FILE)
    if digest != common.N3_FILE_SHA256:
        raise common.CompareError(f"{common.rel(common.N3_FILE)} has sha256 {digest}, not {common.N3_FILE_SHA256}")
    out: dict[tuple[int, float], set[float]] = {}
    for p in common.read_json(common.N3_FILE)["result"]["points"]:
        if p["kind"] == "study":
            out.setdefault((int(p["d"]), float(p["theta"])), set()).add(float(p["dt"]))
    return out


def is_study_point(points: dict[tuple[int, float], set[float]], d: int, theta: float, gaps: Any) -> bool:
    """Addendum 3: an entry lies at an operating point the study ran when every distinct gap it uses is a dt of an N3
    study point at its (d, theta)."""
    used = {float(g) for g in gaps}
    allowed = points.get((int(d), float(theta)), set())
    return bool(used) and used <= allowed


def window_set(paths: dict[str, Any]) -> dict[str, Any]:
    """Addendum 3: every training window of C3's dataset, each at its own gaps (the archive file C3's window comes from).
    Only counts, hashes and tickers enter the output, never a value."""
    import numpy as np

    entry = common.read_json(Path(paths["datasets_registry"]))[DATASET]
    digest = common.sha256_file(entry["path"])
    if digest != entry["npz_sha256"]:
        raise common.CompareError(f"{DATASET}: the archive file has sha256 {digest}, not the registry's {entry['npz_sha256']}")
    with np.load(entry["path"], allow_pickle=False) as z:
        x32 = z["X_train"]
        dt = z["dt_train"].astype(np.float64)
        codes = z["ticker_code_train"]
        vocab = [str(v) for v in z["ticker_vocab"]]
    x = x32.astype(np.float64)
    gap_values, gap_counts = np.unique(dt[:, 1:], return_counts=True)
    code_values, code_counts = np.unique(codes, return_counts=True)
    scale = np.mean(np.abs(x), axis=(0, 1))
    meta = {
        "dataset": DATASET, "npz": common.rel(entry["path"]), "npz_sha256": digest, "split": "train", "windows": int(x.shape[0]), "steps": int(x.shape[1]), "features": int(x.shape[2]),
        "values_sha256": common.sha256_bytes(np.ascontiguousarray(x32).tobytes()), "dt_sha256": common.sha256_bytes(np.ascontiguousarray(dt).tobytes()),
        "tickers": {vocab[int(c)]: int(n) for c, n in zip(code_values, code_counts)}, "gap_counts": {str(int(g)): int(n) for g, n in zip(gap_values, gap_counts)},
        "features_zero_in_every_window": int(np.sum(scale == 0.0)), "model_chunk_windows": WINDOW_CHUNK,
    }
    return {"x": x, "dt": dt, "scale": scale, "gaps": [float(g) for g in gap_values], "meta": meta}


def readout_reference_windows(x: Any, dt: Any, d: int, theta: float, convention: str, pairs: dict[float, tuple[Any, Any]]) -> Any:
    """The readout state (step L - 1) of every window, (n, F, d): the recurrence of ``rollout_reference`` (m_0 = 0,
    m_k = Abar(dt_k) m_(k-1) + Bbar(dt_k) v_k, v = u[k-1] for prev, u[k] for curr), vectorized over windows."""
    import numpy as np

    n_windows, n_steps, channels = x.shape
    m = np.zeros((n_windows, channels, d))
    for k in range(1, n_steps):
        drive = x[:, k - 1, :] if convention == "prev" else x[:, k, :]
        for g in np.unique(dt[:, k]):
            sel = dt[:, k] == g
            abar, bbar = pairs[float(g)]
            m[sel] = m[sel] @ abar.T + drive[sel][:, :, None] * bbar[:, 0][None, None, :]
    return m


def readout_model_windows(memory: Any, harness: Any, x: Any, dt: Any, convention: str) -> Any:
    """The model's readout state of every window, (n, F, d): ``rollout_batch`` in chunks of WINDOW_CHUNK windows (curr
    through the pinned harness's ``aligned_input``)."""
    import numpy as np

    parts = []
    for start in range(0, x.shape[0], WINDOW_CHUNK):
        xs = x[start:start + WINDOW_CHUNK]
        feed = xs if convention == "prev" else harness.aligned_input(xs, "current")
        parts.append(memory.rollout_batch(feed, dt[start:start + WINDOW_CHUNK])[:, -1])
    return np.concatenate(parts, axis=0)


def compare_windows(test: Any, ref: Any, scale: Any, columns: list[str]) -> dict[str, Any]:
    """Addendum 3 (PR-6.3's N4 on a window set): the per-column signal-relative error, per (feature, order) the
    cross-window std of (test - ref) over that of ref, constant columns reported and not graded; and the normwise error,
    per (window, feature) over the d-vector, the largest over windows and features. ``all`` is the larger of the two."""
    import numpy as np

    err = test - ref
    ref_std = np.std(ref, axis=0)
    err_std = np.std(err, axis=0)
    constant = (ref_std < CONSTANT_FRACTION * scale[:, None]) | (ref_std == 0.0)
    ratio = np.where(constant, 0.0, err_std / np.where(constant, 1.0, ref_std))
    ref_norm = np.linalg.norm(ref, axis=2)
    err_norm = np.linalg.norm(err, axis=2)
    nonzero = ref_norm > 0.0
    zero_violations = int(np.sum(np.any(test != 0.0, axis=2) & ~nonzero))
    normwise = float(np.max(err_norm[nonzero] / ref_norm[nonzero])) if np.any(nonzero) else 0.0
    feature, order = np.unravel_index(int(np.argmax(ratio)), ratio.shape)
    per_column = float(ratio[feature, order])
    worst_all = max(per_column, normwise)
    graded = ~constant
    out = {
        "per_column_worst": per_column, "per_column_worst_at": {"feature": columns[int(feature)], "order": int(order)},
        "per_column_grade": common.grade(per_column), "normwise_worst": normwise, "normwise_grade": common.grade(normwise),
        "columns": int(ratio.size), "columns_graded": int(np.sum(graded)), "columns_constant": int(np.sum(constant)),
        "columns_faithful": int(np.sum(graded & (ratio <= common.GATE_FAITHFUL))), "columns_adequate": int(np.sum(graded & (ratio > common.GATE_FAITHFUL) & (ratio <= common.GATE_ADEQUATE))),
        "columns_defect": int(np.sum(graded & (ratio > common.GATE_ADEQUATE))), "defect_columns_by_feature": {columns[f]: int(np.sum(graded[f] & (ratio[f] > common.GATE_ADEQUATE))) for f in range(ratio.shape[0]) if np.any(graded[f] & (ratio[f] > common.GATE_ADEQUATE))},
        "zero_violations": zero_violations, "all": worst_all,
    }
    out["grade"] = common.grade(worst_all) if zero_violations == 0 else "DEFECT"
    return out


def worst_grade(*grades: str) -> str:
    """The worst of N3's grades (FAITHFUL < ADEQUATE < DEFECT)."""
    order = ("FAITHFUL", "ADEQUATE", "DEFECT")
    return order[max(order.index(g) for g in grades)]


def grade_table(points: list[dict[str, Any]], window_entries: list[dict[str, Any]], ref_leg: str) -> list[dict[str, Any]]:
    """Addendum 3: per (d, theta), the trajectory entries' grade (G0 against K1, G1 and G2 against ``ref_leg``), the
    window-set leg's per-column and normwise grades against ``ref_leg``, and C3's grade, the worst of them."""
    rows = []
    for d in DS:
        for theta in THETAS:
            traj = [(p["model_vs_K1"] if p["gaps"] == "G0" and "model_vs_K1" in p else p[ref_leg]) for p in points if p["d"] == d and p["theta"] == theta and (ref_leg in p or "model_vs_K1" in p)]
            wins = [w[ref_leg] for w in window_entries if w["d"] == d and w["theta"] == theta]
            study = [p["study_point"] for p in points if p["d"] == d and p["theta"] == theta] + [w["study_point"] for w in window_entries if w["d"] == d and w["theta"] == theta]
            row = {
                "d": d, "theta": theta, "study_point": all(study),
                "trajectory_worst": max(v["all"] for v in traj), "trajectory_grade": worst_grade(*[v["grade"] for v in traj]),
                "window_set_per_column_worst": max(v["per_column_worst"] for v in wins), "window_set_per_column_grade": worst_grade(*[v["per_column_grade"] for v in wins]),
                "window_set_normwise_worst": max(v["normwise_worst"] for v in wins), "window_set_normwise_grade": worst_grade(*[v["normwise_grade"] for v in wins]),
                "window_set_grade": worst_grade(*[v["grade"] for v in wins]),
                "reference_limited_window_set": any(w["reference_limited"] for w in window_entries if w["d"] == d and w["theta"] == theta),
            }
            row["grade"] = worst_grade(row["trajectory_grade"], row["window_set_grade"])
            row["defect_by"] = [name for name, g in (("normwise", worst_grade(row["trajectory_grade"], row["window_set_normwise_grade"])), ("per column", row["window_set_per_column_grade"])) if g == "DEFECT"]
            rows.append(row)
    return rows


def pr_6_4_reading(rows: list[dict[str, Any]], leg_name: str) -> dict[str, Any]:
    """Addendum 3: what PR-6.4 reads (DEFECT grades at study points) and what it does not (DEFECT grades elsewhere)."""
    read = [{"d": r["d"], "theta": r["theta"], "by": r["defect_by"]} for r in rows if r["grade"] == "DEFECT" and r["study_point"]]
    off = [{"d": r["d"], "theta": r["theta"], "by": r["defect_by"]} for r in rows if r["grade"] == "DEFECT" and not r["study_point"]]

    def words(items: list[dict[str, Any]]) -> str:
        return "; ".join(f"d {x['d']} theta {x['theta']:g} ({' and '.join(x['by'])})" for x in items)

    if read:
        text = f"{leg_name} disagrees beyond N3's gates at operating points the study ran (addendum 3: normwise or per column, study points only): {words(read)}"
    else:
        text = f"{leg_name} agrees within N3's gates at every operating point the study ran (addendum 3: normwise and per column)"
    if off:
        text += f"; DEFECT off the study's operating points (reported, not read by PR-6.4): {words(off)}"
    return {"read": read, "off_study": off, "text": text}


def main() -> int:
    started = common.cpu_seconds()
    record = common.activate_pinned()
    import numpy as np
    from juniper_recurrence_model.units.lmu_varstep import VariableStepLMUMemory

    harness = common.pinned_module().load_harness()
    paths = common.pinned_module().archive_paths()
    XFER.mkdir(parents=True, exist_ok=True)
    synth = synthetic_inputs()
    eq = equities_window(paths)
    blocks = [synth["noise"], synth["steps"], synth["impulses"], eq["x"]]
    u = np.concatenate(blocks, axis=1)
    sizes = [b.shape[1] for b in blocks]
    offsets = np.cumsum([0, *sizes])
    channel_sets = {name: list(range(int(offsets[i]), int(offsets[i + 1]))) for i, name in enumerate(INPUT_SETS)}
    gaps = {"G0": np.concatenate([[0.0], np.ones(L - 1)]), "G1": eq["dt_g1"], "G2": eq["dt_g2"]}
    common.log_step(f"C3: inputs ready ({u.shape[1]} channels; equities window {eq['meta']['window']['ticker']} {eq['meta']['window']['first_date']}..{eq['meta']['window']['last_date']}, gaps {eq['meta']['window']['gap_counts']}; G2 index {eq['meta']['G2']['index']} gaps {eq['meta']['G2']['gap_counts']})")

    # K1 at G0: three feeds of the same input
    feeds = {"prev": np.concatenate([np.zeros((1, u.shape[1])), u[:-1]], axis=0), "curr": np.concatenate([np.zeros((1, u.shape[1])), u[1:]], axis=0), "eq4": u.copy()}
    impulse = np.zeros((1, 1))
    gd_inputs = {}
    for theta in GD_THETAS:
        n_gd = int(100 * theta) + 2
        x_gd = np.zeros((n_gd, 1))
        x_gd[1, 0] = 1.0
        gd_inputs[f"gd_eq4_{theta}"] = x_gd
        gd_inputs[f"gd_prev_{theta}"] = np.concatenate([impulse * 0.0, x_gd[:-1]], axis=0)
    feed_path = XFER / "k1_feeds.npz"
    feed_sha = common.save_npz(feed_path, **feeds, **gd_inputs)
    configs = [{"name": f"{feed}_d{d}_th{theta}", "feed": feed, "d": d, "theta": theta} for feed in ("prev", "curr", "eq4") for d in DS for theta in THETAS]
    configs += [{"name": f"gd_{conv}_d{d}_th{theta}", "feed": f"gd_{conv}_{theta}", "d": d, "theta": theta} for conv in ("eq4", "prev") for d in GD_DS for theta in GD_THETAS]
    cfg_path = XFER / "k1_configs.json"
    with open(cfg_path, "w", encoding="utf-8") as fh:
        json.dump(configs, fh)
    k1_out = XFER / "k1_trajectories.npz"
    k1_meta = common.run_reference("l4-k1", K1_SNIPPET, [str(feed_path), str(cfg_path), str(k1_out)], timeout=3600)
    k1 = common.load_npz(k1_out)
    k1_ref = common.reference_record("l4-k1", ["keras-lmu", "tensorflow", "keras", "numpy"])
    common.log_step(f"C3: K1 ran {k1_meta['n']} configurations")

    points = []
    for d in DS:
        for theta in THETAS:
            pairs_sp: dict[float, tuple[Any, Any]] = {}
            pairs_mp: dict[float, tuple[Any, Any]] = {}
            for g in sorted({float(v) for pattern in gaps.values() for v in pattern[1:]}):
                pairs_sp[g] = step_pair_scipy(d, theta, g)
                pairs_mp[g] = step_pair_mpmath(d, theta, g)
            memory = VariableStepLMUMemory(d, theta)
            for pattern, dt in gaps.items():
                model = {"prev": memory.rollout_batch(u[None], dt[None])[0], "curr": memory.rollout_batch(harness.aligned_input(u[None], "current"), dt[None])[0]}
                for conv in ("prev", "curr"):
                    k4 = rollout_reference(u, dt, d, theta, conv, pairs_sp)
                    k4mp = rollout_reference(u, dt, d, theta, conv, pairs_mp)
                    entry = {"d": d, "theta": theta, "gaps": pattern, "convention": conv, "model_vs_K4": compare(model[conv], k4, channel_sets), "model_vs_K4mp": compare(model[conv], k4mp, channel_sets), "K4_vs_K4mp": compare(k4, k4mp, channel_sets)}
                    if pattern == "G0":
                        k1_traj = k1[f"{conv}_d{d}_th{theta}"]
                        entry["model_vs_K1"] = compare(model[conv], k1_traj, channel_sets)
                        entry["K1_vs_K4"] = compare(k1_traj, k4, channel_sets)
                        entry["reference_limited"] = limited(entry["model_vs_K1"]["all"], entry["K1_vs_K4"]["all"])
                    else:
                        entry["reference_limited"] = limited(entry["model_vs_K4"]["all"], entry["K4_vs_K4mp"]["all"])
                    points.append(entry)
                if pattern == "G0":
                    eq4 = k1[f"eq4_d{d}_th{theta}"]
                    shifted = compare(model["prev"][1:], eq4[:-1], channel_sets)
                    points.append({"d": d, "theta": theta, "gaps": "G0", "convention": "prev_vs_eq4_shifted_one_step", "model_vs_K1": shifted, "K1_eq4_vs_K4_eq4": compare(eq4, rollout_eq4_proper(u, d, theta, pairs_sp[1.0]), channel_sets)})
    common.log_step(f"C3: trajectories compared ({len(points)} entries)")

    # between the conventions: (i) DC group delay at G0
    group = []
    for d in GD_DS:
        for theta in GD_THETAS:
            abar, bbar = step_pair_scipy(d, theta, 1.0)
            c = np.ones((1, d))
            ia = np.linalg.inv(np.eye(d) - abar)
            tau_prev_closed = float((c @ ia @ ia @ bbar)[0, 0] / (c @ ia @ bbar)[0, 0])
            n_gd = int(100 * theta) + 2
            x_gd = np.zeros((n_gd, 1))
            x_gd[1, 0] = 1.0
            dt_gd = np.concatenate([[0.0], np.ones(n_gd - 1)])
            memory = VariableStepLMUMemory(d, theta)
            y_model_prev = (memory.rollout_batch(x_gd[None], dt_gd[None])[0][:, 0, :] @ c.T)[:, 0]
            y_model_curr = (memory.rollout_batch(harness.aligned_input(x_gd[None], "current"), dt_gd[None])[0][:, 0, :] @ c.T)[:, 0]
            y_k1_prev = (k1[f"gd_prev_d{d}_th{theta}"][:, 0, :] @ c.T)[:, 0]
            y_k1_eq4 = (k1[f"gd_eq4_d{d}_th{theta}"][:, 0, :] @ c.T)[:, 0]
            pairs = {1.0: (abar, bbar)}
            y_k4_prev = (rollout_reference(x_gd, dt_gd, d, theta, "prev", pairs)[:, 0, :] @ c.T)[:, 0]
            y_k4_eq4 = (rollout_eq4_proper(x_gd, d, theta, (abar, bbar))[:, 0, :] @ c.T)[:, 0]
            row = {"d": d, "theta": theta, "predicted_prev": theta + 0.5, "predicted_eq4": theta - 0.5, "closed_form_prev_K4": tau_prev_closed, "closed_form_eq4_K4": tau_prev_closed - 1.0,
                   "model_prev": group_delay(y_model_prev, 1), "model_curr": group_delay(y_model_curr, 1), "K1_prev": group_delay(y_k1_prev, 1), "K1_eq4": group_delay(y_k1_eq4, 1), "K4_prev": group_delay(y_k4_prev, 1), "K4_eq4": group_delay(y_k4_eq4, 1)}
            row["dev_model"] = max(abs(row["model_prev"] - tau_prev_closed), abs(row["model_curr"] - (tau_prev_closed - 1)))
            row["dev_K1"] = max(abs(row["K1_prev"] - tau_prev_closed), abs(row["K1_eq4"] - (tau_prev_closed - 1)))
            row["dev_K4"] = max(abs(row["K4_prev"] - tau_prev_closed), abs(row["K4_eq4"] - (tau_prev_closed - 1)))
            row["references_agree_1e-9"] = max(row["dev_K1"], row["dev_K4"]) <= 1e-9
            row["model_agrees_1e-9"] = row["dev_model"] <= 1e-9
            row["difference_between_conventions"] = {"model": row["model_prev"] - row["model_curr"], "K1": row["K1_prev"] - row["K1_eq4"], "K4": row["K4_prev"] - row["K4_eq4"]}
            row["max_dev_from_closed_form"] = max(row["dev_model"], row["dev_K1"], row["dev_K4"])
            row["closed_form_vs_prediction"] = max(abs(tau_prev_closed - (theta + 0.5)), abs(tau_prev_closed - 1.0 - (theta - 0.5)))
            row["agrees_1e-9"] = row["max_dev_from_closed_form"] <= 1e-9
            group.append(row)

    # (ii) no shift aligns the conventions at the real gaps (u_0 := 0), (iii) the readout state's change
    u0 = u.copy()
    u0[0] = 0.0
    shift = []
    readout_change = []
    for d in DS:
        for theta in THETAS:
            pairs_sp = {g: step_pair_scipy(d, theta, g) for g in sorted({float(v) for pattern in gaps.values() for v in pattern[1:]})}
            memory = VariableStepLMUMemory(d, theta)
            for pattern, dt in gaps.items():
                prev = rollout_reference(u0, dt, d, theta, "prev", pairs_sp)
                curr = rollout_reference(u0, dt, d, theta, "curr", pairs_sp)
                rel_by_set = {}
                for name, chans in channel_sets.items():
                    values = [common.rel_fro(prev[2:, c, :], curr[1:-1, c, :]) for c in chans if np.linalg.norm(curr[1:-1, c, :]) > 0]
                    rel_by_set[name] = {"min": min(values) if values else None, "median": float(np.median(values)) if values else None, "max": max(values) if values else None}
                shift.append({"d": d, "theta": theta, "gaps": pattern, "prev_k_vs_curr_k-1": rel_by_set})
                if pattern != "G0":
                    m_prev = memory.rollout_batch(u[None], dt[None])[0]
                    m_curr = memory.rollout_batch(harness.aligned_input(u[None], "current"), dt[None])[0]
                    r_prev = rollout_reference(u, dt, d, theta, "prev", pairs_sp)
                    r_curr = rollout_reference(u, dt, d, theta, "curr", pairs_sp)
                    change = {}
                    for name, chans in channel_sets.items():
                        vals_ref = [common.rel_fro(r_prev[-1, c, :], r_curr[-1, c, :]) for c in chans if np.linalg.norm(r_curr[-1, c, :]) > 0]
                        vals_model = [common.rel_fro(m_prev[-1, c, :], m_curr[-1, c, :]) for c in chans if np.linalg.norm(m_curr[-1, c, :]) > 0]
                        change[name] = {"K4_median": float(np.median(vals_ref)) if vals_ref else None, "K4_max": max(vals_ref) if vals_ref else None, "model_median": float(np.median(vals_model)) if vals_model else None}
                    readout_change.append({"d": d, "theta": theta, "gaps": pattern, "rel_change_prev_vs_curr_at_readout": change})

    graded = [p for p in points if "model_vs_K4" in p or p["convention"] == "prev_vs_eq4_shifted_one_step"]
    defects = []
    for p in graded:
        legs = {k: v for k, v in p.items() if k.startswith("model_vs_")}
        if p["gaps"] == "G0":
            legs = {k: v for k, v in legs.items() if k == "model_vs_K1"}
        else:
            legs = {k: v for k, v in legs.items() if k == "model_vs_K4"}
        for leg, v in legs.items():
            if v["grade"] == "DEFECT":
                defects.append({"d": p["d"], "theta": p["theta"], "gaps": p["gaps"], "convention": p["convention"], "leg": leg, "worst": v["all"]})
    per_d = {}
    for d in DS:
        rows = [p for p in points if p["d"] == d and p["convention"] in ("prev", "curr")]
        g0 = [p["model_vs_K1"]["all"] for p in rows if p["gaps"] == "G0"]
        real = [p["model_vs_K4"]["all"] for p in rows if p["gaps"] != "G0"]
        real_mp = [p["model_vs_K4mp"]["all"] for p in rows if p["gaps"] != "G0"]
        sh = [p["model_vs_K1"]["all"] for p in points if p["d"] == d and p["convention"] == "prev_vs_eq4_shifted_one_step"]
        per_d[str(d)] = {"reference_limited_entries": sum(1 for p in rows if p.get("reference_limited")), "G0_vs_K1_worst": max(g0), "G0_grade": common.grade(max(g0)), "shift_identity_worst": max(sh), "real_vs_K4_worst": max(real), "real_vs_K4mp_worst": max(real_mp), "real_grade": common.grade(max(real)), "ref_K4_vs_K4mp_worst": max(p["K4_vs_K4mp"]["all"] for p in rows), "ref_K1_vs_K4_worst": max(p["K1_vs_K4"]["all"] for p in rows if "K1_vs_K4" in p)}

    # addendum 3: every entry's study-point flag; the per-column window-set leg at the real gaps; C3's grades and what
    # PR-6.4 reads (appended after every computation above, which it does not change)
    sp = study_points()
    used_gaps = {pattern: dt[1:] for pattern, dt in gaps.items()}
    for p in points:
        p["study_point"] = is_study_point(sp, p["d"], p["theta"], used_gaps[p["gaps"]])
    for x in defects:
        x["study_point"] = is_study_point(sp, x["d"], x["theta"], used_gaps[x["gaps"]])
    ws = window_set(paths)
    columns = list(eq["meta"]["columns"])
    common.log_step(f"C3 (addendum 3): window set ready ({ws['meta']['windows']} windows, tickers {ws['meta']['tickers']}, gaps {ws['meta']['gap_counts']})")
    window_entries = []
    for d in DS:
        for theta in THETAS:
            ws_pairs_sp = {g: step_pair_scipy(d, theta, g) for g in ws["gaps"]}
            ws_pairs_mp = {g: step_pair_mpmath(d, theta, g) for g in ws["gaps"]}
            memory = VariableStepLMUMemory(d, theta)
            for conv in ("prev", "curr"):
                model_ws = readout_model_windows(memory, harness, ws["x"], ws["dt"], conv)
                k4_ws = readout_reference_windows(ws["x"], ws["dt"], d, theta, conv, ws_pairs_sp)
                k4mp_ws = readout_reference_windows(ws["x"], ws["dt"], d, theta, conv, ws_pairs_mp)
                entry = {"d": d, "theta": theta, "gaps": "window_set", "convention": conv, "study_point": is_study_point(sp, d, theta, ws["gaps"]), "model_vs_K4": compare_windows(model_ws, k4_ws, ws["scale"], columns), "model_vs_K4mp": compare_windows(model_ws, k4mp_ws, ws["scale"], columns), "K4_vs_K4mp": compare_windows(k4_ws, k4mp_ws, ws["scale"], columns)}
                entry["reference_limited"] = limited(entry["model_vs_K4"]["all"], entry["K4_vs_K4mp"]["all"])
                window_entries.append(entry)
    grades = grade_table(points, window_entries, "model_vs_K4")
    reading = pr_6_4_reading(grades, "C3")
    defects_window_set = [{"d": w["d"], "theta": w["theta"], "convention": w["convention"], "study_point": w["study_point"], "per_column_worst": w["model_vs_K4"]["per_column_worst"], "per_column_worst_at": w["model_vs_K4"]["per_column_worst_at"], "normwise_worst": w["model_vs_K4"]["normwise_worst"], "grade": w["model_vs_K4"]["grade"]} for w in window_entries if w["model_vs_K4"]["grade"] == "DEFECT"]
    per_d_window_set = {}
    for d in DS:
        rows = [w for w in window_entries if w["d"] == d]
        study_rows = [w for w in rows if w["study_point"]]
        per_d_window_set[str(d)] = {
            "per_column_worst": max(w["model_vs_K4"]["per_column_worst"] for w in rows), "normwise_worst": max(w["model_vs_K4"]["normwise_worst"] for w in rows),
            "grade": worst_grade(*[w["model_vs_K4"]["grade"] for w in rows]),
            "study_points_per_column_worst": max((w["model_vs_K4"]["per_column_worst"] for w in study_rows), default=None),
            "study_points_grade": worst_grade(*[w["model_vs_K4"]["grade"] for w in study_rows]) if study_rows else None,
            "K4mp_per_column_worst": max(w["model_vs_K4mp"]["per_column_worst"] for w in rows), "ref_K4_vs_K4mp_all_worst": max(w["K4_vs_K4mp"]["all"] for w in rows),
            "reference_limited_entries": sum(1 for w in rows if w["reference_limited"]),
        }
    common.log_step(f"C3 (addendum 3): window-set leg done ({len(window_entries)} entries, {len(defects_window_set)} DEFECT); PR-6.4 reads {[(x['d'], x['theta']) for x in reading['read']]}")
    k5 = common.k5_status()
    passed = not defects and not defects_window_set
    out = {
        "comparison": "C3",
        "what": "memory trajectories on identical inputs: at constant gaps against K1, at the real gaps against K4 (K4mp the second path; K5 " + ("in c3_k5.json, decision_rules.md addendum 2" if k5["usable"] else "pending") + "), both drive conventions; the difference between conventions as the DC group delay and the readout state's change (plan Part 9, C3); graded per memory column on a window set and flagged by study point (addendum 3)",
        "provenance": common.provenance(__file__, record, [k1_ref]),
        "inputs": {"L": L, "seed": SEED, "channels": {name: len(chans) for name, chans in channel_sets.items()}, "noise": "default_rng(20261207) standard normal, rfft bins below 0.1 cycles per step kept, unit RMS per channel", "steps": "unit steps from k 0 and from k 16", "impulses": "unit impulses at k 0, 31, 62, 63", "equities": eq["meta"], "gap_patterns": {"G0": "constant 1 (dt[0] unused)", "G1": "the equities window's own dt", "G2": "the lowest-index training window whose gaps include 1, 2, 3 and 4"}, "k1_feeds_npz_sha256": feed_sha, "k1_trajectories_npz_sha256": common.sha256_file(k1_out), "archive": {k: v for k, v in paths.items() if k in ("archive_sha256", "members_verified", "verified_utc")}},
        "grid": {"d": list(DS), "theta": list(THETAS)},
        "legs": {"model": "VariableStepLMUMemory(d, theta).rollout_batch; curr through the pinned harness's aligned_input", "K1": "LMUCell(memory_d=24, order=d, theta=theta, hidden_cell=None, kernel_initializer=None, dtype='float64') in keras.layers.RNN(return_sequences=True); feeds: prev = delayed one step behind a leading 0, curr = u with u_0 := 0, eq4 = as is", "K4": "scipy.linalg.expm of the augmented system per distinct gap; float64 recurrence", "K4mp": "mpmath.expm at 40 digits per distinct gap, rounded to float64; the same recurrence (decision_rules.md, C3 addendum)", "K5": "in c3_k5.json (decision_rules.md, addendum 2)" if k5["usable"] else "pending"},
        "per_d": per_d,
        "defects": defects,
        "group_delay": group,
        "shift_alignment": shift,
        "readout_change": readout_change,
        "pass_rule": "at G0 the model equals K1 under each convention and K1-eq4 one step later; at G1 and G2 it equals K4 (and K5) under each convention; all within N3's gates (decision_rules.md, C3)",
        "pass_rule_addendum_3": "also per memory column: on the window set at the real gaps the model's readout states equal K4's (and K5's) within N3's gates per column and normwise; C3's grade at a (d, theta) is the worst of its trajectory and window-set grades; PR-6.4 reads DEFECT grades at study points only (decision_rules.md, addendum 3)",
        "outcome": "PASS" if passed else "FAIL",
        "outcome_scope": "K1 and K4 legs; the K5 leg is pending" if not k5["usable"] else "K1 and K4 legs; K5 runs in an addendum",
        "pr_6_4": reading["text"],
        "pr_6_4_reading": reading,
        "study_points": {"source": common.rel(common.N3_FILE), "sha256": common.N3_FILE_SHA256, "rule": "every distinct gap an entry uses is a dt of an N3 study point at its (d, theta) (addendum 3)", "c3_pairs": [{"d": d, "theta": theta, "dts": sorted(sp.get((d, theta), set()))} for d in DS for theta in THETAS if (d, theta) in sp]},
        "grades": grades,
        "window_set": {"inputs": ws["meta"], "columns": columns, "constant_rule": f"reference cross-window std < {CONSTANT_FRACTION:g} x the feature's mean |input| over the window set's steps, or exactly 0: reported, not graded", "per_d": per_d_window_set, "defects": defects_window_set, "entries": window_entries},
        "k5_status": k5,
        "points": points,
    }
    out["cpu_seconds"] = {k: v - started[k] for k, v in common.cpu_seconds().items()}
    digest = common.write_json(OUT_JSON, out)
    common.log_step(f"C3: {out['outcome']} ({len(defects)} DEFECT entries; {len(defects_window_set)} window-set DEFECT entries); {common.rel(OUT_JSON)} sha256 {digest[:12]}; cpu {out['cpu_seconds']['total']:.0f} s")
    print(json.dumps({"outcome": out["outcome"], "per_d": per_d, "per_d_window_set": per_d_window_set, "group_delay": [{k: r[k] for k in ("d", "theta", "closed_form_prev_K4", "model_prev", "K1_prev", "model_curr", "K1_eq4", "max_dev_from_closed_form", "agrees_1e-9")} for r in group], "pr_6_4": out["pr_6_4"], "cpu": out["cpu_seconds"]}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
