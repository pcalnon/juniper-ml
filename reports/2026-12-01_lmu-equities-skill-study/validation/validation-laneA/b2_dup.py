"""B.2: L1 lb32/64 archived service fold r2 vs the harcot store (via parity_blas1's stored side and, if readable, the harcot run's own files)."""
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
R = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver/reports/2026-12-01_lmu-equities-skill-study"
with open(os.path.join(R, "service/l1_service_tables.json")) as fh:
    t = json.load(fh)
with open(os.path.join(R, "parity_blas1.jsonl")) as fh:
    p1 = {json.loads(line)["run"]: json.loads(line) for line in fh if line.strip()}
l1dir = os.path.join(HERE, "cells", "lmu-equities-l1-lookback-datasets-20261202T003343Z", "cells")
mx_all = 0.0
for dup in t["duplicates"]:
    runs = glob.glob(os.path.join(l1dir, dup["cell_id"], "*"))
    assert len(runs) == 1
    with open(os.path.join(runs[0], "artifacts/results/crossval_response.json")) as fh:
        cv = json.load(fh)
    mine = [f["eval_metrics"]["r2"] for f in cv["folds"]]
    with open(os.path.join(runs[0], "manifest.json")) as fh:
        man = json.load(fh)
    l1_ds = man["dataset"]["dataset_id"]
    l1_ck = man["dataset"]["meta"]["checksum"]
    st = p1.get(dup["stored_run"])
    stored = st["stored_fold_r2"] if st else None
    cfg = st["cfg"] if st else None
    d = max(abs(a - b) for a, b in zip(mine, stored)) if stored else None
    mx_all = max(mx_all, d or 0)
    # harcot store (read-only), if reachable
    h_ds = h_ck = None
    try:
        hm = os.path.join(dup["stored_run"], "manifest.json")
        with open(hm) as fh:
            hman = json.load(fh)
        h_ds = hman["dataset"]["dataset_id"]
        h_ck = hman["dataset"]["meta"]["checksum"]
    except Exception as exc:  # noqa: BLE001
        h_ds = f"unreadable ({type(exc).__name__})"
    print(f"{dup['cell_id']} lb={man['dataset']['meta']['lookback']} L1 ds={l1_ds} harcot ds={h_ds} same_ck={h_ck == l1_ck if h_ck else '?'} cfg={cfg and (cfg['readout'], cfg['ridge'])} max|d|={d:.3g}")
print("max over 12:", mx_all)
