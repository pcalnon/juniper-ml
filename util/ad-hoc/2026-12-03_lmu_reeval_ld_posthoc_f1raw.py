#!/usr/bin/env python3
"""
POST HOC (decided at 2026-12-03T17:52Z, after the two F.1 anomaly cells' recomputations were read; not in the audit
note's Part 5.1 plan): complete F.1's raw-input volatility row (linear/gcv, d 16, theta auto, raw inputs, `previous`,
target |y|) on every development dataset LD's rulings touch, so that the study's D-mean for that row (its F.1:
cv_r2 -0.9341 on raw inputs) can be restated with the defective columns corrected or dropped. Same machinery and
arms as ``2026-12-03_lmu_reeval_ld_recompute.py`` (reproduction first, then corrected / ruled / placebo); the two
anomaly cells are not re-run here and are read from ``ld/recompute.json``.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line LD; POST HOC extension of PR-4.4's recomputations)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_ld_recompute.py; notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md (Part 5.2)

Usage (PYTHONDONTWRITEBYTECODE=1):
    /opt/miniforge3/envs/JuniperCascor1/bin/python -B util/ad-hoc/2026-12-03_lmu_reeval_ld_posthoc_f1raw.py
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve()
_spec = importlib.util.spec_from_file_location("lmu_reeval_ld_recompute", HERE.parent / "2026-12-03_lmu_reeval_ld_recompute.py")
assert _spec is not None and _spec.loader is not None
rec = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = rec
_spec.loader.exec_module(rec)
common, corr = rec.common, rec.corr
corr.common = common  # one activated helper instance: placebo_columns() calls load_harness() through it


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="POST HOC: F.1's raw-input row on every touched development dataset")
    ap.add_argument("--publish", action="store_true", help=common.PUBLISH_HELP)
    args = ap.parse_args(argv)
    out = common.output_dir(args.publish)
    rows_dir = str(rec.ROWS if args.publish else out / "rows")
    rec._init_worker(rows_dir)
    H = rec._W["H"]
    rl = json.loads((common.OUT_DIR / "rulings_and_corrections.json").read_text(encoding="utf-8"))
    done = set(corr.ANOMALY["f1raw"])
    touched = [n for n in corr.DEV if n not in done and any(v["ruling"] != "USABLE" for v in rl["rulings"][n]["columns"].values())]
    tasks = []
    for name in touched:
        excluded = [c for c, v in rl["rulings"][name]["columns"].items() if v["ruling"] == "EXCLUDED"]
        base = {"dataset": name, "row": "f1raw", "cfg": corr.CELLS["f1raw"]}
        tasks.append({**base, "id": f"f1raw__{name}__asrun", "arm": "asrun"})
        if excluded:
            placebo = corr.placebo_columns(name, corr.CELLS["f1raw"], excluded)["placebo_drops"]
            tasks.append({**base, "id": f"f1raw__{name}__ruled", "arm": "ruled", "drop": excluded})
            tasks.append({**base, "id": f"f1raw__{name}__placebo", "arm": "placebo", "drop": placebo})
        else:
            tasks.append({**base, "id": f"f1raw__{name}__corrected", "arm": "corrected"})
    stored = rec.stored_index(H.PROTO_DEFAULTS)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=4, initializer=rec._init_worker, initargs=(rows_dir,)) as pool:
        asrun = list(pool.map(rec.run_task, [t for t in tasks if t["arm"] == "asrun"]))
        other = list(pool.map(rec.run_task, [t for t in tasks if t["arm"] != "asrun"]))
    for r in asrun:
        cands = stored.get((r["dataset"], rec._norm(r["cfg"], H.PROTO_DEFAULTS)), [])
        r["stored"] = cands
        r["reproduced"] = bool(cands) and all(s["fold_r2"] == r["fold_r2"] for s in cands)
    results = {r["id"]: r for r in asrun + other}
    prior = json.loads((common.OUT_DIR / "recompute.json").read_text(encoding="utf-8"))["results"]
    for name in done:
        for arm in ("asrun", "corrected", "ruled", "placebo"):
            k = f"f1raw__{name}__{arm}"
            if k in prior:
                results[k] = prior[k]
    per, before, after = {}, [], []
    for name in corr.DEV:
        a = results.get(f"f1raw__{name}__asrun")
        if a is None:
            s = stored[(name, rec._norm(corr.CELLS["f1raw"], H.PROTO_DEFAULTS))][0]
            per[name] = {"touched": False, "cv_r2": [s["cv_r2"], s["cv_r2"]], "r2_vs_tm": [s["r2_vs_tm"], s["r2_vs_tm"]]}
        else:
            b = results.get(f"f1raw__{name}__corrected") or results[f"f1raw__{name}__ruled"]
            p = results.get(f"f1raw__{name}__placebo")
            per[name] = {"touched": True, "reproduced": a["reproduced"], "cv_r2": [a["cv_r2"], b["cv_r2"]], "r2_vs_tm": [a["r2_vs_tm"], b["r2_vs_tm"]], "fold_r2": [a["fold_r2"], b["fold_r2"]],
                         "placebo": None if p is None else {"cv_r2": p["cv_r2"], "r2_vs_tm": p["r2_vs_tm"]}}
        before.append(per[name]["cv_r2"][0])
        after.append(per[name]["cv_r2"][1])
    summary = {"mean_cv_r2_D_before": sum(before) / len(before), "mean_cv_r2_D_after": sum(after) / len(after),
               "mean_r2_vs_tm_D_before": sum(per[n]["r2_vs_tm"][0] for n in corr.DEV) / 12, "mean_r2_vs_tm_D_after": sum(per[n]["r2_vs_tm"][1] for n in corr.DEV) / 12,
               "datasets_r2_vs_tm_gt0_before": sum(per[n]["r2_vs_tm"][0] > 0 for n in corr.DEV), "datasets_r2_vs_tm_gt0_after": sum(per[n]["r2_vs_tm"][1] > 0 for n in corr.DEV),
               "n_new_cross_validations": len(tasks), "n_new_asrun_reproduced": sum(bool(r["reproduced"]) for r in asrun), "n_new_asrun": len(asrun)}
    payload = {"what": "POST HOC: F.1's raw-input volatility row on every touched development dataset, as-run (reproduced) and with LD's rulings applied", "posthoc": True,
               "summary": summary, "per_dataset": per, "results": {k: v for k, v in results.items() if k.split("__")[1] not in done}, "wall_seconds": time.time() - t0,
               "cpu_seconds_workers": sum(r["cpu_seconds"] for r in asrun + other)}
    digest = common.write_json(out / "recompute_posthoc_f1raw.json", payload, common.provenance(rec._W["record"], __file__, {"recompute_json_sha256": common.sha256_file(common.OUT_DIR / "recompute.json")}))
    print(json.dumps(summary, indent=1))
    print("recompute_posthoc_f1raw.json", digest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
