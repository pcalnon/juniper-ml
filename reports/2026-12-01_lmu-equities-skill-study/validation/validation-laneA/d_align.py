"""D: does const_guard + null_abstain (+ clamp) change the linear/gcv current-alignment and logrel blow-ups? Per dataset."""
import json

from vlib import load, resolve

g2, _ = resolve(load("results/g02_prototypes.jsonl.gz"), "grids/g02_prototypes.json")
g4, _ = resolve(load("results/g04_std_guard_abstain.jsonl.gz"), "grids/g04_std_guard_abstain.json")
g5, _ = resolve(load("results/g05_clamp.jsonl.gz"), "grids/g05_clamp.json")


def pick(cells, block, pred):
    out = {}
    for c in cells:
        if c["block"] == block and pred(c["cfg"].get("proto") or {}):
            out[c["dataset"]] = c["rec"]["result"]["cv_r2"]
    return out


rows = {
    "raw+current (g02)": pick(g2, "feat-linear-gcv", lambda p: p.get("features") == "raw" and p.get("alignment") == "current"),
    "cg+na+current (g04)": pick(g4, "guard-features-linear-gcv", lambda p: p.get("alignment") == "current" and "features" not in p),
    "clamp+cg+na+current (g05)": pick(g5, "clamp-features-linear-gcv", lambda p: p.get("alignment") == "current" and "features" not in p),
    "returns+current (g02)": pick(g2, "feat-linear-gcv", lambda p: p.get("features") == "returns" and p.get("alignment") == "current"),
    "cg+na+returns+current (g04)": pick(g4, "guard-features-linear-gcv", lambda p: p.get("features") == "returns"),
    "logrel+previous (g02)": pick(g2, "feat-linear-gcv", lambda p: p.get("features") == "logrel" and p.get("alignment") == "previous"),
    "cg+na+logrel (g04)": pick(g4, "guard-features-linear-gcv", lambda p: p.get("features") == "logrel"),
}
dss = sorted(next(iter(rows.values())))
print("dataset".ljust(26) + "".join(k[:24].rjust(26) for k in rows))
for ds in dss:
    print(ds.ljust(26) + "".join(f"{rows[k][ds]:26.6g}" for k in rows))
print("mean".ljust(26) + "".join(f"{sum(v.values()) / len(v):26.6g}" for v in rows.values()))
