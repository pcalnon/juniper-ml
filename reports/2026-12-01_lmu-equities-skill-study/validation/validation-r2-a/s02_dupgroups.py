"""G.1: the 61 configurations that reproduce another bit for bit -- every group, and whether each guard row's guard
did anything (remove ONE guard key at a time and look for an identical-vector twin)."""

import json
from collections import Counter, defaultdict

from vlib import D, PROTO_DEF, Index, canon, is_service, load_results, nondefault_proto, target_of

recs = load_results("s1_ofat.jsonl.gz") + load_results("g02_prototypes.jsonl.gz") + load_results("g04_std_guard_abstain.jsonl.gz") + load_results("g05_clamp.jsonl.gz")
idx = Index(recs)
ranked = [k for k, b in idx.m.items() if target_of(k) == "y" and all(ds in b for ds in D)]
vec = {k: tuple(tuple(idx.get(k, ds)["result"]["fold_r2"]) for ds in D) for k in ranked}
groups = defaultdict(list)
for k, v in vec.items():
    groups[v].append(k)
GUARDS = ("std_guard", "const_guard", "null_abstain")


def short(k):
    j = json.loads(k)
    m = {a: b for a, b in j.items() if a in ("readout", "ridge", "d", "theta", "rff_features") and b is not None}
    return f"{m} {nondefault_proto(k)}"


n_beyond = 0
never = Counter()
explained = 0
for v, ms in groups.items():
    if len(ms) < 2:
        continue
    n_beyond += len(ms) - 1
    print("GROUP of", len(ms), "service member:", any(is_service(k) for k in ms))
    for k in sorted(ms, key=lambda k: (len(nondefault_proto(k)), k)):
        nd = nondefault_proto(k)
        twins = []
        for g in GUARDS:
            if g in nd:
                j = json.loads(k)
                pr = {**PROTO_DEF, **{a: b for a, b in nd.items() if a != g}}
                j["proto"] = pr
                tk = json.dumps(j, sort_keys=True)
                if tk in vec and vec[tk] == v:
                    twins.append(g)
        print("   ", short(k), "| guards whose removal leaves an identical twin:", twins)
print("configs beyond the first of each group:", n_beyond)

# For every ranked config holding a guard: does removing that guard give an identical twin (guard inert)?
inert = Counter()
active = Counter()
for k in ranked:
    nd = nondefault_proto(k)
    for g in GUARDS:
        if g not in nd:
            continue
        j = json.loads(k)
        j["proto"] = {**PROTO_DEF, **{a: b for a, b in nd.items() if a != g}}
        tk = json.dumps(j, sort_keys=True)
        if tk not in vec:
            continue
        (inert if vec[tk] == vec[k] else active)[g] += 1
print("guard-removal pairs available: inert", dict(inert), "active", dict(active))
