"""Task-id integrity, code fingerprints per results file, grid coverage with and without resolve_by_grid."""
import collections
import hashlib
import json
import os
import sys

sys.path.insert(0, "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver/tmp/validation-laneC")
from hload import REPORTS, ROOT, load_script, registry, results  # noqa: E402

A = load_script("2026-12-01_lmu_equities_analyze.py", "lmu_analyze")
reg = registry()
with open(os.path.join(REPORTS, "datasets_confirmation.json")) as fh:
    reg_c = json.load(fh)
cur_sha = hashlib.sha256(open(os.path.join(ROOT, "util/ad-hoc/2026-12-01_lmu_equities_harness.py"), "rb").read()).hexdigest()
print("current harness sha256", cur_sha[:16])


def tid(checksum, cfg):
    return hashlib.sha256(json.dumps({"checksum": checksum, "cfg": cfg}, sort_keys=True).encode()).hexdigest()[:16]


FILES = [("s1_ofat.jsonl.gz", "g01_ofat_service_knobs.json", reg), ("g02_prototypes.jsonl.gz", "g02_prototypes.json", reg), ("g03_volatility_control_trends.jsonl.gz", "g03_volatility_control_trends.json", reg), ("g04_std_guard_abstain.jsonl.gz", "g04_std_guard_abstain.json", reg), ("g05_clamp.jsonl.gz", "g05_clamp.json", reg), ("g06_confirmation.jsonl.gz", "g06_confirmation.json", reg_c)]
for fname, gname, rg in FILES:
    recs = results(fname)
    bad_tid = sum(1 for r in recs if r.get("task_id") and tid(r["checksum"], r["cfg"]) != r["task_id"])
    shas = collections.Counter((r.get("fingerprint") or {}).get("harness_sha256", "")[:16] for r in recs)
    srcs = collections.Counter((r.get("fingerprint") or {}).get("source_tree_sha256", "")[:16] for r in recs)
    blas = collections.Counter((r.get("fingerprint") or {}).get("blas_threads") for r in recs)
    vers = collections.Counter(json.dumps({k: (r.get("fingerprint") or {}).get(k, {}).get("version") for k in ("juniper_recurrence_model", "juniper_recurrence", "juniper_model_core")}) for r in recs)
    ok = [r for r in recs if r.get("ok")]
    ids = collections.Counter(r["task_id"] for r in ok)
    # grid coverage, raw tags vs re-tagged
    with open(os.path.join(REPORTS, "grids", gname)) as fh:
        grid = json.load(fh)
    exp = A.expand_grid(grid)
    dsets = grid.get("datasets") or sorted(rg)
    n_grid = sum(len(grid.get("block_datasets", {}).get(t["block"], dsets)) for _, t in exp)
    have = {(r["tags"]["block"], r["dataset"], json.dumps(r["cfg"], sort_keys=True)) for r in ok}
    missing_raw = [(t["block"], ds) for cfg, t in exp for ds in grid.get("block_datasets", {}).get(t["block"], dsets) if (t["block"], ds, json.dumps(cfg, sort_keys=True)) not in have]
    retag = A.resolve_by_grid(recs, os.path.join(REPORTS, "grids", gname), os.path.join(REPORTS, "datasets.json" if rg is reg else "datasets_confirmation.json"))
    print(f"{fname}: records={len(recs)} ok={len(ok)} distinct_ids={len(ids)} dup_ids={sum(1 for v in ids.values() if v > 1)} bad_task_id={bad_tid} grid_tasks={n_grid} missing_under_raw_tags={len(missing_raw)} retagged={len(retag)}")
    print(f"    harness_sha256={dict(shas)} source_tree={dict(srcs)} blas={dict(blas)} versions={dict(vers)}")
    if missing_raw:
        print("    missing (raw tags) by block:", dict(collections.Counter(b for b, _ in missing_raw)))
