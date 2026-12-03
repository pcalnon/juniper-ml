#!/usr/bin/env python3
"""
Line LD, step 2: the corrections, their own checks, and the rulings (pre-registration PR-4.3), derived mechanically
from the defects path A located (``ld/defects.json``) -- all BEFORE any recomputation is read. It also records the
fold geometry of the cells LD recomputes and the placebo columns PR-7.1 asks for where a ruling drops a column.
Nothing here fits a model: the folds come from the harness's ``build_folds`` and the placebo ratios from the
training windows' raw values.

The correction (the only defect class with an exact in-process correction): a share count filed before a split is
in pre-split units while every price is split-adjusted, so each row before a ruled LD1 step is multiplied by the
recorded ratio of every ruled split whose step lies after it (R_t = product of r_j over ruled steps k_j > t);
``market_cap`` is recomputed as close x corrected count. Both are computed in float64 from the cache (path B showed
the cache reproduces every NPZ value bit for bit) and cast to float32, as the generator casts. PR-4.3's check: no LD1
step remains in either column, and the corrected value before each step is within 2% of the post-split filing.

Rules fixed here before any recomputation (none depends on a result of this arc):
R1  "Touches a train or eval block" (PR-4.3; D8 of the checks script): any window of the cross-validation pool, or of
    the held-out test partition (an evaluation too), holds a defective row.
R2  The placebo arm (PR-7.1) for a cell whose ruling drops columns: for each dropped column, in feature order, the
    USABLE column with the nearest log level-to-spread ratio |mean| / std, computed over every step of every window
    in the union of the cell's training folds (the expanding scheme's last training block), chosen without
    replacement among columns whose std there is > 0 (a constant column carries nothing to drop); ties go to the
    lower feature index.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line LD: plan Part 5A; pre-registration Part 4)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_ld_checks.py (path A; its loaders are reused);
         util/ad-hoc/2026-12-03_lmu_reeval_ld_recompute.py (applies corrected_arrays / the drops);
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md (the rulings)

Usage (PYTHONDONTWRITEBYTECODE=1):
    /opt/miniforge3/envs/JuniperCascor1/bin/python -B util/ad-hoc/2026-12-03_lmu_reeval_ld_corrections.py [--publish]
    (without --publish it writes into a new directory under tmp/reeval/ld/runs/, never reports/.../ld/)
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve()


def _load(name: str, file: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, HERE.parent / file)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


common = _load("lmu_reeval_ld_common", "2026-12-03_lmu_reeval_ld_common.py")
checks = _load("lmu_reeval_ld_checks", "2026-12-03_lmu_reeval_ld_checks.py")
C = common.COL
FEATURES = common.FEATURES
WITHIN = 0.02
CELLS = {  # the cells LD recomputes (PR-4.4, PR-4.7, PR-7.2); configurations as the study's grids state them
    "a": {"readout": "rff", "ridge": 100000.0, "d": 16, "rff_features": 256, "rff_gamma": "median"},
    "c": {"readout": "rff", "ridge": 1.0, "rff_features": 256, "rff_gamma": "median", "d": 16, "theta": None},
    "d": {"readout": "linear", "ridge": "gcv", "d": 16, "theta": None},
    "c3m3": {"readout": "linear", "ridge": "gcv", "d": 16, "theta": 21.0},
    "f1raw": {"readout": "linear", "ridge": "gcv", "d": 16, "theta": None, "proto": {"target": "abs", "features": "raw", "alignment": "previous"}},
}
DEV = [f"{u}_{w}_lb{lb}" for u in ("aapl", "megacap5", "sector5") for w in ("2015-2022", "2017-2024") for lb in (32, 64)]
CONF = ["c1_2015-2022_lb32", "c1_2015-2022_lb64", "c2_2015-2022_lb32", "c2_2015-2022_lb64", "megacap5_2019-2026_lb32", "megacap5_2019-2026_lb64", "sector5_2019-2026_lb32", "sector5_2019-2026_lb64"]
ANOMALY = {"c3m3": ["aapl_2017-2024_lb64"], "f1raw": ["megacap5_2015-2022_lb32", "megacap5_2017-2024_lb64"]}
np: Any = None
_CTX: dict[str, Any] = {}


def init(record: dict[str, Any] | None = None) -> dict[str, Any]:
    """Activate (unless the caller did), load the archive, the registries, path A's outputs and the caches."""
    global np
    if record is None:
        record = common.activate_pinned()
    import numpy  # noqa: PLC0415 - after activate()

    np = numpy
    checks.np = numpy
    paths = common.archive()
    entries = common.load_registries(paths)
    defects = json.loads((common.OUT_DIR / "defects.json").read_text(encoding="utf-8"))["defects"]
    ld1 = json.loads((common.OUT_DIR / "ld1.json").read_text(encoding="utf-8"))["results"]
    ciks = common.ticker_ciks()
    root = Path(paths["equities_cache"])
    _CTX.update(record=record, paths=paths, entries=entries, defects=defects, ld1=ld1, ciks=ciks, root=root, caches={}, known={})
    return _CTX


def _cache(tkr: str, start: str, end: str) -> dict[str, Any]:
    key = (tkr, start, end)
    if key not in _CTX["caches"]:
        _CTX["caches"][key] = checks.read_ohlcv(_CTX["root"] / "ohlcv" / f"{tkr}_{start}_{end}.csv")
    if tkr not in _CTX["known"]:
        _CTX["known"][tkr] = checks.sec_known(_CTX["root"] / "shares" / "v2" / f"{_CTX['ciks'][tkr]:010d}.json")
    return _CTX["caches"][key]


def ruled_steps(name: str) -> dict[str, list[tuple[int, float]]]:
    """ticker -> [(panel row of the step, recorded split ratio)] for the ruled total_shares steps."""
    out: dict[str, list[tuple[int, float]]] = {}
    for d in _CTX["defects"][name]:
        if d["check"] == "LD1" and d["column"] == "total_shares":
            out.setdefault(d["ticker"], []).append((int(d["step_row"]), float(d["split_ratio"])))
    return {k: sorted(v) for k, v in out.items()}


def correction_table(name: str) -> dict[str, dict[str, Any]]:
    """ticker -> panel dates and the corrected float32 total_shares / market_cap (and the as-minted ones)."""
    e = _CTX["entries"][name]
    p = e["params"]
    out = {}
    for tkr, steps in ruled_steps(name).items():
        cache = _cache(tkr, p["start_date"], p["end_date"])
        n = len(cache["date"]) - 2
        rc = checks.recompute(cache, _CTX["known"][tkr], n)
        shares = rc["cols"]["total_shares"]
        factor = np.ones(n)
        for k, r in steps:
            factor[:k] *= r
        s_corr = shares * factor
        mc_corr = cache["close"][:n] * s_corr
        out[tkr] = {"dates": cache["date"][:n], "shares": shares.astype(np.float32), "mcap": rc["cols"]["market_cap"].astype(np.float32), "shares_corr": s_corr.astype(np.float32), "mcap_corr": mc_corr.astype(np.float32), "factor": factor, "steps": steps, "close": cache["close"][:n]}
    return out


def corrected_arrays(name: str, arrays: dict[str, Any]) -> dict[str, Any]:
    """A copy of the NPZ arrays with total_shares and market_cap corrected in every window of every split."""
    table = correction_table(name)
    vocab = [str(t) for t in arrays["ticker_vocab"]]
    out = dict(arrays)
    for s in common.SPLITS:
        X = arrays[f"X_{s}"].copy()
        for code, tkr in enumerate(vocab):
            if tkr not in table:
                continue
            sel = np.flatnonzero(arrays[f"ticker_code_{s}"] == code)
            if not len(sel):
                continue
            tb = table[tkr]
            idx = np.searchsorted(tb["dates"], arrays[f"date_{s}"][sel])
            if not np.array_equal(tb["dates"][idx], arrays[f"date_{s}"][sel]):
                raise SystemExit(f"{name}:{tkr}: a window date is not a panel date")
            if not (np.array_equal(X[sel][:, :, C["total_shares"]].view(np.uint32), tb["shares"][idx].view(np.uint32)) and np.array_equal(X[sel][:, :, C["market_cap"]].view(np.uint32), tb["mcap"][idx].view(np.uint32))):
                raise SystemExit(f"{name}:{tkr}: the as-minted columns do not equal the cache recomputation")
            block = X[sel]
            block[:, :, C["total_shares"]] = tb["shares_corr"][idx]
            block[:, :, C["market_cap"]] = tb["mcap_corr"][idx]
            X[sel] = block
        out[f"X_{s}"] = X
    return out


def correction_check(name: str) -> dict[str, Any]:
    res = {}
    for tkr, tb in correction_table(name).items():
        s = tb["shares_corr"].astype(np.float64)
        m = tb["mcap_corr"].astype(np.float64)
        close32 = tb["close"].astype(np.float32).astype(np.float64)
        idx_s = checks.find_steps(s)[0]
        idx_m = checks.find_steps(m, close32)[0]
        within = []
        for k, r in tb["steps"]:
            dev = abs(s[k] / s[k - 1] - 1.0)
            within.append({"step_row": k, "ratio": r, "post_over_corrected_pre_minus_1": float(s[k] / s[k - 1] - 1.0), "within_2pct": bool(dev <= WITHIN)})
        res[tkr] = {"steps_remaining_total_shares": int(len(idx_s)), "steps_remaining_market_cap": int(len(idx_m)), "within_2pct": within,
                    "passes": bool(len(idx_s) == 0 and len(idx_m) == 0 and all(w["within_2pct"] for w in within))}
    return res


def rulings() -> dict[str, Any]:
    out = {}
    per_ds = {r["dataset"]: r for r in json.loads((common.OUT_DIR / "checks_summary.json").read_text(encoding="utf-8"))["per_dataset"]}
    for name in sorted(_CTX["entries"]):
        row = per_ds[name]
        ds_fail = [ck for ck, ok in (("LD3 checksum", row["meta_checksum_equal"]), ("LD4", row["ld4_pass"]), ("LD5", row["ld5_pass"])) if not ok]
        defs = _CTX["defects"][name]
        cc = correction_check(name) if any(d["check"] == "LD1" for d in defs) else {}
        cols = {}
        for col in FEATURES:
            ds = [d for d in defs if d["column"] == col and d["check"] in ("LD1", "LD2", "LD3", "LD6")]
            touch = [d for d in ds if d.get("touches") is None or (d["touches"]["cv_pool"] + d["touches"]["test"]) > 0]
            if not touch:
                cols[col] = {"ruling": "USABLE"}
                continue
            correctable = all(d["correctable"] and d["check"] == "LD1" for d in touch) and all(cc[d["ticker"]]["passes"] for d in touch)
            cols[col] = {"ruling": "CORRECTED" if correctable else "EXCLUDED", "defects": [f"{d['check']} {d['ticker']} {d['rows'][0]}..{d['rows'][1]} ({d['n_rows']} rows): {d['detail']}" for d in touch]}
        out[name] = {"dataset_ruling": f"EXCLUDED ({', '.join(ds_fail)} failed)" if ds_fail else "not excluded (LD3 checksum, LD4 and LD5 pass)", "columns": cols, "correction_check": cc}
    return out


def fold_geometry(name: str, cfg: dict[str, Any]) -> dict[str, Any]:
    H = common.pinned_module().load_harness()
    arrays = H.load_arrays(_CTX["entries"][name]["path"])
    proto = {**H.PROTO_DEFAULTS, **(cfg.get("proto") or {})}
    seq = H.prepare_pool(arrays, {**proto, "target": "y"})[0]
    folds, _ = H.build_folds(seq, n_folds=5, scheme="expanding", embargo=None, min_train=None, embargo_days=None)
    we = np.asarray(seq.window_end_date)
    tc = np.asarray(seq.ticker_code)
    vocab = [str(t) for t in arrays["ticker_vocab"]]
    out = []
    for i, f in enumerate(folds):
        tr, ev = np.asarray(f.train_idx), np.asarray(f.eval_idx)
        out.append({"fold": i, "n_train": int(len(tr)), "n_eval": int(len(ev)), "train_window_ends": [checks.ymd(we[tr].min()), checks.ymd(we[tr].max())], "eval_window_ends": [checks.ymd(we[ev].min()), checks.ymd(we[ev].max())]})
    steps = []
    for d in _CTX["defects"][name]:
        if d["check"] == "LD1" and d["column"] == "total_shares":
            step_date = int(d["detail"].split(" on ")[1].split(";")[0].replace("-", ""))
            code = vocab.index(d["ticker"])
            first_eval_with_step = None
            for i, f in enumerate(folds):
                ev = np.asarray(f.eval_idx)
                sel = ev[tc[ev] == code]
                if len(sel) and we[sel].min() <= step_date <= we[sel].max() + 0:
                    first_eval_with_step = i
                    break
            steps.append({"ticker": d["ticker"], "step": checks.ymd(step_date), "fold_whose_eval_block_spans_the_step": first_eval_with_step})
    return {"folds": out, "ruled_steps": steps}


def placebo_columns(name: str, cfg: dict[str, Any], dropped: list[str]) -> dict[str, Any]:
    H = common.pinned_module().load_harness()
    arrays = H.load_arrays(_CTX["entries"][name]["path"])
    proto = {**H.PROTO_DEFAULTS, **(cfg.get("proto") or {})}
    seq, X, _ = H.prepare_pool(arrays, {**proto, "target": "y"})
    folds, _ = H.build_folds(seq, n_folds=5, scheme="expanding", embargo=None, min_train=None, embargo_days=None)
    train_union = np.unique(np.concatenate([np.asarray(f.train_idx) for f in folds]))
    vals = np.asarray(X, dtype=float)[train_union]
    ratio = {}
    for j, col in enumerate(FEATURES):
        v = vals[:, :, j].ravel()
        sd = float(np.std(v))
        ratio[col] = (abs(float(np.mean(v))) / sd) if sd > 0 else None
    chosen = []
    for col in sorted(dropped, key=FEATURES.index):
        target = ratio[col]
        cands = [c for c in FEATURES if c not in dropped and c not in chosen and ratio[c] is not None and ratio[c] > 0]
        if target is None or target <= 0 or not cands:
            raise SystemExit(f"{name}: no placebo for {col}")
        best = min(cands, key=lambda c: (abs(math.log(ratio[c]) - math.log(target)), FEATURES.index(c)))
        chosen.append(best)
    return {"dropped": dropped, "placebo_drops": chosen, "level_to_spread_ratio": ratio, "n_train_union_windows": int(len(train_union))}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--publish", action="store_true", help=common.PUBLISH_HELP)
    args = ap.parse_args(argv)
    init()
    rl = rulings()
    excluded = {name: [c for c, v in r["columns"].items() if v["ruling"] == "EXCLUDED"] for name, r in rl.items()}
    geometry, placebo = {}, {}
    for row in ("a", "c", "d"):
        for name in DEV + CONF:
            if any(v["ruling"] != "USABLE" for v in rl[name]["columns"].values()):
                geometry[f"{row}:{name}"] = fold_geometry(name, CELLS[row])
                if excluded[name]:
                    placebo[f"{row}:{name}"] = placebo_columns(name, CELLS[row], excluded[name])
    for row, names in ANOMALY.items():
        for name in names:
            geometry[f"{row}:{name}"] = fold_geometry(name, CELLS[row])
            if excluded[name]:
                placebo[f"{row}:{name}"] = placebo_columns(name, CELLS[row], excluded[name])
    counts: dict[str, int] = {}
    for r in rl.values():
        for v in r["columns"].values():
            counts[v["ruling"]] = counts.get(v["ruling"], 0) + 1
    payload = {"what": "corrections, their PR-4.3 checks, the rulings (mechanical from defects.json), fold geometry and placebo columns; written before any recomputation", "ruling_counts_dataset_columns": counts,
               "datasets_with_corrected_columns": sorted(n for n, r in rl.items() if any(v["ruling"] == "CORRECTED" for v in r["columns"].values())),
               "datasets_with_excluded_columns": sorted(n for n, r in rl.items() if any(v["ruling"] == "EXCLUDED" for v in r["columns"].values())),
               "rulings": rl, "fold_geometry": geometry, "placebo": placebo, "cells": CELLS}
    prov = common.provenance(_CTX["record"], __file__, {"defects_json_sha256": common.sha256_file(common.OUT_DIR / "defects.json"), "ld1_json_sha256": common.sha256_file(common.OUT_DIR / "ld1.json")})
    out = common.output_dir(args.publish)
    digest = common.write_json(out / "rulings_and_corrections.json", payload, prov)
    print(json.dumps({k: payload[k] for k in ("ruling_counts_dataset_columns", "datasets_with_corrected_columns", "datasets_with_excluded_columns")}, indent=1))
    print("all corrections pass:", all(t["passes"] for r in rl.values() for t in r["correction_check"].values()))
    print("rulings_and_corrections.json", digest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
