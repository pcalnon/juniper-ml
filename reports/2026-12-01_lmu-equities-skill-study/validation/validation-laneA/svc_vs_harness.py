"""G.3 / G.3a / B.2: service crossval fold r2 vs harness records (g06) and vs the harcot store (L1 parity)."""
import glob
import gzip
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
R = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver/reports/2026-12-01_lmu-equities-skill-study"


def yload_train(path):
    """Minimal parse of the train: block of experiment.yaml (flat scalars)."""
    out, inblock = {}, False
    with open(path) as fh:
        for line in fh:
            if line.startswith("train:"):
                inblock = True
                continue
            if inblock:
                if not line.startswith("  "):
                    break
                k, _, v = line.strip().partition(":")
                v = v.strip()
                if v == "null":
                    v = None
                else:
                    try:
                        v = int(v)
                    except ValueError:
                        try:
                            v = float(v)
                        except ValueError:
                            v = v.strip("'\"")
                out[k] = v
    return out


def svc_cells(suite):
    rows = []
    for cv in glob.glob(os.path.join(HERE, "cells", suite, "cells", "*", "*", "artifacts", "results", "crossval_response.json")):
        run = cv.split("/artifacts/")[0]
        with open(cv) as fh:
            c = json.load(fh)
        with open(os.path.join(run, "manifest.json")) as fh:
            meta = json.load(fh)["dataset"]["meta"]
        train = yload_train(os.path.join(run, "config", "experiment.yaml"))
        rows.append({"cell": run.split("/")[-2], "checksum": meta["checksum"], "dataset_id": meta["dataset_id"], "train": train,
                     "fold_r2": [f["eval_metrics"]["r2"] for f in c["folds"]], "cv_r2": c["eval_aggregate"]["r2"], "diag": [f["diagnostics"] for f in c["folds"]]})
    return sorted(rows, key=lambda r: r["cell"])


def norm(cfg):
    keys = ("readout", "ridge", "d", "theta", "rff_features", "rff_gamma")
    out = {}
    for k in keys:
        v = cfg.get(k)
        if isinstance(v, int) and k == "ridge":
            v = float(v)
        out[k] = v
    return json.dumps(out, sort_keys=True)


with gzip.open(os.path.join(R, "results/g06_confirmation.jsonl.gz"), "rt") as fh:
    g6 = [json.loads(line) for line in fh if line.strip()]
harn = {}
for r in g6:
    if (r["cfg"].get("proto") or {}):
        continue
    harn[(r["checksum"], norm(r["cfg"]))] = r["result"]["fold_r2"]

for suite in ("lmu-equities-c3-confirmation-2019-2026-20261202T013704Z", "lmu-equities-c1-confirmation-2015-2022-20261202T014235Z", "lmu-equities-c1-confirmation-2015-2022-20261202T013550Z"):
    cells = svc_cells(suite)
    exact, mx, n, worst = 0, 0.0, 0, None
    for c in cells:
        h = harn.get((c["checksum"], norm(c["train"])))
        if h is None:
            print("   no harness match:", c["cell"], c["train"])
            continue
        n += 1
        d = max(abs(a - b) for a, b in zip(c["fold_r2"], h))
        exact += all(a == b for a, b in zip(c["fold_r2"], h))
        if d > mx:
            mx, worst = d, (c["cell"], c["train"].get("readout"), c["train"].get("ridge"))
        if c["cell"][:4] in ("c001", "c002") and "c3" in suite:
            print(f"   C3 {c['cell']} max|d|={d:.3g}")
    print(f"== {suite}: service cells with crossval={len(cells)} matched={n} bit-exact={exact} max|d|={mx:.3g} worst={worst}")

# L1: compare service crossval (cells archive) with the stored side of parity_l1_blas2 and with harcot store for lb32/64
l1 = svc_cells("lmu-equities-l1-lookback-datasets-20261202T003343Z")
with open(os.path.join(R, "parity_l1_blas2.jsonl")) as fh:
    par = [json.loads(line) for line in fh if line.strip()]
par_by_run = {os.path.basename(p["run"]): p for p in par}
same = 0
for c in l1:
    pass
runs = glob.glob(os.path.join(HERE, "cells", "lmu-equities-l1-lookback-datasets-20261202T003343Z", "cells", "*", "*"))
for run in runs:
    rid = os.path.basename(run)
    cvp = os.path.join(run, "artifacts", "results", "crossval_response.json")
    with open(cvp) as fh:
        fr = [f["eval_metrics"]["r2"] for f in json.load(fh)["folds"]]
    if rid in par_by_run and par_by_run[rid]["stored_fold_r2"] == fr:
        same += 1
print(f"L1: archive crossval fold r2 == parity file stored_fold_r2 in {same} of {len(runs)} runs")
