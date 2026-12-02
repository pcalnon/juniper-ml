"""Part F: F.1 table and text, dm_lags.jsonl, F.2 trends, the own-ticker null (round-2 lane a)."""

import json
import statistics

from vlib import C, D, Index, canon, cfgkey, cv, dm, ic, jl, load_results, nondefault_proto, p, po, r2, skill

G02 = load_results("g02_prototypes.jsonl.gz")
G03 = load_results("g03_volatility_control_trends.jsonl.gz")
G05 = load_results("g05_clamp.jsonl.gz")
print("g03 records", len(jl(p("results", "g03_volatility_control_trends.jsonl.gz"))), "ok", len(G03))
idx = Index(G02 + G03 + G05)
mean = statistics.fmean
VF = dict(readout="linear", ridge="gcv", d=16, theta=None)


def summ(key, dss=D):
    rs = idx.rows(key, dss)
    return dict(cv=mean(cv(r) for r in rs), cvpos=sum(1 for r in rs if cv(r) > 0), r2=mean(r2(r) for r in rs), r2pos=sum(1 for r in rs if r2(r) > 0),
                ic=mean(ic(r) for r in rs), dm=mean(dm(r) for r in rs), dm2=sum(1 for r in rs if dm(r) > 2), skill=sum(1 for r in rs if skill(r)), rs=rs)


print("\n== F.1 table (vol-features, linear/gcv, d 16, theta auto, target |y|)")
for feat, al in (("ret_range", "previous"), ("ret_range", "current"), ("absret_range", "current"), ("raw", "previous")):
    s = summ(cfgkey(**VF, proto={"target": "abs", "features": feat, "alignment": al}))
    print(f"  {feat:12s} {al:8s}: cv {s['cv']:+.4f} ({s['cvpos']}) R2 {s['r2']:+.4f} (pos {s['r2pos']}) IC {s['ic']:+.4f} dm {s['dm']:+.3f} ({s['dm2']}) skill {s['skill']}")
s = summ(cfgkey(**VF, proto={"target": "abs", "features": "raw"}))
print("  raw previous per dataset: " + ", ".join(f"{r['dataset']} R2 {r2(r):+.3f} dm {dm(r):+.2f}" for r in s["rs"]))
aapl = [r2(r) for r in s["rs"] if r["dataset"].startswith("aapl")]
mc = [r2(r) for r in s["rs"] if r["dataset"].startswith("megacap5")]
print(f"  raw previous: AAPL R2 all negative {all(x < 0 for x in aapl)} ({min(aapl):+.3f}..{max(aapl):+.3f}); mean R2 over the 10 datasets other than megacap5's two worst: "
      f"{mean(sorted([r2(r) for r in s['rs']])[2:]):+.4f}; mean R2 excluding all megacap5: {mean([r2(r) for r in s['rs'] if not r['dataset'].startswith('megacap5')]):+.4f}")

print("\n== dm_lags.jsonl")
rows = jl(p("validation", "dm_lags.jsonl"))
print("rows", len(rows), "blocks", {b: sum(1 for r in rows if r["tags"]["block"] == b) for b in {r["tags"]["block"] for r in rows}})
pc = [r for r in rows if r["tags"]["block"] == "posctl-vol"]
for lab, dss in (("D", D), ("C1/C2", C[:4]), ("C3", C[4:]), ("all", D + C)):
    rs = [r for r in pc if r["dataset"] in dss]
    l7 = sum(1 for r in rs if r["dm_t_rule"] > 2)
    l15 = sum(1 for r in rs if r["dm_t_by_lag"]["15"] > 2)
    l30 = sum(1 for r in rs if r["dm_t_by_lag"]["30"] > 2)
    mono = sum(1 for r in rs if r["dm_t_rule"] > r["dm_t_by_lag"]["15"] > r["dm_t_by_lag"]["30"])
    print(f"  {lab:6s} n {len(rs)} rule lags {sorted({r['rule_lag'] for r in rs})} n_dates {min(r['n_dates'] for r in rs)}..{max(r['n_dates'] for r in rs)}; dm_t>2 at 7/15/30: {l7}/{l15}/{l30}; falls 7>15>30 on {mono}; "
          f"lag15 {min(r['dm_t_by_lag']['15'] for r in rs):+.3f}..{max(r['dm_t_by_lag']['15'] for r in rs):+.3f}; ACF1 {min(r['acf1'] for r in rs):.3f}..{max(r['acf1'] for r in rs):.3f}; ACF20 {min(r['acf20'] for r in rs):.3f}..{max(r['acf20'] for r in rs):.3f}; R2 {min(r['r2_os_vs_trainmean'] for r in rs):+.4f}..{max(r['r2_os_vs_trainmean'] for r in rs):+.4f}")
for r in pc:
    if r["dataset"] in C[:4]:
        print(f"    {r['dataset']}: lag7 {r['dm_t_rule']:+.3f} lag15 {r['dm_t_by_lag']['15']:+.3f} lag30 {r['dm_t_by_lag']['30']:+.3f}")
oth = [r for r in rows if r["tags"]["block"] != "posctl-vol"]
ch = [max(r["dm_t_rule"], *r["dm_t_by_lag"].values()) - min(r["dm_t_rule"], *r["dm_t_by_lag"].values()) for r in oth]
print(f"  a-best-service rows {len(oth)}: dm_t range over all lags {min(min(r['dm_t_rule'], *r['dm_t_by_lag'].values()) for r in oth):+.3f}..{max(max(r['dm_t_rule'], *r['dm_t_by_lag'].values()) for r in oth):+.3f}; largest move across lags {max(ch):.3f}; any > 0: {sum(1 for r in oth if max(r['dm_t_rule'], *r['dm_t_by_lag'].values()) > 0)}")
# the D posctl in dm_lags vs g03/g06 records: same config?
G06 = load_results("g06_confirmation.jsonl.gz")
i6 = Index(G06)
pk = cfgkey(**VF, proto={"target": "abs", "features": "ret_range", "alignment": "current"})
for r in pc:
    src = idx if r["dataset"] in D else i6
    rec = src.get(pk, r["dataset"])
    if abs(dm(rec) - r["dm_t_rule"]) > 1e-12 or abs(r2(rec) - r["r2_os_vs_trainmean"]) > 1e-12:
        print("   MISMATCH dm_lags vs record", r["dataset"], dm(rec), r["dm_t_rule"])
print("  dm_lags posctl rows equal the g03 (D) / g06 (C) records' dm_t and R2: checked")
r2all = [r["r2_os_vs_trainmean"] for r in pc]
print(f"  posctl R2 over the 20: {min(r2all):+.4f}..{max(r2all):+.4f}; all positive {all(x > 0 for x in r2all)}")

print("\n== F.2 alignment (vol-features, d 16)")
for f in ("raw", "window_z", "logrel", "returns", "ret_range", "absret", "absret_range"):
    a = cfgkey(**VF, proto={"target": "abs", "features": f, "alignment": "previous"})
    b = cfgkey(**VF, proto={"target": "abs", "features": f, "alignment": "current"})
    sa, sb = summ(a), summ(b)
    up_cv = sum(1 for x, y in zip(sa["rs"], sb["rs"]) if cv(y) > cv(x))
    up_r2 = sum(1 for x, y in zip(sa["rs"], sb["rs"]) if r2(y) > r2(x))
    dn_dm = sum(1 for x, y in zip(sa["rs"], sb["rs"]) if dm(y) < dm(x))
    print(f"  {f:12s} cv {sa['cv']:+.5g} -> {sb['cv']:+.5g} (diff {sb['cv'] - sa['cv']:+.4f}; up {up_cv}/12) R2 up {up_r2}/12; dm {sa['dm']:+.3f} -> {sb['dm']:+.3f} (down {dn_dm}/12); skill {sa['skill']} -> {sb['skill']}; IC {sa['ic']:+.4f} -> {sb['ic']:+.4f}")

VB = dict(readout="linear", ridge="gcv")
P = {"target": "abs", "features": "absret_range", "alignment": "current"}
print("\n== F.2 d (theta auto)")
dres = {}
for d in (1, 2, 3, 4, 6, 8, 12, 16, 24, 32):
    s = summ(cfgkey(**VB, theta=None, d=d, proto=P))
    dres[d] = s
    print(f"  d {d:2d}: cv {s['cv']:+.4f} dm {s['dm']:+.3f} R2 {s['r2']:+.4f}")
d3d4 = [cv(a) - cv(b) for a, b in zip(dres[3]["rs"], dres[4]["rs"])]
print(f"  d3-d4 mean {mean(d3d4):+.4f} positive {sum(1 for x in d3d4 if x > 0)}/12")
print(f"  d16 below best of d2..8 on {sum(1 for i in range(12) if max(cv(dres[d]['rs'][i]) for d in (2, 3, 4, 6, 8)) > cv(dres[16]['rs'][i]))}/12")
print(f"  d16 below best of d2,3,4,8 (the d values the note lists) on {sum(1 for i in range(12) if max(cv(dres[d]['rs'][i]) for d in (2, 3, 4, 8)) > cv(dres[16]['rs'][i]))}/12")
for u in ("aapl", "megacap5", "sector5"):
    ii = [i for i, ds in enumerate(D) if ds.startswith(u)]
    best = max(dres, key=lambda d: mean(cv(dres[d]["rs"][i]) for i in ii))
    print(f"  {u}: best d {best}; d3 {mean(cv(dres[3]['rs'][i]) for i in ii):+.4f}; d32 {mean(cv(dres[32]['rs'][i]) for i in ii):+.4f} (d32 datasets>0: {sum(1 for i in ii if cv(dres[32]['rs'][i]) > 0)}/4)")
print(f"  dm_t monotone falling over d: {all(dres[b]['dm'] < dres[a]['dm'] for a, b in zip(list(dres), list(dres)[1:]))}; rises at {[(a, b) for a, b in zip(list(dres), list(dres)[1:]) if dres[b]['dm'] >= dres[a]['dm']]}")

print("\n== F.2 theta (d 8)")
tres = {}
for t in (3.0, 5.0, 10.0, 21.0, 42.0, 63.0, 91.0, 126.0, 182.0):
    s = summ(cfgkey(**VB, d=8, theta=t, proto=P))
    tres[t] = s
    print(f"  theta {t:5g}: cv {s['cv']:+.4f} dm {s['dm']:+.3f} R2 {s['r2']:+.4f}")
t2142 = [cv(a) - cv(b) for a, b in zip(tres[21.0]["rs"], tres[42.0]["rs"])]
print(f"  theta21-theta42 mean {mean(t2142):+.4f} positive {sum(1 for x in t2142 if x > 0)}/12")
print("  data-driven theta in vol-d d 8 fold diagnostics: " + str({lb: sorted({f['diagnostics'].get('theta') for r in dres[8]['rs'] if r['dataset'].endswith('_lb' + lb) for f in r['result']['folds']}) for lb in ('32', '64')}))

print("\n== F.2 several windows (d 8) and single window")
for tm in ([1.0], [0.25, 1.0], [0.1, 0.33, 1.0], [0.05, 0.2, 1.0], [0.05, 0.2, 1.0, 3.0]):
    print(f"  {tm}: cv {summ(cfgkey(**VB, d=8, theta=None, proto={**P, 'theta_multipliers': tm}))['cv']:+.4f}")
print(f"  single window d 8 theta auto: {summ(cfgkey(**VB, d=8, theta=None, proto=P))['cv']:+.4f}")

print("\n== F.2 ridge (linear, d 8) and RFF")
for rv in (0.0, 0.1, 1.0, 10.0, 100.0, 1000.0, 10000.0, "gcv"):
    s = summ(cfgkey(readout="linear", d=8, theta=None, ridge=rv, proto=P))
    print(f"  linear ridge {rv}: cv {s['cv']:+.4f}")
for rv in (0.1, 1.0, 10.0, 100.0, 1000.0, "gcv"):
    s = summ(cfgkey(readout="rff", rff_features=256, rff_gamma="median", d=8, theta=None, ridge=rv, proto=P))
    print(f"  rff ridge {rv}: cv {s['cv']:+.4f} (datasets > 0: {s['cvpos']})")

print("\n== F.2 benchmark (d 1, absret, current) by theta, and the best g03 LMU row")
for t in (5.0, 10.0, 21.0, 42.0, 63.0, 91.0):
    s = summ(cfgkey(readout="linear", ridge="gcv", d=1, theta=t, proto={"target": "abs", "features": "absret", "alignment": "current"}))
    print(f"  benchmark theta {t:g}: cv {s['cv']:+.4f} R2 {s['r2']:+.4f} IC {s['ic']:+.4f}")
lmu_rows = []
for r in G03:
    if r["tags"]["block"] == "vol-benchmark-rollmean":
        continue
    lmu_rows.append(canon(r["cfg"]))
best = sorted({k for k in lmu_rows}, key=lambda k: -summ(k)["cv"])[:5]
for k in best:
    j = json.loads(k)
    print(f"  top g03 LMU row: cv {summ(k)['cv']:+.4f} {j['readout']}/{j['ridge']} d {j['d']} theta {j['theta']} {nondefault_proto(k)}")
lmu = cfgkey(**VB, d=8, theta=21.0, proto=P)
roll = cfgkey(readout="linear", ridge="gcv", d=1, theta=10.0, proto={"target": "abs", "features": "absret", "alignment": "current"})
sl, sr = summ(lmu), summ(roll)
dcv = [cv(a) - cv(b) for a, b in zip(sl["rs"], sr["rs"])]
dr2 = [r2(a) - r2(b) for a, b in zip(sl["rs"], sr["rs"])]
print(f"  LMU d8 t21 cv {sl['cv']:+.4f} R2 {sl['r2']:+.4f} IC {sl['ic']:+.4f}; roll cv {sr['cv']:+.4f} R2 {sr['r2']:+.4f} IC {sr['ic']:+.4f}")
print(f"  paired: cv {mean(dcv):+.4f} pos {sum(1 for x in dcv if x > 0)}/12 {[D[i] for i, x in enumerate(dcv) if x > 0]}; R2 {mean(dr2):+.4f} pos {sum(1 for x in dr2 if x > 0)}/12")

print("\n== F.2 per universe at theta 21, d 8")
for u in ("aapl", "megacap5", "sector5"):
    dss = [d for d in D if d.startswith(u)]
    s = summ(lmu, dss)
    print(f"  {u}: cv {s['cv']:+.4f} (>0 {s['cvpos']}/4) R2 {s['r2']:+.4f} dm {min(dm(r) for r in s['rs']):+.2f}..{max(dm(r) for r in s['rs']):+.2f}")

print("\n== own-ticker null (null_reference_ticker_*.json)")
for fn, dss in (("null_reference_ticker_dev.json", D), ("null_reference_ticker_confirm.json", C)):
    es = json.load(open(p("results", fn)))
    for tgt in ("abs", "y"):
        e = [x for x in es if x["target"] == tgt and x["dataset"] in dss]
        for u in sorted({x["dataset"].rsplit("_lb", 1)[0] for x in e}):
            ee = [x for x in e if x["dataset"].startswith(u + "_lb")]
            rr = [x["ticker_train_mean"]["pooled"]["r2_os_vs_trainmean"] for x in ee]
            dd = [x["ticker_train_mean"]["pooled"]["dm_t_vs_trainmean"] for x in ee]
            ps = sum(1 for a, b in zip(rr, dd) if a > 0 and b is not None and b > 2)
            tmcv = [x["train_mean"]["cv_r2"] for x in ee]
            print(f"  {fn[15:-5]:14s} {tgt:3s} {u:20s} R2 {[round(x, 5) for x in rr]} dm {[None if x is None else round(x, 2) for x in dd]} pass {ps}/{len(ee)} train-mean cv {[round(x, 4) for x in tmcv]}")
