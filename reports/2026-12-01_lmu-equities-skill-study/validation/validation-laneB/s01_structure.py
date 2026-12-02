"""Lane B validation: show result-record structure and grid blocks (read-only)."""
import gzip
import json
import os

R = os.path.join(os.path.dirname(__file__), "..", "..", "reports", "2026-12-01_lmu-equities-skill-study")
R = os.path.abspath(R)

rec = json.loads(gzip.open(os.path.join(R, "results", "g03_volatility_control_trends.jsonl.gz"), "rt").readline())


def show(d, ind=0):
    for k, v in d.items():
        if isinstance(v, dict) and k != "fingerprint":
            print(" " * ind + k + ":")
            show(v, ind + 2)
        elif isinstance(v, list):
            print(" " * ind + f"{k}: list[{len(v)}] {str(v)[:120]}")
        else:
            print(" " * ind + f"{k}: {str(v)[:120]}")


show({k: v for k, v in rec.items() if k != "result"})
r = rec["result"]
show({k: v for k, v in r.items() if k != "folds"})
print(json.dumps(r["folds"][0])[:1200])

for g in ("g01_ofat_service_knobs", "g02_prototypes", "g03_volatility_control_trends", "g04_std_guard_abstain", "g05_clamp", "g06_confirmation", "g07_holdout_dev"):
    grid = json.load(open(os.path.join(R, "grids", g + ".json")))
    print("==", g)
    print("datasets", grid.get("datasets"))
    print("block_datasets", {k: len(v) for k, v in (grid.get("block_datasets") or {}).items()})
    for b in grid["blocks"]:
        print(" -", b.get("name"), json.dumps(b.get("base"), sort_keys=True)[:300], "| axes", json.dumps(b.get("axes"))[:400])
