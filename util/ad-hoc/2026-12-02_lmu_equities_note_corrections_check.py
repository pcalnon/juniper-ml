#!/usr/bin/env python3
"""
Re-derive, from the study's raw evidence files, every number the round-1 corrections put into the LMU x equities note.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-02
Status: ad-hoc -- investigation (LMU equities skill study, round-1 corrections)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md (Part J, round 1)

Each section prints one labelled block, ``[Kn] <what> (note section)``. Inputs, all under
``reports/2026-12-01_lmu-equities-skill-study/``: ``results/*.jsonl.gz``, the grids, both registries,
``results/null_reference*.json``, ``validation/dm_lags.jsonl``, ``fast_check.jsonl``, ``probes/*.json``,
``service/*_service_tables.json`` and ``service/suites/*/cells.tar.gz`` (read in place, never extracted).
Section K15 opens the registered NPZs (absolute host paths in the registries) with numpy; every other section uses
the standard library only. It reads the records; it does not call the harness, the model or the selection script,
so it is a second path to each number rather than a re-run of the first. Usage:

    python3 util/ad-hoc/2026-12-02_lmu_equities_note_corrections_check.py > <out>.txt
"""

from __future__ import annotations

import gzip
import hashlib
import itertools
import json
import os
import re
import statistics
import tarfile
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
REP = os.path.join(ROOT, "reports", "2026-12-01_lmu-equities-skill-study")
D = [f"{u}_{w}_lb{lb}" for u in ("aapl", "megacap5", "sector5") for w in ("2015-2022", "2017-2024") for lb in (32, 64)]
C = [f"{s}_2015-2022_lb{lb}" for s in ("c1", "c2") for lb in (32, 64)] + [f"{u}_2019-2026_lb{lb}" for u in ("megacap5", "sector5") for lb in (32, 64)]
PROTO_DEFAULTS = {"alignment": "previous", "features": "raw", "feature_subset": None, "theta_multipliers": None, "gamma_scale": None, "target": "y", "std_guard": None, "null_abstain": False, "const_guard": None, "clamp": False}
MODEL_DEFAULTS = {"readout": "linear", "ridge": None, "d": None, "theta": None, "rff_features": None, "rff_gamma": None}


def path(*parts: str) -> str:
    return os.path.join(REP, *parts)


def load_jsonl(p: str) -> list[dict]:
    opener = gzip.open if p.endswith(".gz") else open
    with opener(p, "rt") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def results(name: str) -> list[dict]:
    return [r for r in load_jsonl(path("results", name)) if r.get("ok")]


def canon(cfg: dict) -> str:
    """One key per model: defaults explicit, so an explicit default and an absent key are the same configuration."""
    out = {**MODEL_DEFAULTS, **{k: v for k, v in cfg.items() if k != "proto"}}
    out["proto"] = {**PROTO_DEFAULTS, **(cfg.get("proto") or {})}
    return json.dumps(out, sort_keys=True)


def target(cfg: dict) -> str:
    return (cfg.get("proto") or {}).get("target", "y")


def is_service(cfg: dict) -> bool:
    return {**PROTO_DEFAULTS, **(cfg.get("proto") or {})} == PROTO_DEFAULTS


def mean(xs):
    xs = [x for x in xs if x is not None]
    return statistics.fmean(xs) if xs else None


def g(x, spec="+.4f"):
    return "--" if x is None else format(x, spec)


def pooled(r: dict, key: str):
    return r["result"]["pooled"].get(key)


def grid_expand(name: str) -> list[tuple[dict, str]]:
    with open(path("grids", name)) as fh:
        grid = json.load(fh)
    out = []
    for block in grid["blocks"]:
        axes = block.get("axes") or {}
        keys = list(axes)
        for combo in itertools.product(*[axes[k] for k in keys]) if keys else [()]:
            cfg = json.loads(json.dumps(block.get("base") or {}))
            for key, value in zip(keys, combo):
                tgt = cfg
                parts = key.split(".")
                for part in parts[:-1]:
                    tgt = tgt.setdefault(part, {})
                tgt[parts[-1]] = value
            out.append((cfg, block.get("name", "")))
    return out


def by_cfg(recs: list[dict], datasets: list[str]) -> dict[str, dict[str, dict]]:
    """canonical cfg -> dataset -> record (the first; duplicates are checked equal in K1/K2)."""
    out: dict[str, dict[str, dict]] = {}
    for r in recs:
        if r["dataset"] in datasets:
            out.setdefault(canon(r["cfg"]), {}).setdefault(r["dataset"], r)
    return out


def cell(index: dict, cfg: dict, ds: str) -> dict:
    return index[canon(cfg)][ds]


def row_mean(index: dict, cfg: dict, datasets: list[str], fn) -> float:
    return mean([fn(cell(index, cfg, ds)) for ds in datasets])


def cv(r):
    return r["result"]["cv_r2"]


def r2os(r):
    return pooled(r, "r2_os_vs_trainmean")


def dmt(r):
    return pooled(r, "dm_t_vs_trainmean")


def ic(r):
    return pooled(r, "ic_pearson")


def skill(r) -> bool:
    return (r2os(r) or 0) > 0 and (dmt(r) or -9) > 2


def header(tag: str, title: str) -> None:
    print(f"\n[{tag}] {title}")


# --------------------------------------------------------------------------------------------------------------- data
S1 = results("s1_ofat.jsonl.gz")
G02 = results("g02_prototypes.jsonl.gz")
G03 = results("g03_volatility_control_trends.jsonl.gz")
G04 = results("g04_std_guard_abstain.jsonl.gz")
G05 = results("g05_clamp.jsonl.gz")
G06 = results("g06_confirmation.jsonl.gz")
G07 = load_jsonl(path("results", "g07_holdout_dev.jsonl.gz"))  # holdout records carry no "ok" key
G10D = results("g10_posthoc_dev.jsonl.gz")
G10C = results("g10_posthoc_confirm.jsonl.gz")
IDX = by_cfg(S1 + G02 + G03 + G04 + G05, D)

BASE_RFF = {"readout": "rff", "d": 16, "theta": None, "rff_features": 256, "rff_gamma": "median"}
LIN_GCV = {"readout": "linear", "ridge": "gcv", "d": 16, "theta": None}


def k1_counts() -> None:
    header("K1", "S1 counts (Part C header, C.1)")
    pts = grid_expand("g01_ofat_service_knobs.json")
    print(f"grid points {len(pts)}; distinct configurations {len({canon(c) for c, _ in pts})}; x 12 datasets = {len(pts) * 12} grid cells, {len({canon(c) for c, _ in pts}) * 12} distinct cells")
    tids: dict[str, list] = {}
    for r in S1:
        tids.setdefault(r["task_id"], []).append(r)
    dups = {t: rs for t, rs in tids.items() if len(rs) > 1}
    same = sum(1 for rs in dups.values() if all(x["result"]["fold_r2"] == rs[0]["result"]["fold_r2"] and x["result"]["pooled"] == rs[0]["result"]["pooled"] for x in rs))
    pids = sum(1 for rs in dups.values() if len({x["pid"] for x in rs}) > 1)
    print(f"records {len(S1)}; distinct task ids {len(tids)}; ran twice {len(dups)} (identical {same}; in different worker processes {pids})")
    first = [rs[0] for rs in tids.values()]
    print(f"distinct cells with cv_r2 > 0: {sum(1 for r in first if cv(r) > 0)}; with dm_t > 2: {sum(1 for r in first if (dmt(r) or -9) > 2)}")


def k2_selection() -> None:
    header("K2", "the ranked configurations and their distinct result vectors (G.1, C.1)")
    sel_in = by_cfg(S1 + G02 + G04 + G05, D)
    ret = {k: v for k, v in sel_in.items() if set(v) == set(D) and json.loads(k)["proto"]["target"] == "y"}
    service = {k for k in ret if json.loads(k)["proto"] == PROTO_DEFAULTS}
    vec = {k: tuple(tuple(v[ds]["result"]["fold_r2"]) for ds in D) for k, v in ret.items()}
    groups: dict[tuple, list[str]] = {}
    for k, v in vec.items():
        groups.setdefault(v, []).append(k)
    print(f"return-target configurations ranked {len(ret)} (service-supported {len(service)}); distinct result vectors {len(groups)}")
    service_vecs = {vec[k] for k in service}
    identity = []
    for k in ret:
        if k in service:
            continue
        p = json.loads(k)["proto"]
        diff = {pk: pv for pk, pv in p.items() if PROTO_DEFAULTS[pk] != pv}
        if diff in ({"gamma_scale": 1.0}, {"theta_multipliers": [1.0]}):
            identity.append((diff, vec[k] in service_vecs))
    print(f"identity-setting rows (gamma_scale 1.0, theta_multipliers [1.0]): {len(identity)}; equal to a service row's vector: {sum(1 for _, eq in identity if eq)}")
    others = sum(1 for k in ret if k not in service and vec[k] in service_vecs) - sum(1 for _, eq in identity if eq)
    print(f"other prototype rows whose vector equals a service row's (a guard that never triggered): {others}")
    best = max(ret, key=lambda k: mean([cv(ret[k][ds]) for ds in D]))
    with open(path("results", "null_reference_dev.json")) as fh:
        null = json.load(fh)
    tm = mean([e["train_mean"]["cv_r2"] for e in null if e["target"] == "y" and e["dataset"] in D])
    print(f"winner mean cv_r2 {mean([cv(ret[best][ds]) for ds in D]):.9f}; train-mean predictor {tm:.9f}; gap {mean([cv(ret[best][ds]) for ds in D]) - tm:+.9f}")
    proto_rows = [json.loads(k) for k in ret if k not in service]
    print(f"prototype rows by readout and ridge: rff ridge > 1000: {sum(1 for c in proto_rows if c['readout'] == 'rff' and isinstance(c['ridge'], float) and c['ridge'] > 1000)}; linear ridge > 1e4: {sum(1 for c in proto_rows if c['readout'] == 'linear' and isinstance(c['ridge'], float) and c['ridge'] > 1e4)}")


def k3_yardstick() -> None:
    header("K3", "return-target cells by the A.6 criterion and its parts (C.1, I.1)")
    for name, recs in (("S1", S1), ("S2 (g02)", G02), ("S4 (g04)", G04), ("S4b (g05)", G05), ("all four, distinct (cfg, dataset)", S1 + G02 + G04 + G05)):
        cells = {}
        for r in recs:
            if r["dataset"] in D and target(r["cfg"]) == "y":
                cells.setdefault((canon(r["cfg"]), r["dataset"]), r)
        rs = list(cells.values())
        pos = [r for r in rs if r2os(r) > 0]
        pos_dm = [r for r in pos if (dmt(r) or -9) > 0]
        print(f"{name:36s} cells {len(rs):5d}  cv_r2>0 {sum(1 for r in rs if cv(r) > 0)}  R2os>0 {len(pos):3d}  R2os>0 & dm_t>0 {len(pos_dm):3d}  dm_t>2 {sum(1 for r in rs if (dmt(r) or -9) > 2)}  skill {sum(1 for r in rs if skill(r))}  max R2os {g(max(r2os(r) for r in rs), '+.6f')}  max dm_t {g(max(dmt(r) or -9 for r in rs), '+.2f')}")


def k4_hitrate() -> None:
    header("K4", "hit rate equal to the train-mean predictor's (C.1)")
    for cfg in ({**BASE_RFF, "ridge": 1e4}, {**BASE_RFF, "ridge": 3e4}, {**BASE_RFF, "ridge": 1e5}, {"readout": "linear", "d": 16, "theta": None, "ridge": 1e6}):
        diff = [ds for ds in D if pooled(cell(IDX, cfg, ds), "hit_rate") != pooled(cell(IDX, cfg, ds), "hit_rate_trainmean")]
        print(f"{cfg['readout']} ridge {cfg['ridge']:g}: datasets whose hit rate differs from the train mean's: {len(diff)} {diff}")


def k5_curves() -> None:
    header("K5", "S1 curves (C.2)")
    rr = [0.01, 0.1, 0.3, 1.0, 3.0, 10.0, 30.0, 100.0, 300.0, 1000.0, 3000.0, 10000.0, 30000.0, 100000.0]
    print("rff ridge -> mean dm_t: " + ", ".join(f"{x:g}: {row_mean(IDX, {**BASE_RFF, 'ridge': x}, D, dmt):+.2f}" for x in rr))
    lr = [0.0, 0.01, 0.1, 1.0, 10.0, 100.0, 300.0, 1000.0, 3000.0, 10000.0, 30000.0, 100000.0, 1000000.0]
    print("linear ridge -> mean dm_t: " + ", ".join(f"{x:g}: {row_mean(IDX, {'readout': 'linear', 'd': 16, 'theta': None, 'ridge': x}, D, dmt):+.2f}" for x in lr))
    gs = [0.0625, 0.125, 0.25, 0.5, 1.0, 2.0, 4.0]
    for ridge in (1.0, 100.0):
        vals = []
        for s in gs:
            cfg = {**BASE_RFF, "ridge": ridge, "proto": {"gamma_scale": s}}
            vals.append(f"{s:g}: {row_mean(IDX, cfg, D, cv):+.4f}")
        print(f"rff ridge {ridge:g}, bandwidth multiple -> mean cv_r2: " + ", ".join(vals))
    print("rff ridge 1.0, d -> mean cv_r2: " + ", ".join(f"{d}: {row_mean(IDX, {**BASE_RFF, 'ridge': 1.0, 'd': d}, D, cv):+.4f}" for d in (1, 2, 3, 4, 6, 8, 12, 16, 24, 32)))


def k6_folds() -> None:
    header("K6", "training-fold sizes (C.2; A.2)")
    cfg = {**BASE_RFF, "ridge": 1.0}
    for uni in ("aapl", "megacap5", "sector5"):
        ntr = [f["n_train"] for ds in D if ds.startswith(uni) for f in cell(IDX, cfg, ds)["result"]["folds"]]
        nev = [f["n_eval"] for ds in D if ds.startswith(uni) for f in cell(IDX, cfg, ds)["result"]["folds"]]
        pn = [pooled(cell(IDX, cfg, ds), "n") for ds in D if ds.startswith(uni)]
        print(f"{uni}: n_train {min(ntr)} to {max(ntr)}; n_eval {min(nev)} to {max(nev)}; pooled eval n {min(pn)} to {max(pn)}")
    f0 = [cell(IDX, cfg, ds)["result"]["folds"][0]["n_train"] for ds in ("aapl_2015-2022_lb64", "aapl_2017-2024_lb64")]
    print(f"fold 0 n_train of the AAPL look-back-64 datasets: {f0}")


def k7_guards_and_clamp() -> None:
    header("K7", "E.1 / E.2: service, const_guard + null_abstain, clamp, clamp + const_guard + null_abstain (mean cv_r2 over D)")
    cg_na = {"const_guard": 1e-08, "null_abstain": True}
    rows = [("theta", t, {**LIN_GCV, "theta": t}) for t in (5.0, 10.0, 21.0, 42.0, 63.0, 91.0, 126.0, 182.0, 273.0, 365.0)]
    rows += [("d", d, {"readout": "linear", "ridge": "gcv", "theta": None, "d": d}) for d in (1, 2, 3, 4, 6, 8, 12, 16, 24, 32)]
    beats = 0
    full_ranges: dict[str, list] = {"theta": [], "d": []}
    cgna_ranges: dict[str, list] = {"theta": [], "d": []}
    for axis, val, base in rows:
        svc = row_mean(IDX, base, D, cv)
        a = row_mean(IDX, {**base, "proto": dict(cg_na)}, D, cv)
        cl = row_mean(IDX, {**base, "proto": {"clamp": True}}, D, cv)
        full = row_mean(IDX, {**base, "proto": {"clamp": True, **cg_na}}, D, cv)
        beats += full > a
        full_ranges[axis].append(full)
        cgna_ranges[axis].append(a)
        verdict = "clamp better than service" if cl > svc else "clamp WORSE than service"
        print(f"{axis} {val:>5}: service {svc:+.6g}  cg+na {a:+.6g}  clamp {cl:+.6g}  clamp+cg+na {full:+.6g}   [{verdict}; clamp+cg+na {'beats' if full > a else 'does not beat'} cg+na]")
    print(f"clamp + const_guard + null_abstain beats const_guard + null_abstain on {beats} of {len(rows)} rows")
    for axis in ("theta", "d"):
        print(f"{axis} axis: cg+na from {max(cgna_ranges[axis]):+.6g} to {min(cgna_ranges[axis]):+.6g}; clamp+cg+na from {max(full_ranges[axis]):+.6g} to {min(full_ranges[axis]):+.6g}")


def k8_alignment_vol() -> None:
    header("K8", "volatility target, previous -> current alignment per input (F.2; g03 vol-features, linear/gcv, d 16)")
    for feat in ("raw", "window_z", "logrel", "returns", "ret_range", "absret", "absret_range"):
        base = {"readout": "linear", "ridge": "gcv", "d": 16, "theta": None}
        p = {**base, "proto": {"target": "abs", "features": feat, "alignment": "previous"}}
        c = {**base, "proto": {"target": "abs", "features": feat, "alignment": "current"}}
        up_cv = sum(1 for ds in D if cv(cell(IDX, c, ds)) > cv(cell(IDX, p, ds)))
        up_r2 = sum(1 for ds in D if r2os(cell(IDX, c, ds)) > r2os(cell(IDX, p, ds)))
        dn_dm = sum(1 for ds in D if dmt(cell(IDX, c, ds)) < dmt(cell(IDX, p, ds)))
        print(
            f"{feat:13s} cv_r2 {row_mean(IDX, p, D, cv):+.4f} -> {row_mean(IDX, c, D, cv):+.4f} (up on {up_cv}/12)  R2os {row_mean(IDX, p, D, r2os):+.4f} -> {row_mean(IDX, c, D, r2os):+.4f} (up {up_r2}/12)  "
            f"dm_t {row_mean(IDX, p, D, dmt):+.2f} -> {row_mean(IDX, c, D, dmt):+.2f} (down on {dn_dm}/12)  skill {sum(1 for ds in D if skill(cell(IDX, p, ds)))} -> {sum(1 for ds in D if skill(cell(IDX, c, ds)))}"
        )


def k9_s2_extremes() -> None:
    header("K9", "S2 extremes and whether guards move the `current` blow-ups (Part D)")
    blocks: dict[tuple, list] = {}
    for r in G02:
        if target(r["cfg"]) == "y" and r["dataset"] in D:
            blocks.setdefault((r["tags"]["block"], canon(r["cfg"])), []).append(cv(r))
    worst = sorted(((mean(v), b, json.loads(k)["proto"]) for (b, k), v in blocks.items()), key=lambda t: t[0])[:8]
    for m, b, p in worst:
        print(f"  worst S2: {m:+.6g}  {b}  {json.dumps({k: v for k, v in p.items() if PROTO_DEFAULTS[k] != v}, sort_keys=True)}")
    mt = [mean(v) for (b, k), v in blocks.items() if b == "multitheta-linear-gcv" and json.loads(k)["proto"]["theta_multipliers"] not in (None, [1.0])]
    print(f"multitheta-linear-gcv (several windows): {min(mt):+.4g} to {max(mt):+.4g}")
    mtr = [mean(v) for (b, k), v in blocks.items() if b == "multitheta-rff-1000"]
    print(f"multitheta-rff-1000 (all five sets): {min(mtr):+.6f} to {max(mtr):+.6f}")
    cgna = {"const_guard": 1e-08, "null_abstain": True}
    for label, proto in (("raw, current", {"alignment": "current"}), ("returns, current", {"features": "returns", "alignment": "current"}), ("logrel, previous", {"features": "logrel"}), ("window_z, current", {"features": "window_z", "alignment": "current"}), ("logrel, current", {"features": "logrel", "alignment": "current"})):
        s2 = row_mean(IDX, {**LIN_GCV, "proto": proto}, D, cv)
        try:
            gd = row_mean(IDX, {**LIN_GCV, "proto": {**proto, **cgna}}, D, cv)
        except KeyError:
            gd = None
        try:
            cl = row_mean(IDX, {**LIN_GCV, "proto": {**proto, **cgna, "clamp": True}}, D, cv)
        except KeyError:
            cl = None
        aapl = [ds for ds in D if ds.startswith("aapl")]
        per = []
        if gd is not None:
            for ds in aapl:
                per.append(f"{ds}: {cv(cell(IDX, {**LIN_GCV, 'proto': proto}, ds)):+.4g}->{cv(cell(IDX, {**LIN_GCV, 'proto': {**proto, **cgna}}, ds)):+.4g}")
        print(f"linear/gcv {label:18s}: S2 {s2:+.6g}; + const_guard + null_abstain {g(gd, '+.6g')}; + clamp too {g(cl, '+.6g')}")
        if per:
            print("     AAPL S2 -> guarded: " + "; ".join(per))


def k10_reversal_in_sample() -> None:
    header("K10", "Part D's reversal rows in sample (g02): pooled IC and within-fold IC")
    for feat in ("returns_min", "ret_range"):
        for name, base in (("linear/gcv", LIN_GCV), ("linear/1000", {"readout": "linear", "ridge": 1000.0, "d": 16, "theta": None}), ("rff/1000", {**BASE_RFF, "ridge": 1000.0}), ("rff/1.0", {**BASE_RFF, "ridge": 1.0})):
            for al in ("previous", "current"):
                cfg = {**base, "proto": {"features": feat, "alignment": al}}
                rs = [cell(IDX, cfg, ds) for ds in D]
                folds = [x for r in rs for x in (r["result"]["pooled"].get("ic_per_fold") or []) if x is not None]
                print(f"{feat:11s} {name:11s} {al:8s} cv_r2 {mean([cv(r) for r in rs]):+.4f}  pooled IC {mean([ic(r) for r in rs]):+.4f} (negative on {sum(1 for r in rs if ic(r) < 0)}/12)  within-fold IC mean {mean(folds):+.4f} (negative {sum(1 for x in folds if x < 0)}/{len(folds)})")


def k11_g10() -> None:
    header("K11", "post-hoc g10 (F.1, Part D)")
    for label, recs, sets in (("dev", G10D, D), ("confirmation", G10C, C)):
        blocks: dict[str, list] = {}
        for r in recs:
            blocks.setdefault(r["tags"]["block"], []).append(r)
        for b, rs in blocks.items():
            rs = [r for r in rs if r["dataset"] in sets]
            ics = [ic(r) for r in rs]
            print(f"{label:12s} {b:28s} n {len(rs):2d}  mean cv_r2 {mean([cv(r) for r in rs]):+.4f}  R2os>0 {sum(1 for r in rs if r2os(r) > 0)}  dm_t>2 {sum(1 for r in rs if (dmt(r) or -9) > 2)}  skill {sum(1 for r in rs if skill(r))}  pooled IC {min(ics):+.4f}..{max(ics):+.4f} (negative {sum(1 for x in ics if x < 0)})  R2os {min(r2os(r) for r in rs):+.4f}..{max(r2os(r) for r in rs):+.4f}  dm_t {min(dmt(r) for r in rs):+.2f}..{max(dmt(r) for r in rs):+.2f}")
        sp = [r for r in recs if r["tags"]["block"].startswith("rev-")]
        if sp:
            print(f"   {label}: Spearman IC of the rev rows {min(pooled(r, 'ic_spearman') for r in sp):+.3f}..{max(pooled(r, 'ic_spearman') for r in sp):+.3f}")


def k12_ticker_mean() -> None:
    header("K12", "own-ticker train mean vs the pooled train mean (F.2; A.6 on a memoryless predictor)")
    for label, fname in (("dev", "null_reference_ticker_dev.json"), ("confirmation", "null_reference_ticker_confirm.json")):
        with open(path("results", fname)) as fh:
            entries = json.load(fh)
        for tgt in ("abs", "y"):
            groups: dict[str, list] = {}
            for e in entries:
                if e["target"] != tgt:
                    continue
                key = e["dataset"].rsplit("_lb", 1)[0]
                groups.setdefault(key, []).append(e)
            for key in sorted(groups):
                es = groups[key]
                r2 = [e["ticker_train_mean"]["pooled"]["r2_os_vs_trainmean"] for e in es]
                dm = [e["ticker_train_mean"]["pooled"]["dm_t_vs_trainmean"] for e in es]
                passes = sum(1 for a, b in zip(r2, dm) if a > 0 and (b or -9) > 2)
                tmic = [e["train_mean"]["pooled"]["ic_pearson"] for e in es]
                print(f"{label:12s} {tgt:3s} {key:20s} ticker-mean R2os {', '.join(f'{x:+.4f}' for x in r2)}  dm_t {', '.join(g(x, '+.2f') for x in dm)}  A.6 pass {passes}/{len(es)}  train-mean pooled IC {', '.join(g(x, '+.3f') for x in tmic)}")


def k13_dm_lags() -> None:
    header("K13", "DM t of the positive control at the rule lag and at 15 and 30 (F.1, G.2, I.1)")
    rows = load_jsonl(path("validation", "dm_lags.jsonl"))
    for label, sets in (("D", D), ("C1/C2", C[:4]), ("C3", C[4:])):
        rs = [r for r in rows if r["tags"]["block"] == "posctl-vol" and r["dataset"] in sets]
        if not rs:
            continue
        lag15 = [r["dm_t_by_lag"]["15"] for r in rs]
        print(f"posctl {label:6s} n {len(rs):2d}  rule lags {sorted({r['rule_lag'] for r in rs})}  dm_t>2: rule {sum(1 for r in rs if r['dm_t_rule'] > 2)}, lag 15 {sum(1 for x in lag15 if x > 2)}, lag 30 {sum(1 for r in rs if r['dm_t_by_lag']['30'] > 2)}  lag-15 range {min(lag15):+.2f}..{max(lag15):+.2f}  R2os {min(r['r2_os_vs_trainmean'] for r in rs):+.3f}..{max(r['r2_os_vs_trainmean'] for r in rs):+.3f}  ACF1 max {max(r['acf1'] for r in rs):.2f}  ACF20 {min(r['acf20'] for r in rs):.2f}..{max(r['acf20'] for r in rs):.2f}")
    other = [r for r in rows if r["tags"]["block"] != "posctl-vol"]
    for r in other[:3]:
        print(f"  {r['tags']['block']} {r['dataset']}: rule {r['dm_t_rule']:+.2f} by lag {json.dumps({k: round(v, 2) for k, v in r['dm_t_by_lag'].items()})}")
    if other:
        print(f"  other rows: {len(other)}; dm_t at any lag > 0: {sum(1 for r in other if max([r['dm_t_rule'], *r['dm_t_by_lag'].values()]) > 0)}; max {max(max([r['dm_t_rule'], *r['dm_t_by_lag'].values()]) for r in other):+.2f}")


def k14_vol_trends() -> None:
    header("K14", "volatility trends (F.2; g03, absret_range, current, linear/gcv)")
    vb = {"readout": "linear", "ridge": "gcv", "proto": {"target": "abs", "features": "absret_range", "alignment": "current"}}
    dvals = (1, 2, 3, 4, 6, 8, 12, 16, 24, 32)
    print("d (theta auto) -> cv_r2: " + ", ".join(f"{d}: {row_mean(IDX, {**vb, 'theta': None, 'd': d}, D, cv):+.4f}" for d in dvals))
    print("d (theta auto) -> dm_t: " + ", ".join(f"{d}: {row_mean(IDX, {**vb, 'theta': None, 'd': d}, D, dmt):+.2f}" for d in dvals))
    diff = [cv(cell(IDX, {**vb, "theta": None, "d": 3}, ds)) - cv(cell(IDX, {**vb, "theta": None, "d": 4}, ds)) for ds in D]
    print(f"d3 - d4: mean {mean(diff):+.4f}, positive on {sum(1 for x in diff if x > 0)}/12")
    for uni in ("aapl", "megacap5", "sector5"):
        ds_u = [ds for ds in D if ds.startswith(uni)]
        best = max(dvals, key=lambda d: row_mean(IDX, {**vb, "theta": None, "d": d}, ds_u, cv))
        print(f"  {uni}: best d by cv_r2 {best}")
    beaten = sum(1 for ds in D if max(cv(cell(IDX, {**vb, "theta": None, "d": d}, ds)) for d in (2, 3, 4, 6, 8)) > cv(cell(IDX, {**vb, "theta": None, "d": 16}, ds)))
    print(f"d 16 below the best of d 2..8 on {beaten}/12 datasets")
    tvals = (3.0, 5.0, 10.0, 21.0, 42.0, 63.0, 91.0, 126.0, 182.0)
    print("theta (d 8) -> cv_r2: " + ", ".join(f"{t:g}: {row_mean(IDX, {**vb, 'd': 8, 'theta': t}, D, cv):+.4f}" for t in tvals))
    print("theta (d 8) -> dm_t: " + ", ".join(f"{t:g}: {row_mean(IDX, {**vb, 'd': 8, 'theta': t}, D, dmt):+.2f}" for t in tvals))
    td = [cv(cell(IDX, {**vb, "d": 8, "theta": 21.0}, ds)) - cv(cell(IDX, {**vb, "d": 8, "theta": 42.0}, ds)) for ds in D]
    print(f"theta 21 - 42: mean {mean(td):+.4f}, positive on {sum(1 for x in td if x > 0)}/12")
    print("theta (d 8) -> R2os: " + ", ".join(f"{t:g}: {row_mean(IDX, {**vb, 'd': 8, 'theta': t}, D, r2os):+.4f}" for t in tvals))
    roll = {"readout": "linear", "ridge": "gcv", "d": 1, "theta": 10.0, "proto": {"target": "abs", "features": "absret", "alignment": "current"}}
    lmu = {**vb, "d": 8, "theta": 21.0}
    dcv = [cv(cell(IDX, lmu, ds)) - cv(cell(IDX, roll, ds)) for ds in D]
    dr2 = [r2os(cell(IDX, lmu, ds)) - r2os(cell(IDX, roll, ds)) for ds in D]
    print(f"LMU (d 8, theta 21) minus rolling mean (theta 10): cv_r2 {mean(dcv):+.4f} (positive on {sum(1 for x in dcv if x > 0)}/12: {[ds for ds, x in zip(D, dcv) if x > 0]}); R2os {mean(dr2):+.4f} (positive {sum(1 for x in dr2 if x > 0)}/12)")
    print(f"   LMU R2os {row_mean(IDX, lmu, D, r2os):+.4f} IC {row_mean(IDX, lmu, D, ic):+.4f}; rolling mean R2os {row_mean(IDX, roll, D, r2os):+.4f} IC {row_mean(IDX, roll, D, ic):+.4f}")
    for uni in ("aapl", "megacap5", "sector5"):
        ds_u = [ds for ds in D if ds.startswith(uni)]
        print(f"  theta 21 (d 8) {uni}: cv_r2 {row_mean(IDX, lmu, ds_u, cv):+.4f}  R2os {row_mean(IDX, lmu, ds_u, r2os):+.4f}  dm_t {min(dmt(cell(IDX, lmu, ds)) for ds in ds_u):+.2f}..{max(dmt(cell(IDX, lmu, ds)) for ds in ds_u):+.2f}")
    mtv = [[1.0], [0.25, 1.0], [0.1, 0.33, 1.0], [0.05, 0.2, 1.0], [0.05, 0.2, 1.0, 3.0]]
    print("several windows (d 8) -> cv_r2: " + ", ".join(f"{m}: {row_mean(IDX, {**vb, 'd': 8, 'theta': None, 'proto': {**vb['proto'], 'theta_multipliers': m}}, D, cv):+.4f}" for m in mtv))
    print(f"single window, d 8, theta auto: {row_mean(IDX, {**vb, 'd': 8, 'theta': None}, D, cv):+.4f}")


def k15_overlap() -> None:
    header("K15", "row overlap of the confirmation sets with D (A.4, G.2, G.4), from the NPZs with numpy")
    import numpy as np

    regs = {}
    for name in ("datasets.json", "datasets_confirmation.json"):
        with open(path(name)) as fh:
            regs.update(json.load(fh))

    def rows(ds: str, splits: tuple[str, ...]) -> set:
        with np.load(regs[ds]["path"], allow_pickle=False) as z:
            vocab = [str(s) for s in z["ticker_vocab"]]
            out = set()
            for s in splits:
                for t, d in zip(z[f"ticker_code_{s}"].tolist(), z[f"window_end_date_{s}"].tolist()):
                    out.add((vocab[int(t)], int(d)))
        return out

    for uni in ("megacap5", "sector5"):
        for lb in (32, 64):
            c3 = rows(f"{uni}_2019-2026_lb{lb}", ("train", "val"))
            dpool = rows(f"{uni}_2017-2024_lb{lb}", ("train", "val"))
            dtest = rows(f"{uni}_2017-2024_lb{lb}", ("test",))
            print(f"{uni} lb{lb}: C3 pool {len(c3)} rows, shared with D 2017-2024 pool {len(c3 & dpool)} ({len(c3 & dpool) / len(c3):.1%}); D 2017-2024 test {len(dtest)} rows, inside C3's pool {len(dtest & c3)}; dates {min(d for _, d in c3)}..{max(d for _, d in c3)} vs D pool ..{max(d for _, d in dpool)}")
    for ds in ("c1_2015-2022_lb64", "c2_2015-2022_lb64", "megacap5_2015-2022_lb64"):
        r = rows(ds, ("train", "val", "test"))
        print(f"{ds}: tickers {sorted({t for t, _ in r})}; window-end dates {min(d for _, d in r)}..{max(d for _, d in r)}")


def _suite_runs(suite: str) -> list[dict]:
    sdir = path("service", "suites", suite)
    with open(os.path.join(sdir, "registry.jsonl")) as fh:
        outcome = {json.loads(line)["run_id"]: json.loads(line)["outcome"] for line in fh if line.strip()}
    runs: dict[str, dict] = {}
    with tarfile.open(os.path.join(sdir, "cells.tar.gz"), "r:gz") as tf:
        for m in tf.getmembers():
            base = os.path.basename(m.name)
            if base not in ("ports.json", "teardown.json"):
                continue
            fh = tf.extractfile(m)
            if fh is None:
                continue
            doc = json.loads(fh.read().decode())
            cell_id = m.name.split("/")[1]
            slot = runs.setdefault(m.name.rsplit("/", 1)[0], {"cell": cell_id})
            if base == "ports.json":
                slot.update(run_id=doc["run_id"], data=doc["data"], rec=doc["recurrence"], start=datetime.strptime(doc["run_id"].split("-")[0], "%Y%m%dT%H%M%SZ"))
            else:
                slot["td"] = datetime.strptime(doc["torn_down_utc"], "%Y-%m-%dT%H:%M:%SZ")
    out = [r for r in runs.values() if "run_id" in r]
    for r in out:
        r["outcome"] = outcome.get(r["run_id"])
    return sorted(out, key=lambda r: (r["start"], r["cell"]))


def k16_ports() -> None:
    header("K16", "ports and teardowns, from each suite's cells.tar.gz (G.3)")
    for suite in sorted(os.listdir(path("service", "suites"))):
        runs = _suite_runs(suite)
        shared = []
        for a, b in itertools.combinations(runs, 2):
            if a.get("td") and b.get("td") and a["start"] < b["td"] and b["start"] < a["td"]:
                for key in ("data", "rec"):
                    if a[key] == b[key]:
                        shared.append(f"{a['cell'][:4]}/{b['cell'][:4]} {key} {a[key]}")
        seconds = len({r["start"] for r in runs})
        ok = sum(1 for r in runs if r["outcome"] == "succeeded")
        print(f"{suite}: runs {len(runs)}, succeeded {ok}, launch seconds {seconds}, data ports {sorted({r['data'] for r in runs})}; port pairs shared by runs alive together: {len(shared)}")
        if "013550Z" in suite or "c3-" in suite:
            for r in runs:
                life = (r["td"] - r["start"]).total_seconds() if r.get("td") else None
                print(f"   {r['cell'][:4]} launch {r['start']:%H:%M:%S} data {r['data']} rec {r['rec']} teardown {r['td']:%H:%M:%S} after {life:.0f} s  {r['outcome']}")
            print(f"   shared: {shared}")


def k17_service_vs_harness() -> None:
    header("K17", "service vs harness on the confirmation cells (G.3, G.3a, B.1)")
    for name in ("c3_confirmation_service_tables.json", "c1_confirmation_service_tables.json", "l1_service_tables.json"):
        with open(path("service", name)) as fh:
            t = json.load(fh)
        hc = t.get("harness_comparison") or []
        if hc:
            # None = unequal fold counts (service_tables since round 1): it sorts first and prints as "--"
            worst = max(hc, key=lambda x: float("inf") if x["max_abs_fold_r2_diff"] is None else x["max_abs_fold_r2_diff"])
            print(f"{name}: compared {len(hc)}, exact {sum(1 for x in hc if x['exact'])}, fold counts equal {sum(1 for x in hc if x['fold_counts_equal'])}, max |diff| {g(worst['max_abs_fold_r2_diff'], '.2g')} ({worst['cell_id']} {worst['model']['readout']}/{worst['model']['ridge']})")
            for x in hc:
                if x["cell_id"][:4] in ("c001", "c002") and "c3_" in name:
                    print(f"   {x['cell_id']} {x['dataset']}: max |diff| {g(x['max_abs_fold_r2_diff'], '.2g')}")
        dups = t.get("duplicates") or []
        if dups:
            print(f"   duplicates of stored cells: {len(dups)}; max |diff| {max((d.get('max_abs_fold_r2_diff') or 0) for d in dups):.2g}")


def k18_versions() -> None:
    header("K18", "harness versions in the evidence (Part B; disclosure)")
    with open(os.path.join(ROOT, "util", "ad-hoc", "2026-12-01_lmu_equities_harness.py"), "rb") as fh:
        current = hashlib.sha256(fh.read()).hexdigest()
    print(f"current harness file sha256 {current[:12]}")
    seen: dict[str, set] = {}
    files = sorted(os.listdir(path("results")))
    for f in files:
        if not f.endswith(".jsonl.gz"):
            continue
        shas: dict[str, int] = {}
        for r in load_jsonl(path("results", f)):
            fp = r.get("fingerprint") or {}
            k = (fp.get("harness_sha256") or "none")[:12]
            shas[k] = shas.get(k, 0) + 1
            seen.setdefault(k, set()).add(f)
        print(f"  {f}: {json.dumps(shas, sort_keys=True)}")
    for f in ("parity_blas1.jsonl", "parity_blas_native.jsonl", "parity_l1_blas2.jsonl", "holdout_parity_native.jsonl", "fast_check.jsonl"):
        shas = {}
        for r in load_jsonl(path(f)):
            fp = r.get("fingerprint") or {}
            k = (fp.get("harness_sha256") or "none")[:12]
            shas[k] = shas.get(k, 0) + 1
            seen.setdefault(k, set()).add(f)
        print(f"  {f}: {json.dumps(shas, sort_keys=True)}")
    named = sorted(k for k in seen if k != "none")
    print(f"distinct harness versions named by these records: {len(named)} {named}; current file among them: {current[:12] in named}")
    s1 = load_jsonl(path("results", "s1_ofat.jsonl.gz"))
    order = []
    for r in s1:
        k = r["fingerprint"]["harness_sha256"][:12]
        if not order or order[-1][0] != k:
            order.append([k, 0])
        order[-1][1] += 1
    print(f"S1 in file order (version, records): {order}")


def k19_fast_check() -> None:
    header("K19", "fast-path coverage (B.1, H.1)")
    rows = load_jsonl(path("fast_check.jsonl"))
    keys: dict[str, set] = {}
    for r in rows:
        for k, v in (r["cfg"].get("proto") or {}).items():
            keys.setdefault(k, set()).add(json.dumps(v))
    sp = sorted(r["slow_s"] / r["fast_s"] for r in rows if r.get("fast_s"))
    print(f"records {len(rows)}; identical {sum(1 for r in rows if r['identical'])}; datasets {sorted({r['dataset'] for r in rows})}; configurations {len({canon(r['cfg']) for r in rows})}; median speed-up {statistics.median(sp):.1f}x")
    for k in sorted(keys):
        print(f"  proto.{k}: {sorted(keys[k])}")
    multi = sorted({r["dataset"] for r in rows if r["cfg"].get("proto") and any(x in r["cfg"]["proto"] for x in ("const_guard", "std_guard", "null_abstain", "clamp"))})
    print(f"  guard / clamp records: {sum(1 for r in rows if r['cfg'].get('proto') and any(x in r['cfg']['proto'] for x in ('const_guard', 'std_guard', 'null_abstain', 'clamp')))} on {multi}")


def k20_holdout() -> None:
    header("K20", "held-out test partitions (G.4, I.1)")
    for b in ("a-best-service", "c-baseline", "d-linear-gcv", "posctl-vol"):
        rs = [r for r in G07 if r["tags"]["block"] == b]
        r2 = [r2os(r) for r in rs]
        print(f"{b:15s} n {len(rs)}  R2os {min(r2):+.6f}..{max(r2):+.6f}  dm_t {min(dmt(r) for r in rs):+.2f}..{max(dmt(r) for r in rs):+.2f}  skill {sum(1 for r in rs if skill(r))}")
    for r in G07:
        if r["tags"]["block"] == "posctl-vol" and not skill(r):
            print(f"   posctl without skill: {r['dataset']} R2os {r2os(r):+.4f} dm_t {dmt(r):+.2f}")


def k21_feature_names() -> None:
    header("K21", "the feature columns and the 9-column subset (Part D)")
    src = os.path.join(os.path.dirname(ROOT.split("/.claude/")[0]), "juniper-data", "juniper_data", "generators", "equities", "defaults.py")
    with open(src) as fh:
        text = fh.read()
    m = re.search(r"EQUITIES_FEATURE_COLUMNS[^=]*=\s*\(([^)]*)\)", text, re.S) or re.search(r"EQUITIES_FEATURE_COLUMNS[^=]*=\s*\[([^\]]*)\]", text, re.S)
    cols = re.findall(r"[\"']([a-z0-9_]+)[\"']", m.group(1)) if m else []
    print(f"{len(cols)} columns: {list(enumerate(cols))}")
    print(f"subset [0, 1, 2, 3, 4, 5, 6, 12, 13] = {[cols[i] for i in (0, 1, 2, 3, 4, 5, 6, 12, 13)] if len(cols) >= 14 else 'unparsed'}")


def k22_probes() -> None:
    header("K22", "the GCV probes (C.3, E.1)")
    for name in sorted(os.listdir(path("probes"))):
        with open(path("probes", name)) as fh:
            p = json.load(fh)
        for f in p["folds"]:
            line = f"{name[15:-5]:24s} fold {f['fold']} n_train {f['n_train']} theta {g(f.get('theta'), '.1f')} lambda {f.get('ridge_selected')} null {f.get('null_model')} r2 {g(f.get('eval_r2_returned_fit'), '+.3g')} intercept-only {g(f.get('eval_r2_intercept_only'), '+.3g')} max|z| {g(f.get('max_abs_eval_z'), '.3g')} on {(f.get('max_z_column') or {}).get('feature')}/{(f.get('max_z_column') or {}).get('legendre_order')} train std {g(f.get('train_std_of_that_column'), '.3g')}"
            fr = f.get("feature_ratios")
            if fr:
                po = fr["per_order"]
                own = [x["std_over_own_max"] for x in po if x["order"] >= 1]
                scale = [x["std_over_input_scale"] for x in po]
                line += f"\n     ratios for {fr['feature']} (train input {fr['train_input_min']:.2f}..{fr['train_input_max']:.2f}): order 0 std/own-max {po[0]['std_over_own_max']:.3g}; orders 1-15 std/own-max {min(own):.3g}..{max(own):.3g}; std/input-scale {min(scale):.3g}..{max(scale):.3g}"
            print(line)
    cg = {**LIN_GCV, "theta": 21.0, "proto": {"const_guard": 1e-08}}
    r = cell(IDX, cg, "megacap5_2017-2024_lb64")
    print(f"const_guard, theta 21, megacap5_2017-2024_lb64 fold r2: {[f'{x:.3g}' for x in r['result']['fold_r2']]}")


def k24_theta_defaults() -> None:
    header("K24", "the data-driven theta per look-back (F.2, I.2): fold diagnostics of vol-d at d 8")
    vb = {"readout": "linear", "ridge": "gcv", "theta": None, "d": 8, "proto": {"target": "abs", "features": "absret_range", "alignment": "current"}}
    for lb in ("32", "64"):
        thetas = sorted({f["diagnostics"].get("theta") for ds in D if ds.endswith("_lb" + lb) for f in cell(IDX, vb, ds)["result"]["folds"]})
        print(f"look-back {lb}: theta in the fold diagnostics {thetas}")


def k25_h3_by_universe() -> None:
    header("K25", "H3 per universe: raw vs scale-free inputs at a fixed readout (return target, g02)")
    for name, base in (("linear/1000", {"readout": "linear", "ridge": 1000.0, "d": 16, "theta": None}), ("rff/1.0", {**BASE_RFF, "ridge": 1.0})):
        for uni in ("aapl", "megacap5", "sector5"):
            ds_u = [ds for ds in D if ds.startswith(uni)]
            vals = []
            for feat in ("raw", "window_z", "returns", "returns_min", "ret_range"):
                vals.append(f"{feat} {row_mean(IDX, {**base, 'proto': {'features': feat}}, ds_u, cv):+.4f}")
            print(f"{name:11s} {uni:9s} " + "  ".join(vals))


def k26_raw_vol_rows() -> None:
    header("K26", "the volatility target on RAW inputs, per dataset (F.1): linear/gcv (row d's model) and rff/gcv")
    for name, base in (("linear/gcv", LIN_GCV), ("rff/gcv", {**BASE_RFF, "ridge": "gcv"})):
        cfg = {**base, "proto": {"target": "abs"}}
        print(f"{name}: " + ", ".join(f"{ds}: R2os {r2os(cell(IDX, cfg, ds)):+.3f} dm_t {dmt(cell(IDX, cfg, ds)):+.2f}" for ds in D))


def k27_duplicate_vectors() -> None:
    header("K27", "the 61 configurations that reproduce another bit for bit (G.1)")
    sel_in = by_cfg(S1 + G02 + G04 + G05, D)
    ret = {k: v for k, v in sel_in.items() if set(v) == set(D) and json.loads(k)["proto"]["target"] == "y"}
    groups: dict[tuple, list[str]] = {}
    for k, v in ret.items():
        groups.setdefault(tuple(tuple(v[ds]["result"]["fold_r2"]) for ds in D), []).append(k)
    kinds: dict[str, int] = {}
    for members in groups.values():
        if len(members) < 2:
            continue
        # keep the service member (or the one with the fewest prototype keys) as the representative
        def nproto(k):
            return sum(1 for pk, pv in json.loads(k)["proto"].items() if PROTO_DEFAULTS[pk] != pv)

        members = sorted(members, key=lambda k: (nproto(k), k))
        rep = json.loads(members[0])
        for k in members[1:]:
            c = json.loads(k)
            diff = sorted(pk for pk, pv in c["proto"].items() if PROTO_DEFAULTS[pk] != pv and rep["proto"].get(pk) != pv)
            model_diff = sorted(mk for mk in ("readout", "ridge", "d", "theta", "rff_features", "rff_gamma") if c[mk] != rep[mk])
            kind = "+".join(diff) + (" | model: " + ",".join(model_diff) if model_diff else "")
            kinds[kind] = kinds.get(kind, 0) + 1
    print(f"groups with more than one member: {sum(1 for m in groups.values() if len(m) > 1)}; configurations beyond the first of each: {sum(len(m) - 1 for m in groups.values())}")
    for kind, n in sorted(kinds.items(), key=lambda t: -t[1]):
        print(f"  {n:3d}  differs from its group's representative by: {kind or '(nothing)'}")


def k23_env() -> None:
    header("K23", "environment.json (B.6)")
    with open(path("environment.json")) as fh:
        env = json.load(fh)
    print(json.dumps(env, sort_keys=True)[:3000])


def main() -> int:
    for fn in (k1_counts, k2_selection, k3_yardstick, k4_hitrate, k5_curves, k6_folds, k7_guards_and_clamp, k8_alignment_vol, k9_s2_extremes, k10_reversal_in_sample, k11_g10, k12_ticker_mean, k13_dm_lags, k14_vol_trends, k15_overlap, k16_ports, k17_service_vs_harness, k18_versions, k19_fast_check, k20_holdout, k21_feature_names, k22_probes, k24_theta_defaults, k25_h3_by_universe, k26_raw_vol_rows, k27_duplicate_vectors, k23_env):
        fn()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
