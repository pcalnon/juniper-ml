"""Part G: G.1 hashes, G.2 table, G.4 table and text, timing of g06 vs g07 (round-2 lane a)."""

import hashlib
import json
import os
import statistics
from collections import Counter

from vlib import C, D, Index, canon, cfgkey, cv, dm, ic, jl, load_results, p, po, r2, skill

mean = statistics.fmean
for f in ("results/selection.json", "grids/g06_confirmation.json"):
    h = hashlib.sha256(open(p(f), "rb").read()).hexdigest()
    print(f"sha256 {f}: {h[:8]}...{h[-6:]}")
sel = json.load(open(p("results", "selection.json")))
print("selection.json: n return", sel["n_configs_measured_return_target"], "service", sel["n_configs_measured_service_supported"], "posctl", sel["n_configs_positive_control"], "conflicts", len(sel["duplicate_conflicts"]),
      "best overall", {k: v for k, v in sel["best_overall"]["cfg"].items() if v is not None and k != "proto"}, sel["best_overall"]["mean_cv_r2"], "best service", sel["best_service_supported"]["mean_cv_r2"])

G06 = load_results("g06_confirmation.jsonl.gz")
print("\n== G.2 (g06): records", len(jl(p("results", "g06_confirmation.jsonl.gz"))), "ok", len(G06), "blas threads", Counter(str(r["fingerprint"].get("blas_threads")) for r in G06))
blocks = {}
for r in G06:
    blocks.setdefault(r["tags"]["block"], []).append(r)
for b, rs in blocks.items():
    rs = [r for r in rs if r["dataset"] in C]
    print(f"  {b:15s} n {len(rs)} cv {mean(cv(r) for r in rs):+.4f} R2 {mean(r2(r) for r in rs):+.6f} ({min(r2(r) for r in rs):+.6f}..{max(r2(r) for r in rs):+.6f}) IC {mean(ic(r) for r in rs):+.4f} dm {mean(dm(r) for r in rs):+.3f} ({min(dm(r) for r in rs):+.3f}..{max(dm(r) for r in rs):+.3f}) skill {sum(1 for r in rs if skill(r))} R2>0 {sum(1 for r in rs if r2(r) > 0)}")
a = blocks["a-best-service"]
b_ = blocks["b-best-overall"]
print("  (a) and (b) bit-identical:", all(x["result"]["fold_r2"] == y["result"]["fold_r2"] for x, y in zip(sorted(a, key=lambda r: r["dataset"]), sorted(b_, key=lambda r: r["dataset"]))))
print("  n_dates / nw lag of g06 records:", Counter((po(r, "n_dates"), po(r, "dm_nw_lag")) for r in G06).most_common(8))

G07 = jl(p("results", "g07_holdout_dev.jsonl.gz"))
print("\n== G.4 (g07): records", len(G07), "keys", list(G07[0].keys()), "result keys", list(G07[0]["result"].keys()))
for b in ("a-best-service", "c-baseline", "d-linear-gcv", "posctl-vol"):
    rs = [r for r in G07 if r["tags"]["block"] == b]
    tr2 = [r["result"]["test_metrics"]["r2"] if "test_metrics" in r["result"] else r["result"].get("test_r2") for r in rs]
    print(f"  {b:15s} n {len(rs)} test r2 {min(tr2):+.4f}..{max(tr2):+.4f}  R2 {min(r2(r) for r in rs):+.6f}..{max(r2(r) for r in rs):+.6f}  dm {min(dm(r) for r in rs):+.2f}..{max(dm(r) for r in rs):+.2f}  skill {sum(1 for r in rs if skill(r))}  lags {sorted({po(r, 'dm_nw_lag') for r in rs})} n_dates {sorted({po(r, 'n_dates') for r in rs})}")
    if b == "posctl-vol":
        for r in rs:
            if not skill(r):
                print(f"     no skill: {r['dataset']} R2 {r2(r):+.4f} dm {dm(r):+.3f}")
print("  test partition sizes:", sorted({(r["dataset"], po(r, "n"), po(r, "n_dates")) for r in G07 if r["tags"]["block"] == "a-best-service"}))
print("  g07 blas threads:", Counter(str(r["fingerprint"].get("blas_threads")) for r in G07))

print("\n== timing: when were g06 and g07 written? (record time fields, console logs, file mtimes)")
for f in ("g06_confirmation.jsonl.gz", "g07_holdout_dev.jsonl.gz", "g10_posthoc_dev.jsonl.gz"):
    rs = jl(p("results", f))
    tkeys = [k for k in rs[0].keys() if "time" in k or k in ("ts", "started", "finished", "utc")]
    print(f"  {f}: time-like keys {tkeys}; fingerprint keys {list(rs[0]['fingerprint'].keys())}")
log = p("results", "g07_holdout_dev.console.log")
print("  g07 console log head:", open(log).read().splitlines()[:5])
