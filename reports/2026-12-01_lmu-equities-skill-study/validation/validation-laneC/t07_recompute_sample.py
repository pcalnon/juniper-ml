"""Recompute a stratified sample of stored sweep records with the CURRENT harness (sweep path, 1 BLAS thread) and
compare fold r2, pooled metrics and diagnostics exactly. Records were written by 4 earlier harness versions."""
import collections
import json
import multiprocessing as mp
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver/tmp/validation-laneC")
from hload import REPORTS, load_harness, registry, results  # noqa: E402

H = load_harness()

reg = registry()
with open(os.path.join(REPORTS, "datasets_confirmation.json")) as fh:
    reg_c = json.load(fh)
PER_BLOCK = int(sys.argv[1]) if len(sys.argv) > 1 else 3
rnd = random.Random(20261201)
tasks = []
for fname, rg in [("s1_ofat.jsonl.gz", reg), ("g02_prototypes.jsonl.gz", reg), ("g03_volatility_control_trends.jsonl.gz", reg), ("g04_std_guard_abstain.jsonl.gz", reg), ("g05_clamp.jsonl.gz", reg), ("g06_confirmation.jsonl.gz", reg_c)]:
    recs = [r for r in results(fname) if r.get("ok")]
    by_block = collections.defaultdict(list)
    for r in recs:
        by_block[r["tags"]["block"]].append(r)
    for block, lst in by_block.items():
        for r in rnd.sample(lst, min(PER_BLOCK, len(lst))):
            tasks.append({"file": fname, "task_id": r["task_id"], "dataset": r["dataset"], "checksum": r["checksum"], "path": rg[r["dataset"]]["path"], "cfg": r["cfg"], "tags": r["tags"], "stored": r["result"], "sha": r["fingerprint"]["harness_sha256"][:12]})


def run(t):
    w = H._worker({k: t[k] for k in ("task_id", "dataset", "checksum", "path", "cfg", "tags")})
    if not w["ok"]:
        return t, None, w["error"]
    return t, w["result"], None


diffs = 0
with ProcessPoolExecutor(max_workers=10, mp_context=mp.get_context("fork")) as pool:
    for t, res, err in pool.map(run, tasks):
        if err:
            print("ERROR", t["file"], t["dataset"], err)
            diffs += 1
            continue
        s = t["stored"]
        same_r2 = s["fold_r2"] == res["fold_r2"]
        same_pooled = s["pooled"] == res["pooled"]
        same_diag = [f["diagnostics"] for f in s["folds"]] == [f["diagnostics"] for f in res["folds"]]
        same_train = [f["train_metrics"] for f in s["folds"]] == [f["train_metrics"] for f in res["folds"]]
        ok = same_r2 and same_pooled and same_diag and same_train
        if not ok:
            diffs += 1
            mx = max(abs(a - b) for a, b in zip(s["fold_r2"], res["fold_r2"])) if len(s["fold_r2"]) == len(res["fold_r2"]) else float("inf")
            print(f"DIFF {t['file']} sha={t['sha']} {t['dataset']} r2={same_r2} pooled={same_pooled} diag={same_diag} train={same_train} max|dr2|={mx:.3e} stored_cv={s['cv_r2']:+.6g} now_cv={res['cv_r2']:+.6g} {json.dumps(t['cfg'], sort_keys=True)}", flush=True)
print(f"recomputed {len(tasks)} records: {diffs} differ")
print("by file/version:", dict(collections.Counter((t["file"], t["sha"]) for t in tasks)))
