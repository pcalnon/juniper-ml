"""Part D (S2) and positive-control rows from g02."""
import json
from collections import Counter, defaultdict

from vlib import load, resolve, summ, fmt

recs = load("results/g02_prototypes.jsonl.gz")
print("records", len(recs), "errors", sum(1 for r in recs if not r.get("ok")), "distinct tids", len({r["task_id"] for r in recs}))
cells, missing = resolve(recs, "grids/g02_prototypes.json")
print("grid cells", len(cells), "missing", len(missing))
ret = [c for c in cells if (c["cfg"].get("proto") or {}).get("target", "y") == "y"]
ctl = [c for c in cells if (c["cfg"].get("proto") or {}).get("target", "y") != "y"]
print("return cells", len(ret), "control cells", len(ctl))
print("return cells cv>0:", sum(1 for c in ret if c["rec"]["result"]["cv_r2"] > 0), "; dm>2:", sum(1 for c in ret if (c["rec"]["result"]["pooled"]["dm_t_vs_trainmean"] or -9) > 2),
      "; r2os>0:", sum(1 for c in ret if c["rec"]["result"]["pooled"]["r2_os_vs_trainmean"] > 0))
blocks = defaultdict(lambda: defaultdict(list))
for c in cells:
    blocks[c["block"]][json.dumps(c["axis"], sort_keys=True)].append(c)
for b, groups in blocks.items():
    print("==", b)
    for k, cs in groups.items():
        print("  ", k, fmt(summ(cs)))
