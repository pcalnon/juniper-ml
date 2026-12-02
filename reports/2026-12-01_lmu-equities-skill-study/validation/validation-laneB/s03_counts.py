"""Lane B: return-target cell counts (R2 vs train mean > 0, dm_t > 0/2), data-driven theta by look-back, clamp theta axis."""
import gzip
import json
import os
import statistics as st

R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "reports", "2026-12-01_lmu-equities-skill-study"))


def load(name):
    out = []
    with gzip.open(os.path.join(R, "results", name + ".jsonl.gz"), "rt") as fh:
        for line in fh:
            rec = json.loads(line)
            if rec.get("ok"):
                out.append(rec)
    return out


def target(rec):
    return (rec["cfg"].get("proto") or {}).get("target", "y")


allret = []
for name in ("s1_ofat", "g02_prototypes", "g04_std_guard_abstain", "g05_clamp"):
    recs = load(name)
    ret = [r for r in recs if target(r) == "y"]
    allret += ret
    r2 = [r["result"]["pooled"]["r2_os_vs_trainmean"] for r in ret]
    dm = [r["result"]["pooled"]["dm_t_vs_trainmean"] for r in ret if r["result"]["pooled"]["dm_t_vs_trainmean"] is not None]
    cv = [r["result"]["cv_r2"] for r in ret]
    print(f"{name:24s} return cells {len(ret):5d}  cv_r2>0 {sum(x > 0 for x in cv):3d}  R2os>0 {sum(x > 0 for x in r2):3d}  dm_t>0 {sum(x > 0 for x in dm):3d}  dm_t>2 {sum(x > 2 for x in dm):3d}  max dm_t {max(dm):+.2f}  max R2os {max(r2):+.6f}")
    pos = [(r["result"]["pooled"]["r2_os_vs_trainmean"], r["result"]["pooled"]["dm_t_vs_trainmean"], r["dataset"], json.dumps(r["cfg"], sort_keys=True)) for r in ret if r["result"]["pooled"]["r2_os_vs_trainmean"] > 0]
    for p in sorted(pos, reverse=True)[:6]:
        print("    R2os>0:", f"{p[0]:+.6f} dm_t {p[1]:+.2f}", p[2], p[3][:160])

# by configuration: mean IC and dm_t; the best configurations by mean dm_t and by mean IC (what A.6 does NOT select on)
by_cfg = {}
for r in allret:
    k = json.dumps(r["cfg"], sort_keys=True)
    by_cfg.setdefault(k, []).append(r)
rows = []
for k, rs in by_cfg.items():
    if len(rs) < 12:
        continue
    p = [x["result"]["pooled"] for x in rs]
    rows.append((st.mean(x["result"]["cv_r2"] for x in rs), st.mean(q["r2_os_vs_trainmean"] for q in p), st.mean(q["dm_t_vs_trainmean"] for q in p if q["dm_t_vs_trainmean"] is not None), st.mean(q["ic_pearson"] for q in p if q["ic_pearson"] is not None), max(q["dm_t_vs_trainmean"] for q in p if q["dm_t_vs_trainmean"] is not None), k))
print("\nconfigs with >=12 datasets:", len(rows))
print("top 5 by mean dm_t:")
for row in sorted(rows, key=lambda x: -x[2])[:5]:
    print(f"   cv {row[0]:+.5f} R2os {row[1]:+.6f} dm_t {row[2]:+.3f} (max {row[4]:+.2f}) IC {row[3]:+.4f} {row[5][:170]}")
print("top 5 by |mean IC|:")
for row in sorted(rows, key=lambda x: -abs(x[3]))[:5]:
    print(f"   cv {row[0]:+.5f} R2os {row[1]:+.6f} dm_t {row[2]:+.3f} IC {row[3]:+.4f} {row[5][:170]}")

# data-driven theta per look-back (vol-d block, theta null) from fold diagnostics
g03 = load("g03_volatility_control_trends")
th = {}
for r in g03:
    if r["tags"]["block"] == "vol-d" and r["cfg"]["d"] == 8:
        lb = r["dataset"].split("_lb")[1]
        th.setdefault(lb, []).extend(f["diagnostics"]["theta"] for f in r["result"]["folds"])
print("\ndata-driven theta by look-back (vol-d, d 8):", {k: (min(v), max(v)) for k, v in th.items()})

# clamp theta axis vs the service (S1 theta-linear-gcv)
s1 = load("s1_ofat")
g05 = load("g05_clamp")
g04 = load("g04_std_guard_abstain")
svc = {}
for r in s1:
    if r["tags"]["block"] == "theta-linear-gcv":
        svc.setdefault(r["cfg"]["theta"], []).append(r["result"]["cv_r2"])
cl = {}
for r in g05:
    if r["tags"]["block"] == "clamp-theta-linear-gcv" and r["cfg"]["proto"] == {"clamp": True}:
        cl.setdefault(r["cfg"]["theta"], []).append(r["result"]["cv_r2"])
cg = {}
for r in g04:
    if r["tags"]["block"] == "guard-theta-linear-gcv" and r["cfg"]["proto"] == {"const_guard": 1e-08}:
        cg.setdefault(r["cfg"]["theta"], {})[r["dataset"]] = r["result"]
print("\ntheta: service mean cv_r2 -> clamp mean cv_r2")
for t in sorted(svc):
    print(f"  theta {t:6.1f}: service {st.mean(svc[t]):+.4g}  clamp {st.mean(cl[t]):+.4g}  {'WORSE' if st.mean(cl[t]) < st.mean(svc[t]) else 'better'}")
print("\nconst_guard at theta 21: per-dataset cv_r2 and worst fold r2")
for ds, res in sorted(cg[21.0].items()):
    print(f"  {ds:26s} cv_r2 {res['cv_r2']:+.4g}  fold_r2 {[round(x, 3) if abs(x) < 1e3 else float(f'{x:.3g}') for x in res['fold_r2']]}  null_model {[f['diagnostics']['null_model'] for f in res['folds']]}")
