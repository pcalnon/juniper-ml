"""C.1 table and text, C.2 trends (S1), B.4 nulls, train-mean pooled IC (round-2 lane a)."""

import json
import statistics

from vlib import D, Index, canon, cfgkey, cv, dm, ic, jl, load_results, p, po, r2

S1 = load_results("s1_ofat.jsonl.gz")
G02 = load_results("g02_prototypes.jsonl.gz")
idx = Index(S1 + G02)
BR = dict(readout="rff", d=16, theta=None, rff_features=256, rff_gamma="median")
LIN = dict(readout="linear", d=16, theta=None)
mean = statistics.fmean


def row(key, dss=D):
    rs = idx.rows(key, dss)
    return dict(cv=mean(cv(r) for r in rs), r2=mean(r2(r) for r in rs), ic=mean(ic(r) for r in rs),
                dm=mean(dm(r) for r in rs if dm(r) is not None), hit=mean(po(r, "hit_rate") for r in rs),
                hit_tm=mean(po(r, "hit_rate_trainmean") for r in rs),
                hit_diff=[r["dataset"] for r in rs if po(r, "hit_rate") != po(r, "hit_rate_trainmean")],
                ic_min=min(ic(r) for r in rs), ic_max=max(ic(r) for r in rs), n_dm_none=sum(1 for r in rs if dm(r) is None))


print("== C.1 table")
for label, key in [("baseline rff 1.0", cfgkey(**BR, ridge=1.0)), ("rff 1e4", cfgkey(**BR, ridge=10000.0)), ("rff 3e4", cfgkey(**BR, ridge=30000.0)),
                   ("rff 1e5", cfgkey(**BR, ridge=100000.0)), ("linear 1e6", cfgkey(**LIN, ridge=1000000.0)), ("rff gcv", cfgkey(**BR, ridge="gcv")), ("linear gcv", cfgkey(**LIN, ridge="gcv"))]:
    x = row(key)
    print(f"{label:18s} cv {x['cv']:+.6f} r2 {x['r2']:+.6f} ic {x['ic']:+.5f} (per-dataset {x['ic_min']:+.4f}..{x['ic_max']:+.4f}) hit {x['hit']:.5f} (tm {x['hit_tm']:.5f}) dm {x['dm']:+.3f} hit differs on {len(x['hit_diff'])} {x['hit_diff']} dm None {x['n_dm_none']}")

print("\n== C.2 ridge curves (mean over D): cv_r2 / R2 vs train mean / dm_t")
for name, base, grid in [("rff", BR, [0.01, 0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 100.0, 300.0, 1000.0, 3000.0, 10000.0, 30000.0, 100000.0]),
                         ("linear", LIN, [0.0, 0.01, 0.1, 1.0, 10.0, 100.0, 300.0, 1000.0, 3000.0, 10000.0, 30000.0, 100000.0, 1000000.0])]:
    vals = []
    for rv in grid:
        x = row(cfgkey(**base, ridge=rv))
        vals.append((rv, x["cv"], x["r2"], x["dm"]))
        print(f"  {name} ridge {rv:>10g}: cv {x['cv']:+.6g}  R2 {x['r2']:+.6g}  dm_t {x['dm']:+.3f}")
    cvs = [v[1] for v in vals]
    r2s = [v[2] for v in vals]
    dms = [v[3] for v in vals]
    print(f"  {name}: cv_r2 strictly increasing in ridge: {all(b > a for a, b in zip(cvs, cvs[1:]))}; non-decreasing: {all(b >= a for a, b in zip(cvs, cvs[1:]))}")
    print(f"  {name}: R2 all < 0: {all(x < 0 for x in r2s)}; R2 increasing: {all(b > a for a, b in zip(r2s, r2s[1:]))}; dm_t all < 0: {all(x < 0 for x in dms)}; dm_t increasing: {all(b > a for a, b in zip(dms, dms[1:]))}")
    print(f"  {name}: dm_t decreases at: {[(vals[i][0], vals[i+1][0]) for i in range(len(vals)-1) if dms[i+1] < dms[i]]}")

print("\n== C.2 RFF width at ridge 1.0 and 100 (mean over D and per universe)")
for rv in (1.0, 100.0):
    allv = []
    for nf in (16, 32, 64, 128, 256, 512, 1024, 2048):
        k = cfgkey(readout="rff", d=16, theta=None, ridge=rv, rff_gamma="median", rff_features=nf)
        x = row(k)
        per = {u: row(k, [d for d in D if d.startswith(u)])["cv"] for u in ("aapl", "megacap5", "sector5")}
        allv.append((nf, x["cv"], per))
        print(f"  ridge {rv:g} width {nf:5d}: cv {x['cv']:+.5f}  " + "  ".join(f"{u} {v:+.5f}" for u, v in per.items()))
    for u in ("aapl", "megacap5", "sector5"):
        worst = min(allv, key=lambda t: t[2][u])
        print(f"   ridge {rv:g} {u}: worst (the bump's peak) at {worst[0]}")
    print(f"   ridge {rv:g}: range over widths {min(t[1] for t in allv):+.5f} .. {max(t[1] for t in allv):+.5f}")

print("\n== C.2 bandwidth (proto.gamma_scale) at ridge 1 and 100")
for rv in (1.0, 100.0):
    out = []
    for s in (0.0625, 0.125, 0.25, 0.5, 1.0, 2.0, 4.0):
        k = cfgkey(**BR, ridge=rv, proto={"gamma_scale": s})
        out.append((s, row(k)["cv"]))
    print(f"  ridge {rv:g}: " + ", ".join(f"{s:g}: {v:+.5f}" for s, v in out))

print("\n== C.2 d and theta at RFF ridge 1.0")
dv = [(d, row(cfgkey(readout="rff", theta=None, ridge=1.0, rff_features=256, rff_gamma="median", d=d))["cv"]) for d in (1, 2, 3, 4, 6, 8, 12, 16, 24, 32)]
print("  d: " + ", ".join(f"{d}: {v:+.4f}" for d, v in dv), "| best", max(dv, key=lambda t: t[1]), "range", f"{min(v for _, v in dv):+.4f}..{max(v for _, v in dv):+.4f}")
tv = [(t, row(cfgkey(readout="rff", d=16, ridge=1.0, rff_features=256, rff_gamma="median", theta=t))["cv"]) for t in (5.0, 10.0, 21.0, 42.0, 63.0, 91.0, 126.0, 182.0, 273.0, 365.0)]
print("  theta: " + ", ".join(f"{t:g}: {v:+.4f}" for t, v in tv), "| range", f"{min(v for _, v in tv):+.4f}..{max(v for _, v in tv):+.4f}")

print("\n== C.2 IC: mean pooled IC of every S1 configuration")
keys = {canon(r["cfg"]) for r in S1}
ics = sorted((statistics.fmean(ic(idx.get(k, ds)) for ds in D), k) for k in keys)
print("  configurations", len(ics), "mean IC range", f"{ics[0][0]:+.4f} .. {ics[-1][0]:+.4f}", "| outside +-0.03:", sum(1 for v, _ in ics if abs(v) > 0.03))
print("  1/sqrt(1265) =", f"{1 / 1265 ** 0.5:.4f}", " 1/sqrt(6325) =", f"{1 / 6325 ** 0.5:.4f}")

print("\n== C.2 / K12: the train-mean predictor's pooled IC on the return target")
for fn in ("null_reference_ticker_dev.json", "null_reference_ticker_confirm.json"):
    e = [x for x in json.load(open(p("results", fn))) if x["target"] == "y"]
    v = [x["train_mean"]["pooled"]["ic_pearson"] for x in e]
    print(f"  {fn}: n {len(v)} IC {min(v):+.4f} .. {max(v):+.4f}")
    e = [x for x in json.load(open(p("results", fn))) if x["target"] != "y"]
    v = [x["train_mean"]["pooled"]["ic_pearson"] for x in e]
    print(f"  {fn} (|y|): n {len(v)} IC {min(v):+.4f} .. {max(v):+.4f}")

print("\n== fold sizes (baseline S1 rows) and pooled n")
for u in ("aapl", "megacap5", "sector5"):
    rs = [idx.get(cfgkey(**BR, ridge=1.0), ds) for ds in D if ds.startswith(u)]
    ntr = [f["n_train"] for r in rs for f in r["result"]["folds"]]
    nd = [po(r, "n_dates") for r in rs]
    print(f"  {u}: n_train {min(ntr)}..{max(ntr)}; pooled n_dates {min(nd)}..{max(nd)}; nw lag {sorted({po(r, 'dm_nw_lag') for r in rs})}")
# every S1 record's n_train range (all configs)
for u in ("aapl", "megacap5", "sector5"):
    ntr = [f["n_train"] for r in S1 if r["dataset"].startswith(u) for f in r["result"]["folds"]]
    print(f"  all S1 records {u}: n_train {min(ntr)}..{max(ntr)}")

print("\n== B.4 nulls (null_reference_dev.json)")
nd = json.load(open(p("results", "null_reference_dev.json")))
for tgt in ("y", "abs"):
    e = [x for x in nd if x["target"] == tgt and x["dataset"] in D]
    print(f"  {tgt}: n {len(e)} train-mean {statistics.fmean(x['train_mean']['cv_r2'] for x in e):+.7f} zero {statistics.fmean(x['zero']['cv_r2'] for x in e):+.7f}")

print("\n== G.1 winner vs train mean")
w = cfgkey(**BR, ridge=100000.0)
wv = statistics.fmean(cv(idx.get(w, ds)) for ds in D)
tm = statistics.fmean(x["train_mean"]["cv_r2"] for x in nd if x["target"] == "y")
print(f"  winner {wv:.9f} train-mean {tm:.9f} diff {wv - tm:+.9f}")
x = row(w)
print(f"  winner row: cv {x['cv']:+.6f} r2 {x['r2']:+.7f} ic {x['ic']:+.5f} cv>0 on {sum(1 for ds in D if cv(idx.get(w, ds)) > 0)}")
for lab, k in (("c", cfgkey(**BR, ridge=1.0)), ("d", cfgkey(**LIN, ridge="gcv"))):
    x = row(k)
    print(f"  ({lab}) cv {x['cv']:+.5f} r2 {x['r2']:+.5f} ic {x['ic']:+.5f} cv>0 on {sum(1 for ds in D if cv(idx.get(k, ds)) > 0)}")
