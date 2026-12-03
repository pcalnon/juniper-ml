"""Round-2 lane-a validator: independent loaders for the LMU x equities evidence (standard library only).

Written from scratch for round 2; does not import the study's scripts or the round-1 corrections check.
"""

from __future__ import annotations

import gzip
import json
import math
import os
import statistics

WT = "/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/streamed-gathering-pretzel"
REP = os.path.join(WT, "reports", "2026-12-01_lmu-equities-skill-study")
NOTE = os.path.join(WT, "notes", "JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md")
OUT = os.path.join(WT, "tmp", "validation-r2-a")

UNIS = ("aapl", "megacap5", "sector5")
D = [f"{u}_{w}_lb{lb}" for u in UNIS for w in ("2015-2022", "2017-2024") for lb in (32, 64)]
C = ["c1_2015-2022_lb32", "c1_2015-2022_lb64", "c2_2015-2022_lb32", "c2_2015-2022_lb64",
     "megacap5_2019-2026_lb32", "megacap5_2019-2026_lb64", "sector5_2019-2026_lb32", "sector5_2019-2026_lb64"]

# Defaults that make an explicit default and an absent key the same model (the study's convention).
PROTO_DEF = {"alignment": "previous", "features": "raw", "feature_subset": None, "theta_multipliers": None,
             "gamma_scale": None, "target": "y", "std_guard": None, "null_abstain": False, "const_guard": None,
             "clamp": False}
MODEL_DEF = {"readout": "linear", "ridge": None, "d": None, "theta": None, "rff_features": None, "rff_gamma": None,
             "mlp_hidden": None, "mlp_weight_decay": None, "mlp_lr": None, "mlp_max_epochs": None, "mlp_patience": None,
             "n_folds": 5, "scheme": "expanding", "embargo": None, "min_train": None, "embargo_days": None}


def p(*parts):
    return os.path.join(REP, *parts)


def jl(path):
    op = gzip.open if path.endswith(".gz") else open
    with op(path, "rt") as fh:
        return [json.loads(x) for x in fh if x.strip()]


def canon(cfg):
    m = dict(MODEL_DEF)
    for k, v in cfg.items():
        if k == "proto":
            continue
        m[k] = float(v) if isinstance(v, int) and not isinstance(v, bool) and k in ("ridge", "theta") else v
    pr = dict(PROTO_DEF)
    pr.update(cfg.get("proto") or {})
    m["proto"] = pr
    return json.dumps(m, sort_keys=True)


def cfgkey(**kw):
    """Build a canonical key from keyword model keys plus proto=dict."""
    proto = kw.pop("proto", None)
    cfg = dict(kw)
    if proto:
        cfg["proto"] = proto
    return canon(cfg)


def proto_of(key):
    return json.loads(key)["proto"]


def nondefault_proto(key):
    pr = proto_of(key)
    return {k: v for k, v in pr.items() if PROTO_DEF[k] != v}


def is_service(key):
    return proto_of(key) == PROTO_DEF


def target_of(key):
    return proto_of(key)["target"]


class Index:
    """canonical cfg -> dataset -> list of records (duplicates kept)."""

    def __init__(self, recs):
        self.m = {}
        for r in recs:
            if r.get("ok") is False:
                continue
            self.m.setdefault(canon(r["cfg"]), {}).setdefault(r["dataset"], []).append(r)

    def get(self, key, ds):
        lst = self.m[key][ds]
        return lst[0]

    def has(self, key, ds):
        return key in self.m and ds in self.m[key]

    def rows(self, key, dss):
        return [self.get(key, ds) for ds in dss]

    def mean(self, key, dss, fn):
        return statistics.fmean(fn(self.get(key, ds)) for ds in dss)


def cv(r):
    return r["result"]["cv_r2"]


def po(r, k):
    return r["result"]["pooled"].get(k)


def r2(r):
    return po(r, "r2_os_vs_trainmean")


def dm(r):
    return po(r, "dm_t_vs_trainmean")


def ic(r):
    return po(r, "ic_pearson")


def skill(r):
    a, b = r2(r), dm(r)
    return a is not None and b is not None and a > 0 and b > 2.0


def fmt(x, s="+.4f"):
    return "None" if x is None else format(x, s)


def load_results(name):
    return jl(p("results", name))


def nw_lag(T):
    return int(math.floor(4 * (T / 100.0) ** (2.0 / 9.0)))
