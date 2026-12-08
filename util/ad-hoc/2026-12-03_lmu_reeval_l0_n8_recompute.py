#!/usr/bin/env python3
"""
Line L0's N8 (LMU skill-study reevaluation arc): does the eigen route's numerics DEFECT change any study statement?

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L0, numeric half L0-N: check N8)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md (Part 5, N8; Part 9, K4);
         reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md (v1.1: PR-6.5, PR-3.9, PR-4.4, PR-0.7 (12); written against v1.0, and v1.1 changes none of these rules);
         util/ad-hoc/2026-12-03_lmu_reeval_l0_checks.py (N1 to N7, the cell grades this script reads); juniper-recurrence#248

What it does
------------
``plan``      every stored study record whose cell (dataset, input set, d, theta) the cell grades
              (reports/2026-12-03_lmu-skill-reevaluation/l0/cell_grades.json) mark DEFECT, plus every d 24 and d 32
              record of the C.2 / S1 d sweeps (s1 d-rff-r1, d-linear-gcv), F.2's (g03 vol-d) and the S4 / S4b d grids
              (g04 guard-d-linear-gcv, g05 clamp-d-linear-gcv), which the brief names; states the count and the CPU
              estimate before anything runs (tmp/reeval/l0n/n8_plan.json).
``run``       each record is first reproduced through the harness's own sweep path (``run_crossval`` with the fast
              path, the stored cfg) against its stored fold r2, bit for bit; then recomputed with the same call and
              the memory block of the reference memory (a float64 step-by-step zero-order hold with Abar, Bbar per
              distinct gap from N3's mpmath reference, the order-A roll-out N4 calibrated); same folds, readouts,
              seeds. Both runs keep every eval row's prediction and train mean (PR-4.4), under tmp/ only (they are
              derived from third-party price data).
``evaluate``  PR-6.5's statement-change rule, exactly as fixed before any N8 number was read.

Usage::

    PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -I -B \\
        util/ad-hoc/2026-12-03_lmu_reeval_l0_n8_recompute.py {plan,run,evaluate} [--workers N]
"""

from __future__ import annotations

import argparse
import concurrent.futures
import gzip
import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
CHECKS = REPO / "util" / "ad-hoc" / "2026-12-03_lmu_reeval_l0_checks.py"
PREREG_REL = "reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md"
PREREG_SHA256 = "705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d"
PREREG_VERSION = "v1.1"
OUT = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "l0"
SCRATCH = REPO / "tmp" / "reeval" / "l0n"
ROWS_DIR = SCRATCH / "n8_rows"
STUDY = REPO / "reports" / "2026-12-01_lmu-equities-skill-study"
MAX_WORKERS = 4
D_SWEEPS = {  # the d trends PR-6.5 (b) names: (results file, block, proto-key filter)
    "C.2 d sweep, RFF ridge 1.0 (S1 d-rff-r1)": ("s1_ofat", "d-rff-r1"),
    "S1 linear/gcv d sweep (S1 d-linear-gcv; C.3 quotes d 1 to 6)": ("s1_ofat", "d-linear-gcv"),
    "F.2 d sweep on volatility (g03 vol-d)": ("g03_volatility_control_trends", "vol-d"),
    "S4 d grid (g04 guard-d-linear-gcv)": ("g04_std_guard_abstain", "guard-d-linear-gcv"),
    "S4b d grid (g05 clamp-d-linear-gcv)": ("g05_clamp", "clamp-d-linear-gcv"),
}
NW_LAGS = (None, 15, 30)  # PR-3.9: the harness's lag, 15 and 30

C: Any = None
np: Any = None
SCRIPT_SHA256_AT_LOAD = hashlib.sha256(Path(__file__).resolve().read_bytes()).hexdigest()  # the code that runs


def sha256_file(path: Path | str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def env() -> dict[str, Any]:
    """Refuse on a pre-registration mismatch (this script's own constant), then activate through the checks module."""
    global C, np
    if C is None:
        digest = sha256_file(REPO / PREREG_REL)
        if digest != PREREG_SHA256:
            raise SystemExit(f"{PREREG_REL} has sha256 {digest}, not the {PREREG_SHA256} this script was written against: refusing")
        spec = importlib.util.spec_from_file_location("lmu_reeval_l0_checks", CHECKS)
        if spec is None or spec.loader is None:
            raise SystemExit(f"cannot load {CHECKS}")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
        if mod.PREREG_SHA256 != PREREG_SHA256:
            raise SystemExit("the checks module was written against another pre-registration")
        C = mod
    record = C.env()
    np = C.np
    return record


def worker_init() -> None:
    env()


def stored_record(file: str, line: int) -> dict[str, Any]:
    with gzip.open(STUDY / "results" / f"{file}.jsonl.gz", "rt", encoding="utf-8") as fh:
        for i, text in enumerate(fh):
            if i == line:
                return json.loads(text)
    raise KeyError(f"{file}:{line}")


def dm_lags(rows: dict[str, Any], harness: Any) -> dict[str, Any]:
    """dm_t of the squared-error differential against the train mean, summed per date, at the harness's lag, 15, 30."""
    y, p, m, dates = (np.asarray(rows[k], dtype=float) for k in ("y", "pred", "train_mean", "date"))
    diff = (y - m) ** 2 - (y - p) ** 2
    order = np.argsort(dates, kind="stable")
    _u, starts = np.unique(dates[order], return_index=True)
    per_date = np.add.reduceat(diff[order], starts)
    out = {}
    for lag in NW_LAGS:
        t, used = harness.newey_west_t(per_date, lag)
        out["harness" if lag is None else f"lag{lag}"] = {"dm_t": t, "lag": used}
    return out


def summary(res: dict[str, Any], rows: dict[str, Any], harness: Any) -> dict[str, Any]:
    pooled = res["pooled"]
    dm = dm_lags(rows, harness)
    r2os = pooled["r2_os_vs_trainmean"]

    def skill(key: str) -> bool | None:
        t = dm[key]["dm_t"]
        return None if (t is None or r2os is None) else bool(r2os > 0 and t > 2.0)

    a6 = {"harness_lag": skill("harness"), "lag15": skill("lag15"), "lag30": skill("lag30")}
    a6["skill_pr39"] = None if None in (a6["harness_lag"], a6["lag15"]) else bool(a6["harness_lag"] and a6["lag15"])
    return {"cv_r2": res["cv_r2"], "fold_r2": res["fold_r2"], "fold_r2_hex": [float.hex(x) for x in res["fold_r2"]], "pooled_r2_os_vs_trainmean": r2os, "pooled_r2": pooled["r2_pooled"], "dm": dm, "a6": a6, "blow_up": bool(min(res["fold_r2"]) < -1.0), "diagnostics": [f["diagnostics"] for f in res["folds"]]}


# --------------------------------------------------------------------------------------------------------------------
# plan
# --------------------------------------------------------------------------------------------------------------------

# Run order under the CPU cap (the brief: about 6 CPU hours): the brief-mandated d 24 / d 32 records first, then the
# d 16 blocks whose means the study states (S1's theta sweeps: C.2; E.1's guard and clamp theta rows), then the rest.
D16_PRIORITY = {"theta-rff-r1": 1, "theta-linear-gcv": 1, "guard-theta-linear-gcv": 2, "clamp-theta-linear-gcv": 3, "rawvol-rff-1000": 4, "guard-features-linear-gcv": 4, "clamp-features-linear-gcv": 4, "multitheta-linear-gcv": 5, "multitheta-rff-1000": 5}


def priority(t: dict[str, Any]) -> int:
    return 0 if t["d"] in (24, 32) else D16_PRIORITY.get(t.get("block") or "", 6)


def run_plan(_: argparse.Namespace) -> int:
    env()
    grades = json.loads((OUT / "cell_grades.json").read_text(encoding="utf-8"))["result"]
    graded = json.loads((SCRATCH / "n7_graded.json").read_text(encoding="utf-8"))
    tasks: dict[tuple[str, int], dict[str, Any]] = {}
    for cell in grades["cells"]:
        if cell["grade"] != "DEFECT":
            continue
        for r in cell["records"]:
            if isinstance(r, list):  # cell_grades.json's compact record: [results file stem, line, block]
                r = {"file": f"results/{r[0]}.jsonl.gz", "line": r[1], "block": r[2], "task_id": stored_record(r[0], r[1]).get("task_id")}
            tasks[(r["file"], r["line"])] = {"file": r["file"], "line": r["line"], "task_id": r.get("task_id"), "block": r.get("block"), "dataset": cell["dataset"], "kind": cell["kind"], "input_set": cell["input_set"], "d": cell["d"], "theta_cfg": cell["theta_cfg"], "reason": "cell graded DEFECT"}
    mandated = 0
    for _label, (file, block) in D_SWEEPS.items():
        with gzip.open(STUDY / "results" / f"{file}.jsonl.gz", "rt", encoding="utf-8") as fh:
            for line, text in enumerate(fh):
                rec = json.loads(text)
                if (rec.get("tags") or {}).get("block") == block and int(rec["cfg"]["d"]) in (24, 32):
                    key = (f"results/{file}.jsonl.gz", line)
                    if key not in tasks:
                        mandated += 1
                        proto = rec["cfg"].get("proto") or {}
                        tasks[key] = {"file": key[0], "line": line, "task_id": rec.get("task_id"), "block": block, "dataset": rec["dataset"], "kind": "crossval", "input_set": {"features": proto.get("features", "raw"), "feature_subset": proto.get("feature_subset"), "alignment": proto.get("alignment", "previous"), "theta_multipliers": proto.get("theta_multipliers")}, "d": int(rec["cfg"]["d"]), "theta_cfg": rec["cfg"].get("theta"), "reason": "brief-mandated d 24 / d 32 cell of a d sweep (not graded DEFECT)"}
    # CPU estimate: each record's stored fast-path seconds twice (reproduction and recomputation), plus one eigen and
    # one reference block per (dataset, input set, d, theta) -- taken as two thirds of N7's per-group time, which
    # computed one eigen and two reference blocks per cell
    stored_seconds = 0.0
    for t in tasks.values():
        rec = stored_record(t["file"].split("/")[-1].removesuffix(".jsonl.gz"), t["line"])
        t["stored_seconds"] = float(rec["result"].get("seconds") or 0.0)
        t["priority"] = priority(t)
        stored_seconds += t["stored_seconds"]
    groups = {json.dumps([t["dataset"], t["input_set"]], sort_keys=True) for t in tasks.values()}
    n7_group_seconds = {json.dumps([g["dataset"], g["input_set"]], sort_keys=True): g["seconds"] for g in graded["groups"]}
    block_seconds = sum(n7_group_seconds.get(g, 0.0) for g in groups) * 2 / 3
    estimate = 2 * stored_seconds + block_seconds
    by_d: dict[int, int] = {}
    by_file: dict[str, int] = {}
    for t in tasks.values():
        by_d[t["d"]] = by_d.get(t["d"], 0) + 1
        by_file[t["file"]] = by_file.get(t["file"], 0) + 1
    plan = {"created_utc": C.utc(), "prereg": {"path": PREREG_REL, "sha256": PREREG_SHA256, "version": PREREG_VERSION}, "n_tasks": len(tasks), "n_brief_mandated_extra": mandated, "n_groups": len(groups), "by_d": dict(sorted(by_d.items())), "by_file": by_file, "cpu_estimate_seconds": {"fits": 2 * stored_seconds, "blocks": block_seconds, "total": estimate}, "tasks": sorted(tasks.values(), key=lambda t: (t["dataset"], json.dumps(t["input_set"], sort_keys=True), t["file"], t["line"]))}
    C.save_scratch("n8_plan.json", plan)
    print(f"N8 plan: {len(tasks)} records ({mandated} brief-mandated beyond the DEFECT cells) in {len(groups)} groups; by d {plan['by_d']}; by file {by_file}")
    print(f"N8 CPU estimate: {estimate / 3600:.2f} CPU hours (fits {2 * stored_seconds / 3600:.2f} h, blocks {block_seconds / 3600:.2f} h)")
    return 0


# --------------------------------------------------------------------------------------------------------------------
# run
# --------------------------------------------------------------------------------------------------------------------


def make_ref_cache(harness: Any, X: Any, dt: Any, mats_cache: dict[str, Any]) -> Any:
    class RefBlockCache(harness._BlockCache):
        """The harness's block cache, its blocks computed by the reference memory instead of the eigen route."""

        def block(self, d: int, theta: float, alignment: str, multipliers: tuple[float, ...] | None) -> Any:
            key = (float(theta), int(d), alignment, multipliers)
            if key not in self._cache:
                U = self.X
                if alignment == "current":
                    U = np.concatenate([U[:, 1:, :], U[:, -1:, :]], axis=1)
                gaps = sorted({float(g) for g in np.unique(self.dt[:, 1:])})
                thetas = [theta] if multipliers is None else [theta * m for m in multipliers]
                parts = []
                for th in thetas:
                    mats = C.ref_mats_f64(int(d), gaps, th, mats_cache)
                    S = C.f64_rollout_final(U, self.dt, mats, "A")
                    parts.append(S.reshape(U.shape[0], -1))
                self._cache[key] = parts[0] if multipliers is None else np.concatenate(parts, axis=1)
            return self._cache[key]

    return RefBlockCache(X, dt)


def n8_group(job: dict[str, Any]) -> list[dict[str, Any]]:
    env()
    harness, _arch = C.harness_and_archive()
    reg = C.study_registry()
    tasks = job["tasks"]
    ds = tasks[0]["dataset"]
    entry = reg[ds]
    npz_ok = C.sha256_file(entry["path"]) == entry["npz_sha256"]
    arrays = harness.load_arrays(entry["path"])
    iset = tasks[0]["input_set"]
    proto = {**harness.PROTO_DEFAULTS, "features": iset["features"], "feature_subset": iset["feature_subset"], "target": "y"}
    seq, X, _y = harness.prepare_pool(arrays, proto)
    dt = np.asarray(seq.dt)
    mats_cache: dict[str, Any] = {}
    store = SCRATCH / "n3_ref_f64.json"
    if store.is_file():
        for key, m in json.loads(store.read_text(encoding="utf-8"))["mats"].items():
            mats_cache[key] = (np.array(m["A"], dtype=float), np.array(m["B"], dtype=float))
    eigen_cache = harness._BlockCache(X, dt)
    ref_cache = make_ref_cache(harness, X, dt, mats_cache)
    ROWS_DIR.mkdir(parents=True, exist_ok=True)
    out = []
    for t in tasks:
        t0 = time.perf_counter()
        stored = stored_record(t["file"].split("/")[-1].removesuffix(".jsonl.gz"), t["line"])
        cfg = stored["cfg"]
        row: dict[str, Any] = {k: t[k] for k in ("file", "line", "task_id", "block", "dataset", "d", "theta_cfg", "input_set", "reason", "priority")}
        row.update(cfg=cfg, npz_sha256_matches_registry=npz_ok, stored={"cv_r2": stored["result"]["cv_r2"], "fold_r2": stored["result"]["fold_r2"]}, scripts={"n8": SCRIPT_SHA256_AT_LOAD, "checks": C.SCRIPT_SHA256_AT_LOAD, "prereg_sha256": PREREG_SHA256})
        if t["kind"] != "crossval":
            row.update(status="NOT RUN", why="holdout cells are not on the sweep path; none is in N8's set unless a d 16 cell is DEFECT")
            out.append(row)
            continue
        rep = json.loads(json.dumps(harness.run_crossval(arrays, cfg, fast=True, cache=eigen_cache, keep_predictions=True)))
        rows_rep = rep.pop("_rows")
        differing = sorted(k for k in set(rep) | set(stored["result"]) if k != "seconds" and rep.get(k) != stored["result"].get(k))
        exact = rep["fold_r2"] == stored["result"]["fold_r2"]
        row["reproduction"] = {"exact_fold_r2": exact, "differing_result_keys": differing, "fold_r2_hex": [float.hex(x) for x in rep["fold_r2"]], "stored_fold_r2_hex": [float.hex(x) for x in stored["result"]["fold_r2"]]}
        if not exact:
            row.update(status="NOT REPRODUCED", seconds=time.perf_counter() - t0)
            out.append(row)
            continue
        rec = json.loads(json.dumps(harness.run_crossval(arrays, cfg, fast=True, cache=ref_cache, keep_predictions=True)))
        rows_rec = rec.pop("_rows")
        same_rows = all(rows_rep[k] == rows_rec[k] for k in ("y", "train_mean", "date", "ticker", "fold"))
        np.savez_compressed(ROWS_DIR / f"{Path(t['file']).name.split('.')[0]}_{t['line']}.npz", y=np.asarray(rows_rep["y"]), pred_eigen=np.asarray(rows_rep["pred"]), pred_reference=np.asarray(rows_rec["pred"]), train_mean=np.asarray(rows_rep["train_mean"]), date=np.asarray(rows_rep["date"]), ticker=np.asarray(rows_rep["ticker"]), fold=np.asarray(rows_rep["fold"]))
        row.update(status="RECOMPUTED", rows_identical_except_pred=same_rows, as_run=summary(rep, rows_rep, harness), recomputed=summary(rec, rows_rec, harness), seconds=time.perf_counter() - t0)
        out.append(row)
    return out


def run_run(args: argparse.Namespace) -> int:
    env()
    plan = json.loads((SCRATCH / "n8_plan.json").read_text(encoding="utf-8"))
    done_path = SCRATCH / "n8_results.jsonl"
    done, used = set(), 0.0
    if done_path.is_file():
        for text in done_path.read_text(encoding="utf-8").splitlines():
            r = json.loads(text)
            done.add((r["file"], r["line"]))
            used += float(r.get("seconds") or 0.0) + float(r.get("reproduction_seconds") or 0.0)
    groups: dict[str, list[dict[str, Any]]] = {}
    for t in plan["tasks"]:
        if (t["file"], t["line"]) not in done:
            groups.setdefault(json.dumps([t["priority"], t["dataset"], t["input_set"]], sort_keys=True), []).append(t)

    def est(job: dict[str, Any]) -> float:
        return sum(2 * t["stored_seconds"] for t in job["tasks"])

    pending = sorted(({"tasks": ts} for ts in groups.values()), key=lambda j: (j["tasks"][0]["priority"], -est(j)))
    cap = args.max_cpu_hours * 3600
    print(f"N8 run: {sum(len(j['tasks']) for j in pending)} records in {len(pending)} jobs ({len(done)} already done, {used / 3600:.2f} CPU h used); cap {args.max_cpu_hours} CPU h", flush=True)
    inflight: dict[Any, dict[str, Any]] = {}
    n_done = 0
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers, initializer=worker_init) as ex, open(done_path, "a", encoding="utf-8") as fh:
        while pending or inflight:
            while pending and len(inflight) < args.workers and used + sum(est(j) for j in inflight.values()) + est(pending[0]) <= cap:
                job = pending.pop(0)
                inflight[ex.submit(n8_group, job)] = job
            if not inflight:
                break
            finished, _ = concurrent.futures.wait(list(inflight), return_when=concurrent.futures.FIRST_COMPLETED)
            for f in finished:
                inflight.pop(f)
                rows = f.result()
                for r in rows:
                    used += float(r.get("seconds") or 0.0) + float(r.get("reproduction_seconds") or 0.0)
                    fh.write(json.dumps(C.clean(r), sort_keys=True, allow_nan=False) + "\n")
                fh.flush()
                n_done += 1
                st: dict[str, int] = {}
                for r in rows:
                    st[r["status"]] = st.get(r["status"], 0) + 1
                print(f"  n8 job {n_done} p{rows[0].get('priority', '?')} {rows[0]['dataset']} {rows[0]['input_set']['features']}: {st}; {used / 3600:.2f} CPU h used", flush=True)
    skipped = [{k: t[k] for k in ("file", "line", "task_id", "block", "dataset", "d", "priority", "stored_seconds")} for j in pending for t in j["tasks"]]
    C.save_scratch("n8_not_run.json", {"created_utc": C.utc(), "cap_cpu_hours": args.max_cpu_hours, "used_cpu_hours": used / 3600, "n_not_run": len(skipped), "reason": "NOT RUN (CPU budget): the brief caps N8 at about 6 CPU hours; jobs ran in priority order", "tasks": skipped})
    print(f"N8 run done: {used / 3600:.2f} CPU h used (sum of per-record times); {len(skipped)} records not run under the cap")
    return 0


# --------------------------------------------------------------------------------------------------------------------
# evaluate (PR-6.5, fixed before any N8 number was read)
# --------------------------------------------------------------------------------------------------------------------


def margin(cv_as_run: float) -> float:
    return max(0.005, 0.1 * abs(cv_as_run))


def rank_order(fold_r2: list[float]) -> list[int]:
    return sorted(range(len(fold_r2)), key=lambda i: fold_r2[i])


def cell_changes(r: dict[str, Any]) -> dict[str, Any]:
    a, b = r["as_run"], r["recomputed"]
    out: dict[str, Any] = {}
    if a["blow_up"] or b["blow_up"]:
        out["rule"] = "blow-up cell: A.6 outcome, a fold crossing -1, the five folds' rank order (PR-6.5)"
        out["a6_flip"] = a["a6"]["skill_pr39"] != b["a6"]["skill_pr39"]
        out["fold_crosses_minus1"] = [i for i, (x, y) in enumerate(zip(a["fold_r2"], b["fold_r2"])) if (x < -1.0) != (y < -1.0)]
        out["rank_order_changed"] = rank_order(a["fold_r2"]) != rank_order(b["fold_r2"])
        out["changed"] = bool(out["a6_flip"] or out["fold_crosses_minus1"] or out["rank_order_changed"])
        return out
    mg = margin(a["cv_r2"])
    d_cv = b["cv_r2"] - a["cv_r2"]
    d_pool = None if None in (a["pooled_r2_os_vs_trainmean"], b["pooled_r2_os_vs_trainmean"]) else b["pooled_r2_os_vs_trainmean"] - a["pooled_r2_os_vs_trainmean"]
    pool_mg = None if a["pooled_r2_os_vs_trainmean"] is None else margin(a["pooled_r2_os_vs_trainmean"])
    out.update(rule="(c): cv_r2 or pooled R2 against the train mean moves by more than max(0.005, 0.1 |as run|), or crosses 0", cv_r2_delta=d_cv, cv_r2_margin=mg, cv_r2_moved=abs(d_cv) > mg, cv_r2_crosses_0=(a["cv_r2"] > 0) != (b["cv_r2"] > 0), pooled_delta=d_pool, pooled_margin=pool_mg, pooled_moved=bool(d_pool is not None and abs(d_pool) > pool_mg), pooled_crosses_0=None if d_pool is None else (a["pooled_r2_os_vs_trainmean"] > 0) != (b["pooled_r2_os_vs_trainmean"] > 0), a6_flip_single_dataset=a["a6"]["skill_pr39"] != b["a6"]["skill_pr39"])
    out["changed"] = bool(out["cv_r2_moved"] or out["cv_r2_crosses_0"] or out["pooled_moved"] or out["pooled_crosses_0"])
    return out


def sweep_means(file: str, block: str, recomputed: dict[tuple[str, int], dict[str, Any]]) -> dict[str, Any]:
    """Per proto variant: d -> (12-dataset mean cv_r2 as run, recomputed), per-dataset values, dm_t means, counts."""
    variants: dict[str, dict[int, dict[str, Any]]] = {}
    with gzip.open(STUDY / "results" / f"{file}.jsonl.gz", "rt", encoding="utf-8") as fh:
        for line, text in enumerate(fh):
            rec = json.loads(text)
            if (rec.get("tags") or {}).get("block") != block:
                continue
            cfg = rec["cfg"]
            var = json.dumps({k: v for k, v in (cfg.get("proto") or {}).items()}, sort_keys=True)
            d = int(cfg["d"])
            slot = variants.setdefault(var, {}).setdefault(d, {"as_run": {}, "recomputed": {}, "dm_as_run": {}, "dm_recomputed": {}})
            key = (f"results/{file}.jsonl.gz", line)
            slot["as_run"][rec["dataset"]] = rec["result"]["cv_r2"]
            slot["dm_as_run"][rec["dataset"]] = rec["result"]["pooled"]["dm_t_vs_trainmean"]
            r = recomputed.get(key)
            if r is not None and r.get("status") == "RECOMPUTED":
                slot["recomputed"][rec["dataset"]] = r["recomputed"]["cv_r2"]
                slot["dm_recomputed"][rec["dataset"]] = r["recomputed"]["dm"]["harness"]["dm_t"]
            else:
                slot["recomputed"][rec["dataset"]] = rec["result"]["cv_r2"]
                slot["dm_recomputed"][rec["dataset"]] = rec["result"]["pooled"]["dm_t_vs_trainmean"]
            slot.setdefault("n_recomputed", 0)
            slot["n_recomputed"] += int(r is not None and r.get("status") == "RECOMPUTED")
    def mean_nn(values: list[Any]) -> float | None:  # a dm_t is None where the HAC variance is not positive
        present = [v for v in values if v is not None]
        return sum(present) / len(present) if present else None

    out = {}
    for var, by_d in variants.items():
        rows = []
        for d in sorted(by_d):
            s = by_d[d]
            ds = sorted(s["as_run"])
            rows.append({"d": d, "n_datasets": len(ds), "n_recomputed": s.get("n_recomputed", 0), "mean_as_run": sum(s["as_run"][k] for k in ds) / len(ds), "mean_recomputed": sum(s["recomputed"][k] for k in ds) / len(ds), "dm_mean_as_run": mean_nn([s["dm_as_run"][k] for k in ds]), "dm_mean_recomputed": mean_nn([s["dm_recomputed"][k] for k in ds]), "dm_n_none": [sum(s["dm_as_run"][k] is None for k in ds), sum(s["dm_recomputed"][k] is None for k in ds)], "per_dataset_as_run": s["as_run"], "per_dataset_recomputed": s["recomputed"]})
        out[var] = rows
    return out


def trend_checks(label: str, variants: dict[str, list[dict[str, Any]]], recomputed_d: set[int], stated_direction: dict[tuple[int, int], str]) -> list[dict[str, Any]]:
    checks = []
    for var, rows in variants.items():
        a_arg = max(rows, key=lambda r: r["mean_as_run"])["d"]
        b_arg = max(rows, key=lambda r: r["mean_recomputed"])["d"]
        checks.append({"sweep": label, "variant": var, "check": "(b) the 12-dataset mean's argmax over d", "as_run": a_arg, "recomputed": b_arg, "changed": a_arg != b_arg})
        for r1, r2 in zip(rows, rows[1:]):
            if r1["d"] not in recomputed_d and r2["d"] not in recomputed_d:
                continue
            da = r2["mean_as_run"] - r1["mean_as_run"]
            db = r2["mean_recomputed"] - r1["mean_recomputed"]
            mg_a = margin(r1["mean_as_run"])
            stated = stated_direction.get((r1["d"], r2["d"]))
            sign_change = (da > 0) != (db > 0)
            applies = stated is not None and abs(da) > mg_a and abs(db) > mg_a
            checks.append({"sweep": label, "variant": var, "check": f"(b) sign of the d {r1['d']} -> {r2['d']} difference", "study_states_direction": stated, "as_run": da, "recomputed": db, "margin": mg_a, "sign_changed": sign_change, "changed": bool(applies and sign_change), "note": None if stated else "the study states no direction for this difference: its sign carries no statement"})
        for r in rows:
            if r["d"] in recomputed_d:
                mg = margin(r["mean_as_run"])
                moved = abs(r["mean_recomputed"] - r["mean_as_run"]) > mg
                cross = (r["mean_as_run"] > 0) != (r["mean_recomputed"] > 0)
                checks.append({"sweep": label, "variant": var, "check": f"(c) the 12-dataset mean at d {r['d']}", "as_run": r["mean_as_run"], "recomputed": r["mean_recomputed"], "margin": mg, "moved": moved, "crosses_0": cross, "changed": bool(moved or cross)})
    return checks


def run_evaluate(_: argparse.Namespace) -> int:
    env()
    t0 = C.cpu_seconds()
    results = [json.loads(x) for x in (SCRATCH / "n8_results.jsonl").read_text(encoding="utf-8").splitlines()]
    plan = json.loads((SCRATCH / "n8_plan.json").read_text(encoding="utf-8"))
    by_key = {(r["file"], r["line"]): r for r in results}
    status: dict[str, int] = {}
    for r in results:
        status[r["status"]] = status.get(r["status"], 0) + 1
    cells = []
    for r in results:
        if r["status"] == "RECOMPUTED":
            # compact (the repository refuses files over 1,000 KB): dm_t at [the harness's lag, 15, 30]; A.6 as
            # [harness lag, lag 15, lag 30, PR-3.9 outcome]; the cell's input set and task id follow from file and line
            cells.append({"file": r["file"].split("/")[-1].removesuffix(".jsonl.gz"), "line": r["line"], "block": r["block"], "dataset": r["dataset"], "d": r["d"], "theta_cfg": r["theta_cfg"], "cv_r2_as_run": r["as_run"]["cv_r2"], "cv_r2_recomputed": r["recomputed"]["cv_r2"], "pooled_as_run": r["as_run"]["pooled_r2_os_vs_trainmean"], "pooled_recomputed": r["recomputed"]["pooled_r2_os_vs_trainmean"], "dm_as_run": [r["as_run"]["dm"][k]["dm_t"] for k in ("harness", "lag15", "lag30")], "dm_recomputed": [r["recomputed"]["dm"][k]["dm_t"] for k in ("harness", "lag15", "lag30")], "a6_as_run": [r["as_run"]["a6"][k] for k in ("harness_lag", "lag15", "lag30", "skill_pr39")], "a6_recomputed": [r["recomputed"]["a6"][k] for k in ("harness_lag", "lag15", "lag30", "skill_pr39")], "fold_r2_as_run": r["as_run"]["fold_r2"], "fold_r2_recomputed": r["recomputed"]["fold_r2"], "change": cell_changes(r)})
    recomputed_d = {r["d"] for r in results if r["status"] == "RECOMPUTED"}
    # the directions the study states for consecutive-d differences (PR-6.5 (b)); C.2's ridge-1.0 sweep states none
    stated = {
        "F.2 d sweep on volatility (g03 vol-d)": {pair: "down (past the optimum in d 2 to 8: DECISION_RULES.md addendum)" for pair in ((8, 12), (12, 16), (16, 24), (24, 32))},
    }
    trends, sweeps = [], {}
    for label, (file, block) in D_SWEEPS.items():
        variants = sweep_means(file, block, by_key)
        sweeps[label] = variants
        trends.extend(trend_checks(label, variants, recomputed_d, stated.get(label, {})))
    # the stated comparisons and counts that involve d 24 or d 32 (PR-6.5 (b)'s list, and E.2's)
    statements = []
    f2 = next(iter(sweeps["F.2 d sweep on volatility (g03 vol-d)"].values()))
    by_d = {r["d"]: r for r in f2}
    if 32 in by_d and 1 in by_d:
        statements.append({"statement": "F.2: `dm_t` falls from +3.86 at d 1 to +2.67 at d 32", "as_run": [by_d[1]["dm_mean_as_run"], by_d[32]["dm_mean_as_run"]], "recomputed": [by_d[1]["dm_mean_recomputed"], by_d[32]["dm_mean_recomputed"]], "changed": (by_d[32]["dm_mean_recomputed"] < by_d[1]["dm_mean_recomputed"]) != (by_d[32]["dm_mean_as_run"] < by_d[1]["dm_mean_as_run"])})
        aapl = sorted(k for k in by_d[32]["per_dataset_as_run"] if k.startswith("aapl"))
        cnt_a = sum(by_d[32]["per_dataset_as_run"][k] > 0 for k in aapl)
        cnt_b = sum(by_d[32]["per_dataset_recomputed"][k] > 0 for k in aapl)
        mean_a = sum(by_d[32]["per_dataset_as_run"][k] for k in aapl) / len(aapl)
        mean_b = sum(by_d[32]["per_dataset_recomputed"][k] for k in aapl) / len(aapl)
        pools = {}
        for u in ("megacap5", "sector5"):
            ks = [k for k in by_d[32]["per_dataset_as_run"] if k.startswith(u)]
            pools[u] = {"as_run": sum(by_d[32]["per_dataset_as_run"][k] for k in ks) / len(ks), "recomputed": sum(by_d[32]["per_dataset_recomputed"][k] for k in ks) / len(ks)}
        statements.append({"statement": "F.2: At d 32 AAPL drops to -0.0108 (2 of 4 datasets > 0) while the pools hold +0.105 and +0.113", "as_run": {"aapl_mean": mean_a, "aapl_count_gt0": cnt_a, "pools": {u: v["as_run"] for u, v in pools.items()}}, "recomputed": {"aapl_mean": mean_b, "aapl_count_gt0": cnt_b, "pools": {u: v["recomputed"] for u, v in pools.items()}}, "changed": bool(cnt_a != cnt_b or abs(mean_b - mean_a) > margin(mean_a) or any(abs(v["recomputed"] - v["as_run"]) > margin(v["as_run"]) for v in pools.values()))})
        if 16 in by_d:
            best_a = {k: max(by_d[dd]["per_dataset_as_run"][k] for dd in (2, 3, 4, 6, 8) if dd in by_d) for k in by_d[16]["per_dataset_as_run"]}
            cnt = sum(by_d[16]["per_dataset_recomputed"][k] < best_a[k] for k in best_a)
            statements.append({"statement": "F.2: d 16 scores below the best of d 2 to 8 on 12 of 12 datasets", "as_run": sum(by_d[16]["per_dataset_as_run"][k] < best_a[k] for k in best_a), "recomputed": cnt, "changed": cnt != sum(by_d[16]["per_dataset_as_run"][k] < best_a[k] for k in best_a), "note": "d 2 to 8 as run (not recomputed); d 16 recomputed only if its cells are DEFECT"})
    for label, text in (("S4 d grid (g04 guard-d-linear-gcv)", "E.2: the guard pair (const_guard + null_abstain) ranges from -0.058 (d 24) to -234.9 (d 2) across the d axis"), ("S4b d grid (g05 clamp-d-linear-gcv)", "E.2: clamp + const_guard + null_abstain ranges from -0.036 (d 24) to -40.65 (d 1) across the d axis")):
        want = '{"const_guard": 1e-08, "null_abstain": true}' if "S4 " in label else '{"clamp": true, "const_guard": 1e-08, "null_abstain": true}'
        rows = sweeps[label].get(want)
        if rows:
            a_best = max(rows, key=lambda r: r["mean_as_run"])
            b_best = max(rows, key=lambda r: r["mean_recomputed"])
            a_worst = min(rows, key=lambda r: r["mean_as_run"])
            b_worst = min(rows, key=lambda r: r["mean_recomputed"])
            statements.append({"statement": text, "as_run": {"best": [a_best["d"], a_best["mean_as_run"]], "worst": [a_worst["d"], a_worst["mean_as_run"]]}, "recomputed": {"best": [b_best["d"], b_best["mean_recomputed"]], "worst": [b_worst["d"], b_worst["mean_recomputed"]]}, "changed": bool(a_best["d"] != b_best["d"] or a_worst["d"] != b_worst["d"] or abs(b_best["mean_recomputed"] - a_best["mean_as_run"]) > margin(a_best["mean_as_run"]))})
    pair = {r["d"]: r for r in sweeps["S4 d grid (g04 guard-d-linear-gcv)"].get('{"const_guard": 1e-08, "null_abstain": true}', [])}
    trio = {r["d"]: r for r in sweeps["S4b d grid (g05 clamp-d-linear-gcv)"].get('{"clamp": true, "const_guard": 1e-08, "null_abstain": true}', [])}
    if pair and trio:
        beats_a = sum(trio[d]["mean_as_run"] > pair[d]["mean_as_run"] for d in trio if d in pair)
        beats_b = sum(trio[d]["mean_recomputed"] > pair[d]["mean_recomputed"] for d in trio if d in pair)
        statements.append({"statement": "E.2: all three together beat the pair on every d row (part of 'beat the pair on 14 of the 20 rows')", "as_run": f"{beats_a} of {len(trio)} d rows", "recomputed": f"{beats_b} of {len(trio)} d rows", "changed": beats_a != beats_b})
    c2 = next(iter(sweeps["C.2 d sweep, RFF ridge 1.0 (S1 d-rff-r1)"].values()))
    lo_a, hi_a = min(r["mean_as_run"] for r in c2), max(r["mean_as_run"] for r in c2)
    lo_b, hi_b = min(r["mean_recomputed"] for r in c2), max(r["mean_recomputed"] for r in c2)
    statements.append({"statement": "C.2: d 1 to 32: -0.070 to -0.101, d 1 best, no monotone pattern", "as_run": {"range": [lo_a, hi_a], "best_d": max(c2, key=lambda r: r["mean_as_run"])["d"]}, "recomputed": {"range": [lo_b, hi_b], "best_d": max(c2, key=lambda r: r["mean_recomputed"])["d"]}, "changed": bool(max(c2, key=lambda r: r["mean_as_run"])["d"] != max(c2, key=lambda r: r["mean_recomputed"])["d"] or abs(lo_b - lo_a) > margin(lo_a) or abs(hi_b - hi_a) > margin(hi_a))})
    # (c) on every 12-dataset mean a recomputed record enters (DECISION_RULES.md addendum): each results file's
    # records grouped by (block, configuration without the dataset)
    group_means = []
    for file in sorted({r["file"] for r in results if r["status"] == "RECOMPUTED"}):
        name = file.split("/")[-1].removesuffix(".jsonl.gz")
        mgroups: dict[str, dict[str, Any]] = {}
        with gzip.open(STUDY / "results" / f"{name}.jsonl.gz", "rt", encoding="utf-8") as fh:
            for line, text in enumerate(fh):
                rec = json.loads(text)
                gk = json.dumps({"block": (rec.get("tags") or {}).get("block"), "cfg": rec["cfg"]}, sort_keys=True)
                g = mgroups.setdefault(gk, {"as_run": [], "recomputed": [], "pool_as_run": [], "pool_recomputed": [], "n_recomputed": 0, "datasets": []})
                rr = by_key.get((file, line))
                g["datasets"].append(rec["dataset"])
                g["as_run"].append(rec["result"]["cv_r2"])
                g["pool_as_run"].append(rec["result"]["pooled"]["r2_os_vs_trainmean"])
                if rr is not None and rr.get("status") == "RECOMPUTED":
                    g["recomputed"].append(rr["recomputed"]["cv_r2"])
                    g["pool_recomputed"].append(rr["recomputed"]["pooled_r2_os_vs_trainmean"])
                    g["n_recomputed"] += 1
                else:
                    g["recomputed"].append(rec["result"]["cv_r2"])
                    g["pool_recomputed"].append(rec["result"]["pooled"]["r2_os_vs_trainmean"])
        for gk, g in mgroups.items():
            if not g["n_recomputed"] or len(g["datasets"]) < 2:
                continue
            ma, mb = sum(g["as_run"]) / len(g["as_run"]), sum(g["recomputed"]) / len(g["recomputed"])
            pa, pb = sum(g["pool_as_run"]) / len(g["pool_as_run"]), sum(g["pool_recomputed"]) / len(g["pool_recomputed"])
            mg, pmg = margin(ma), margin(pa)
            ch = bool(abs(mb - ma) > mg or (ma > 0) != (mb > 0) or abs(pb - pa) > pmg or (pa > 0) != (pb > 0))
            group_means.append({"file": file, "group": json.loads(gk), "n_datasets": len(g["datasets"]), "n_recomputed": g["n_recomputed"], "mean_as_run": ma, "mean_recomputed": mb, "margin": mg, "moved": abs(mb - ma) > mg, "crosses_0": (ma > 0) != (mb > 0), "pooled_mean_as_run": pa, "pooled_mean_recomputed": pb, "pooled_margin": pmg, "pooled_moved": abs(pb - pa) > pmg, "pooled_crosses_0": (pa > 0) != (pb > 0), "changed": ch})
    changed_means = [g for g in group_means if g["changed"]]
    crosses = [c for c in cells if c["change"].get("cv_r2_crosses_0") or c["change"].get("pooled_crosses_0")]
    statements.append({"statement": "C.1 / C.2 / I.1: none has cv_r2 > 0; the pooled R2 against the train mean approaches 0 from below and never crosses it (where the recomputed cells enter those statements)", "as_run": "see cells", "recomputed": f"{len(crosses)} recomputed cells cross 0 in cv_r2 or pooled R2", "changed": bool(crosses), "cells": [(c["file"], c["line"], c["dataset"], c["d"]) for c in crosses]})
    changed_cells = [c for c in cells if c["change"]["changed"]]
    changed_trends = [t for t in trends if t["changed"]]
    changed_statements = [s for s in statements if s["changed"]]
    doc = C.header(
        "N8",
        "the impact of the numerics DEFECT: every study cell whose (d, theta) N3 / N4 / N7 grade DEFECT, reproduced bit for bit through the eigen route and recomputed with the reference memory (PR-6.5)",
        [
            "PR-6.5 verbatim in effect: reproduction against the stored fold r2 bit for bit (else NOT REPRODUCED, excluded); a statement changes on (a) an A.6 confirmation outcome flip (PR-3.9: skill = pooled R2 vs train mean > 0 and dm_t > 2 at the harness's lag AND at lag 15), (b) a d trend's 12-dataset-mean argmax moving, a consecutive-d sign change where the study states the direction and both differences exceed (c)'s margin, or a stated comparison / count involving a recomputed d changing, (c) a cell's cv_r2 or a 12-dataset mean (pooled R2 against the train mean likewise) moving by more than max(0.005, 0.1 |as run|) or crossing 0; blow-up cells (a fold r2 < -1) by A.6 outcome, a fold crossing -1 or the folds' rank order",
            "the reference memory: float64 step-by-step zero-order hold, the model's drive, Abar / Bbar per distinct gap from N3's mpmath reference (correctly rounded), roll-out order A (N4: within 4e-15 normwise of the exact reference); the harness's own run_crossval (fast path) with only the memory block replaced",
            "the study's stated d directions read here: F.2 (the decline past the optimum in d 2 to 8 to d 16 and 32); C.2 states 'no monotone pattern', so its consecutive signs carry no statement; S4 / S4b state the d axis's best and worst rows",
        ],
    )
    doc["script"] = {"path": str(Path(__file__).resolve().relative_to(REPO)), "sha256": SCRIPT_SHA256_AT_LOAD, "hashed": "at module load (the code that ran)"}
    doc["script_shared"] = {"path": str(CHECKS.relative_to(REPO)), "sha256": C.SCRIPT_SHA256_AT_LOAD, "role": "env(), the reference roll-out and the output helpers"}
    doc.update(result={"plan": {k: plan[k] for k in ("n_tasks", "n_brief_mandated_extra", "n_groups", "by_d", "by_file", "cpu_estimate_seconds")}, "status_counts": status, "not_reproduced": [(r["file"], r["line"], r["dataset"]) for r in results if r["status"] == "NOT REPRODUCED"], "n_cells_changed_c": len(changed_cells), "changed_cells": [{k: c[k] for k in ("file", "line", "dataset", "d", "theta_cfg", "block", "cv_r2_as_run", "cv_r2_recomputed")} | {"change": c["change"]} for c in changed_cells], "trend_checks": trends, "changed_trends": changed_trends, "statements": statements, "changed_statements": changed_statements, "group_means_c": group_means, "changed_group_means": changed_means, "second_path_duplicate": json.loads((SCRATCH / "n8_duplicate.json").read_text(encoding="utf-8")) if (SCRATCH / "n8_duplicate.json").is_file() else None, "not_run_under_cap": json.loads((SCRATCH / "n8_not_run.json").read_text(encoding="utf-8")) if (SCRATCH / "n8_not_run.json").is_file() else None, "decision_rules_file": {"path": "tmp/reeval/l0n/DECISION_RULES.md", "sha256": sha256_file(SCRATCH / "DECISION_RULES.md"), "text": (SCRATCH / "DECISION_RULES.md").read_text(encoding="utf-8")}, "any_study_statement_changes": bool(changed_trends or changed_statements or changed_cells or changed_means), "sweeps": sweeps, "cells": cells}, cpu_seconds=C.cpu_seconds() - t0)
    C.write_output("n8_recompute.json", doc, compact=True)
    print(f"N8: {status}; cells changed by (c): {len(changed_cells)}; trends changed: {len(changed_trends)}; statements changed: {len(changed_statements)}; 12-dataset means changed: {len(changed_means)} of {len(group_means)}")
    for s in statements:
        print(f"  {'CHANGED' if s['changed'] else 'same   '} {s['statement'][:110]} | as run {s['as_run']} | recomputed {s['recomputed']}"[:400])
    return 0


DUP_TOL_ABS, DUP_TOL_REL = 1e-8, 1e-6  # fixed before the duplicate ran: |fold r2 (slow path) - fold r2 (fast path)| <= 1e-8 + 1e-6 |r2|


def run_duplicate(_: argparse.Namespace) -> int:
    """N8's second path: the model's own fit / predict (harness.run_crossval, slow path) with
    VariableStepLMUMemory.rollout_batch replaced by a reference trajectory (column-form roll-out, scipy expm matrices
    where dt/theta <= 1, N3's mpmath matrices above), against the fast path's recomputation. Selection rule (fixed
    before running): on AAPL datasets (small enough for full trajectories), the first RECOMPUTED record by (file, line)
    without a fold r2 below -1, at each d in {16, 24, 32}."""
    env()
    harness, _arch = C.harness_and_archive()
    from juniper_recurrence_model.units import lmu_varstep

    results = [json.loads(x) for x in (SCRATCH / "n8_results.jsonl").read_text(encoding="utf-8").splitlines()]
    chosen = []
    for d in (16, 24, 32):
        cands = sorted((r for r in results if r["status"] == "RECOMPUTED" and r["d"] == d and r["dataset"].startswith("aapl") and min(r["recomputed"]["fold_r2"]) >= -1.0 and min(r["as_run"]["fold_r2"]) >= -1.0), key=lambda r: (r["file"], r["line"]))
        if cands:
            chosen.append(cands[0])
    mats_cache: dict[str, Any] = {}

    def ref_traj(self: Any, u: Any, dt: Any) -> Any:
        u = np.asarray(u, dtype=float)
        if u.ndim == 2:
            u = u[:, :, None]
        dt = np.asarray(dt, dtype=float)
        n, T, F = u.shape
        gaps = sorted({float(g) for g in np.unique(dt[:, 1:])})
        mA = C.ref_mats_f64(self.d, gaps, self.theta, mats_cache)
        sp = C.scipy_mats_f64(self.d, gaps, self.theta)
        mats = {g: (sp[g] if (g == 0.0 or g / self.theta <= 1.0) else mA[g]) for g in gaps}
        out = np.zeros((n, T, F, self.d))
        S = np.zeros((n, F, self.d))
        for k in range(1, T):
            for g in np.unique(dt[:, k]):
                g = float(g)
                idx = np.nonzero(dt[:, k] == g)[0]
                if g != 0.0:
                    A, B = mats[g]
                    S[idx] = np.matmul(A, S[idx].transpose(0, 2, 1)).transpose(0, 2, 1) + u[idx, k - 1, :][:, :, None] * B[None, None, :]
            out[:, k] = S
        return out

    reg = C.study_registry()
    rows = []
    original = lmu_varstep.VariableStepLMUMemory.rollout_batch
    try:
        lmu_varstep.VariableStepLMUMemory.rollout_batch = ref_traj
        for r in chosen:
            t0 = time.perf_counter()
            arrays = harness.load_arrays(reg[r["dataset"]]["path"])
            slow = json.loads(json.dumps(harness.run_crossval(arrays, r["cfg"])))
            fast = r["recomputed"]["fold_r2"]
            diffs = [abs(a - b) for a, b in zip(slow["fold_r2"], fast)]
            ok = all(abs(a - b) <= DUP_TOL_ABS + DUP_TOL_REL * abs(b) for a, b in zip(slow["fold_r2"], fast))
            rows.append({"file": r["file"], "line": r["line"], "dataset": r["dataset"], "d": r["d"], "block": r["block"], "fast_path_recomputed_fold_r2": fast, "slow_path_reference_fold_r2": slow["fold_r2"], "max_abs_diff": max(diffs), "within_tolerance": ok, "cv_r2_fast": r["recomputed"]["cv_r2"], "cv_r2_slow": slow["cv_r2"], "seconds": time.perf_counter() - t0})
            print(f"  dup {r['dataset']} d={r['d']} {r['block']}: max |diff| {max(diffs):.3g} {'OK' if ok else 'OUT OF TOLERANCE'}", flush=True)
    finally:
        lmu_varstep.VariableStepLMUMemory.rollout_batch = original
    C.save_scratch("n8_duplicate.json", {"created_utc": C.utc(), "scripts": {"n8": SCRIPT_SHA256_AT_LOAD, "checks": C.SCRIPT_SHA256_AT_LOAD}, "tolerance": f"|slow - fast| <= {DUP_TOL_ABS:g} + {DUP_TOL_REL:g} |fast| per fold r2 (fixed before running)", "rows": rows, "all_within_tolerance": all(x["within_tolerance"] for x in rows)})
    print(f"N8 duplicate: {sum(x['within_tolerance'] for x in rows)} of {len(rows)} within tolerance")
    return 0


COMMANDS = {"plan": run_plan, "run": run_run, "evaluate": run_evaluate, "duplicate": run_duplicate}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").strip().split("\n")[0])
    parser.add_argument("command", choices=sorted(COMMANDS))
    parser.add_argument("--workers", type=int, default=MAX_WORKERS, help=f"worker processes (at most {MAX_WORKERS})")
    parser.add_argument("--max-cpu-hours", type=float, default=6.0, help="run: stop submitting jobs once the per-record CPU time used plus the in-flight estimate would pass this (the brief: about 6)")
    args = parser.parse_args(argv)
    if not 1 <= args.workers <= MAX_WORKERS:
        parser.error(f"--workers must be 1..{MAX_WORKERS}")
    return COMMANDS[args.command](args)


if __name__ == "__main__":
    raise SystemExit(main())
