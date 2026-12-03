"""Part G.1: independent re-selection over S1, S2, S4, S4b."""
import hashlib
import json
from collections import defaultdict

from vlib import load, jload, R

PROTO_D = {"alignment": "previous", "features": "raw", "feature_subset": None, "theta_multipliers": None, "gamma_scale": None,
           "target": "y", "std_guard": None, "null_abstain": False, "const_guard": None, "clamp": False}
MODEL_KEYS = ["readout", "ridge", "d", "theta", "rff_features", "rff_gamma"]
DEV = sorted(k for k in jload("datasets.json") if k.endswith("_lb32") or k.endswith("_lb64"))
assert len(DEV) == 12, DEV


def canon(cfg):
    m = {k: cfg.get(k) for k in MODEL_KEYS}
    extra = set(cfg) - set(MODEL_KEYS) - {"proto"}
    assert not extra, extra
    p = dict(PROTO_D)
    p.update(cfg.get("proto") or {})
    return json.dumps({"m": m, "p": p}, sort_keys=True)


files = ["results/s1_ofat.jsonl.gz", "results/g02_prototypes.jsonl.gz", "results/g04_std_guard_abstain.jsonl.gz", "results/g05_clamp.jsonl.gz"]
slots = defaultdict(dict)
conflicts = 0
nrec = 0
for f in files:
    for r in load(f):
        if not r.get("ok"):
            print("ERROR record in", f)
            continue
        if r["dataset"] not in DEV:
            continue
        nrec += 1
        k = canon(r["cfg"])
        prev = slots[k].get(r["dataset"])
        if prev is not None and prev["result"]["fold_r2"] != r["result"]["fold_r2"]:
            conflicts += 1
        slots[k][r["dataset"]] = r
print("records read", nrec, "canonical configs", len(slots), "conflicts", conflicts)

rows = []
for k, runs in slots.items():
    if set(runs) != set(DEV):
        print("incomplete config:", k, len(runs))
        continue
    c = json.loads(k)
    res = [runs[d]["result"] for d in DEV]
    rows.append({
        "k": k, "c": c, "service": c["p"] == PROTO_D, "target": c["p"]["target"],
        "cv": sum(x["cv_r2"] for x in res) / 12,
        "wins": sum(1 for x in res if x["cv_r2"] > 0),
        "r2os": sum(x["pooled"]["r2_os_vs_trainmean"] for x in res) / 12,
        "ic": sum(x["pooled"]["ic_pearson"] for x in res) / 12 if all(x["pooled"]["ic_pearson"] is not None for x in res) else None,
        "dm2": sum(1 for x in res if (x["pooled"]["dm_t_vs_trainmean"] or 0) > 2),
        "skill": sum(1 for x in res if x["pooled"]["r2_os_vs_trainmean"] > 0 and (x["pooled"]["dm_t_vs_trainmean"] or 0) > 2),
        "sig": hashlib.sha256(json.dumps([x["fold_r2"] for x in res]).encode()).hexdigest()[:12],
    })
ret = [r for r in rows if r["target"] == "y"]
ctl = [r for r in rows if r["target"] != "y"]
svc = [r for r in ret if r["service"]]
print("return-target configs on all 12:", len(ret), "service-supported:", len(svc), "positive-control configs:", len(ctl))
print("distinct result signatures among return-target configs:", len({r["sig"] for r in ret}))
print("return configs with any dataset cv_r2>0:", sum(1 for r in ret if r["wins"] > 0), "; with any skill cell:", sum(1 for r in ret if r["skill"] > 0), "; with any dm_t>2:", sum(1 for r in ret if r["dm2"] > 0))
ret.sort(key=lambda r: r["cv"], reverse=True)
svc.sort(key=lambda r: r["cv"], reverse=True)
print("\nTOP 8 overall:")
for r in ret[:8]:
    print(f"  cv={r['cv']:+.7f} wins={r['wins']} r2os={r['r2os']:+.7f} ic={r['ic']} svc={r['service']} {r['k']}")
print("\nTOP 3 service:")
for r in svc[:3]:
    print(f"  cv={r['cv']:+.7f} wins={r['wins']} r2os={r['r2os']:+.7f} ic={r['ic']} {r['k']}")

# dump a duplicate-signature report: configs that are computationally identical
sig = defaultdict(list)
for r in ret:
    sig[r["sig"]].append(r["k"])
print("\nsignature groups with >1 config:")
for s, ks in sig.items():
    if len(ks) > 1:
        print(" ", s, len(ks))
        for k in ks:
            print("     ", k)

# compare against the stored selection.json
sel = jload("results/selection.json")
print("\nselection.json:", {k: sel[k] for k in ("n_configs_measured_return_target", "n_configs_measured_service_supported", "n_configs_positive_control")}, "conflicts", len(sel["duplicate_conflicts"]))
for key in ("best_overall", "best_service_supported"):
    b = sel[key]
    print(key, b["mean_cv_r2"], b["datasets_cv_r2_positive"], b["mean_r2os"], b["mean_ic"], json.dumps(b["cfg"], sort_keys=True))
