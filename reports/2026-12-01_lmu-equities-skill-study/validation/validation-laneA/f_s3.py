"""Part F (S3) checks, overall and per universe."""
import json
from collections import defaultdict

from vlib import load, resolve, summ, fmt

recs = load("results/g03_volatility_control_trends.jsonl.gz")
print("records", len(recs), "errors", sum(1 for r in recs if not r.get("ok")), "distinct tids", len({r["task_id"] for r in recs}))
cells, missing = resolve(recs, "grids/g03_volatility_control_trends.json")
print("grid cells", len(cells), "missing", len(missing))
blocks = defaultdict(lambda: defaultdict(list))
for c in cells:
    blocks[c["block"]][json.dumps(c["axis"], sort_keys=True)].append(c)
for b, groups in blocks.items():
    print("==", b)
    for k, cs in groups.items():
        s = summ(cs)
        print("  ", k, fmt(s), f"r2os={s['r2os']:+.4f} ic={s['ic']:+.4f}")
        if b in ("vol-theta", "vol-d") or (b == "vol-benchmark-rollmean"):
            byu = defaultdict(list)
            for c in cs:
                byu[c["dataset"].split("_")[0]].append(c)
            for u in sorted(byu):
                su = summ(byu[u])
                print(f"       {u}: cv={su['cv_r2']:+.4f} wins={su['wins']}/{su['n']} dm=[{su['dm_min']:+.2f},{su['dm_max']:+.2f}] dm>2={su['dm2']} skill={su['skill']}")
