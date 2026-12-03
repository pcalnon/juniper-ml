"""Part E: the E.1 table, its bullets, E.2's ranges (round-2 lane a)."""

import statistics

from vlib import D, Index, cfgkey, cv, load_results

idx = Index(load_results("s1_ofat.jsonl.gz") + load_results("g04_std_guard_abstain.jsonl.gz") + load_results("g05_clamp.jsonl.gz"))
mean = statistics.fmean
COLS = [("service", {}), ("std_guard", {"std_guard": 1e-08}), ("const_guard", {"const_guard": 1e-08}), ("null_abstain", {"null_abstain": True}),
        ("cg+na", {"const_guard": 1e-08, "null_abstain": True}), ("clamp", {"clamp": True}), ("clamp+cg+na", {"clamp": True, "const_guard": 1e-08, "null_abstain": True})]


def m(key):
    return mean(cv(idx.get(key, ds)) for ds in D)


rows = [("theta", t, dict(readout="linear", ridge="gcv", d=16, theta=t)) for t in (5.0, 10.0, 21.0, 42.0, 63.0, 91.0, 126.0, 182.0, 273.0, 365.0)]
rows += [("d", d, dict(readout="linear", ridge="gcv", theta=None, d=d)) for d in (1, 2, 3, 4, 6, 8, 12, 16, 24, 32)]
table = {}
for axis, val, base in rows:
    vals = {}
    for name, pr in COLS:
        k = cfgkey(**base, proto=pr) if pr else cfgkey(**base)
        vals[name] = m(k) if all(idx.has(k, ds) for ds in D) else None
    table[(axis, val)] = vals
    print(f"{axis:5s} {val:>5}: " + "  ".join(f"{n} {('%+.6g' % v) if v is not None else 'None'}" for n, v in vals.items()))

print("\n== bullet checks")
th = [v for a, v, _ in rows if a == "theta"]
dd = [v for a, v, _ in rows if a == "d"]
print("const_guard == service on every d row:", all(table[("d", d)]["const_guard"] == table[("d", d)]["service"] for d in dd))
print("const_guard == service on theta rows:", {t: table[("theta", t)]["const_guard"] == table[("theta", t)]["service"] for t in th})
print("null_abstain improves on theta rows:", {t: (table[("theta", t)]["null_abstain"] > table[("theta", t)]["service"], round(table[("theta", t)]["null_abstain"], 4)) for t in th})
print("null_abstain improves on d rows:", {d: (table[("d", d)]["null_abstain"] > table[("d", d)]["service"], round(table[("d", d)]["null_abstain"], 4)) for d in dd})
print("clamp better than service:", {f"{a}{v}": table[(a, v)]["clamp"] > table[(a, v)]["service"] for a, v, _ in rows})
beats = [(a, v) for a, v, _ in rows if table[(a, v)]["clamp+cg+na"] > table[(a, v)]["cg+na"]]
print("clamp+cg+na beats cg+na on", len(beats), "of", len(rows), beats)
for axis, vs in (("theta", th), ("d", dd)):
    cg = [(table[(axis, v)]["cg+na"], v) for v in vs]
    fu = [(table[(axis, v)]["clamp+cg+na"], v) for v in vs]
    print(f"{axis}: cg+na best {max(cg)} worst {min(cg)}; clamp+cg+na best {max(fu)} worst {min(fu)}")

print("\n== const_guard at theta 21: per-dataset cv_r2 and the megacap5 2017-2024 lb64 folds")
k = cfgkey(readout="linear", ridge="gcv", d=16, theta=21.0, proto={"const_guard": 1e-08})
for ds in D:
    r = idx.get(k, ds)
    print(f"  {ds:24s} cv {cv(r):+.6g} folds {[('%.4g' % x) for x in r['result']['fold_r2']]}")
r = idx.get(k, "megacap5_2017-2024_lb64")
f0 = r["result"]["fold_r2"][0]
print(f"  fold 0 {f0:.6g}; fold 0 / 60 = {f0 / 60:.6g}; row mean {m(k):.6g}; row mean without that dataset's fold 0 contribution {(m(k) * 12 - f0 / 5) / 12:.6g}")
