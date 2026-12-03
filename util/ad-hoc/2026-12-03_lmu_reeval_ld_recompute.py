#!/usr/bin/env python3
"""
Line LD, step 3: the recomputations (pre-registration PR-4.4, PR-4.6, PR-4.7) of the study cells LD's defects touch,
run after the rulings were frozen (``tmp/reeval/ld/rulings_frozen.sha256``). Each cell is first reproduced through
the harness exactly as the study's sweep ran it (``_cached_pool`` then ``run_crossval(fast=True)``; for C.3, as the
abstention probe ran it) and its fold r2 compared with the stored record as a float64; then the corrected, ruled
(dropped) and placebo arms run on the same folds, readouts and seeds. The cells, arms and criteria are the ones the
audit note's Part 5.1 fixed before this script existed.

Every eval row's prediction and train mean (and target, so that PR-3.1's bootstrap can be computed) are kept under
``tmp/reeval/ld/rows/`` -- price-derived, never committed; their sha256 goes into the committed output.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line LD: plan Part 5A; pre-registration Part 4)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_ld_corrections.py (corrected_arrays, the cells, the placebo columns);
         util/ad-hoc/2026-12-01_lmu_equities_harness.py (pinned); util/ad-hoc/2026-12-01_lmu_equities_gcv_abstention_probe.py;
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md (Part 5)

Usage (PYTHONDONTWRITEBYTECODE=1; at most 4 worker processes, BLAS 1 thread each):
    /opt/miniforge3/envs/JuniperCascor1/bin/python -B util/ad-hoc/2026-12-03_lmu_reeval_ld_recompute.py [--workers 4]
"""

from __future__ import annotations

import argparse
import copy
import gzip
import importlib.util
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve()


def _load(name: str, file: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, HERE.parent / file)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


common = _load("lmu_reeval_ld_common", "2026-12-03_lmu_reeval_ld_common.py")
corr = _load("lmu_reeval_ld_corrections", "2026-12-03_lmu_reeval_ld_corrections.py")
FEATURES = common.FEATURES
STUDY = common.REPO / "reports" / "2026-12-01_lmu-equities-skill-study"
ROWS = common.SCRATCH / "rows"
FROZEN = common.SCRATCH / "rulings_frozen.sha256"
STORED_FILES = ("s1_ofat", "g02_prototypes", "g03_volatility_control_trends", "g06_confirmation")
C3_PROBE = STUDY / "probes" / "gcv_abstention_aapl2017lb64_d16_theta21.json"
_W: dict[str, Any] = {}


def _init_worker(rows_dir: str | None = None) -> None:
    _W["rows"] = Path(rows_dir) if rows_dir else ROWS  # per-row predictions: ROWS only for a --publish run
    record = common.activate_pinned()
    import numpy  # noqa: PLC0415 - after activate()

    _W["np"] = numpy
    _W["H"] = common.pinned_module().load_harness()
    corr.init(record)
    _W["record"] = record


def _norm(cfg: dict[str, Any], proto_defaults: dict[str, Any]) -> str:
    c = copy.deepcopy(cfg)
    p = {**proto_defaults, **(c.pop("proto", None) or {})}
    c.setdefault("theta", None)
    return json.dumps({"m": c, "p": p}, sort_keys=True)


def stored_index(proto_defaults: dict[str, Any]) -> dict[tuple[str, str], list[dict[str, Any]]]:
    """(dataset, normalised cfg) -> every stored record of it in the study's result files."""
    out: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for f in STORED_FILES:
        with gzip.open(STUDY / "results" / f"{f}.jsonl.gz", "rt", encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                if not r.get("ok", True):
                    continue
                key = (r["dataset"], _norm(r["cfg"], proto_defaults))
                res = r["result"]
                out.setdefault(key, []).append({"file": f, "task_id": r.get("task_id"), "fold_r2": res["fold_r2"], "cv_r2": res["cv_r2"], "r2_vs_tm": res["pooled"]["r2_os_vs_trainmean"], "dm_t": res["pooled"]["dm_t_vs_trainmean"]})
    return out


def _per_date_dm(rows: dict[str, Any], lag: int | None) -> float | None:
    np, H = _W["np"], _W["H"]
    y, p, m, d = rows["y"], rows["pred"], rows["train_mean"], rows["date"]
    diff = (y - m) ** 2 - (y - p) ** 2
    order = np.argsort(d, kind="stable")
    _, starts = np.unique(d[order], return_index=True)
    per_date = np.add.reduceat(diff[order], starts)
    t, _ = H.newey_west_t(per_date, lag)
    return t


def run_task(task: dict[str, Any]) -> dict[str, Any]:
    np, H = _W["np"], _W["H"]
    t0 = time.process_time()
    name = task["dataset"]
    arrays = H.load_arrays(corr._CTX["entries"][name]["path"])
    if task["arm"] == "corrected":
        arrays = corr.corrected_arrays(name, arrays)
    cfg = copy.deepcopy(task["cfg"])
    if task.get("drop"):
        cfg.setdefault("proto", {})["feature_subset"] = [j for j, c in enumerate(FEATURES) if c not in task["drop"]]
    proto = {**H.PROTO_DEFAULTS, **(cfg.get("proto") or {})}
    seq, X, _ = H.prepare_pool(arrays, {**proto, "target": "y"})
    cache = H._BlockCache(X, np.asarray(seq.dt))
    res = H.run_crossval(arrays, cfg, keep_predictions=True, fast=True, cache=cache)
    rows = {k: np.asarray(v) for k, v in res.pop("_rows").items()}
    _W["rows"].mkdir(parents=True, exist_ok=True)
    rows_path = _W["rows"] / f"{task['id']}.npz"
    np.savez_compressed(rows_path, **rows)
    pooled = res["pooled"]
    r2 = pooled["r2_os_vs_trainmean"]
    out = {"id": task["id"], "dataset": name, "row": task["row"], "arm": task["arm"], "drop": task.get("drop"), "cfg": cfg, "fold_r2": res["fold_r2"], "cv_r2": res["cv_r2"],
           "r2_vs_tm": r2, "theta_plus": max(r2, 0.0) if r2 is not None else None, "ic": pooled["ic_pearson"], "dm_t": pooled["dm_t_vs_trainmean"], "dm_lag": pooled["dm_nw_lag"],
           "dm_t15": _per_date_dm(rows, 15), "dm_t30": _per_date_dm(rows, 30), "n": pooled["n"], "n_dates": pooled["n_dates"],
           "ridge_per_fold": [f["diagnostics"].get("ridge") for f in res["folds"]], "rows_file": common.tilde(rows_path), "rows_sha256": common.sha256_file(rows_path)}
    out["a6_harness_lag"] = bool(r2 is not None and r2 > 0 and out["dm_t"] is not None and out["dm_t"] > 2)
    out["a6_pr39"] = bool(out["a6_harness_lag"] and out["dm_t15"] is not None and out["dm_t15"] > 2)
    if task["row"] == "c3m3":  # the probe's |z| on fold 2 (and every fold)
        folds, _ = H.build_folds(seq, n_folds=5, scheme="expanding", embargo=None, min_train=None, embargo_days=None)
        block = cache.block(16, 21.0, "previous", None)
        d = 16
        ts = list(range(FEATURES.index("total_shares") * d, FEATURES.index("total_shares") * d + d)) if not task.get("drop") or "total_shares" not in task["drop"] else []
        zs = []
        for i, f in enumerate(folds):
            tr, ev = np.asarray(f.train_idx), np.asarray(f.eval_idx)
            mean, std = H.model_readouts._standardize_fit(block[tr])
            z = np.abs((block[ev] - mean) / std)
            col = int(np.argmax(z.max(axis=0)))
            zs.append({"fold": i, "max_abs_eval_z": float(z.max()), "max_z_column": {"feature": FEATURES[col // d] if not task.get("drop") else "subset", "legendre_order": col % d}, "max_abs_eval_z_total_shares": float(z[:, ts].max()) if ts else None})
        out["z"] = zs
    out["cpu_seconds"] = time.process_time() - t0
    return out


def build_tasks(rl: dict[str, Any]) -> list[dict[str, Any]]:
    excluded = {n: [c for c, v in r["columns"].items() if v["ruling"] == "EXCLUDED"] for n, r in rl["rulings"].items()}
    touched = {n for n, r in rl["rulings"].items() if any(v["ruling"] != "USABLE" for v in r["columns"].values())}
    tasks = []

    def add(row: str, name: str) -> None:
        cfg = corr.CELLS[row]
        tasks.append({"id": f"{row}__{name}__asrun", "dataset": name, "row": row, "arm": "asrun", "cfg": cfg})
        if excluded[name]:
            placebo = rl["placebo"][f"{row}:{name}"]["placebo_drops"]
            tasks.append({"id": f"{row}__{name}__ruled", "dataset": name, "row": row, "arm": "ruled", "cfg": cfg, "drop": excluded[name]})
            tasks.append({"id": f"{row}__{name}__placebo", "dataset": name, "row": row, "arm": "placebo", "cfg": cfg, "drop": placebo})
        else:
            tasks.append({"id": f"{row}__{name}__corrected", "dataset": name, "row": row, "arm": "corrected", "cfg": cfg})

    for row, names in corr.ANOMALY.items():
        for name in names:
            add(row, name)
    for row in ("a", "c", "d"):
        for name in corr.DEV + corr.CONF:
            if name in touched:
                add(row, name)
    return tasks


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--publish", action="store_true", help=common.PUBLISH_HELP)
    args = ap.parse_args(argv)
    if not 1 <= args.workers <= 4:
        raise SystemExit("at most 4 worker processes (common rules)")
    frozen = FROZEN.read_text(encoding="utf-8").split()[0]
    out = common.output_dir(args.publish)
    rows_dir = str(ROWS if args.publish else out / "rows")
    _init_worker(rows_dir)
    H = _W["H"]
    rl = json.loads((common.OUT_DIR / "rulings_and_corrections.json").read_text(encoding="utf-8"))
    tasks = build_tasks(rl)
    stored = stored_index(H.PROTO_DEFAULTS)
    asrun = [t for t in tasks if t["arm"] == "asrun"]
    other = [t for t in tasks if t["arm"] != "asrun"]
    print(f"{len(tasks)} cross-validations ({len(asrun)} as-run first, then {len(other)} arms); rulings frozen at {frozen[:12]}", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_worker, initargs=(rows_dir,)) as pool:
        res_asrun = list(pool.map(run_task, asrun))
        res_other = list(pool.map(run_task, other))
    wall = time.time() - t0
    results = {r["id"]: r for r in res_asrun + res_other}
    probe = json.loads(C3_PROBE.read_text(encoding="utf-8"))
    for r in res_asrun:  # reproduction (PR-4.4)
        if r["row"] == "c3m3":
            want = [f["eval_r2_returned_fit"] for f in probe["folds"]]
            zwant = [f["max_abs_eval_z"] for f in probe["folds"]]
            r["stored"] = [{"file": "probes/" + C3_PROBE.name, "fold_r2": want, "max_abs_eval_z": zwant}]
            r["reproduced"] = r["fold_r2"] == want and [z["max_abs_eval_z"] for z in r["z"]] == zwant
            extra = stored.get((r["dataset"], _norm(r["cfg"], H.PROTO_DEFAULTS)), [])
            r["stored"] += extra
            r["reproduced"] = r["reproduced"] and all(s["fold_r2"] == r["fold_r2"] for s in extra)
        else:
            cands = stored.get((r["dataset"], _norm(r["cfg"], H.PROTO_DEFAULTS)), [])
            r["stored"] = cands
            r["reproduced"] = bool(cands) and all(s["fold_r2"] == r["fold_r2"] for s in cands)
    comparisons = compare(results, rl)
    comparisons["e0_carried_rows"] = e0_summary(results, stored, H.PROTO_DEFAULTS)
    cpu = sum(r["cpu_seconds"] for r in results.values())
    payload = {"what": "LD's recomputations: reproduction of each touched cell, then its corrected / ruled / placebo arms (PR-4.4, PR-4.6, PR-4.7)", "rulings_frozen_sha256": frozen,
               "n_cross_validations": len(tasks), "workers": args.workers, "wall_seconds": wall, "cpu_seconds_workers": cpu,
               "n_asrun": len(res_asrun), "n_reproduced": sum(bool(r["reproduced"]) for r in res_asrun), "not_reproduced": [r["id"] for r in res_asrun if not r["reproduced"]],
               "comparisons": comparisons, "results": results}
    prov = common.provenance(_W["record"], __file__, {"rulings_and_corrections_sha256": common.sha256_file(common.OUT_DIR / "rulings_and_corrections.json"), "probe_sha256": common.sha256_file(C3_PROBE),
                                                      "stored_files_sha256": {f: common.sha256_file(STUDY / "results" / f"{f}.jsonl.gz") for f in STORED_FILES}})
    digest = common.write_json(out / "recompute.json", payload, prov)
    print(json.dumps({k: payload[k] for k in ("n_cross_validations", "wall_seconds", "cpu_seconds_workers", "n_asrun", "n_reproduced", "not_reproduced")}, indent=1))
    print("recompute.json", digest)
    return 0


def compare(results: dict[str, Any], rl: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {"cells": {}}
    cells = sorted({(r["row"], r["dataset"]) for r in results.values()})
    for row, name in cells:
        a = results[f"{row}__{name}__asrun"]
        entry: dict[str, Any] = {"reproduced": a["reproduced"], "asrun": {k: a[k] for k in ("fold_r2", "cv_r2", "r2_vs_tm", "theta_plus", "dm_t", "dm_t15", "dm_t30", "a6_harness_lag", "a6_pr39")}}
        for arm in ("corrected", "ruled", "placebo"):
            k = f"{row}__{name}__{arm}"
            if k in results:
                b = results[k]
                entry[arm] = {kk: b[kk] for kk in ("fold_r2", "cv_r2", "r2_vs_tm", "theta_plus", "dm_t", "dm_t15", "dm_t30", "a6_harness_lag", "a6_pr39")}
                entry[arm]["delta_vs_asrun"] = {kk: (b[kk] - a[kk]) if (a[kk] is not None and b[kk] is not None) else None for kk in ("cv_r2", "r2_vs_tm", "theta_plus", "dm_t", "dm_t15")}
                entry[arm]["a6_flip_pr39"] = a["a6_pr39"] != b["a6_pr39"]
                if row == "c3m3":
                    entry[arm]["z"] = b.get("z")
        if "ruled" in entry and "placebo" in entry:
            yr = _load_rows(results[f"{row}__{name}__ruled"])
            yp = _load_rows(results[f"{row}__{name}__placebo"])
            sse_r = float(((yr["y"] - yr["pred"]) ** 2).sum())
            sse_p = float(((yp["y"] - yp["pred"]) ** 2).sum())
            entry["ruled_vs_placebo"] = {"r2_ruled_against_placebo": 1.0 - sse_r / sse_p if sse_p > 0 else None, "r2_vs_tm_ruled_minus_placebo": entry["ruled"]["r2_vs_tm"] - entry["placebo"]["r2_vs_tm"], "same_rows": bool(_W["np"].array_equal(yr["y"], yp["y"]))}
        if row == "c3m3":
            entry["asrun"]["z"] = a.get("z")
            c = entry.get("corrected")
            if c:
                f2 = c["fold_r2"][2]
                zts = c["z"][2]["max_abs_eval_z_total_shares"]
                entry["pr47"] = {"fold2_r2_corrected": f2, "fold2_ge_minus1": f2 >= -1.0, "total_shares_max_eval_z_fold2_corrected": zts, "z_below_82_3": zts is not None and zts < 82.3, "explained": bool(f2 >= -1.0 and zts is not None and zts < 82.3)}
        if row == "f1raw":
            base = a["r2_vs_tm"]
            arm = "corrected" if "corrected" in entry else "ruled"
            new = entry[arm]["r2_vs_tm"]
            half = base / 2.0
            v = {"arm": arm, "asrun_r2_vs_tm": base, "new_r2_vs_tm": new, "explained_r2_gt_0": new > 0, "partly_rises_half_way": new >= half}
            if arm == "ruled":
                rp = entry["ruled_vs_placebo"]
                v["placebo_r2_vs_tm"] = entry["placebo"]["r2_vs_tm"]
                v["explained_vs_placebo"] = rp["r2_ruled_against_placebo"] is not None and rp["r2_ruled_against_placebo"] > 0
                v["partly_vs_placebo"] = rp["r2_vs_tm_ruled_minus_placebo"] >= abs(base) / 2.0
                v["explained"] = bool(v["explained_r2_gt_0"] and v["explained_vs_placebo"])
                v["partly_explained"] = bool(v["partly_rises_half_way"] and v["partly_vs_placebo"])
            else:
                v["explained"] = bool(v["explained_r2_gt_0"])
                v["partly_explained"] = bool(v["partly_rises_half_way"])
            entry["pr47"] = v
        out["cells"][f"{row}:{name}"] = entry
    return out


def e0_summary(results: dict[str, Any], stored: dict[tuple[str, str], list[dict[str, Any]]], proto_defaults: dict[str, Any]) -> dict[str, Any]:
    """PR-4.6's measured changes per carried row: means over D (12) and C (8), the untouched (all-USABLE) datasets
    entering unchanged from the stored records; A.6 counts at the harness's lag (stored and recomputed alike) and,
    for touched cells, at lag 15 too (PR-3.9); and A.6's confirmation rule (two of C1 to C3 at one look-back, C3
    counting only where both universes do). DATA's contrast against the placebo arm is reported where a drop ran."""
    out = {}
    for row in ("a", "c", "d"):
        per = {}
        for name in corr.DEV + corr.CONF:
            a = results.get(f"{row}__{name}__asrun")
            new = results.get(f"{row}__{name}__corrected") or results.get(f"{row}__{name}__ruled")
            plc = results.get(f"{row}__{name}__placebo")
            if a is None:
                s = stored[(name, _norm(corr.CELLS[row], proto_defaults))][0]
                base = {"cv_r2": s["cv_r2"], "r2_vs_tm": s["r2_vs_tm"], "dm_t": s["dm_t"], "a6_harness_lag": bool(s["r2_vs_tm"] > 0 and s["dm_t"] is not None and s["dm_t"] > 2), "a6_pr39": None}
                per[name] = {"touched": False, "before": base, "after": base}
            else:
                pick = ("cv_r2", "r2_vs_tm", "dm_t", "dm_t15", "a6_harness_lag", "a6_pr39")
                per[name] = {"touched": True, "reproduced": a["reproduced"], "before": {k: a[k] for k in pick}, "after": {k: new[k] for k in pick}}
                if plc is not None:
                    per[name]["placebo"] = {k: plc[k] for k in pick}
        res = {"per_dataset": per}
        for label, names in (("D", corr.DEV), ("C", corr.CONF)):
            b = [per[n]["before"] for n in names]
            f = [per[n]["after"] for n in names]
            res[label] = {
                "mean_cv_r2_before": sum(x["cv_r2"] for x in b) / len(b), "mean_cv_r2_after": sum(x["cv_r2"] for x in f) / len(f),
                "mean_r2_vs_tm_before": sum(x["r2_vs_tm"] for x in b) / len(b), "mean_r2_vs_tm_after": sum(x["r2_vs_tm"] for x in f) / len(f),
                "mean_theta_plus_before": sum(max(x["r2_vs_tm"], 0.0) for x in b) / len(b), "mean_theta_plus_after": sum(max(x["r2_vs_tm"], 0.0) for x in f) / len(f),
                "a6_harness_lag_before": sum(x["a6_harness_lag"] for x in b), "a6_harness_lag_after": sum(x["a6_harness_lag"] for x in f),
                "touched": sum(per[n]["touched"] for n in names), "reproduced": sum(bool(per[n].get("reproduced")) for n in names if per[n]["touched"]),
            }
        conf = {}
        for when in ("before", "after"):
            hits = {}
            for lb in (32, 64):
                c1 = per[f"c1_2015-2022_lb{lb}"][when]["a6_harness_lag"]
                c2 = per[f"c2_2015-2022_lb{lb}"][when]["a6_harness_lag"]
                c3 = per[f"megacap5_2019-2026_lb{lb}"][when]["a6_harness_lag"] and per[f"sector5_2019-2026_lb{lb}"][when]["a6_harness_lag"]
                hits[f"lb{lb}"] = int(c1) + int(c2) + int(c3)
            conf[when] = {"sets_with_skill_by_lookback": hits, "a6_confirmed": any(v >= 2 for v in hits.values())}
        res["a6_confirmation_rule_harness_lag"] = conf
        out[row] = res
    return out


def _load_rows(r: dict[str, Any]) -> dict[str, Any]:
    with _W["np"].load(common.REPO / r["rows_file"]) as z:
        return {k: z[k] for k in z.files}


if __name__ == "__main__":
    raise SystemExit(main())
