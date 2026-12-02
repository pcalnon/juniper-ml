"""B.1 diagnostics: S1 harness baseline records vs L1 service crossval diagnostics on the same 12 datasets (by checksum)."""
import glob
import json
import os

from vlib import load

HERE = os.path.dirname(os.path.abspath(__file__))
s1 = load("results/s1_ofat.jsonl.gz")
base = {}
for r in s1:
    c = r["cfg"]
    if c == {"readout": "rff", "d": 16, "theta": None, "rff_features": 256, "rff_gamma": "median", "ridge": 1.0}:
        base[r["checksum"]] = r["result"]
print("harness baseline records:", len(base))
n = eq = 0
mx = 0.0
for cv in glob.glob(os.path.join(HERE, "cells", "lmu-equities-l1-lookback-datasets-20261202T003343Z", "cells", "*", "*", "artifacts", "results", "crossval_response.json")):
    run = cv.split("/artifacts/")[0]
    with open(os.path.join(run, "manifest.json")) as fh:
        ck = json.load(fh)["dataset"]["meta"]["checksum"]
    if ck not in base:
        continue
    with open(cv) as fh:
        svc = json.load(fh)
    h = base[ck]
    n += 1
    sd = [f["diagnostics"] for f in svc["folds"]]
    hd = [f["diagnostics"] for f in h["folds"]]
    same = all(all(a.get(k) == b.get(k) for k in ("readout", "theta", "ridge_mode", "ridge_selected", "gcv_at_edge", "null_model")) and abs(a["gamma"] - b["gamma"]) <= 1e-15 * abs(a["gamma"]) for a, b in zip(sd, hd))
    eq += same
    mx = max(mx, max(abs(f["eval_metrics"]["r2"] - g) for f, g in zip(svc["folds"], h["fold_r2"])))
print(f"L1 service vs S1 harness baseline: matched {n}, diagnostics equal {eq}, max |fold r2 diff| {mx:.3g}")
