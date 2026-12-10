#!/usr/bin/env python3
"""
Line L4: the K5 legs of comparisons C1 and C3 (decision_rules.md, addendum 2) -- K5's A and B against the model's, and
K5's memory trajectories under its two stated drive conventions against the model's on C3's inputs and gaps.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-07
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L4: the K5 legs of comparisons C1 and C3, plan
        Part 9)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: reports/2026-12-03_lmu-skill-reevaluation/l4/comparisons/decision_rules.md (addendum 2);
         reports/2026-12-03_lmu-skill-reevaluation/l4/k5/ (K5's statement, self-test and SHA256SUMS, another agent's);
         util/ad-hoc/2026-12-07_lmu_reeval_l4_c3_trajectories.py (C3's inputs, gaps and metrics, reused);
         notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md

K5 (util/ad-hoc/2026-12-07_lmu_reeval_l4_k5_reference.py) is used only after its SHA256SUMS exists and checks and its
module's sha256 equals the one its statement records. It runs in JuniperCascor1's interpreter in a separate process
(``-I -B``, one thread), loaded by path, without ``activate()``; the model runs in this process after ``activate()``.
K5's files are never edited. Outputs: ``c1_k5.json`` and ``c3_k5.json``.

Addendum 3 of decision_rules.md (2026-12-08, after the result review; post hoc): C3's K5 leg also flags every entry by
study point and grades the model per memory column and normwise on C3's window set (every training window of the
equities dataset at its own gaps) against K5's ``memory_trajectory`` (run per window and feature in two processes),
with K4 against K5 reported; PR-6.4 reads DEFECT grades at study points only. These computations follow every earlier
one and change none of them.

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
C3_PATH = Path(__file__).resolve().parent / "2026-12-07_lmu_reeval_l4_c3_trajectories.py"
OUT_C1 = common.OUT / "c1_k5.json"
OUT_C3 = common.OUT / "c3_k5.json"
XFER = common.XFER / "k5"
K5_MODULE_SHA256 = "f8c5c4a36a8833848e101e87579d50074436d93d1e0195c8e7052ab957120314"
D_MAX = 64

# Run under JuniperCascor1's interpreter in its own process: argv = K5 module path, input npz, config json, output npz.
K5_SNIPPET = """
import importlib.util, json, sys
import numpy as np
path, src, cfg_path, dst = sys.argv[1:5]
spec = importlib.util.spec_from_file_location("lmu_reeval_l4_k5_reference", path)
k5 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = k5
spec.loader.exec_module(k5)
loaded = sorted(n for n in sys.modules if n.startswith("juniper"))
with open(cfg_path) as fh:
    cfg = json.load(fh)
with np.load(src, allow_pickle=False) as z:
    data = {k: z[k] for k in z.files}
arrays = {}
for d in range(1, cfg["d_max"] + 1):
    a, b = k5.lmu_matrices(d)
    ai, bi = k5.lmu_matrices_int(d)
    arrays[f"A_{d}"], arrays[f"B_{d}"] = a, b
    arrays[f"Aint_{d}"] = np.array(ai, dtype=np.int64)
    arrays[f"Bint_{d}"] = np.array(bi, dtype=np.int64)
u = data["u"]
for job in cfg["jobs"]:
    dt = data["dt_" + job["gaps"]]
    traj = np.zeros((u.shape[0], u.shape[1], job["d"]))
    for c in range(u.shape[1]):
        m = k5.memory_trajectory(job["d"], job["theta"], dt[1:], u[1:, c], convention=job["k5_convention"], u_before=float(u[0, c]))
        traj[1:, c, :] = m
    arrays[job["name"]] = traj
delays = {}
for g in cfg["group_delay"]:
    delays[g["name"]] = k5.dc_group_delay(g["d"], g["theta"], 1.0, g["theta"], g["k5_convention"])
with open(dst, "wb") as fh:
    np.savez(fh, **arrays)
print(json.dumps({"juniper_modules_loaded": loaded, "group_delay": delays, "numpy": np.__version__, "mpmath": __import__("mpmath").__version__, "python": sys.version.split()[0]}))
"""


# Addendum 3: the readout state of every window of C3's window set under K5's memory_trajectory, one feature at a time.
# argv = K5 module path, window-set npz (x, dt), job json, output directory; one .npz per job (n, F, d).
K5_WINDOWS_SNIPPET = """
import importlib.util, json, sys
import numpy as np
path, src, cfg_path, out_dir = sys.argv[1:5]
spec = importlib.util.spec_from_file_location("lmu_reeval_l4_k5_reference", path)
k5 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = k5
spec.loader.exec_module(k5)
loaded = sorted(n for n in sys.modules if n.startswith("juniper"))
with open(cfg_path) as fh:
    jobs = json.load(fh)
with np.load(src, allow_pickle=False) as z:
    x = z["x"]
    dt = z["dt"]
done = []
for job in jobs:
    final = np.zeros((x.shape[0], x.shape[2], job["d"]))
    for w in range(x.shape[0]):
        for f in range(x.shape[2]):
            m = k5.memory_trajectory(job["d"], job["theta"], dt[w, 1:], x[w, 1:, f], convention=job["k5_convention"], u_before=float(x[w, 0, f]))
            final[w, f] = m[-1]
    with open(out_dir + "/" + job["name"] + ".npz", "wb") as fh:
        np.savez(fh, final=final)
    done.append(job["name"])
print(json.dumps({"juniper_modules_loaded": loaded, "jobs_done": done, "numpy": np.__version__, "mpmath": __import__("mpmath").__version__, "python": sys.version.split()[0]}))
"""
K5_WINDOW_PROCESSES = 2  # addendum 3: K5's window-set leg in two processes (the line's two-core cap)


def run_k5_parallel(code: str, arg_lists: list[list[str]], timeout: int) -> list[dict[str, Any]]:
    """Run ``code`` in JuniperCascor1's interpreter (-I -B) once per argument list, the processes side by side, each with
    ``run_k5``'s environment; each prints one JSON object last."""
    import subprocess
    import time

    started = time.perf_counter()
    env = common.reference_env(common.JUNIPER_PYTHON.parent.parent)
    procs = [subprocess.Popen([str(common.JUNIPER_PYTHON), "-I", "-B", "-c", code, *args], cwd=common.SANDBOX, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for args in arg_lists]
    results = []
    for proc in procs:
        stdout, stderr = proc.communicate(timeout=timeout)
        lines = [line for line in stdout.splitlines() if line.startswith("{")]
        if proc.returncode != 0 or not lines:
            tail = "\n".join(stderr.strip().splitlines()[-25:])
            raise common.CompareError(f"K5 (window set) failed (returncode {proc.returncode}):\n{tail}")
        result = json.loads(lines[-1])
        result["_wall_seconds"] = time.perf_counter() - started
        result["interpreter"] = str(common.JUNIPER_PYTHON)
        results.append(result)
    return results


def run_k5(code: str, args: list[str], timeout: int) -> dict[str, Any]:
    """Run ``code`` in JuniperCascor1's interpreter (-I -B), in its own process, with the reference environment of the
    common module (one thread for every library, HOME and TMPDIR in this line's sandbox); it prints one JSON object last."""
    import subprocess
    import time

    started = time.perf_counter()
    env = common.reference_env(common.JUNIPER_PYTHON.parent.parent)
    proc = subprocess.run([str(common.JUNIPER_PYTHON), "-I", "-B", "-c", code, *args], cwd=common.SANDBOX, env=env, capture_output=True, text=True, timeout=timeout, check=False)
    lines = [line for line in proc.stdout.splitlines() if line.startswith("{")]
    if proc.returncode != 0 or not lines:
        tail = "\n".join(proc.stderr.strip().splitlines()[-25:])
        raise common.CompareError(f"K5 failed (returncode {proc.returncode}):\n{tail}")
    result = json.loads(lines[-1])
    result["_wall_seconds"] = time.perf_counter() - started
    result["interpreter"] = str(common.JUNIPER_PYTHON)
    return result


def load_c3() -> Any:
    spec = importlib.util.spec_from_file_location("lmu_reeval_l4_c3_trajectories", C3_PATH)
    if spec is None or spec.loader is None:
        raise common.CompareError(f"cannot load {C3_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def main() -> int:
    started = common.cpu_seconds()
    status = common.k5_status()
    if not status["usable"]:
        raise common.CompareError(f"K5 is not usable: {status['reason']}")
    k5_sha = common.sha256_file(common.K5_SCRIPT)
    if k5_sha != K5_MODULE_SHA256:
        raise common.CompareError(f"{common.rel(common.K5_SCRIPT)} has sha256 {k5_sha}, not the {K5_MODULE_SHA256} its statement records")
    record = common.activate_pinned()
    pinned = common.pinned_module()
    c3 = load_c3()
    import numpy as np
    from juniper_recurrence_model.units.lmu_varstep import VariableStepLMUMemory, lmu_matrices

    harness = pinned.load_harness()
    paths = pinned.archive_paths()
    synth = c3.synthetic_inputs()
    eq = c3.equities_window(paths)
    blocks = [synth["noise"], synth["steps"], synth["impulses"], eq["x"]]
    u = np.concatenate(blocks, axis=1)
    offsets = np.cumsum([0, *[b.shape[1] for b in blocks]])
    channel_sets = {name: list(range(int(offsets[i]), int(offsets[i + 1]))) for i, name in enumerate(c3.INPUT_SETS)}
    gaps = {"G0": np.concatenate([[0.0], np.ones(c3.L - 1)]), "G1": eq["dt_g1"], "G2": eq["dt_g2"]}

    XFER.mkdir(parents=True, exist_ok=True)
    src = XFER / "k5_inputs.npz"
    src_sha = common.save_npz(src, u=u, **{f"dt_{k}": v for k, v in gaps.items()})
    jobs = [{"name": f"{conv}_{pattern}_d{d}_th{theta}", "d": d, "theta": theta, "gaps": pattern, "convention": conv, "k5_convention": "b" if conv == "prev" else "a"} for d in c3.DS for theta in c3.THETAS for pattern in gaps for conv in ("prev", "curr")]
    group = [{"name": f"gd_{conv}_d{d}_th{theta}", "d": d, "theta": theta, "convention": conv, "k5_convention": "b" if conv == "prev" else "a"} for d in c3.GD_DS for theta in c3.GD_THETAS for conv in ("prev", "curr")]
    cfg_path = XFER / "k5_config.json"
    with open(cfg_path, "w", encoding="utf-8") as fh:
        json.dump({"d_max": D_MAX, "jobs": jobs, "group_delay": group}, fh)
    out_npz = XFER / "k5_outputs.npz"
    meta = run_k5(K5_SNIPPET, [str(common.K5_SCRIPT), str(src), str(cfg_path), str(out_npz)], timeout=7200)
    if meta["juniper_modules_loaded"]:
        raise common.CompareError(f"K5's process imported {meta['juniper_modules_loaded']}")
    k5 = common.load_npz(out_npz)
    common.log_step(f"K5 legs: K5 ran ({len(jobs)} trajectory jobs, {meta['_wall_seconds']:.0f} s wall)")

    # C1's K5 leg
    rows = []
    for d in range(1, D_MAX + 1):
        a, b = lmu_matrices(d)
        ka, kb = k5[f"A_{d}"], k5[f"B_{d}"].reshape(d, 1)
        exact = bool(np.array_equal(ka, a) and np.array_equal(kb, b) and np.array_equal(k5[f"Aint_{d}"].astype(np.float64), a) and np.array_equal(k5[f"Bint_{d}"].astype(np.float64).reshape(d, 1), b))
        err = max(common.rel_fro(ka, a), common.rel_fro(kb, b))
        rows.append({"d": d, "normwise": err, "exact": exact, "pass": err <= 1e-15})
    c1_pass = all(r["pass"] for r in rows)
    c1_out = {
        "comparison": "C1 (K5 leg)",
        "what": "K5's lmu_matrices and lmu_matrices_int against the model's lmu_matrices, d 1 to 64, in equation (2)'s basis (decision_rules.md, addendum 2)",
        "provenance": common.provenance(__file__, record, []),
        "k5": {"status": status, "module": {"path": common.rel(common.K5_SCRIPT), "sha256": k5_sha}, "process": {k: v for k, v in meta.items() if k != "group_delay"}, "configuration": "lmu_matrices(d), lmu_matrices_int(d) as K5's statement documents (section 1.2)"},
        "rows": rows,
        "worst_normwise": max(r["normwise"] for r in rows),
        "all_exact": all(r["exact"] for r in rows),
        "outcome": "PASS" if c1_pass else "FAIL",
        "pr_6_4": "C1's K5 leg agrees at every d 1..64" if c1_pass else "C1's K5 leg disagrees",
    }

    # C3's K5 leg
    points = []
    defects = []
    for d in c3.DS:
        for theta in c3.THETAS:
            pairs_sp = {g: c3.step_pair_scipy(d, theta, g) for g in sorted({float(v) for pattern in gaps.values() for v in pattern[1:]})}
            memory = VariableStepLMUMemory(d, theta)
            for pattern, dt in gaps.items():
                model = {"prev": memory.rollout_batch(u[None], dt[None])[0], "curr": memory.rollout_batch(harness.aligned_input(u[None], "current"), dt[None])[0]}
                for conv in ("prev", "curr"):
                    k5_traj = k5[f"{conv}_{pattern}_d{d}_th{theta}"]
                    k4 = c3.rollout_reference(u, dt, d, theta, conv, pairs_sp)
                    entry = {"d": d, "theta": theta, "gaps": pattern, "convention": conv, "k5_convention": "b" if conv == "prev" else "a", "model_vs_K5": c3.compare(model[conv], k5_traj, channel_sets), "K4_vs_K5": c3.compare(k4, k5_traj, channel_sets)}
                    entry["reference_limited"] = c3.limited(entry["model_vs_K5"]["all"], entry["K4_vs_K5"]["all"])
                    points.append(entry)
                    if entry["model_vs_K5"]["grade"] == "DEFECT":
                        defects.append({"d": d, "theta": theta, "gaps": pattern, "convention": conv, "worst": entry["model_vs_K5"]["all"]})
    per_d = {}
    for d in c3.DS:
        sel = [p for p in points if p["d"] == d]
        worst_real = max(p["model_vs_K5"]["all"] for p in sel if p["gaps"] != "G0")
        per_d[str(d)] = {"G0_vs_K5_worst": max(p["model_vs_K5"]["all"] for p in sel if p["gaps"] == "G0"), "real_vs_K5_worst": worst_real, "real_grade": common.grade(worst_real), "K4_vs_K5_worst": max(p["K4_vs_K5"]["all"] for p in sel), "reference_limited_entries": sum(1 for p in sel if p["reference_limited"])}
    gd = []
    for g in group:
        abar, bbar = c3.step_pair_scipy(g["d"], g["theta"], 1.0)
        c = np.ones((1, g["d"]))
        ia = np.linalg.inv(np.eye(g["d"]) - abar)
        closed = float((c @ ia @ ia @ bbar)[0, 0] / (c @ ia @ bbar)[0, 0]) - (0.0 if g["convention"] == "prev" else 1.0)
        value = meta["group_delay"][g["name"]]
        gd.append({**g, "K5": value, "closed_form_K4": closed, "abs_diff": abs(value - closed), "agrees_1e-9": abs(value - closed) <= 1e-9})

    # addendum 3: every entry's study-point flag, and K5's window-set leg (per memory column and normwise) at the real
    # gaps; appended after every computation above, which it does not change
    sp = c3.study_points()
    used_gaps = {pattern: dt[1:] for pattern, dt in gaps.items()}
    for p in points:
        p["study_point"] = c3.is_study_point(sp, p["d"], p["theta"], used_gaps[p["gaps"]])
    for x in defects:
        x["study_point"] = c3.is_study_point(sp, x["d"], x["theta"], used_gaps[x["gaps"]])
    ws = c3.window_set(paths)
    columns = list(eq["meta"]["columns"])
    ws_src = XFER / "k5_window_set.npz"
    ws_src_sha = common.save_npz(ws_src, x=ws["x"], dt=ws["dt"])
    ws_dir = XFER / "k5_window_set"
    ws_dir.mkdir(parents=True, exist_ok=True)
    ws_jobs = [{"name": f"ws_{conv}_d{d}_th{theta}", "d": d, "theta": theta, "convention": conv, "k5_convention": "b" if conv == "prev" else "a"} for d in c3.DS for theta in c3.THETAS for conv in ("prev", "curr")]
    shares: list[list[dict[str, Any]]] = [[] for _ in range(K5_WINDOW_PROCESSES)]
    loads = [0.0] * K5_WINDOW_PROCESSES
    for pair_jobs in sorted(([j for j in ws_jobs if (j["d"], j["theta"]) == key] for key in sorted({(j["d"], j["theta"]) for j in ws_jobs})), key=lambda js: -js[0]["d"]):
        target = loads.index(min(loads))
        shares[target].extend(pair_jobs)
        loads[target] += (1.3 if pair_jobs[0]["d"] > 16 else 1.0) * len(pair_jobs)
    arg_lists = []
    for i, share in enumerate(shares):
        share_cfg = XFER / f"k5_window_set_jobs_{i}.json"
        with open(share_cfg, "w", encoding="utf-8") as fh:
            json.dump(share, fh)
        arg_lists.append([str(common.K5_SCRIPT), str(ws_src), str(share_cfg), str(ws_dir)])
    common.log_step(f"K5 legs (addendum 3): K5's window-set leg starts ({len(ws_jobs)} jobs in {K5_WINDOW_PROCESSES} processes, {ws['meta']['windows']} windows x {ws['meta']['features']} features each)")
    ws_meta = run_k5_parallel(K5_WINDOWS_SNIPPET, arg_lists, timeout=14400)
    if any(m["juniper_modules_loaded"] for m in ws_meta):
        raise common.CompareError(f"K5's window-set processes imported {[m['juniper_modules_loaded'] for m in ws_meta]}")
    window_entries = []
    for d in c3.DS:
        for theta in c3.THETAS:
            ws_pairs_sp = {g: c3.step_pair_scipy(d, theta, g) for g in ws["gaps"]}
            memory = VariableStepLMUMemory(d, theta)
            for conv in ("prev", "curr"):
                name = f"ws_{conv}_d{d}_th{theta}"
                with np.load(ws_dir / f"{name}.npz", allow_pickle=False) as z:
                    k5_ws = z["final"]
                model_ws = c3.readout_model_windows(memory, harness, ws["x"], ws["dt"], conv)
                k4_ws = c3.readout_reference_windows(ws["x"], ws["dt"], d, theta, conv, ws_pairs_sp)
                entry = {"d": d, "theta": theta, "gaps": "window_set", "convention": conv, "k5_convention": "b" if conv == "prev" else "a", "study_point": c3.is_study_point(sp, d, theta, ws["gaps"]), "model_vs_K5": c3.compare_windows(model_ws, k5_ws, ws["scale"], columns), "K4_vs_K5": c3.compare_windows(k4_ws, k5_ws, ws["scale"], columns), "k5_final_states_npz_sha256": common.sha256_file(ws_dir / f"{name}.npz")}
                entry["reference_limited"] = c3.limited(entry["model_vs_K5"]["all"], entry["K4_vs_K5"]["all"])
                window_entries.append(entry)
    grades = c3.grade_table(points, window_entries, "model_vs_K5")
    reading = c3.pr_6_4_reading(grades, "C3's K5 leg")
    defects_window_set = [{"d": w["d"], "theta": w["theta"], "convention": w["convention"], "study_point": w["study_point"], "per_column_worst": w["model_vs_K5"]["per_column_worst"], "per_column_worst_at": w["model_vs_K5"]["per_column_worst_at"], "normwise_worst": w["model_vs_K5"]["normwise_worst"], "grade": w["model_vs_K5"]["grade"]} for w in window_entries if w["model_vs_K5"]["grade"] == "DEFECT"]
    per_d_window_set = {}
    for d in c3.DS:
        sel = [w for w in window_entries if w["d"] == d]
        per_d_window_set[str(d)] = {"per_column_worst": max(w["model_vs_K5"]["per_column_worst"] for w in sel), "normwise_worst": max(w["model_vs_K5"]["normwise_worst"] for w in sel), "grade": c3.worst_grade(*[w["model_vs_K5"]["grade"] for w in sel]), "K4_vs_K5_all_worst": max(w["K4_vs_K5"]["all"] for w in sel), "reference_limited_entries": sum(1 for w in sel if w["reference_limited"])}
    common.log_step(f"K5 legs (addendum 3): K5's window-set leg done ({len(window_entries)} entries, {len(defects_window_set)} DEFECT; K5 processes {[round(m['_wall_seconds']) for m in ws_meta]} s wall)")
    c3_pass = not defects and not defects_window_set
    c3_out = {
        "comparison": "C3 (K5 leg)",
        "what": "K5's memory trajectories under its conventions 'b' (the model's) and 'a' (equation (4) as the harness implements it) against the model's, on C3's inputs, gaps and grid; K4 against K5 as the references' agreement (decision_rules.md, addendum 2); graded per memory column on C3's window set and flagged by study point (addendum 3)",
        "provenance": common.provenance(__file__, record, []),
        "k5": {"status": status, "module": {"path": common.rel(common.K5_SCRIPT), "sha256": k5_sha}, "mapping": "gaps = dt[1:], inputs = u[1:], u_before = u[0] for 'b'; the zero initial state prepended as step 0; 'b' = prev, 'a' = curr"},
        "inputs": {"npz_sha256": src_sha, "equities": eq["meta"], "c3_script": common.script_identity(C3_PATH)},
        "per_d": per_d,
        "defects": defects,
        "group_delay": gd,
        "outcome": "PASS" if c3_pass else "FAIL",
        "pr_6_4": reading["text"],
        "pr_6_4_reading": reading,
        "grades": grades,
        "window_set": {"inputs": ws["meta"], "k5_inputs_npz_sha256": ws_src_sha, "k5_processes": ws_meta, "columns": columns, "per_d": per_d_window_set, "defects": defects_window_set, "entries": window_entries},
        "points": points,
    }
    cpu = {k: v - started[k] for k, v in common.cpu_seconds().items()}
    c1_out["cpu_seconds_shared_run"] = cpu
    c3_out["cpu_seconds_shared_run"] = cpu
    d1 = common.write_json(OUT_C1, c1_out)
    d3 = common.write_json(OUT_C3, c3_out)
    common.log_step(f"K5 legs: C1 {c1_out['outcome']} (worst {c1_out['worst_normwise']:.1e}, exact {c1_out['all_exact']}); C3 {c3_out['outcome']} ({len(defects)} DEFECT entries); {common.rel(OUT_C1)} {d1[:12]}, {common.rel(OUT_C3)} {d3[:12]}; cpu {cpu['total']:.0f} s")
    print(json.dumps({"c1": {k: c1_out[k] for k in ("outcome", "worst_normwise", "all_exact")}, "c3": {"outcome": c3_out["outcome"], "per_d": per_d, "group_delay": [{k: x[k] for k in ("name", "K5", "closed_form_K4", "abs_diff")} for x in gd], "pr_6_4": c3_out["pr_6_4"]}, "cpu": cpu}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
