"""Part B: B.1 table + paragraph, B.2, B.5 table and recomputations, B.6 environment (round-2 lane a)."""

import gzip
import hashlib
import json
import os
import statistics
from collections import Counter

from vlib import REP, WT, canon, jl, p


def parity_summary(path):
    rs = jl(path)
    ex = sum(1 for r in rs if r.get("exact"))
    mx = max(r.get("max_abs_diff", 0.0) for r in rs)
    de = sum(1 for r in rs if r.get("diagnostics_equal"))
    fps = Counter((str((r.get("fingerprint") or {}).get("harness_sha256"))[:8], str((r.get("fingerprint") or {}).get("blas_threads"))) for r in rs)
    thr = Counter(json.dumps(r.get("service_thread_env"), sort_keys=True) for r in rs)
    nfold = Counter(len(r.get("harness_fold_r2") or []) for r in rs)
    return f"{os.path.relpath(path, REP)}: n {len(rs)} exact {ex} max|diff| {mx:.3g} diag-equal {de} fingerprints {dict(fps)} folds {dict(nfold)} service env {dict(thr)}"


print("== B.1 parity files")
for f in ("parity_blas1.jsonl", "parity_blas_native.jsonl", "parity_l1_blas2.jsonl", "validation/validation-laneD/parity_native_all.jsonl", "validation/parity_confirmation_service_threads.jsonl"):
    print(" ", parity_summary(p(f)))
rs = jl(p("parity_blas1.jsonl"))
print("  parity_blas1 diffs sorted:", [f"{r['max_abs_diff']:.2g}" for r in sorted(rs, key=lambda r: -r["max_abs_diff"])][:6])
nat = jl(p("parity_blas_native.jsonl"))
print("  parity_blas_native cells:", [r.get("cell_id") for r in nat])
pc = jl(p("validation/parity_confirmation_service_threads.jsonl"))
print("  parity_confirmation_service_threads runs:", Counter(r["run"].split("/")[-1][:15] for r in pc).most_common(3), "...", "cfg readouts", Counter((r["cfg"]["readout"], str(r["cfg"]["ridge"])) for r in pc))
print("  its blas threads by service env:", Counter((json.dumps(r["service_thread_env"].get("OPENBLAS_NUM_THREADS")), r["fingerprint"]["blas_threads"]) for r in pc))
hp = jl(p("holdout_parity_native.jsonl"))
print("  holdout_parity_native:", [(r["cell_id"], r["exact_predictions"], r["diagnostics_equal"], r["train_metrics_equal"], r["n_test"]) for r in hp])

print("\n== B.1 fast_check.jsonl")
fc = jl(p("fast_check.jsonl"))
sp = sorted(r["slow_s"] / r["fast_s"] for r in fc)
print(f"  records {len(fc)} identical {sum(1 for r in fc if r['identical'])} configurations {len({canon(r['cfg']) for r in fc})} datasets {sorted({r['dataset'] for r in fc})} median speed-up {statistics.median(sp):.2f}x")
keys = Counter()
for r in fc:
    for k, v in (r["cfg"].get("proto") or {}).items():
        keys[(k, json.dumps(v))] += 1
print("  proto keys covered:", sorted(keys))
gc = [r for r in fc if any(k in (r["cfg"].get("proto") or {}) for k in ("const_guard", "std_guard", "null_abstain", "clamp"))]
print(f"  guard/clamp records {len(gc)} on {sorted({r['dataset'] for r in gc})}")
print("  max_abs_pred_diff max:", max(r["max_abs_pred_diff"] for r in fc))

print("\n== B.1 paragraph: every harness-vs-service comparison's max |diff|")
for name in ("c3_confirmation_service_tables.json", "c1_confirmation_service_tables.json", "l1_service_tables.json"):
    t = json.load(open(p("service", name)))
    print(f"  {name}: keys {list(t.keys())}")
    hc = t.get("harness_comparison") or []
    if hc:
        diffs = sorted(((x["max_abs_fold_r2_diff"], x["cell_id"], x["model"]["readout"], x["model"]["ridge"], x["exact"], x.get("dataset")) for x in hc), reverse=True)
        print(f"    harness comparison: n {len(hc)} exact {sum(1 for x in hc if x['exact'])}; diffs: " + "; ".join(f"{d:.2g} {c[:4]} {ro}/{rg} {ds}" for d, c, ro, rg, ex, ds in diffs))
    dups = t.get("duplicates") or []
    if dups:
        print(f"    duplicates: n {len(dups)} max {max(d['max_abs_fold_r2_diff'] for d in dups):.3g}; keys {list(dups[0].keys())}")

print("\n== B.2 checksum of aapl_2015-2022_lb64 and the cited note")
reg = json.load(open(p("datasets.json")))
print("  aapl_2015-2022_lb64 checksum", reg["aapl_2015-2022_lb64"]["checksum"][:16], "dataset_id", reg["aapl_2015-2022_lb64"]["dataset_id"], "path", reg["aapl_2015-2022_lb64"]["path"])
nn = os.path.join(WT, "notes", "JUNIPER_2026-10-05_JUNIPER-RECURRENCE_EQUITIES-CV-BLOWUP-CONSENSUS-VALIDATION.md")
print("  cited note exists:", os.path.exists(nn))
if os.path.exists(nn):
    txt = open(nn).read()
    i = txt.find("c02004e1")
    print("  'c02004e1' in it:", i >= 0, repr(txt[max(0, i - 400): i + 120]) if i >= 0 else "")

print("\n== B.5 fingerprints per evidence file")
seen = Counter()
for root, _, files in os.walk(REP):
    for f in sorted(files):
        if not (f.endswith(".jsonl") or f.endswith(".jsonl.gz") or (f.endswith(".json") and ("null_reference" in f))):
            continue
        fp = os.path.join(root, f)
        try:
            rows = jl(fp) if not f.endswith(".json") else json.load(open(fp))
        except Exception as e:  # noqa: BLE001
            print("  cannot read", fp, e)
            continue
        if isinstance(rows, dict):
            rows = [rows]
        c = Counter(str(((r.get("fingerprint") or {}) if isinstance(r, dict) else {}).get("harness_sha256", "none"))[:8] for r in rows)
        for k in c:
            seen[k] += 1
        print(f"  {os.path.relpath(fp, REP)}: {dict(c)}")
print("  distinct harness prefixes in the evidence:", sorted(k for k in seen if k not in ("none",)))
h = hashlib.sha256(open(os.path.join(WT, "util", "ad-hoc", "2026-12-01_lmu_equities_harness.py"), "rb").read()).hexdigest()
print("  committed harness sha256:", h[:12])
s1 = jl(p("results", "s1_ofat.jsonl.gz"))
order = []
for r in s1:
    k = r["fingerprint"]["harness_sha256"][:8]
    if not order or order[-1][0] != k:
        order.append([k, 0])
    order[-1][1] += 1
print("  S1 in file order:", order)
log = open(p("results", "s1_ofat.console.log")).read().splitlines()
print("  s1 console log lines 20-23:", log[19:23])

print("\n== B.5 recomputation files")
for f in ("validation/recompute_141_after_round1_fixes.txt", "validation/rerun_late_evidence.txt", "validation/validation-laneC/t07_out.txt"):
    txt = open(p(f)).read()
    print(f"  --- {f} ({len(txt.splitlines())} lines); head:")
    for line in txt.splitlines()[:6]:
        print("     ", line[:200])
    print("      ... tail:")
    for line in txt.splitlines()[-8:]:
        print("     ", line[:200])

print("\n== B.6 environment.json")
env = json.load(open(p("environment.json")))
print("  top keys", list(env.keys()))
print(json.dumps({k: v for k, v in env.items() if k not in ("envs",)}, sort_keys=True)[:3000])
for en, ev in env.get("envs", {}).items():
    print("  env", en, "keys", list(ev.keys()))
    for k, v in ev.items():
        if k == "dists":
            for dn in ("juniper-data", "juniper-data-client", "juniper-recurrence", "juniper-recurrence-model", "juniper-model-core", "numpy", "pandas", "yfinance"):
                if dn in v:
                    print("     dist", dn, json.dumps(v[dn])[:300])
        else:
            print("    ", k, json.dumps(v)[:400])
