"""Part C (S1) checks."""
import json
from collections import Counter, defaultdict

from vlib import load, resolve, summ, fmt, jload, tid

recs = load("results/s1_ofat.jsonl.gz")
print("records", len(recs), "ok", sum(1 for r in recs if r.get("ok")), "errors", sum(1 for r in recs if not r.get("ok")))
tc = Counter(r["task_id"] for r in recs)
print("distinct task ids", len(tc), "ran>1:", sum(1 for v in tc.values() if v > 1), "max", max(tc.values()))
# determinism: compare duplicate records
dups = [t for t, v in tc.items() if v > 1]
same_pid = 0
ident = 0
for t in dups:
    rs = [r for r in recs if r["task_id"] == t]
    a, b = rs[0], rs[1]
    ra, rb = dict(a["result"]), dict(b["result"])
    ra.pop("seconds", None); rb.pop("seconds", None)
    if json.dumps(ra, sort_keys=True) == json.dumps(rb, sort_keys=True):
        ident += 1
    if a.get("pid") == b.get("pid"):
        same_pid += 1
    print("  dup", t, a["dataset"], json.dumps(a["cfg"], sort_keys=True), a["tags"], b["tags"], "pids", a.get("pid"), b.get("pid"))
print("dup bit-identical (result minus seconds):", ident, "of", len(dups), "; same pid:", same_pid)

# verify task ids are recomputable
reg = jload("datasets.json")
bad = sum(1 for r in recs if tid(reg[r["dataset"]]["checksum"], r["cfg"]) != r["task_id"])
print("task ids not recomputable:", bad)

cells, missing = resolve(recs, "grids/g01_ofat_service_knobs.json")
print("grid cells", len(cells), "missing", len(missing))
distinct_cfg = {json.dumps(c["cfg"], sort_keys=True) for c in cells}
print("grid points", len(cells) // 12, "distinct cfgs", len(distinct_cfg))
pos = [c for c in cells if c["rec"]["result"]["cv_r2"] > 0]
print("cells with cv_r2>0:", len(pos))
dm2 = [c for c in cells if (c["rec"]["result"]["pooled"]["dm_t_vs_trainmean"] or -99) > 2]
print("cells with dm_t>2:", len(dm2))
print("max cv_r2 over all records:", max(r["result"]["cv_r2"] for r in recs if r.get("ok")))
print("max dm_t over all records:", max(r["result"]["pooled"]["dm_t_vs_trainmean"] for r in recs if r.get("ok") and r["result"]["pooled"]["dm_t_vs_trainmean"] is not None))
print("max r2os over all records:", max(r["result"]["pooled"]["r2_os_vs_trainmean"] for r in recs if r.get("ok")))

blocks = defaultdict(lambda: defaultdict(list))
for c in cells:
    blocks[c["block"]][json.dumps(c["axis"], sort_keys=True)].append(c)
for b, groups in blocks.items():
    print("==", b)
    for k, cs in groups.items():
        print("  ", k, fmt(summ(cs)))

# IC range over every row
ics = []
for b, groups in blocks.items():
    for k, cs in groups.items():
        ics.append((summ(cs)["ic"], b, k))
print("row mean IC min", min(ics), "max", max(ics))
# dm_t range over rows
dms = []
for b, groups in blocks.items():
    for k, cs in groups.items():
        dms.append((summ(cs)["dm"], b, k))
print("row mean dm min", min(dms), "max", max(dms))
# n_train range per universe (fold sizes)
ntr = defaultdict(list)
for r in recs:
    if not r.get("ok"):
        continue
    u = r["dataset"].split("_")[0]
    for f in r["result"]["folds"]:
        ntr[u].append(f["n_train"])
for u, v in ntr.items():
    print("n_train", u, min(v), max(v))
