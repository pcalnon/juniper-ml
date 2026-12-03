"""Lane-A validation helpers: independent re-implementation (does NOT import the study's scripts)."""
import gzip
import hashlib
import itertools
import json
import math
import os

ROOT = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/mossy-swimming-beaver"
R = os.path.join(ROOT, "reports/2026-12-01_lmu-equities-skill-study")


def load(name):
    p = os.path.join(R, name)
    op = gzip.open if p.endswith(".gz") else open
    out = []
    with op(p, "rt") as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def jload(name):
    with open(os.path.join(R, name)) as fh:
        return json.load(fh)


def tid(checksum, cfg):
    blob = json.dumps({"checksum": checksum, "cfg": cfg}, sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


def expand(grid):
    out = []
    for b in grid["blocks"]:
        axes = b.get("axes") or {}
        keys = list(axes)
        combos = list(itertools.product(*[axes[k] for k in keys])) if keys else [()]
        for combo in combos:
            cfg = json.loads(json.dumps(b.get("base") or {}))
            for k, v in zip(keys, combo):
                t = cfg
                parts = k.split(".")
                for p in parts[:-1]:
                    t = t.setdefault(p, {})
                t[parts[-1]] = v
            out.append((b["name"], cfg, dict(zip(keys, combo))))
    return out


def resolve(recs, grid_name, registry_name="datasets.json"):
    """Return list of dict(block, cfg, axis, dataset, rec) for every grid cell; missing cells reported."""
    grid = jload(grid_name)
    reg = jload(registry_name)
    by = {}
    for r in recs:
        if r.get("ok"):
            by.setdefault(r["task_id"], []).append(r)
    cells, missing = [], []
    for block, cfg, axis in expand(grid):
        for ds in grid.get("datasets") or sorted(reg):
            t = tid(reg[ds]["checksum"], cfg)
            if t in by:
                cells.append({"block": block, "cfg": cfg, "axis": axis, "dataset": ds, "rec": by[t][0], "n": len(by[t])})
            else:
                missing.append((block, cfg, ds))
    return cells, missing


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def summ(cells):
    """Aggregate over a list of cells (one per dataset)."""
    res = [c["rec"]["result"] for c in cells]
    P = [x["pooled"] for x in res]
    dm = [p["dm_t_vs_trainmean"] for p in P]
    return {
        "n": len(res),
        "cv_r2": mean([x["cv_r2"] for x in res]),
        "wins": sum(1 for x in res if x["cv_r2"] > 0),
        "r2os": mean([p["r2_os_vs_trainmean"] for p in P]),
        "ic": mean([p["ic_pearson"] for p in P]),
        "hit": mean([p["hit_rate"] for p in P]),
        "hitB": mean([p["hit_rate_trainmean"] for p in P]),
        "dm": mean(dm),
        "dm_min": min(d for d in dm if d is not None) if any(d is not None for d in dm) else None,
        "dm_max": max(d for d in dm if d is not None) if any(d is not None for d in dm) else None,
        "dm2": sum(1 for d in dm if d is not None and d > 2),
        "skill": sum(1 for p in P if p["r2_os_vs_trainmean"] > 0 and p["dm_t_vs_trainmean"] is not None and p["dm_t_vs_trainmean"] > 2),
        "cv_min": min(x["cv_r2"] for x in res),
        "cv_max": max(x["cv_r2"] for x in res),
        "r2os_min": min(p["r2_os_vs_trainmean"] for p in P),
        "r2os_max": max(p["r2_os_vs_trainmean"] for p in P),
        "ic_min": min(p["ic_pearson"] for p in P),
        "ic_max": max(p["ic_pearson"] for p in P),
    }


def fmt(s):
    return (f"n={s['n']} cv={s['cv_r2']:+.6g} wins={s['wins']} r2os={s['r2os']:+.6g} ic={s['ic']:+.5f} "
            f"hit={s['hit']:.4f} hitB={s['hitB']:.4f} dm={s['dm']:+.3f} [{s['dm_min']:+.2f},{s['dm_max']:+.2f}] dm>2={s['dm2']} skill={s['skill']}")
