"""Counts: Part C header, C.1, Part D, G.1, I.1 (round-2 lane a)."""

import itertools
import json
import statistics
from collections import Counter, defaultdict

from vlib import C, D, PROTO_DEF, Index, canon, cv, dm, fmt, is_service, jl, load_results, nondefault_proto, p, r2, skill, target_of

S1 = load_results("s1_ofat.jsonl.gz")
G02 = load_results("g02_prototypes.jsonl.gz")
G04 = load_results("g04_std_guard_abstain.jsonl.gz")
G05 = load_results("g05_clamp.jsonl.gz")


def expand(gridname):
    g = json.load(open(p("grids", gridname)))
    out = []
    for b in g["blocks"]:
        axes = b.get("axes") or {}
        keys = list(axes)
        combos = itertools.product(*[axes[k] for k in keys]) if keys else [()]
        for combo in combos:
            cfg = json.loads(json.dumps(b.get("base") or {}))
            for k, v in zip(keys, combo):
                if k == "proto":
                    cfg["proto"] = {**(cfg.get("proto") or {}), **v}
                    continue
                parts = k.split(".")
                t = cfg
                for q in parts[:-1]:
                    t = t.setdefault(q, {})
                t[parts[-1]] = v
            out.append((b["name"], cfg))
    return out


print("== types of ridge/theta in all records (int vs float would split configurations)")
tc = Counter()
for r in S1 + G02 + G04 + G05:
    for k in ("ridge", "theta"):
        v = r["cfg"].get(k)
        tc[(k, type(v).__name__)] += 1
print(dict(tc))

print("\n== S1 (Part C header)")
pts = expand("g01_ofat_service_knobs.json")
keys = [canon(c) for _, c in pts]
cnt = Counter(keys)
print("grid points", len(pts), "distinct configurations", len(cnt))
for k, n in cnt.items():
    if n > 1:
        blocks = [b for (b, c), kk in zip(pts, keys) if kk == k]
        print("  repeated x", n, "in blocks", blocks, json.dumps({a: b for a, b in json.loads(k).items() if b is not None and a not in ("n_folds", "scheme", "proto")}), nondefault_proto(k))
print("records", len(load_results("s1_ofat.jsonl.gz")), "ok", sum(1 for r in S1 if r.get("ok")), "not ok", sum(1 for r in S1 if not r.get("ok")))
tid = defaultdict(list)
for r in S1:
    tid[r["task_id"]].append(r)
dups = {t: v for t, v in tid.items() if len(v) > 1}
ident = sum(1 for v in dups.values() if all(json.dumps(x["result"]["fold_r2"]) == json.dumps(v[0]["result"]["fold_r2"]) and json.dumps(x["result"]["pooled"], sort_keys=True) == json.dumps(v[0]["result"]["pooled"], sort_keys=True) and json.dumps(x["result"]["folds"], sort_keys=True) == json.dumps(v[0]["result"]["folds"], sort_keys=True) for x in v))
diffpid = sum(1 for v in dups.values() if len({x["pid"] for x in v}) > 1)
print("distinct task ids", len(tid), "ran twice", len(dups), "identical (fold_r2, pooled, folds)", ident, "different pid", diffpid)
s1cells = {}
for r in S1:
    s1cells.setdefault((canon(r["cfg"]), r["dataset"]), r)
print("distinct (canonical cfg, dataset) cells", len(s1cells), "datasets", len({d for _, d in s1cells}), "configs", len({k for k, _ in s1cells}))
print("all S1 datasets are D:", all(d in D for _, d in s1cells))
print("S1 configs that are not service-supported (prototype keys):", Counter(json.dumps(nondefault_proto(k), sort_keys=True) for k in {k for k, _ in s1cells} if not is_service(k)))

# first 27 records claim (Status line)
first27 = S1[:27]
print("first 27 S1 records: readout/ridge", Counter((r["cfg"]["readout"], r["cfg"].get("ridge")) for r in first27), "all cv_r2 < 0:", all(cv(r) < 0 for r in first27))


def dmv(r):
    x = dm(r)
    return float("-inf") if x is None else x


def cellstats(name, cells):
    rs = list(cells.values())
    pos = [r for r in rs if r2(r) is not None and r2(r) > 0]
    print(f"{name}: cells {len(rs)}; cv_r2>0 {sum(1 for r in rs if cv(r) > 0)}; dm_t>2 {sum(1 for r in rs if dmv(r) > 2)}; skill {sum(1 for r in rs if skill(r))}; R2>0 {len(pos)}; R2>0 & dm_t>0 {sum(1 for r in pos if dmv(r) > 0)}; "
          f"max R2 {max(r2(r) for r in rs if r2(r) is not None):+.7f}; max dm_t overall {max(dmv(r) for r in rs):+.4f}; max dm_t among R2>0 {fmt(max((dmv(r) for r in pos), default=None), '+.4f')}; max R2 among R2>0 {fmt(max((r2(r) for r in pos), default=None), '+.7f')}; "
          f"cells with dm_t>0 {sum(1 for r in rs if dmv(r) > 0)}; dm_t>0 but R2<=0 {sum(1 for r in rs if dmv(r) > 0 and (r2(r) or 0) <= 0)}; dm_t None {sum(1 for r in rs if dm(r) is None)}; R2 None {sum(1 for r in rs if r2(r) is None)}")
    return pos


print("\n== C.1 over S1's distinct cells (return target)")
pos_s1 = cellstats("S1", s1cells)
for r in sorted(pos_s1, key=lambda r: -r2(r)):
    print("   ", r["dataset"], json.dumps(r["cfg"]), f"R2 {r2(r):+.6f} dm_t {dm(r):+.3f}")

print("\n== Part D (g02)")
print("records", len(load_results("g02_prototypes.jsonl.gz")), "ok", len(G02))
ret = [r for r in G02 if target_of(canon(r["cfg"])) == "y"]
vol = [r for r in G02 if target_of(canon(r["cfg"])) != "y"]
print("return-target records", len(ret), "positive control", len(vol))
g02cells = {}
for r in ret:
    g02cells.setdefault((canon(r["cfg"]), r["dataset"]), r)
pos_g02 = cellstats("S2 return", g02cells)
for r in sorted(pos_g02, key=lambda r: -r2(r)):
    print("   ", r["dataset"], r["tags"]["block"], json.dumps(r["cfg"].get("proto")), r["cfg"].get("readout"), r["cfg"].get("ridge"), f"R2 {r2(r):+.6f} dm_t {dm(r):+.3f}")
print("S2 return cells that are also S1 cells:", sum(1 for k in g02cells if k in s1cells))

print("\n== G.1 / I.1: the ranked configurations")
allrecs = S1 + G02 + G04 + G05
idx = Index(allrecs)
ranked = []
for k, byds in idx.m.items():
    if target_of(k) != "y":
        continue
    if all(ds in byds for ds in D):
        ranked.append(k)
partial = [k for k, byds in idx.m.items() if target_of(k) == "y" and not all(ds in byds for ds in D)]
print("ranked (return target, all 12 D)", len(ranked), "service", sum(1 for k in ranked if is_service(k)), "partial-coverage return configs", len(partial))
# conflicts: same canonical cfg, same dataset, different fold_r2
conf = 0
for k, byds in idx.m.items():
    for ds, lst in byds.items():
        if len({json.dumps(x["result"]["fold_r2"]) for x in lst}) > 1:
            conf += 1
print("duplicate conflicts", conf)
allcells = {}
for k in ranked:
    for ds in D:
        allcells[(k, ds)] = idx.get(k, ds)
cellstats("all four files, ranked configs x D", allcells)
# every return-target (cfg, ds) cell in D, whether or not ranked
everycell = {}
for r in allrecs:
    k = canon(r["cfg"])
    if target_of(k) == "y" and r["dataset"] in D:
        everycell.setdefault((k, r["dataset"]), r)
print("every return-target (cfg, D-dataset) cell in S1/S2/S4/S4b:", len(everycell))

vec = {k: tuple(tuple(idx.get(k, ds)["result"]["fold_r2"]) for ds in D) for k in ranked}
groups = defaultdict(list)
for k, v in vec.items():
    groups[v].append(k)
print("distinct result vectors", len(groups), "configs beyond the first of each group", sum(len(g) - 1 for g in groups.values()))
service_vecs = {vec[k] for k in ranked if is_service(k)}
GUARDS = ("std_guard", "const_guard", "null_abstain")
identity, guard_only, other = [], [], []
for v, members in groups.items():
    if len(members) < 2:
        continue
    for k in members:
        nd = nondefault_proto(k)
        if not nd:
            continue
        # strip guards: does the stripped cfg exist among ranked with the same vector?
        stripped = {kk: vv for kk, vv in nd.items() if kk not in GUARDS}
        base = json.loads(k)
        base["proto"] = {**PROTO_DEF, **stripped}
        sk = json.dumps(base, sort_keys=True)
        if nd in ({"gamma_scale": 1.0}, {"theta_multipliers": [1.0]}):
            identity.append(k)
        elif any(g in nd for g in GUARDS) and sk in vec and vec[sk] == v:
            guard_only.append((k, sorted(g for g in GUARDS if g in nd)))
        else:
            other.append(k)
print("identity-setting rows in duplicate groups", len(identity), [nondefault_proto(k) for k in identity], "equal to a service vector:", sum(1 for k in identity if vec[k] in service_vecs))
print("guard rows whose guard-stripped twin has the identical vector:", len(guard_only), Counter("+".join(g) for _, g in guard_only))
print("other members of duplicate groups (representatives or unexplained):", len(other))
# how many groups have a service member? how many members are 'beyond the first' in my own representative choice
reps = 0
kinds = Counter()
for v, members in groups.items():
    if len(members) < 2:
        continue
    ms = sorted(members, key=lambda k: (len(nondefault_proto(k)), k))
    rep = ms[0]
    for k in ms[1:]:
        a, b = nondefault_proto(rep), nondefault_proto(k)
        diff = sorted(set(a) ^ set(b) | {x for x in set(a) & set(b) if a[x] != b[x]})
        kinds["+".join(diff)] += 1
print("members beyond the representative, by differing proto keys:", dict(kinds))
# rows that ARE the service model by vector
print("ranked configs whose vector equals some service config's vector:", sum(1 for k in ranked if vec[k] in service_vecs), "of which non-service:", sum(1 for k in ranked if vec[k] in service_vecs and not is_service(k)))
# the guard rows that never triggered: which base configs
gbase = Counter()
for k, g in guard_only:
    j = json.loads(k)
    gbase[(j["readout"], str(j["ridge"]), "+".join(g))] += 1
print("guard-only duplicates by readout/ridge/guard:", dict(gbase))

print("\n== prototype rows by readout and ridge among ranked (G.1 table (b))")
prot = [json.loads(k) for k in ranked if not is_service(k)]
rr = Counter((c["readout"], c["ridge"]) for c in prot)
print(sorted(rr.items(), key=lambda t: (t[0][0], str(t[0][1]))))
