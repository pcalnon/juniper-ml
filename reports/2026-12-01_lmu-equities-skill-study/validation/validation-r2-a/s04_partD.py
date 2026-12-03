"""Part D: table, reversal paragraph, worst-numbers paragraph; H3 per universe (I.2a); post-hoc g10 (round-2 lane a)."""

import json
import statistics

from vlib import C, D, Index, canon, cfgkey, cv, dm, ic, load_results, nondefault_proto, po, r2, skill, target_of

S1 = load_results("s1_ofat.jsonl.gz")
G02 = load_results("g02_prototypes.jsonl.gz")
G04 = load_results("g04_std_guard_abstain.jsonl.gz")
G05 = load_results("g05_clamp.jsonl.gz")
idx = Index(S1 + G02 + G04 + G05)
mean = statistics.fmean
R1 = dict(readout="rff", ridge=1.0, rff_features=256, rff_gamma="median", d=16, theta=None)
R1000 = dict(readout="rff", ridge=1000.0, rff_features=256, rff_gamma="median", d=16, theta=None)
L1000 = dict(readout="linear", ridge=1000.0, d=16, theta=None)
LG = dict(readout="linear", ridge="gcv", d=16, theta=None)


def m(key, fn=cv, dss=D):
    return mean(fn(idx.get(key, ds)) for ds in dss)


print("== alignment row (H2)")
for name, base in (("rff/1.0", R1), ("linear/1000", L1000), ("rff/1000", R1000), ("linear/gcv", LG)):
    a, b = cfgkey(**base), cfgkey(**base, proto={"alignment": "current"})
    print(f"  {name}: cv {m(a):+.5f} -> {m(b):+.5f}; IC {m(a, ic):+.4f} -> {m(b, ic):+.4f}")

print("\n== feature rows at linear/1000, rff/1.0, rff/1000, linear/gcv (previous and current)")
for name, base in (("linear/1000", L1000), ("rff/1.0", R1), ("rff/1000", R1000), ("linear/gcv", LG)):
    for al in ("previous", "current"):
        out = []
        for f in ("raw", "window_z", "logrel", "returns", "returns_min", "ret_range"):
            out.append(f"{f} {m(cfgkey(**base, proto={'features': f, 'alignment': al})):+.6g}")
        print(f"  {name} {al}: " + "; ".join(out))

print("\n== H3 per universe: raw vs each scale-free input (previous alignment), at linear/1000 and rff/1.0 and rff/1000")
for name, base in (("linear/1000", L1000), ("rff/1.0", R1), ("rff/1000", R1000)):
    for u in ("aapl", "megacap5", "sector5"):
        dss = [d for d in D if d.startswith(u)]
        raw = m(cfgkey(**base, proto={"features": "raw"}), dss=dss)
        parts = []
        for f in ("window_z", "logrel", "returns", "returns_min", "ret_range"):
            v = m(cfgkey(**base, proto={"features": f}), dss=dss)
            parts.append(f"{f} {v:+.4f} ({'better' if v > raw else 'WORSE'} {v - raw:+.4f})")
        print(f"  {name:11s} {u:9s} raw {raw:+.4f}: " + "; ".join(parts))

print("\n== feature_subset at linear/gcv and rff/1000")
for name, base in (("linear/gcv", LG), ("rff/1000", R1000)):
    out = []
    for sub in ([3], [0, 1, 2, 3], [0, 1, 2, 3, 4], [0, 1, 2, 3, 4, 5, 6, 12, 13], None):
        out.append(f"{sub if sub is None else len(sub)}: {m(cfgkey(**base, proto={'feature_subset': sub})):+.5f}")
    print(f"  {name}: " + "; ".join(out))

print("\n== theta_multipliers at rff/1000 and linear/gcv")
for name, base in (("rff/1000", R1000), ("linear/gcv", LG)):
    out = []
    for tm in ([1.0], [0.25, 1.0], [0.1, 0.33, 1.0], [0.05, 0.2, 1.0], [0.05, 0.2, 1.0, 3.0]):
        out.append(f"{tm}: {m(cfgkey(**base, proto={'theta_multipliers': tm})):+.6g}")
    print(f"  {name}: " + "; ".join(out))

print("\n== logrel / current blow-ups and the guards (g04, g05)")
CG = {"const_guard": 1e-08, "null_abstain": True}
for lab, pr in (("raw/current", {"alignment": "current"}), ("returns/current", {"features": "returns", "alignment": "current"}),
                ("logrel/previous", {"features": "logrel"}), ("logrel/current", {"features": "logrel", "alignment": "current"}),
                ("window_z/current", {"features": "window_z", "alignment": "current"}), ("multitheta 0.1,0.33,1", {"theta_multipliers": [0.1, 0.33, 1.0]})):
    a = cfgkey(**LG, proto=pr)
    b = cfgkey(**LG, proto={**pr, **CG})
    c = cfgkey(**LG, proto={**pr, **CG, "clamp": True})
    vb = m(b) if all(idx.has(b, ds) for ds in D) else None
    vc = m(c) if all(idx.has(c, ds) for ds in D) else None
    line = f"  {lab:22s}: S2 {m(a):+.8g}; +cg+na {vb if vb is None else format(vb, '+.8g')}; +clamp {vc if vc is None else format(vc, '+.8g')}"
    if vb is not None:
        same = [ds for ds in D if idx.get(a, ds)["result"]["fold_r2"] == idx.get(b, ds)["result"]["fold_r2"]]
        aapl = [ds for ds in D if ds.startswith("aapl")]
        line += f"; datasets bit-identical under cg+na: {len(same)}/12 (AAPL {sum(1 for ds in aapl if ds in same)}/4)"
        print(line)
        for ds in aapl:
            x, y = cv(idx.get(a, ds)), cv(idx.get(b, ds))
            print(f"      {ds}: {x:+.10g} -> {y:+.10g} (rel change {abs(y - x) / abs(x):.2e})")
        continue
    print(line)

print("\n== worst S2 return rows (mean cv_r2 over D), all blocks")
rows = {}
for r in G02:
    k = canon(r["cfg"])
    if target_of(k) == "y":
        rows.setdefault(k, r["tags"]["block"])
ranked = sorted(((m(k), b, nondefault_proto(k), json.loads(k)["readout"], json.loads(k)["ridge"]) for k, b in rows.items()), key=lambda t: t[0])
for v, b, pr, ro, rg in ranked[:14]:
    print(f"  {v:+.6g}  {b:24s} {ro}/{rg} {pr}")

print("\n== reversal: mean pooled IC of returns_min / ret_range rows by readout and alignment; within-fold IC")
for f in ("returns_min", "ret_range"):
    for name, base in (("linear/gcv", LG), ("linear/1000", L1000), ("rff/1000", R1000), ("rff/1.0", R1)):
        for al in ("previous", "current"):
            k = cfgkey(**base, proto={"features": f, "alignment": al})
            rs = idx.rows(k, D)
            folds = [x for r in rs for x in (po(r, "ic_per_fold") or []) if x is not None]
            print(f"  {f:11s} {name:11s} {al:8s} pooled IC {mean(ic(r) for r in rs):+.5f} (neg {sum(1 for r in rs if ic(r) < 0)}/12) within-fold mean {mean(folds):+.4f} neg {sum(1 for x in folds if x < 0)}/{len(folds)}  R2>0 {sum(1 for r in rs if r2(r) > 0)}/12")

print("\n== post-hoc g10 (dev, confirm)")
for lab, fn, dss in (("dev", "g10_posthoc_dev.jsonl.gz", D), ("confirm", "g10_posthoc_confirm.jsonl.gz", C)):
    allrecs = load_results(fn)
    recs = [r for r in allrecs if r["dataset"] in dss]
    print(f"  {lab}: records {len(allrecs)} (datasets {len({r['dataset'] for r in allrecs})}); kept for this set {len(recs)}")
    blocks = {}
    for r in recs:
        blocks.setdefault(r["tags"]["block"], []).append(r)
    for b, rs in blocks.items():
        rs = sorted(rs, key=lambda r: dss.index(r["dataset"]))
        ics = [ic(r) for r in rs]
        wf = [x for r in rs for x in (po(r, "ic_per_fold") or []) if x is not None]
        print(f"   {b:28s} n {len(rs)} cv {mean(cv(r) for r in rs):+.4f} R2>0 {sum(1 for r in rs if r2(r) > 0)} skill {sum(1 for r in rs if skill(r))} IC {min(ics):+.4f}..{max(ics):+.4f} (neg {sum(1 for x in ics if x < 0)}) R2 {min(r2(r) for r in rs):+.5f}..{max(r2(r) for r in rs):+.5f} dm {min(dm(r) for r in rs):+.2f}..{max(dm(r) for r in rs):+.2f}; within-fold IC mean {mean(wf):+.4f} (pos {sum(1 for x in wf if x > 0)}/{len(wf)})")
        if b == "rawvol-rff-1000":
            for r in rs:
                f = po(r, "ic_per_fold")
                print(f"      {r['dataset']:24s} R2 {r2(r):+.5f} dm {dm(r):+.2f} skill {skill(r)} pooled IC {ic(r):+.4f} within-fold IC {[round(x, 3) for x in f]} mean {mean(f):+.4f}")
