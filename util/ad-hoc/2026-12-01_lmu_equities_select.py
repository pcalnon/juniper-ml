#!/usr/bin/env python3
"""
The pre-registered selection of the LMU x equities study (note section A.6): rank every configuration by its mean
cv_r2 over the development datasets it ran on, and say how many configurations were tried.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-01
Status: ad-hoc -- investigation (LMU equities skill study)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md

* A configuration is the harness ``cfg`` with defaults made explicit, so ``{"proto": {"alignment": "previous"}}`` and
  no ``proto`` key are the same configuration (duplicate measurements of it are checked for equality, not averaged).
* Only configurations measured on every dataset in ``--datasets`` (default: the 12 development datasets) are ranked.
* "Service-supported" = no prototype key differs from the service behaviour.
* Rows whose target is not the return (``proto.target != y``) are the positive control and are never selected.

Standard library only. Usage:
    python3 util/ad-hoc/2026-12-01_lmu_equities_select.py RESULTS.jsonl [...] --registry datasets.json --out selection.json
"""

from __future__ import annotations

import argparse
import gzip
import json
import statistics

PROTOCOL_DEFAULTS = {"n_folds": 5, "scheme": "expanding", "embargo": None, "min_train": None, "embargo_days": None}
PROTO_DEFAULTS = {"alignment": "previous", "features": "raw", "feature_subset": None, "theta_multipliers": None, "gamma_scale": None, "target": "y", "std_guard": None, "null_abstain": False, "const_guard": None, "clamp": False}
MODEL_DEFAULTS = {"readout": "linear", "ridge": None, "d": None, "theta": None, "rff_features": None, "rff_gamma": None, "mlp_hidden": None, "mlp_weight_decay": None, "mlp_lr": None, "mlp_max_epochs": None, "mlp_patience": None}


def canonical(cfg: dict) -> dict:
    out = {**MODEL_DEFAULTS, **PROTOCOL_DEFAULTS}
    out.update({k: v for k, v in cfg.items() if k != "proto"})
    out["proto"] = {**PROTO_DEFAULTS, **(cfg.get("proto") or {})}
    return out


def is_service(c: dict) -> bool:
    return c["proto"] == PROTO_DEFAULTS


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("results", nargs="+")
    ap.add_argument("--registry", required=True)
    ap.add_argument("--datasets", nargs="*", default=None, help="the datasets a configuration must have run on (default: every registry entry whose name has no lookback other than 32/64)")
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--out", default=None)
    ap.add_argument("--emit-grid", default=None, help="write the confirmation grid (A.6 rows + the positive control) here")
    ap.add_argument("--confirm-datasets", nargs="*", default=None, help="the confirmation datasets the emitted grid names")
    args = ap.parse_args()
    with open(args.registry) as fh:
        registry = json.load(fh)
    datasets = args.datasets or sorted(k for k in registry if k.endswith("_lb32") or k.endswith("_lb64"))
    by_cfg: dict[str, dict] = {}
    conflicts = []
    for path in args.results:
        opener = gzip.open if path.endswith(".gz") else open
        with opener(path, "rt") as fh:
            for line in fh:
                if not line.strip():
                    continue
                rec = json.loads(line)
                if not rec.get("ok") or rec["dataset"] not in datasets:
                    continue
                c = canonical(rec["cfg"])
                key = json.dumps(c, sort_keys=True)
                slot = by_cfg.setdefault(key, {"cfg": c, "runs": {}})
                prev = slot["runs"].get(rec["dataset"])
                if prev is not None and prev["fold_r2"] != rec["result"]["fold_r2"]:
                    conflicts.append({"cfg": c, "dataset": rec["dataset"], "a": prev["fold_r2"], "b": rec["result"]["fold_r2"]})
                slot["runs"][rec["dataset"]] = rec["result"]
    rows = []
    for key, slot in by_cfg.items():
        if set(slot["runs"]) != set(datasets):
            continue
        res = [slot["runs"][d] for d in datasets]
        rows.append(
            {
                "cfg": slot["cfg"],
                "service_supported": is_service(slot["cfg"]),
                "target": slot["cfg"]["proto"]["target"],
                "mean_cv_r2": statistics.fmean(r["cv_r2"] for r in res),
                "datasets_cv_r2_positive": sum(1 for r in res if r["cv_r2"] > 0),
                "mean_r2os": statistics.fmean(r["pooled"]["r2_os_vs_trainmean"] for r in res),
                "datasets_r2os_positive": sum(1 for r in res if r["pooled"]["r2_os_vs_trainmean"] > 0),
                "mean_ic": statistics.fmean(r["pooled"]["ic_pearson"] or 0.0 for r in res),
                "mean_dm_t": statistics.fmean(r["pooled"]["dm_t_vs_trainmean"] or 0.0 for r in res),
                "datasets_dm_t_gt2": sum(1 for r in res if (r["pooled"]["dm_t_vs_trainmean"] or 0.0) > 2.0),
            }
        )
    ret_rows = [r for r in rows if r["target"] == "y"]
    ret_rows.sort(key=lambda r: r["mean_cv_r2"], reverse=True)
    service_rows = [r for r in ret_rows if r["service_supported"]]
    summary = {
        "datasets": datasets,
        "n_configs_measured_return_target": len(ret_rows),
        "n_configs_measured_service_supported": len(service_rows),
        "n_configs_positive_control": len(rows) - len(ret_rows),
        "duplicate_conflicts": conflicts,
        "best_overall": ret_rows[0] if ret_rows else None,
        "best_service_supported": service_rows[0] if service_rows else None,
        "top_overall": ret_rows[: args.top],
        "top_service_supported": service_rows[: args.top],
    }
    print(f"{len(ret_rows)} return-target configurations ranked over {len(datasets)} datasets ({len(service_rows)} service-supported); {len(conflicts)} duplicate conflict(s)")
    for title, lst in (("top overall", ret_rows), ("top service-supported", service_rows)):
        print(f"\n{title}:")
        for r in lst[: args.top]:
            c = r["cfg"]
            short = {k: v for k, v in c.items() if k != "proto" and v is not None and PROTOCOL_DEFAULTS.get(k, "x") != v}
            proto = {k: v for k, v in c["proto"].items() if PROTO_DEFAULTS[k] != v}
            print(f"  cv_r2={r['mean_cv_r2']:+.5f} (+{r['datasets_cv_r2_positive']}/12) r2os={r['mean_r2os']:+.5f} (+{r['datasets_r2os_positive']}) ic={r['mean_ic']:+.4f} dm_t={r['mean_dm_t']:+.2f} (>2: {r['datasets_dm_t_gt2']}) {json.dumps(short, sort_keys=True)} {json.dumps(proto, sort_keys=True) if proto else ''}")
    if args.out:
        with open(args.out, "w") as fh:
            json.dump(summary, fh, indent=2, sort_keys=True)
    if args.emit_grid:
        # The confirmation grid of note section A.6: (a) best service-supported, (b) best overall, (c) the baseline,
        # (d) linear/gcv -- each as the canonical cfg the harness ran -- plus the positive control (added after the
        # pre-registration; it selects nothing, it shows the confirmation data can still reveal skill).
        def harness_cfg(c: dict) -> dict:
            cfg = {k: v for k, v in c.items() if k != "proto" and v is not None and not (k in PROTOCOL_DEFAULTS and PROTOCOL_DEFAULTS[k] == v)}
            proto = {k: v for k, v in c["proto"].items() if PROTO_DEFAULTS[k] != v}
            if proto:
                cfg["proto"] = proto
            return cfg

        baseline = {"readout": "rff", "ridge": 1.0, "rff_features": 256, "rff_gamma": "median", "d": 16, "theta": None}
        linear_gcv = {"readout": "linear", "ridge": "gcv", "d": 16, "theta": None}
        positive_control = {"readout": "linear", "ridge": "gcv", "d": 16, "theta": None, "proto": {"target": "abs", "features": "ret_range", "alignment": "current"}}
        blocks = [
            {"name": "a-best-service", "base": harness_cfg(summary["best_service_supported"]["cfg"])},
            {"name": "b-best-overall", "base": harness_cfg(summary["best_overall"]["cfg"])},
            {"name": "c-baseline", "base": baseline},
            {"name": "d-linear-gcv", "base": linear_gcv},
            {"name": "posctl-vol", "base": positive_control},
        ]
        with open(args.emit_grid, "w") as fh:
            json.dump({"description": "C: the A.6 selection, frozen from " + ", ".join(args.results), "datasets": args.confirm_datasets, "blocks": blocks}, fh, indent=1)
        print(f"\nconfirmation grid -> {args.emit_grid}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
