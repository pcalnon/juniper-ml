"""Lane B: per-dataset paired differences behind the F.2 / C.2 trend claims (read-only on the evidence)."""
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


def key(cfg):
    return json.dumps(cfg, sort_keys=True)


g03 = load("g03_volatility_control_trends")
g02 = load("g02_prototypes")
DS = sorted({r["dataset"] for r in g03})
print("datasets", len(DS))


def table(recs, block, metric="cv_r2"):
    """{axis-value-cfg-key: {dataset: metric}} for one block."""
    out = {}
    for r in recs:
        if r["tags"]["block"] != block:
            continue
        val = r["result"]["cv_r2"] if metric == "cv_r2" else r["result"]["pooled"][metric]
        out.setdefault(key(r["cfg"]), {})[r["dataset"]] = val
    return out


def univ(ds):
    return ds.split("_")[0]


def paired(a, b, label):
    """a, b: {dataset: value}; prints mean(a-b), sd, n>0, per-universe mean diff, and the across-dataset sd of a."""
    ds = sorted(set(a) & set(b))
    diff = [a[d] - b[d] for d in ds]
    m = st.mean(diff)
    sd = st.stdev(diff) if len(diff) > 1 else float("nan")
    pos = sum(x > 0 for x in diff)
    by_u = {}
    for d, x in zip(ds, diff):
        by_u.setdefault(univ(d), []).append(x)
    lvl_sd = st.stdev([a[d] for d in ds])
    t_naive = m / (sd / len(diff) ** 0.5) if sd > 0 else float("nan")
    print(f"{label:58s} mean diff {m:+.4f} sd {sd:.4f} naive-t {t_naive:+.2f} pos {pos}/{len(diff)} | by universe " + " ".join(f"{u} {st.mean(v):+.4f}" for u, v in sorted(by_u.items())) + f" | level sd across datasets {lvl_sd:.4f}")
    return diff


def find(tab, **want):
    for k, v in tab.items():
        cfg = json.loads(k)
        flat = {**cfg, **(cfg.get("proto") or {})}
        if all(flat.get(kk) == vv for kk, vv in want.items()):
            return v
    raise KeyError(want)


for metric in ("cv_r2", "r2_os_vs_trainmean", "dm_t_vs_trainmean"):
    print(f"\n===== metric {metric} =====")
    # d axis
    tab = table(g03, "vol-d", metric)
    dvals = {}
    for k, v in tab.items():
        dvals[json.loads(k)["d"]] = v
    for d in sorted(dvals):
        print(f"  d {d:3d}: mean {st.mean(dvals[d].values()):+.4f}  by-universe " + " ".join(f"{u} {st.mean([x for dd, x in dvals[d].items() if univ(dd) == u]):+.4f}" for u in ("aapl", "megacap5", "sector5")))
    paired(dvals[3], dvals[2], "d3 - d2")
    paired(dvals[3], dvals[4], "d3 - d4")
    paired(dvals[3], dvals[8], "d3 - d8")
    paired(dvals[3], dvals[16], "d3 - d16 (service default)")
    # theta axis (d 8)
    tab = table(g03, "vol-theta", metric)
    tvals = {json.loads(k)["theta"]: v for k, v in tab.items()}
    for t in sorted(tvals):
        print(f"  theta {t:6.1f}: mean {st.mean(tvals[t].values()):+.4f}  by-universe " + " ".join(f"{u} {st.mean([x for dd, x in tvals[t].items() if univ(dd) == u]):+.4f}" for u in ("aapl", "megacap5", "sector5")))
    paired(tvals[21.0], tvals[10.0], "theta21 - theta10")
    paired(tvals[21.0], tvals[42.0], "theta21 - theta42")
    paired(tvals[21.0], tvals[63.0], "theta21 - theta63")
    paired(tvals[21.0], tvals[91.0], "theta21 - theta91")
    # alignment per feature
    tab = table(g03, "vol-features", metric)
    for feat in ("ret_range", "absret", "absret_range", "window_z", "returns", "logrel", "raw"):
        try:
            cur = find(tab, features=feat, alignment="current")
            prev = find(tab, features=feat, alignment="previous")
        except KeyError:
            continue
        paired(cur, prev, f"current - previous [{feat}]")
    # naive benchmark vs best LMU row (theta 21, d 8, absret_range, current)
    tabb = table(g03, "vol-benchmark-rollmean", metric)
    bvals = {json.loads(k)["theta"]: v for k, v in tabb.items()}
    for t in sorted(bvals):
        print(f"  rollmean theta {t:5.1f}: mean {st.mean(bvals[t].values()):+.4f}")
    best_lmu = tvals[21.0]
    paired(best_lmu, bvals[10.0], "best LMU (d8 theta21) - rollmean(d1 absret theta10)")
    best_b = max(bvals, key=lambda t: st.mean(bvals[t].values()))
    paired(best_lmu, bvals[best_b], f"best LMU - best rollmean (theta {best_b})")
