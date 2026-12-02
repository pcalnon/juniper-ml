"""Part E (S4 / S4b) checks: rebuild the E.1 table independently."""
import json
from collections import defaultdict

from vlib import load, resolve, summ, fmt

s1 = load("results/s1_ofat.jsonl.gz")
g4 = load("results/g04_std_guard_abstain.jsonl.gz")
g5 = load("results/g05_clamp.jsonl.gz")
for n, rs in (("g04", g4), ("g05", g5)):
    print(n, "records", len(rs), "errors", sum(1 for r in rs if not r.get("ok")), "distinct", len({r["task_id"] for r in rs}))
c1, m1 = resolve(s1, "grids/g01_ofat_service_knobs.json")
c4, m4 = resolve(g4, "grids/g04_std_guard_abstain.json")
c5, m5 = resolve(g5, "grids/g05_clamp.json")
print("missing", len(m1), len(m4), len(m5))


def key(c):
    cfg = c["cfg"]
    p = dict(cfg.get("proto") or {})
    return (cfg.get("readout"), str(cfg.get("ridge")), cfg.get("d"), cfg.get("theta"), json.dumps(p, sort_keys=True))


agg = defaultdict(list)
for c in c1 + c4 + c5:
    agg[key(c)].append(c)


def val(d, theta, proto):
    k = ("linear", "gcv", d, theta, json.dumps(proto, sort_keys=True))
    cs = agg.get(k)
    if not cs:
        return None
    # dedupe datasets
    byds = {}
    for c in cs:
        byds.setdefault(c["dataset"], c)
    assert len(byds) == 12, (k, len(byds))
    return summ(list(byds.values()))


cols = [("service", {}), ("std_guard", {"std_guard": 1e-8}), ("const_guard", {"const_guard": 1e-8}), ("null_abstain", {"null_abstain": True}),
        ("cg+na", {"const_guard": 1e-8, "null_abstain": True}), ("clamp", {"clamp": True}), ("clamp+cg+na", {"clamp": True, "const_guard": 1e-8, "null_abstain": True})]
rows = [(16, t) for t in (5.0, 10.0, 21.0, 42.0, 63.0, 91.0, 126.0, 182.0, 273.0, 365.0)] + [(d, None) for d in (1, 2, 3, 4, 6, 8, 12, 16, 24, 32)]
print("\nrow | " + " | ".join(n for n, _ in cols))
for d, t in rows:
    out = []
    for n, p in cols:
        s = val(d, t, p)
        out.append("--" if s is None else f"{s['cv_r2']:.7g}")
    print(f"d {d}, theta {t} | " + " | ".join(out))

print("\n-- other g04/g05 blocks")
for cs, name in ((c4, "g04"), (c5, "g05")):
    blocks = defaultdict(lambda: defaultdict(list))
    for c in cs:
        if c["block"] in ("guard-d-linear-gcv", "guard-theta-linear-gcv", "clamp-d-linear-gcv", "clamp-theta-linear-gcv"):
            continue
        blocks[c["block"]][json.dumps(c["axis"], sort_keys=True)].append(c)
    for b, groups in blocks.items():
        print("==", name, b)
        for k, g in groups.items():
            print("  ", k, fmt(summ(g)))
