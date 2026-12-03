"""G.4 held-out (g07) table, matched by (dataset, cfg) through the grid."""
import json

from vlib import load, jload, expand

g7 = load("results/g07_holdout_dev.jsonl.gz")
grid = jload("grids/g07_holdout_dev.json")
print("records", len(g7), "blocks in tags", sorted({r["tags"]["block"] for r in g7}))
reg = jload("datasets.json")
print("checksums match registry:", all(reg[r["dataset"]]["checksum"] == r["checksum"] for r in g7))
for block, cfg, _ in expand(grid):
    rows = []
    for ds in grid["datasets"]:
        cand = [x for x in g7 if x["dataset"] == ds and json.dumps(x["cfg"], sort_keys=True) == json.dumps(cfg, sort_keys=True)]
        assert len(cand) == 1, (block, ds, len(cand))
        rows.append((ds, cand[0]))
    tr2 = [r["result"]["test_metrics"]["r2"] for ds, r in rows]
    r2os = [r["result"]["pooled"]["r2_os_vs_trainmean"] for ds, r in rows]
    dm = [r["result"]["pooled"]["dm_t_vs_trainmean"] for ds, r in rows]
    nsk = sum(1 for p, d in zip(r2os, dm) if p > 0 and d > 2)
    print(f"== {block}: test r2 [{min(tr2):+.5f}, {max(tr2):+.5f}] r2os [{min(r2os):+.6f}, {max(r2os):+.6f}] dm [{min(dm):+.3f}, {max(dm):+.3f}] skill={nsk}/12")
    for (ds, r), a, p, d in zip(rows, tr2, r2os, dm):
        flag = "" if (p > 0 and d > 2) else "  <-- no skill"
        print(f"      {ds}: test_r2={a:+.6f} r2os={p:+.6f} dm={d:+.3f} n_test={r['result']['n_test']} n_train={r['result']['n_train']} n_dates={r['result']['pooled'].get('n_dates')}{flag}")
