"""G.2 confirmation (g06) and G.4 held-out (g07)."""
import json
from collections import defaultdict

from vlib import load, resolve, summ, fmt, jload

g6 = load("results/g06_confirmation.jsonl.gz")
print("g06 records", len(g6), "errors", sum(1 for r in g6 if not r.get("ok")), "distinct tids", len({r["task_id"] for r in g6}))
print("g06 finished_at range", min(r["finished_at"] for r in g6), max(r["finished_at"] for r in g6))
cells, missing = resolve(g6, "grids/g06_confirmation.json", "datasets_confirmation.json")
print("cells", len(cells), "missing", len(missing))
by = defaultdict(list)
for c in cells:
    by[c["block"]].append(c)
for b, cs in by.items():
    s = summ(cs)
    print(f"== {b}: {fmt(s)}")
    print(f"    r2os mean={s['r2os']:+.5f} range [{s['r2os_min']:+.6f}, {s['r2os_max']:+.6f}]  ic={s['ic']:+.4f} cv={s['cv_r2']:+.4f}")
    for c in sorted(cs, key=lambda c: c["dataset"]):
        p = c["rec"]["result"]["pooled"]
        print(f"      {c['dataset']}: cv={c['rec']['result']['cv_r2']:+.5f} r2os={p['r2_os_vs_trainmean']:+.6f} dm={p['dm_t_vs_trainmean']:+.3f} ic={p['ic_pearson']:+.4f}")

# which C-set does each skill dataset belong to (for 'two of C1..C3')
print()
g7 = load("results/g07_holdout_dev.jsonl.gz")
print("g07 records", len(g7), "errors", sum(1 for r in g7 if not r.get("ok")))
print("g07 record keys", sorted(g7[0].keys()), "result keys", sorted(g7[0]["result"].keys()))
print("g07 finished_at range", min(r.get("finished_at", "") for r in g7), max(r.get("finished_at", "") for r in g7))
reg = jload("datasets.json")
grid = jload("grids/g07_holdout_dev.json")
from vlib import expand, tid
byt = {r["task_id"]: r for r in g7}
for block, cfg, _ in expand(grid):
    rows = []
    for ds in grid["datasets"]:
        t = tid(reg[ds]["checksum"], cfg)
        r = byt.get(t)
        if r is None:
            # holdout may use a different id scheme: fall back to cfg+dataset match
            cand = [x for x in g7 if x["dataset"] == ds and json.dumps(x["cfg"], sort_keys=True) == json.dumps(cfg, sort_keys=True)]
            r = cand[0] if cand else None
        rows.append((ds, r))
    tr2 = [r["result"]["test_metrics"]["r2"] for ds, r in rows]
    r2os = [r["result"]["pooled"]["r2_os_vs_trainmean"] for ds, r in rows]
    dm = [r["result"]["pooled"]["dm_t_vs_trainmean"] for ds, r in rows]
    sk = [(ds, p, d) for (ds, r), p, d in zip(rows, r2os, dm) if not (p > 0 and d is not None and d > 2)]
    print(f"== {block}: test r2 [{min(tr2):+.5f}, {max(tr2):+.5f}] r2os [{min(r2os):+.6f}, {max(r2os):+.6f}] dm [{min(dm):+.3f}, {max(dm):+.3f}] skill={sum(1 for p, d in zip(r2os, dm) if p > 0 and d > 2)}/12")
    if block == "posctl-vol" or block == "a-best-service":
        for (ds, r), a, p, d in zip(rows, tr2, r2os, dm):
            print(f"      {ds}: test_r2={a:+.6f} r2os={p:+.6f} dm={d:+.3f} n_test={r['result']['n_test']} n_train={r['result']['n_train']}")
