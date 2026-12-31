#!/usr/bin/env python3
"""
Synthetic inputs with known answers for line L5's values computation, and the tests that prove both paths on them
(no value of record: every input here is made up; the archive and line L1's catalog are never opened).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-14
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L5 values preparation, lane L5VP; lane L5VC,
        2026-12-21; lane L5VC6, 2026-12-22: unit_rev6 and the rev6 driver tests; lane L5VC6B, 2026-12-23: unit_rev6b, unit_rev6b_review and
        unit_rev6b_q15; round 4, 2026-12-24: unit_rev6b_review2, unit_rev6b_q15_review2 and the identity_ambiguous driver test;
        round 6, 2026-12-24: unit_rev6b_l_garch (L5R7C-6) and the rev7 re-pin's REPIN tests; round 11, 2026-12-26: the rev8 re-pin's
        REPIN tests and driver refusal copies; round 8: unit_rev6b_l_garch_review4,
        E2E_KNOWN_BLOCKING and the rev6 base / replay REPIN tests, L5VR6B4-1 to -4; round 9: the Overtoad's ruling
        L5V-Q16 of 2026-12-24T10:25:30Z (A), REV6B-Q16-RULING-A, E2E_KNOWN_BLOCKING empty)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/reeval/l5/values_prep/DESIGN.md ("Synthetic proofs"); tmp/reeval/l5/values_code_rev6/DESIGN.md (lane L5VC6's
         tests); tmp/reeval/l5/values_code_rev6/code/l5v_driver.py; tmp/reeval/l5/values_code_rev6/code/l5v_fit_synthetic.py

Subcommands (JuniperCascor1, ``PYTHONDONTWRITEBYTECODE=1 .../python -B``):
    build  --root DIR            synthetic NPZs (the archive's schema), catalog, determinability, floor table, V0,
                                 LD rulings, V12 table, manifest.json (synthetic: true)
    unit   --root DIR --out F    known-answer tests of paths A and B (calls activate() first)
    driver --root DIR --out F    the driver end to end and its refusals, as subprocesses
"""

from __future__ import annotations

import argparse
import datetime
import importlib.util
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent


def _code_sha256() -> dict[str, str]:
    """The sha256 of every code file beside this one, recorded with each test record (which code the tests ran)."""
    return {f.name: C.sha256_file(f) for f in sorted(HERE.glob("*.py"))}


def _load(name: str, file: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


C = _load("l5v_common", "l5v_common.py")
SEED = 20261214  # the synthetic inputs' own seed (no study seed)
FEATURES = 15

# --------------------------------------------------------------------------------------------------------------------
# build: synthetic NPZs with the archive's schema
# --------------------------------------------------------------------------------------------------------------------


def _sessions(np: Any, start: str, count: int) -> Any:
    """``count`` business days from ``start`` (weekend gaps kept, as the real calendar's)."""
    days = np.busday_offset(np.datetime64(start), np.arange(count), roll="forward")
    return days


def _yyyymmdd(np: Any, days: Any) -> Any:
    s = days.astype("datetime64[D]").astype(str)
    return np.array([int(x.replace("-", "")) for x in s], dtype=np.int32)


GARCH_T = {"alpha": 0.08, "beta": 0.90, "nu": 5.0}  # the synthetic returns' made-up GARCH(1,1)-t process


def make_npz(np: Any, path: Path, symbols: list[str], lookback: int, pool_rows: int, rng: Any, *, sd: float = 0.015, rho: float = 0.0) -> str:
    """One synthetic dataset: per ticker ``pool_rows`` cross-validation windows (train 80/90, val 10/90 of them) and a
    test partition of 10/90, the windows ending on consecutive business days. Daily log returns follow a GARCH(1,1)
    (GARCH_T, unconditional sd ``sd``) driven by unit-variance Student t(5) shocks mixed to cross-ticker correlation
    ``rho`` (heavy-tailed like equities, so M2's nu is identified); prices, ranges and the other columns are made up
    but well formed."""
    n_t = len(symbols)
    test_rows = pool_rows // 9
    total_rows = pool_rows + test_rows
    n_days = lookback + total_rows + 1
    nu, alpha, beta = GARCH_T["nu"], GARCH_T["alpha"], GARCH_T["beta"]
    scale_t = math.sqrt((nu - 2.0) / nu)
    common = rng.standard_t(nu, n_days) * scale_t
    r = np.empty((n_t, n_days))
    omega = sd * sd * (1.0 - alpha - beta)
    for i in range(n_t):
        z = math.sqrt(rho) * common + math.sqrt(1 - rho) * rng.standard_t(nu, n_days) * scale_t
        h = sd * sd
        for t in range(n_days):
            r[i, t] = math.sqrt(h) * z[t]
            h = omega + alpha * r[i, t] ** 2 + beta * h
    close = 100.0 * np.exp(np.cumsum(r, axis=1))
    days = _sessions(np, "2015-01-02", n_days)
    ymd = _yyyymmdd(np, days)
    gap = np.diff(days.astype("datetime64[D]").astype(np.int64)).astype(np.float32)
    parts: dict[str, dict[str, list]] = {s: {k: [] for k in ("X", "y", "y_reg", "date", "dt", "target_dt", "window_end_date", "ticker_code", "observed_mask")} for s in ("train", "val", "test")}
    n_train = pool_rows * 8 // 9
    for i in range(n_t):
        openp = close[i] * np.exp(0.002 * rng.standard_normal(n_days))
        high = np.maximum(openp, close[i]) * np.exp(np.abs(0.004 * rng.standard_normal(n_days)))
        low = np.minimum(openp, close[i]) * np.exp(-np.abs(0.004 * rng.standard_normal(n_days)))
        vol = np.exp(15 + 0.3 * rng.standard_normal(n_days))
        feats = np.zeros((n_days, FEATURES))
        feats[:, 0], feats[:, 1], feats[:, 2], feats[:, 3], feats[:, 4] = openp, high, low, close[i], vol
        feats[:, 5] = np.maximum.accumulate(close[i])
        feats[:, 6] = np.minimum.accumulate(close[i])
        feats[:, 7] = 1e9
        feats[:, 8] = 1e9 * close[i]
        feats[:, 9] = 50.0
        feats[:, 11] = 1.0
        feats[:, 12] = np.arange(n_days) % 50
        feats[:, 13] = np.arange(n_days) % 70
        feats[:, 14] = np.arange(n_days) % 63
        for w in range(total_rows):
            end = lookback - 1 + w  # the window's last day index
            split = "train" if w < n_train else ("val" if w < pool_rows else "test")
            P = parts[split]
            P["X"].append(feats[end - lookback + 1 : end + 1])
            yr = math.log(close[i, end + 1] / close[i, end])
            P["y_reg"].append([yr])
            P["y"].append([1.0, 0.0] if yr < 0 else [0.0, 1.0])
            P["date"].append(ymd[end - lookback + 1 : end + 1])
            dtw = np.concatenate([[0.0], gap[end - lookback + 1 : end]])
            P["dt"].append(dtw)
            P["target_dt"].append(gap[end])
            P["window_end_date"].append(ymd[end])
            P["ticker_code"].append(i)
            P["observed_mask"].append(np.ones(lookback, dtype=np.uint8))
    arrays: dict[str, Any] = {}
    for split, P in parts.items():
        arrays[f"X_{split}"] = np.asarray(P["X"], dtype=np.float32)
        arrays[f"y_{split}"] = np.asarray(P["y"], dtype=np.float32)
        arrays[f"y_reg_{split}"] = np.asarray(P["y_reg"], dtype=np.float32)
        arrays[f"date_{split}"] = np.asarray(P["date"], dtype=np.int32)
        arrays[f"dt_{split}"] = np.asarray(P["dt"], dtype=np.float32)
        arrays[f"target_dt_{split}"] = np.asarray(P["target_dt"], dtype=np.float32)
        arrays[f"window_end_date_{split}"] = np.asarray(P["window_end_date"], dtype=np.int32)
        arrays[f"ticker_code_{split}"] = np.asarray(P["ticker_code"], dtype=np.int32)
        arrays[f"observed_mask_{split}"] = np.asarray(P["observed_mask"], dtype=np.uint8)
    arrays["ticker_vocab"] = np.asarray(symbols)
    np.savez(path, **arrays)
    return C.sha256_file(path)


SYN_DATASETS = {
    # name: (symbols, look-back, pool rows per ticker): real names, made-up content, real per-ticker pool sizes
    "aapl_2015-2022_lb32": (["SYA"], 32, 1554),
    "sector5_2015-2022_lb64": (["SB1", "SB2", "SB3", "SB4", "SB5"], 64, 1522),
    "c1_2015-2022_lb32": (["SC1", "SC2", "SC3", "SC4", "SC5"], 32, 1554),
    "megacap5_2015-2022_lb32": (["SM1", "SM2", "SM3", "SM4", "SM5"], 32, 1554),
    "sector5_2015-2022_lb32": (["SS1", "SS2", "SS3", "SS4", "SS5"], 32, 1554),
    "c2_2015-2022_lb32": (["SD1", "SD2", "SD3", "SD4", "SD5"], 32, 1554),
}


def synthetic_catalog() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    """A catalog and a determinability file with the REAL field names and made-up values, with known answers:
    cell 1|own-ticker: three sources at class 2, two of them sharing an author (groups 2), odd count, one C3-16 member
    (mean_cs_rank_ic, rho given); cell 2|own-ticker: four sources, an even count, class 0 holding two (so pooled out
    to class 1); cell 1|cross-sectional: three sources, no member (C3-16 never applies to that kind); cell
    1|market-wide: three, one mean_cs_pearson_ic member and one mean_cs_r2 effect (open point P15)."""

    def eff(eid: str, metric: str, r2: float, classes: dict[str, int | None], kinds: list[str], rho: float | None = None, kind: str = "FITTED") -> dict[str, Any]:
        mapping = {"mapped": True, "kind": kind, "r2": r2, "r2_check": r2, "assumption": "synthetic"}
        if rho is not None:
            mapping["rho"] = rho
        return {"id": eid, "metric": metric, "mapping": mapping, "classes": {str(h): classes.get(str(h)) for h in C.GRID}, "kinds": kinds, "headline": True, "horizon_sessions": 1, "universe": "synthetic", "universe_type": "synthetic", "screen_v11_result": "PASS", "value": r2}

    rho_ic = 0.07  # rho |rho| = 0.0049
    sources = [
        {"source_id": "s1", "author_group": ["Ann A"], "effects": [eff("e1", "oos_r2_vs_hist_mean", 0.004, {"1": 2, "2": 0}, ["own-ticker"])]},
        {"source_id": "s2", "author_group": ["Ann A", "Bob B"], "effects": [eff("e2", "mean_cs_rank_ic", rho_ic * abs(rho_ic), {"1": 2, "2": 0}, ["own-ticker", "market-wide"], rho=rho_ic)]},
        {"source_id": "s3", "author_group": ["Cy C"], "effects": [eff("e3", "oos_r2_vs_hist_mean", -0.001, {"1": 2, "2": 1}, ["own-ticker"])]},
        {"source_id": "s4", "author_group": ["Di D"], "effects": [eff("e4", "oos_r2_vs_hist_mean", 0.010, {"2": 1}, ["own-ticker"])]},
        {"source_id": "s5", "author_group": ["Ed E"], "effects": [eff("e5", "oos_r2_vs_hist_mean", 0.002, {"1": 2}, ["cross-sectional"]), eff("e5m", "mean_cs_pearson_ic", 0.0009, {"1": 2}, ["market-wide"], rho=0.03)]},
        {"source_id": "s6", "author_group": ["Flo F"], "effects": [eff("e6", "oos_r2_vs_hist_mean", 0.003, {"1": 2}, ["cross-sectional"]), eff("e6m", "mean_cs_r2", 0.0016, {"1": 2}, ["market-wide"])]},
        {"source_id": "s7", "author_group": ["Gus G"], "effects": [eff("e7", "oos_r2_vs_hist_mean", 0.006, {"1": 2}, ["cross-sectional"]), eff("e7m", "oos_r2_vs_hist_mean", 0.0025, {"1": 2}, ["market-wide"])]},
    ]
    catalog = {"grid": list(C.GRID), "idiosyncratic_share": 0.5, "n_sources": len(sources), "prereg": {"version": "synthetic"}, "reading": "synthetic", "sources": sources, "utc": C.utc_now()}

    def cell(entries: list[tuple[str, str, int, float]], cls: int, effects: int, groups: int) -> dict[str, Any]:
        return {"class": cls, "effects": effects, "groups": groups, "sources": sorted(e[0] for e in entries), "counted_effects": {s: {"effect": e, "class": c} for s, e, c, _ in entries}, "counted_values_listed_never_a_median": {s: {"effect": e, "class": c, "r2": r, "kind": "FITTED"} for s, e, c, r in entries if c <= cls}, "counted_but_not_eligible": {}}

    det = {"pes_by_h_kind": {
        "1|own-ticker": cell([("s1", "e1", 2, 0.004), ("s2", "e2", 2, rho_ic * abs(rho_ic)), ("s3", "e3", 2, -0.001)], 2, 3, 2),
        "2|own-ticker": cell([("s1", "e1", 0, 0.004), ("s2", "e2", 0, rho_ic * abs(rho_ic)), ("s3", "e3", 1, -0.001), ("s4", "e4", 1, 0.010)], 1, 4, 3),
        "1|cross-sectional": cell([("s5", "e5", 2, 0.002), ("s6", "e6", 2, 0.003), ("s7", "e7", 2, 0.006)], 2, 3, 3),
        "1|market-wide": cell([("s5", "e5m", 2, 0.0009), ("s6", "e6m", 2, 0.0016), ("s7", "e7m", 2, 0.0025)], 2, 3, 3),
    }}
    table = {"rows": [{"target": "t31_ar1", "effect": "e1"}, {"target": "t31_ar1", "effect": "e3"}, {"target": "t33_reversal_ic", "effect": "e2"}, {"target": "t31_hist_mean", "effect": "e_missing"}]}
    return catalog, det, table


def cmd_build(root: Path) -> int:
    import numpy as np

    root.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    registry = {}
    for name, (symbols, lb, rows) in SYN_DATASETS.items():
        path = root / f"{name}__synthetic.npz"
        sha = make_npz(np, path, symbols, lb, rows, rng, rho=0.3 if len(symbols) > 1 else 0.0)
        registry[name] = {"path": path.name, "npz_sha256": sha}
    catalog, det, table = synthetic_catalog()
    files = {"catalogue": ("catalogue_synthetic.json", catalog), "determinability": ("determinability_synthetic.json", det), "v12_table": ("v12_table_synthetic.json", table)}
    floor = {"floor_table": {"nu": [3.0, 5.0, 10.0, "inf"], "h": list(C.GRID), "draws": 0, "floor": {str(h): [2.0 - 0.1 * i - 0.01 * h for i in range(4)] for h in C.GRID}}, "note": "made-up numbers in vol_truth.json's schema"}
    v0 = {"V0": 0, "lane": "synthetic", "utc": C.utc_now(), "agreement": "synthetic"}
    usable = {n: {"ruling": "USABLE"} for n in ("open", "high", "low", "close", "volume", "week52_high", "week52_low", "cost_basis", "dividend", "split_ratio", "days_since_week52_high", "days_since_week52_low", "days_since_report")}
    ld = {"rulings": {name: {"columns": {**usable, "total_shares": {"ruling": "EXCLUDED"}, "market_cap": {"ruling": "CORRECTED"}}} for name in SYN_DATASETS}}
    for fname, obj in files.values():
        C.write_json(root / fname, obj)
    with open(root / "floor_table_synthetic.json", "w", encoding="utf-8") as fh:
        fh.write(json.dumps(floor).replace('"inf"', "Infinity"))
    C.write_json(root / "v0_synthetic.json", v0)
    C.write_json(root / "ld_rulings_synthetic.json", ld)
    returns = f"GARCH(1,1) alpha {GARCH_T['alpha']}, beta {GARCH_T['beta']}, unit-variance t({GARCH_T['nu']:g}) shocks, unconditional sd 0.015; within-dataset correlation 0.3 for five tickers"
    manifest = {
        "synthetic": True, "seed": SEED, "returns": returns, "utc": C.utc_now(), "registry": registry, "catalogue": "catalogue_synthetic.json", "determinability": "determinability_synthetic.json",
        "floor_table": "floor_table_synthetic.json", "v0": "v0_synthetic.json", "ld_rulings": "ld_rulings_synthetic.json", "v12_table": "v12_table_synthetic.json",
    }
    C.write_json(root / "manifest.json", manifest)
    print(f"built {len(registry)} synthetic datasets under {root}")
    return 0


# --------------------------------------------------------------------------------------------------------------------
# unit: known-answer tests of paths A and B
# --------------------------------------------------------------------------------------------------------------------


class Results:
    def __init__(self) -> None:
        self.tests: list[dict[str, Any]] = []

    def add(self, cls: str, name: str, passed: bool, **detail: Any) -> None:
        self.tests.append({"class": cls, "test": name, "verdict": "PASS" if passed else "FAIL", **detail})
        print(f"{'PASS' if passed else 'FAIL'}  {cls:<14} {name}")


def _activate() -> tuple[Any, Any, dict[str, Any]]:
    spec = importlib.util.spec_from_file_location("lmu_reeval_pinned_env", C.REPO / C.PINNED_ENV_HELPER)
    pinned = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = pinned
    spec.loader.exec_module(pinned)
    record = pinned.activate(prereg_path=C.PREREG_PATH, prereg_sha256=C.PREREG_SHA256, blas_threads="1")
    return pinned, pinned.load_harness(), record


def _rel_ok(a: float, b: float, rel: float) -> bool:
    return abs(a - b) <= rel * max(abs(a), abs(b), 1e-300)


def unit_arith(R: Results, A: Any, B: Any) -> None:
    # made-up parameters (never PR-1.3's): S_a 0.5, DeltaS2_a 0.1; at h = 252 the closed form is 0.1 / 1.35
    for h, expect in ((252, 0.1 / 1.35), (126, 0.05 / (1 + 0.125 + 0.05)), (1, (0.1 / 252) / (1 + 0.25 / 252 + 0.1 / 252))):
        a = A.sesoi_u2_a(h, "0.5", "0.1", "252")
        b, _ = B.sesoi_u2_b(h, "0.5", "0.1", "252")
        R.add("ARITH-SESOI", f"V1 made-up S_a 0.5 dS2 0.1 h {h}", _rel_ok(a, b, 1e-12) and _rel_ok(a, expect, 1e-12), a=a, b=b, known=expect)
    a = A.sesoi_u1_a("0.001", 0.3, 0.02)
    b, bq = B.sesoi_u1_b("0.001", 0.3, 0.02)
    R.add("ARITH-SESOI", "V4 (c p / m)^2 with c 0.001, p 0.3, m 0.02 = 2.25e-4", _rel_ok(a, b, 1e-12) and _rel_ok(a, 2.25e-4, 1e-12), a=a, b=b)
    a = A.sesoi_u1_half_a("0.001", 0.02)
    b, bq2 = B.sesoi_u1_half_b("0.001", 0.02)
    R.add("ARITH-SESOI", "V5 (c / 2m)^2 with c 0.001, m 0.02 = 6.25e-4", _rel_ok(a, b, 1e-12) and _rel_ok(a, 6.25e-4, 1e-12), a=a, b=b)
    a5 = A.sesoi_u5_a(2.25e-4, 6.25e-4)
    b5, _ = B.sesoi_u5_b(bq, bq2)
    R.add("ARITH-SESOI", "V6 min", _rel_ok(a5, b5, 1e-12) and _rel_ok(a5, 2.25e-4, 1e-12), a=a5, b=b5)


def _toy_pool(np: Any, y1: list[float], lookback: int = 2) -> dict[str, Any]:
    n = len(y1)
    days = _sessions(np, "2020-01-02", n + 1)
    ymd = _yyyymmdd(np, days)
    gaps = np.diff(days.astype("datetime64[D]").astype(np.int64)).astype(float)
    return {"y1": np.asarray(y1, dtype=float), "date": ymd[:n].astype(np.int64), "ticker": np.zeros(n, dtype=np.int64), "target_dt": gaps[:n], "lookback": lookback}


def unit_data(R: Results, np: Any, A: Any, B: Any, harness: Any, seq_from_arrays: Any, build_folds: Any, to_days: Any, root: Path) -> None:
    # (1) the harness's folds against path B's, on every synthetic dataset and horizon (exact)
    with open(root / "manifest.json", encoding="utf-8") as fh:
        man = json.load(fh)
    for name in ("aapl_2015-2022_lb32", "sector5_2015-2022_lb64", "c1_2015-2022_lb32"):
        with np.load(root / man["registry"][name]["path"], allow_pickle=False) as z:
            arrays = {k: z[k] for k in z.files}
        pa = A.pool_a(arrays, seq_from_arrays)
        pb = B.pool_b(arrays)
        same_pool = all(np.array_equal(pa[k], pb[k]) for k in ("y1", "date", "ticker"))
        all_same = True
        counts = {}
        for h in C.GRID:
            fa = A.folds_a(pa, h, build_folds, to_days)
            fb = B.folds_b(pb, h)
            same = all(np.array_equal(x["train"], y["train"]) and np.array_equal(x["eval"], y["eval"]) for x, y in zip(fa, fb)) and len(fa) == len(fb)
            ba, bb = A.blocks_a(pa, fa, h), B.blocks_b(pb, fb, h)
            same_b = all(all(list(x[t]) == [blk[0] for blk in y[t]] for t in x) and sorted(x) == sorted(y) for x, y in zip(ba, bb))
            all_same &= bool(same and same_b)
            per_ticker = [sum(len(per[t]) for per in ba) for t in sorted(ba[0])]
            counts[str(h)] = per_ticker
            for unit in ("per_block", "per_row"):
                ra, rb = A.m_h_a(pa, fa, h, unit), B.m_h_b(pb, fb, h, unit)
                all_same &= _rel_ok(ra["m_h"], rb["m_h"], 1e-12) and ra["n_terms"] == rb["n_terms"]
        R.add("DATA-folds", f"{name}: pools, folds, blocks and m_h (both P14 units) equal at every h", bool(same_pool and all_same), blocks_per_ticker_by_h=counts)
        if name == "sector5_2015-2022_lb64":
            # a FINDING, recorded (dates only, made-up returns): on five tickers of 1,522 windows each the cut falls
            # inside a date (7,610 // 6 = 1,268 rows = 253.6 dates), so each ticker holds 1,268 eval rows at h 1 and
            # 632 or 633 blocks at h 2, where L5-1.4 prints 1,265 and 630 (the one-ticker geometry, 5 x 253)
            R.add("DATA-folds", "five-ticker pool at look-back 64: per-ticker block counts recorded (they differ from L5-1.4's one-ticker counts at h 1 and 2)", True, per_ticker_blocks_by_h=counts)
    # the one-ticker geometry at look-back 64 (1,522 windows) and 32 (1,554) reproduces L5-1.4's printed counts exactly
    for lb, n_rows, expect in ((64, 1522, [1265, 630, 420, 250, 124, 59, 29, 19]), (32, 1554, [1295, 645, 429, 255, 125, 59, 29, 19])):
        toy1 = _toy_pool(np, [0.0] * n_rows, lookback=lb)
        got = [sum(len(per.get(0, [])) for per in B.blocks_b(toy1, B.folds_b(toy1, h), h)) for h in C.GRID]
        R.add("DATA-folds", f"one ticker, {n_rows} windows, look-back {lb}: block counts equal L5-1.4's {expect}", got == expect, got=got, expected=expect)
    # (2) a hand-computable toy: one ticker, y1 = 1, 2, ..., 60; h 2, per_block: a direct brute-force formula
    y1 = [float(i + 1) for i in range(60)]
    toy = _toy_pool(np, y1)
    fb = B.folds_b(toy, 2)
    brute = []
    for fold in fb:
        ev = sorted(fold["eval"].tolist())
        blocks = [ev[i : i + 2] for i in range(0, len(ev) - len(ev) % 2, 2)]
        sums = [y1[b[0]] + y1[b[0] + 1] for b in blocks]
        for i in range(len(sums) - 1):
            later = sums[i + 1 :]
            brute.append(abs(sums[i] - sum(later) / len(later)))
    known = sum(brute) / len(brute)
    rb = B.m_h_b(toy, fb, 2, "per_block")
    R.add("DATA-iid", "toy pool y1 = 1..60, h 2, per_block: path B equals a brute-force formula", abs(rb["m_h"] - known) < 1e-12, known=known, b=rb["m_h"])
    # (3) i.i.d. Gaussian y1: E m_h = mean over scored blocks of sqrt(2 h s^2 (1 + 1/K_b) / pi), K_b the later blocks
    s = 0.015
    rng = np.random.default_rng(SEED + 1)
    for h in (1, 5, 21):
        reps, vals = 300, []
        toy0 = _toy_pool(np, [0.0] * 1554, lookback=32)
        folds = B.folds_b(toy0, h)
        expect_terms = []
        for fold in folds:
            n_b = len(fold["eval"]) // h
            expect_terms += [math.sqrt(2 * h * s * s * (1 + 1 / (n_b - 1 - i)) / math.pi) for i in range(n_b - 1)]
        expect = sum(expect_terms) / len(expect_terms)
        for _ in range(reps):
            toy0["y1"] = rng.standard_normal(1554) * s
            vals.append(A.m_h_a(toy0, folds, h, "per_block")["m_h"])
        mean, se = float(np.mean(vals)), float(np.std(vals, ddof=1) / math.sqrt(reps))
        R.add("DATA-iid", f"i.i.d. N(0, 0.015^2) returns, h {h}: mean m_h over {reps} pools within 4 SE of the closed form", abs(mean - expect) <= 4 * se, mean=mean, se=se, known=expect, z=(mean - expect) / se)


def unit_share(R: Results, np: Any, A: Any, B: Any) -> None:
    rng = np.random.default_rng(SEED + 2)
    n, rho, t_len, reps = 20, 0.3, 1500, 60
    out = {"one_minus_mean_pairwise_corr": [], "demeaned_variance_share": []}
    agree = True
    for rep in range(reps):
        common = rng.standard_normal((t_len, 1))
        r = math.sqrt(rho) * common + math.sqrt(1 - rho) * rng.standard_normal((t_len, n))
        for est in out:
            a = A.share_a(r, est)["share"]
            if rep < 3:
                agree &= _rel_ok(a, B.share_b(r, est)["share"], 1e-12)
            out[est].append(a)
    R.add("DATA-equicorr", "V7 both estimators: path A equals path B (1e-12 relative) on three draws", bool(agree))
    for est, known in (("one_minus_mean_pairwise_corr", 1 - rho), ("demeaned_variance_share", (1 - rho) * (1 - 1 / n))):
        mean, se = float(np.mean(out[est])), float(np.std(out[est], ddof=1) / math.sqrt(reps))
        R.add("DATA-equicorr", f"V7 {est}: N 20, rho 0.3: within 4 SE of {known:.4f}", abs(mean - known) <= 4 * se, mean=mean, se=se, known=known)
    toy = np.array([[1.0, 2.0], [2.0, 4.0], [3.0, 6.0], [4.0, 8.0]])
    a, b = A.share_a(toy, "one_minus_mean_pairwise_corr")["share"], B.share_b(toy, "one_minus_mean_pairwise_corr")["share"]
    R.add("DATA-equicorr", "V7 toy: perfectly correlated columns give share 0", abs(a) < 1e-12 and abs(b) < 1e-12, a=a, b=b)


def unit_p_h(R: Results, np: Any, A: Any, B: Any, S: Any, harness: Any, memory_cls: Any) -> None:
    rng = np.random.default_rng(SEED + 3)
    pool = _toy_pool(np, [0.0] * 1554, lookback=32)
    for h in (1, 3):
        folds = B.folds_b(pool, h)
        evs = [f["eval"] for f in folds]
        sig = [rng.standard_normal((40, len(ev))) for ev in evs]
        ra, rb = A.p_h_a(sig, evs, pool, folds, h), B.p_h_b(sig, evs, pool, folds, h)
        se = math.sqrt(0.25 / (ra["pairs_per_draw"] * ra["n_draws"]))
        R.add("MEMORY-p_h", f"i.i.d. signal h {h}: A equals B exactly; p_h within 4 SE of 1/2", ra["p_h"] == rb["p_h"] and ra["changes"] == rb["changes"] and abs(ra["p_h"] - 0.5) <= 4 * se, a=ra["p_h"], b=rb["p_h"], se=se)
    # Gaussian AR(1) at h 1: P(sign change) = 1/2 - arcsin(phi)/pi (Sheppard)
    phi = 0.6
    folds = B.folds_b(pool, 1)
    evs = [f["eval"] for f in folds]
    n = len(pool["y1"])
    x = np.empty((40, n))
    x[:, 0] = rng.standard_normal(40)
    e = rng.standard_normal((40, n)) * math.sqrt(1 - phi * phi)
    for t in range(1, n):
        x[:, t] = phi * x[:, t - 1] + e[:, t]
    sig = [x[:, ev] for ev in evs]
    ra, rb = A.p_h_a(sig, evs, pool, folds, 1), B.p_h_b(sig, evs, pool, folds, 1)
    known = 0.5 - math.asin(phi) / math.pi
    se = math.sqrt(known * (1 - known) / (ra["pairs_per_draw"] * ra["n_draws"]))
    R.add("MEMORY-p_h", "Gaussian AR(1) phi 0.6, h 1: A equals B; p_h within 4 SE of 1/2 - arcsin(phi)/pi", ra["p_h"] == rb["p_h"] and abs(ra["p_h"] - known) <= 4 * se, a=ra["p_h"], known=known, se=se)
    # a synthetic series through the pinned model's memory block (d 4 and 16): Sheppard at the measured lag-1 correlation
    lb = 32
    for d in (4, 16):
        u = rng.standard_normal((n + lb, 1))
        X = np.stack([u[i : i + lb] for i in range(n)], axis=0)  # (n, lb, 1) windows of one Gaussian input
        dt = np.ones((n, lb))
        dt[:, 0] = 0.0
        folds1 = B.folds_b(pool, 1)
        theta = S.theta_for_fold(dt, folds1[0]["train"])
        check = S.check_memory_against_model_api(X, dt, d, theta, harness, memory_cls)
        mems = [harness._BlockCache(X, dt).block(d, S.theta_for_fold(dt, f["train"]), "previous", None) for f in folds1]
        mask = np.ones(mems[0].shape[1], dtype=bool)
        keys = [C.seed_key("A", 0, 0, "in_span", "as_run", C.LEVEL_FREE, r) for r in range(40)]
        sig = S.in_span_signal(mems, [f["train"] for f in folds1], [f["eval"] for f in folds1], pool["ticker"], mask, keys, C.ENTROPY_PRIMARY, "per_ticker_pool_rows", "raw_columns")
        evs1 = [f["eval"] for f in folds1]
        ra, rb = A.p_h_a(sig, evs1, pool, folds1, 1), B.p_h_b(sig, evs1, pool, folds1, 1)
        # per draw: realized p against Sheppard's at that draw's own lag-1 correlation over the scored pairs
        diffs = []
        for dr in range(40):
            xs = [s_[dr] for s_ in sig]
            num = sum(float(np.sum((v[1:-1] - v[:-1].mean()) * (v[:-2] - v[:-1].mean()))) for v in xs)
            den = sum(float(np.sum((v[:-1] - v[:-1].mean()) ** 2)) for v in xs)
            r1 = num / den
            changes = sum(int(np.sum(np.sign(v[1:-1]) != np.sign(v[:-2]))) for v in xs)
            pairs = sum(len(v) - 2 for v in xs)
            diffs.append(changes / pairs - (0.5 - math.asin(max(-1.0, min(1.0, r1))) / math.pi))
        mdiff, sdiff = float(np.mean(diffs)), float(np.std(diffs, ddof=1) / math.sqrt(len(diffs)))
        R.add("MEMORY-p_h", f"memory block d {d}: harness == model API ({check['max_abs_diff']:.1e}); A == B; p_h matches Sheppard at its lag-1 correlation within 4 SE", check["equal"] and ra["p_h"] == rb["p_h"] and abs(mdiff) <= 4 * sdiff + 1e-3, p_h=ra["p_h"], lag1=S.lag1_autocorr(sig), mean_diff=mdiff, se=sdiff, memory_check=check)


def unit_arms(R: Results, np: Any, S: Any) -> None:
    """The pooled arms (L5-7.9 (c); gap L5VP-G4 (c)): the common signal is identical for every ticker on a date (even
    with a date missing for one ticker); the idiosyncratic one draws an independent direction per ticker."""
    rng = np.random.default_rng(SEED + 4)
    n_per, n_t, cols = 300, 3, 8
    date = np.tile(np.arange(20200101, 20200101 + n_per), n_t)
    ticker = np.repeat(np.arange(n_t), n_per)
    keep = ~((ticker == 2) & (np.arange(len(date)) % n_per == 7))  # ticker 2 lacks one date
    date, ticker = date[keep], ticker[keep]
    m = rng.standard_normal((len(date), cols))
    rows = np.arange(len(date))
    keys = [C.seed_key("P", 3, 20, "in_span", "common", C.LEVEL_FREE, r) for r in range(5)]
    mask = np.ones(cols, dtype=bool)
    for scope in ("per_ticker_pool_rows", "dataset_pool_rows"):
        sig = S.in_span_signal([m], [rows], [rows], ticker, mask, keys, C.ENTROPY_PRIMARY, scope, "raw_columns", arm="common", date=date)[0]
        same = True
        for d in np.unique(date)[:50]:
            vals = sig[:, date == d]
            same &= bool(np.allclose(vals, vals[:, :1], atol=1e-12)) if scope == "dataset_pool_rows" else True
        raw = S.in_span_signal([m], [rows], [rows], ticker, mask, keys, C.ENTROPY_PRIMARY, "dataset_pool_rows", "raw_columns", arm="common", date=date)[0]
        what = "one signal per date across tickers" if scope == "dataset_pool_rows" else "built (per-ticker standardization then rescales each ticker's copy by its own mean and sd: identical only where the tickers' dates are)"
        R.add("MEMORY-arms", f"common arm ({scope}): {what}; a date missing for one ticker tolerated", bool(same) and raw.shape == (5, len(date)))
    sig_i = S.in_span_signal([m], [rows], [rows], ticker, mask, keys, C.ENTROPY_PRIMARY, "per_ticker_pool_rows", "raw_columns", arm="idiosyncratic", date=date)[0]
    rng_dirs = S.unit_directions(S.rng_for(np.random.SeedSequence, C.ENTROPY_PRIMARY, keys[0]), cols, mask, n_t)
    R.add("MEMORY-arms", "idiosyncratic arm: an independent unit direction per ticker (rows of unit norm, pairwise distinct)", bool(np.allclose(np.linalg.norm(rng_dirs, axis=1), 1.0)) and len({tuple(np.round(r, 12)) for r in rng_dirs}) == n_t and sig_i.shape == (5, len(date)))


def unit_catalog(R: Results, A: Any, B: Any) -> None:
    catalog, det, table = synthetic_catalog()
    effects = {e["id"]: e for s in catalog["sources"] for e in s["effects"]}
    share = 0.5
    rho_ic = 0.07
    m2 = rho_ic * abs(rho_ic)
    for p15 in ("not_demeaned_form", "demeaned_form", "assert_none_counted"):
        for p9 in ("mean_of_two_middle", "lower_middle", "upper_middle"):
            opts = {"p15_mean_cs_r2": p15, "p9_even_median": p9}
            try:
                pa, pb = A.pes_a(det, effects, share, opts), B.pes_b(det, catalog, share, opts)
            except RuntimeError as exc:
                R.add("CATALOG", f"P15 {p15}, P9 {p9}: refuses as asked ({exc})", p15 == "assert_none_counted")
                continue
            # known answers
            k1 = sorted([0.004, m2 * share, -0.001])[1]  # odd: the member multiplied
            even = sorted([0.004, m2 * share, -0.001, 0.010])  # 2|own-ticker pooled to class 1: four, even
            k2 = {"mean_of_two_middle": (even[1] + even[2]) / 2, "lower_middle": even[1], "upper_middle": even[2]}[p9]
            mw = [0.0009 * share, (0.0016 * share) if p15 == "demeaned_form" else 0.0016, 0.0025]
            k3 = sorted(mw)[1]
            k_cs = sorted([0.002, 0.003, 0.006])[1]
            ok = all(_rel_ok(pa[c]["pes"], pb[c]["pes"], 1e-12) for c in pa)
            ok &= _rel_ok(pa["1|own-ticker"]["pes"], k1, 1e-12) and _rel_ok(pa["2|own-ticker"]["pes"], k2, 1e-12) and _rel_ok(pa["1|market-wide"]["pes"], k3, 1e-12) and _rel_ok(pa["1|cross-sectional"]["pes"], k_cs, 1e-12)
            ok &= [pb[c]["class"] for c in sorted(pb)] == [pa[c]["class"] for c in sorted(pa)] and pb["2|own-ticker"]["class"] == 1 and pb["1|own-ticker"]["groups"] == 2
            ok &= _rel_ok(pa["1|own-ticker"]["pes_as_mapped"], sorted([0.004, m2, -0.001])[1], 1e-12) and pa["1|cross-sectional"]["c3_16_members"] == []
            R.add("CATALOG", f"V8/V9 P15 {p15}, P9 {p9}: medians (odd, even), C3-16 both readings, class pooling, groups", bool(ok), pes={c: pa[c]["pes"] for c in pa})
    la = A.v12_lists_a(catalog, table["rows"], C.GRID)
    lb = B.v12_lists_b(catalog, table["rows"], C.GRID)
    ok = la == lb and [r["effect"] for r in la["t31_ar1|1"]] == ["e1", "e3"] and la["t31_hist_mean|1"] == "none detectable" and [(r["effect"], r["class"]) for r in la["t31_ar1|2"]] == [("e1", 0), ("e3", 1)]
    R.add("CATALOG", "V12: two extractions equal; classes nearest first; 'none detectable' where nothing matches", bool(ok))
    vals = [0.0005, 0.0123, 0.0123, 0.2, 3.3e-5]
    la, lb = A.levels_a(vals, C.BASE_GRID), B.levels_b(vals, C.BASE_GRID)
    R.add("CATALOG", "V13: union less base-grid levels, deduplicated, sorted: both paths", la == lb and la["levels"] == [3.3e-5, 0.0123] and la["dropped_equal_to_base"] == [0.0005, 0.2], a=la, b=lb)


def unit_repin(R: Results, np: Any, S: Any) -> None:
    """Lane L5VC's re-pin items that need no fit: R3/R15 (superseded pins), R5/R6 (ruled options), R16 (the unpinned
    table), R7 (level index), R8 (block P's E5 cells), R9 (the E5 feature builders, known answers), R9c (tickers whose
    dates differ)."""
    R.add("REPIN", "R3/R15: the code's own pins name no superseded file", C.superseded_problems() == [], problems=C.superseded_problems())
    saved_draft, saved_spec = C.DRAFT, C.INPUTS["values_spec"]
    caught: dict[str, list[bool]] = {}
    try:
        for path, sha in C.SUPERSEDED.items():
            is_draft = "draft" in path.rsplit("/", 1)[-1].lower()  # round 11: rev8_check's and rev8_final's copies name it in lower case
            renamed = "tmp/reeval/s12/renamed_copy.md" if is_draft else "tmp/reeval/s12/renamed_copy.txt"
            for pin_path in (path, renamed):
                if is_draft:
                    C.DRAFT = (pin_path, "superseded", sha)
                else:
                    C.INPUTS["values_spec"] = (pin_path, sha)
                caught.setdefault(path, []).append(bool(C.superseded_problems()))
                C.DRAFT, C.INPUTS["values_spec"] = saved_draft, saved_spec
    finally:
        C.DRAFT, C.INPUTS["values_spec"] = saved_draft, saved_spec
    n_d = sum("draft" in p.rsplit("/", 1)[-1].lower() for p in caught)
    R.add("REPIN", f"R3/R15: DRAFT pinned to each of the {n_d} superseded drafts and VALUES_SPEC to each of the {len(caught) - n_d} superseded VALUES_SPECs (v0.2 to rev7 as landed, rev6's and rev7's bases and candidates, the rev8 passes' bases, candidates and checked and proved copies), by path and by sha256 alone: each caught", len(caught) == 46 and n_d == 23 and all(all(v) and len(v) == 2 for v in caught.values()), caught=caught)
    for rev4 in ("tmp/reeval/s11/l5_preregistration_DRAFT_v0_3_rev4.md", "tmp/reeval/s11/VALUES_SPEC_v0_3_rev4.txt"):
        R.add("REPIN", f"R3/R15 (rev5 re-pin): a pin to rev4's {rev4}, by path and by sha256 alone: caught", caught.get(rev4) == [True, True], caught=caught.get(rev4))
    for rev5 in ("tmp/reeval/s12/l5_preregistration_DRAFT_v0_3_rev5.md", "tmp/reeval/s12/VALUES_SPEC_v0_3_rev5.txt"):
        R.add("REPIN", f"L5VC6 (rev6 re-pin): a pin to rev5's {rev5}, by path and by sha256 alone: caught", caught.get(rev5) == [True, True], caught=caught.get(rev5), inputs={"pins": [rev5, "tmp/reeval/s12/renamed_copy (sha256 alone)"]})
    for cand in ("tmp/reeval/l5/rev6_edit/l5_preregistration_DRAFT_v0_3_rev6_candidate.md", "tmp/reeval/l5/rev6_edit/VALUES_SPEC_v0_3_rev6_candidate.txt"):
        R.add("REPIN", f"L5VC6 (rev6 as landed): a pin to L5F6's candidate {cand}, by path and by sha256 alone: caught", caught.get(cand) == [True, True], caught=caught.get(cand), inputs={"pins": [cand, "tmp/reeval/s12/renamed_copy (sha256 alone)"]})
    # lane L5VC6B round 6 (re-pin to rev7 as landed): rev6 as landed and lane L5F7's base and candidates, by path and sha256
    for prev in ("tmp/reeval/s13/l5_preregistration_DRAFT_v0_3_rev6.md", "tmp/reeval/s13/VALUES_SPEC_v0_3_rev6.txt", "tmp/reeval/l5/rev7_edit/l5_preregistration_DRAFT_v0_3_rev7_base.md", "tmp/reeval/l5/rev7_edit/VALUES_SPEC_v0_3_rev7_base.txt", "tmp/reeval/l5/rev7_edit/l5_preregistration_DRAFT_v0_3_rev7_candidate.md", "tmp/reeval/l5/rev7_edit/VALUES_SPEC_v0_3_rev7_candidate.txt"):
        R.add("REPIN", f"L5VC6B round 6 (rev7 as landed): a pin to {prev}, by path and by sha256 alone: caught", caught.get(prev) == [True, True], caught=caught.get(prev))
    # by path only: the replay copies and lane L5R7C's checked copies (byte-identical to the landed rev7, so the landed
    # rev7's sha256 under another path is NOT refused)
    by_path: dict[str, bool] = {}
    try:
        for path in ("tmp/reeval/l5/rev7_check/rev7_checked_draft.md", "tmp/reeval/l5/rev7_check/replay/draft_step4.md", "tmp/reeval/l5/rev7_edit/replay/draft_step3.md"):
            C.DRAFT = (path, "superseded", saved_draft[2])
            by_path[path] = bool(C.superseded_problems())
        for path in ("tmp/reeval/l5/rev7_check/rev7_checked_values_spec.txt", "tmp/reeval/l5/rev7_check/replay/vs_step4.txt", "tmp/reeval/l5/rev7_edit/replay/vs_step3.txt"):
            C.DRAFT = saved_draft
            C.INPUTS["values_spec"] = (path, saved_spec[1])
            by_path[path] = bool(C.superseded_problems())
        C.INPUTS["values_spec"] = saved_spec
        C.DRAFT = ("tmp/reeval/s14/renamed_copy.md", "rev7", saved_draft[2])
        renamed_ok = not C.superseded_problems()
    finally:
        C.DRAFT, C.INPUTS["values_spec"] = saved_draft, saved_spec
    R.add("REPIN", "L5VC6B round 6: a pin under rev7_edit/ or rev7_check/ (the replay copies and the checked copies, with the landed rev7's sha256) is refused by path; the pinned draft's bytes under another path are not refused", all(by_path.values()) and len(by_path) == 6 and renamed_ok, by_path=by_path, renamed_ok=renamed_ok)
    # round 8 (lane L5VR6B4's L5VR6B4-4): rev6's base by path and sha256, rev6's replay and trial copies by path
    for prev in ("tmp/reeval/s12/l5_preregistration_DRAFT_v0_3_rev6_base.md", "tmp/reeval/s12/VALUES_SPEC_v0_3_rev6_base.txt"):
        R.add("REPIN", f"L5VC6B round 8 (L5VR6B4-4): a pin to rev6's base {prev}, by path and by sha256 alone: caught", caught.get(prev) == [True, True], caught=caught.get(prev))
    by_path6: dict[str, bool] = {}
    try:
        for path in ("tmp/reeval/s12/rev6/draft_step6.md", "tmp/reeval/s12/rev6_trial/draft_settled.md", "tmp/reeval/l5/rev6_edit/replay/draft_step6.md", "tmp/reeval/l5/rev6_check/replay/d6.md"):
            C.DRAFT = (path, "superseded", "0" * 64)
            by_path6[path] = bool(C.superseded_problems())
    finally:
        C.DRAFT = saved_draft
    R.add("REPIN", "L5VC6B round 8 (L5VR6B4-4): a pin under rev6's replay or trial directories (s12/rev6/, s12/rev6_trial/, rev6_edit/replay/, rev6_check/replay/) is refused by path", len(by_path6) == 4 and all(by_path6.values()), by_path=by_path6)
    # round 11 (re-pin to rev8 as landed, REPIN_DONE_REV8.txt): rev7 as landed and the rev8 passes' bases, candidates,
    # checked and proved copies by path and sha256; their directories by path, including rev8f_check's checked copies,
    # which carry the landed rev8's sha256 (so the landed rev8's bytes under another path are not refused)
    for prev in ("tmp/reeval/s14/l5_preregistration_DRAFT_v0_3_rev7.md", "tmp/reeval/s14/VALUES_SPEC_v0_3_rev7.txt", "tmp/reeval/l5/rev8_edit/l5_preregistration_DRAFT_v0_3_rev8_candidate.md", "tmp/reeval/l5/rev8_edit/VALUES_SPEC_v0_3_rev8_base.txt", "tmp/reeval/l5/rev8_check/rev8_checked_draft.md", "tmp/reeval/l5/rev8_check/proved/vs_Q17_A.txt", "tmp/reeval/l5/rev8_final/step1_draft.md", "tmp/reeval/l5/rev8f_edit/VALUES_SPEC_v0_3_rev8_candidate.txt"):
        R.add("REPIN", f"L5VC6B round 11 (rev8 as landed): a pin to {prev}, by path and by sha256 alone: caught", caught.get(prev) == [True, True], caught=caught.get(prev))
    by_path8: dict[str, bool] = {}
    try:
        for path in ("tmp/reeval/l5/rev8f_check/rev8f_checked_draft.md", "tmp/reeval/l5/rev8f_check/replay/d2.md", "tmp/reeval/l5/rev8f_check/steps/draft_npr8f1.md", "tmp/reeval/l5/rev8_edit/replay/draft_step1.md", "tmp/reeval/l5/rev8_check/replay/d2.md", "tmp/reeval/l5/rev8f_edit/replay/draft_step1.md"):
            C.DRAFT = (path, "superseded", saved_draft[2])
            by_path8[path] = bool(C.superseded_problems())
        C.DRAFT = saved_draft
        C.INPUTS["values_spec"] = ("tmp/reeval/l5/rev8f_check/rev8f_checked_values_spec.txt", saved_spec[1])
        by_path8["tmp/reeval/l5/rev8f_check/rev8f_checked_values_spec.txt"] = bool(C.superseded_problems())
        C.INPUTS["values_spec"] = saved_spec
        C.DRAFT = ("tmp/reeval/s14/renamed_copy_rev8.md", "rev8", saved_draft[2])
        renamed8_ok = not C.superseded_problems()
    finally:
        C.DRAFT, C.INPUTS["values_spec"] = saved_draft, saved_spec
    R.add("REPIN", "L5VC6B round 11: a pin under rev8_edit/, rev8_check/, rev8f_edit/ or rev8f_check/ (replay, step and checked copies; rev8f_check's checked copies carry the landed rev8's sha256) is refused by path; the landed rev8's bytes under another path are not refused", len(by_path8) == 7 and all(by_path8.values()) and renamed8_ok, by_path=by_path8, renamed_ok=renamed8_ok)
    pins_rev8 = C.DRAFT == ("tmp/reeval/s14/l5_preregistration_DRAFT_v0_3_rev8.md", "v0.3 rev8 (2026-12-24 to 2026-12-26; lane L5F8's and lane L5F8F's editor passes with lanes L5R8C's and L5R8FC's checked fixes)", "f7a2b491d00af709218eedf461f319920060fbc71c9f1646c63bd41aeda2d60f") and C.VALUES_SPEC == ("tmp/reeval/s14/VALUES_SPEC_v0_3_rev8.txt", "bc645e29d021cfdc2a13f30045b9798aafd7e7566bd9e36504eb04a05bf5df1a") and C.INPUTS["values_spec"] == C.VALUES_SPEC and C.INPUTS["answers_l5v"][1] == "11da3044997cb6e2404a84322a2cc5a515f957ed3aa7be6f24b47d0cb7f4481a"
    R.add("REPIN", "L5VC6B round 11: the code pins draft v0.3 rev8 and its VALUES_SPEC as landed under tmp/reeval/s14/, and answers_l5v at 11da3044... (rulings L5V-Q16 and Q17)", pins_rev8)
    ruled = {name: v for name, (v, _src) in C.RULED.items()}
    probs = C.ruled_problems(ruled)
    unruled = [n for n in C.OPTIONS if n not in C.RULED]
    R.add("REPIN", f"R5/R6 (lane L5VC6: N1 ruled, L5V-Q13's option ruled, g8 ruled to the pinned table): every option at its ruled value leaves no problem; options with no ruled value: {unruled}", probs == [] and unruled == [], problems=probs)
    probs2 = C.ruled_problems({**ruled, "p8b_B": "20"})
    R.add("REPIN", "R5: a ruled option at another value (p8b_B 20, ruled 2000) is listed", any("p8b-B" in p and "2000" in p for p in probs2), problems=probs2)
    # R16 (lane L5VC6): the pinned table. check_real_documents is called with INPUTS cut to the table and VALUES_SPEC,
    # so that no catalog or archive file is hashed by a test; the draft is checked as in a real run.
    D = _load("l5v_driver", "l5v_driver.py")
    DC = D.C  # the driver loads its own copy of l5v_common: its INPUTS are the ones check_real_documents reads
    saved_inputs = dict(DC.INPUTS)
    record, refused_bad = None, None
    try:
        DC.INPUTS.clear()
        DC.INPUTS.update({k: saved_inputs[k] for k in ("v12_table", "values_spec")})
        record = D.check_real_documents()
        DC.INPUTS["v12_table"] = (saved_inputs["v12_table"][0], "0" * 64)
        try:
            D.check_real_documents()
            refused_bad = False
        except SystemExit as exc:
            refused_bad = exc.code == 2
    finally:
        DC.INPUTS.clear()
        DC.INPUTS.update(saved_inputs)
    pinned_ok = C.INPUTS["v12_table"] == ("tmp/reeval/l5/v12_table_check/TABLE_checked.json", "d454e6cdeb76d0bb8cba97924d2647ce14c3840c887a49ac3d06acc04f6417af") and C.sha256_file(C.REPO / C.INPUTS["v12_table"][0]) == C.INPUTS["v12_table"][1]
    g8_other = C.ruled_problems({**ruled, "g8_v12_match": "manual_table:tmp/reeval/l5/v12_table/TABLE.json"})
    R.add(
        "REPIN",
        "R16 (lane L5VC6): v12_table pinned to TABLE_checked.json (d454e6cd..., measured); INPUTS_UNPINNED empty; check_real_documents passes the draft and the table, refuses the table at another sha256 (exit 2); a real run's --g8-v12-match must name the pinned table",
        pinned_ok and C.INPUTS_UNPINNED == {} and record is not None and sorted(record) == ["draft", "v12_table", "values_spec"] and record.get("v12_table", {}).get("sha256") == C.INPUTS["v12_table"][1] and refused_bad is True and any("g8-v12-match" in x for x in g8_other),
        record=record,
        refused_other_sha=refused_bad,
        g8_other_problems=g8_other,
    )
    R.add("REPIN", "R7: LEVEL_FREE is 21 (one past T1.2's levels 0 to 20)", C.LEVEL_FREE == 21)
    idx = sorted(spec["index"] for spec in C.E5_PREDICTORS.values())
    R.add("REPIN", "R7/R9: E5's 13 predictors take configuration indices 5 to 17, the reselected configuration 18", idx == list(range(5, 18)) and C.RESELECTED_CONFIG_INDEX == 18 and [C.config_index(p) for p in C.E5_PREDICTORS] == [C.E5_PREDICTORS[p]["index"] for p in C.E5_PREDICTORS])
    base = {"p6_block_g_arms": "both_arms", "p7_pooled_lookbacks": "32"}
    for p7 in ("32", "both"):
        none = C.cells_v3({**base, "p7_pooled_lookbacks": p7, "p6_e5_cells": "none"})
        full = C.cells_v3({**base, "p7_pooled_lookbacks": p7, "p6_e5_cells": "pooled_both_arms_and_confirmation_every_h"})
        n_pl = len(C.pooled_lookbacks({"p7_pooled_lookbacks": p7}))
        extra = [c for c in full if c["config"] in C.E5_PREDICTORS]
        expect = len(C.GRID) * (len(C.E5_PREDICTORS) * n_pl * 2 + len(C.T31_PREDICTORS) * len(C.C_DATASETS))
        unprepared = sorted({c["config"] for c in extra if not c["prepared"]})
        want_unprepared = sorted(p for p, spec in C.E5_PREDICTORS.items() if not spec["prepared"])
        ok = len(full) - len(none) == len(extra) == expect and all(c["block"] == "P" for c in extra) and unprepared == want_unprepared and {c["h"] for c in extra} == set(C.GRID)
        R.add("REPIN", f"R8: block P gains {expect} E5 cells (p7 {p7}: 13 predictors x {n_pl} pooled x 2 arms + T3.1's 4 x 8 confirmation, x 8 horizons); not prepared: {unprepared}", ok, by_h=len(extra) // len(C.GRID))
    ruled_cells = C.cells_v3({**ruled})
    n1, ng = sum(c["h"] == 1 for c in ruled_cells), sum(c["h"] > 1 for c in ruled_cells)
    d1 = len({c["signal"] for c in ruled_cells if c["h"] == 1})
    R.add("REPIN", f"R8: the ruled options give VALUES_SPEC V3's counts at P_L 2: {n1} units at h 1 (612), {ng} at h > 1 (924), {d1} distinct p_h at h 1 (432 + 30 P_L = 492)", (n1, ng, d1) == (612, 924, 492))
    rng = np.random.default_rng(SEED + 5)
    n_per, lb = 40, 32
    ticker = np.repeat(np.arange(3), n_per)
    date = np.tile(np.arange(20200101, 20200101 + n_per), 3)
    win = rng.standard_normal((ticker.shape[0], lb)) * 0.01
    # review finding L5VR6-2: the rows go in permuted, so a builder that reads them in row order, not date order, fails
    perm = np.random.default_rng(SEED + 13).permutation(ticker.shape[0])
    hm = np.empty(ticker.shape[0])
    hm[perm] = S.e5_feature_matrix("t31_hist_mean", win[perm], ticker[perm], date[perm])[:, 0]
    ok_hm = all(abs(hm[t * n_per + k] - win[t * n_per : t * n_per + k + 1, -1].mean()) < 1e-15 for t in range(3) for k in (0, 7, n_per - 1))
    rev = S.e5_feature_matrix("t31_reversal", win, ticker, date)[:, 0]
    lags = S.e5_feature_matrix("t31_ridge_lags", win, ticker, date)
    xs = S.e5_feature_matrix("t33_xs_reversal", win, ticker, date, "xs_demeaned_r_t")[:, 0]
    xr = S.e5_feature_matrix("t33_xs_reversal", win, ticker, date, "xs_rank_r_t")[:, 0]
    ok = ok_hm and np.allclose(rev, win[:, -5:].sum(axis=1), rtol=0, atol=1e-15) and lags.shape == (ticker.shape[0], 21) and np.array_equal(lags[:, 0], win[:, -1]) and np.array_equal(lags[:, 20], win[:, -21])
    ok &= all(abs(xs[date == d].sum()) < 1e-15 for d in np.unique(date)[:10]) and all(sorted(xr[date == d].tolist()) == [-0.5, 0.0, 0.5] for d in np.unique(date)[:10])
    refused = []
    for pred, kw in (("t33_xs_reversal", {}), ("t34_arm_x", {})):
        try:
            S.e5_feature_matrix(pred, win, ticker, date, **kw)
            refused.append(False)
        except ValueError:
            refused.append(True)
    R.add("REPIN", "R9: E5 feature builders' known answers (expanding mean, its rows given in a random order, 5-session sum, lags 1 to 21, cross-sectional demeaned sums to 0, ranks -1/2..1/2); T3.3 unnamed form and an unknown predictor refused", bool(ok) and all(refused))
    keep = ~((ticker == 1) & (date == 20200105))
    diff = S.tickers_dates_differ(ticker[keep], date[keep], ["X", "Y", "Z"])
    R.add("REPIN", "R9c: a ticker lacking one pool date is recorded (symbol, dates, lacks 1); the others are not", diff == [{"ticker_code": 1, "symbol": "Y", "n_dates": n_per - 1, "lacks": 1}], got=diff)


def _std_rows(np: Any, x: Any, ticker: Any) -> Any:
    """Each ticker's series to mean 0 and sd 1 (population), written independently of l5v_signals.standardize."""
    out = np.empty_like(x, dtype=float)
    for t in np.unique(ticker):
        sel = ticker == t
        v = x[sel] - x[sel].mean()
        sd = math.sqrt(float(np.mean(v * v)))
        out[sel] = v / sd if sd > 0 else v
    return out


def _date_mean(np: Any, m: Any, date: Any) -> Any:
    """Each row's columns replaced by the mean over the rows of its date (a loop: independent of _xs_mean_memory)."""
    out = np.empty_like(m, dtype=float)
    for d in np.unique(date):
        sel = date == d
        out[sel] = m[sel].mean(axis=0)
    return out


def _toy_panel(np: Any, rng: Any, n_t: int, n_d: int, cols: int, drop: tuple[int, int] | None = None) -> tuple[Any, Any, Any]:
    """n_t tickers on n_d consecutive dates (ticker-major rows), ``cols`` feature columns of very different scales and a
    level that drifts over the dates; ``drop`` (ticker, date position) removes one row."""
    ticker = np.repeat(np.arange(n_t), n_d)
    pos = np.tile(np.arange(n_d), n_t)
    date = 20200101 + pos
    scales = 10.0 ** np.linspace(-2, 2, cols)
    m = (rng.standard_normal((n_t * n_d, cols)) + 0.01 * pos[:, None] * np.arange(1, cols + 1)) * scales
    m += 0.5 * rng.standard_normal((n_t, cols))[ticker] * scales  # a per-ticker level
    keep = np.ones(len(ticker), dtype=bool) if drop is None else ~((ticker == drop[0]) & (pos == drop[1]))
    return m[keep], ticker[keep], date[keep]


def unit_rev6(R: Results, np: Any, A: Any, B: Any, S: Any, harness: Any) -> None:
    """Lane L5VC6's tests of the rev6 changes, each on inputs where a wrong implementation gives a different answer:
    N1 (window_end_r_t), ruling L5V-Q12 A's per-fold scaling, ruling L5V-Q13 B's shared demeaned direction, the fixed
    signs, T3.4's builders and encodings, the fit units, V12's table adapter (R16). Seeds SEED + 6 to SEED + 12."""
    scope = "per_ticker_pool_rows"
    # ---------------------------------------------------------------- N1 (lane L5NT's settlement as lane L5Q12C checked it)
    rng = np.random.default_rng(SEED + 6)
    n_t, n_d, lb = 20, 120, 32
    ticker = np.repeat(np.arange(n_t), n_d)
    date = np.tile(20200101 + np.arange(n_d), n_t)
    win = (0.6 * rng.standard_normal((n_d, lb))[np.tile(np.arange(n_d), n_t)] + rng.standard_normal((n_t * n_d, lb))) * 0.01
    f_n1 = S.e5_feature_matrix("t33_xs_reversal", win, ticker, date, "window_end_r_t")
    xs_r = _date_mean(np, f_n1, date)[:, 0]
    xs_dm = _date_mean(np, S.e5_feature_matrix("t33_xs_reversal", win, ticker, date, "xs_demeaned_r_t"), date)[:, 0]
    ok = np.array_equal(f_n1[:, 0], win[:, -1]) and C.RULED["e5_t33_xs_feature"][0] == "window_end_r_t" and C.OPTIONS["e5_t33_xs_feature"]["choices"][0] == "window_end_r_t"
    ok = ok and float(np.std(xs_r)) > 1e-3 and float(np.max(np.abs(xs_dm))) < 1e-15
    R.add("REV6-N1", "N1: T3.3's cross-sectional reversal's feature is r_t (window_end_r_t, ruled); its date mean is a real series (the common arm has one to standardize), where the rejected demeaned form's is zero up to round-off", bool(ok), inputs="20 tickers x 120 dates, window returns 0.6 common + 1 own N(0,1) x 0.01, look-back 32", seed=SEED + 6, sd_date_mean_window_end_r_t=float(np.std(xs_r)), max_abs_date_mean_xs_demeaned=float(np.max(np.abs(xs_dm))))

    # ---------------------------------------------------------------- L5V-Q12 A: per-fold scaling on fold k's training rows
    rng = np.random.default_rng(SEED + 7)
    m, tk, dt_ = _toy_panel(np, rng, 4, 300, 6)
    cuts = (120, 180, 240)
    trs = [np.flatnonzero(dt_ < 20200101 + c) for c in cuts]
    evs = [np.flatnonzero((dt_ >= 20200101 + c) & (dt_ < 20200101 + c + 60)) for c in cuts]
    mask = np.ones(m.shape[1], dtype=bool)
    keys = [C.seed_key("P", 16, 20, "in_span", "idiosyncratic", C.LEVEL_FREE, r) for r in range(3)]
    got = S.in_span_signal([m] * 3, trs, evs, tk, mask, keys, C.ENTROPY_PRIMARY, scope, "standardized_columns", arm="shared_xs_demeaned", date=dt_)
    worst_fold, worst_all = 0.0, 0.0
    for k, (tr, ev) in enumerate(zip(trs, evs)):
        mu, sd = m[tr].mean(axis=0), m[tr].std(axis=0)
        mu_all, sd_all = m.mean(axis=0), m.std(axis=0)
        for i, key in enumerate(keys):
            w = S.unit_directions(S.rng_for(np.random.SeedSequence, C.ENTROPY_PRIMARY, key), m.shape[1], mask, 1)[0]
            zk = (m - mu) / sd
            want = _std_rows(np, (zk - _date_mean(np, zk, dt_)) @ w, tk)[ev]
            za = (m - mu_all) / sd_all
            wrong = _std_rows(np, (za - _date_mean(np, za, dt_)) @ w, tk)[ev]
            worst_fold = max(worst_fold, float(np.max(np.abs(got[k][i] - want))))
            worst_all = max(worst_all, float(np.max(np.abs(got[k][i] - wrong))))
    scal = {p: C.e5_column_scaling(p, "raw_columns") for p in C.E5_PREDICTORS}
    scal_std = {p: C.e5_column_scaling(p, "standardized_columns") for p in C.E5_PREDICTORS}
    want_std = {p for p in C.E5_PREDICTORS if p.startswith(("t34_iii", "t34_iv"))}
    map_ok = {p for p, v in scal.items() if v == "standardized_columns"} == want_std and all(scal_std[p] == "raw_columns" for p in C.E5_PREDICTORS if p.startswith(("t34_i_", "t34_ii_"))) and all(scal_std[p] == "standardized_columns" for p in C.E5_PREDICTORS if p.startswith(("t31", "t33")))
    R.add(
        "REV6-Q12A",
        "ruling L5V-Q12 A, per fold: T3.4 (iii)/(iv)'s direction over columns standardized on fold k's training rows equals a hand computation per fold (max diff <= 1e-12) and differs from scaling on all rows; (iii)/(iv) standardized and (i)/(ii) raw whatever --g4-column-scaling, the rest per the option",
        worst_fold <= 1e-12 and worst_all > 1e-3 and map_ok,
        inputs="4 tickers x 300 dates, 6 columns of scales 1e-2..1e2 with a drift over dates and a per-ticker level; 3 expanding folds (train before date 120/180/240, eval the next 60)",
        seed=SEED + 7,
        max_diff_per_fold_hand=worst_fold,
        max_diff_vs_all_rows_scaling=worst_all,
        scaling_by_predictor=scal,
    )

    # ---------------------------------------------------------------- L5V-Q13 B: one shared direction on date-demeaned columns
    rng = np.random.default_rng(SEED + 8)
    m, tk, dt_ = _toy_panel(np, rng, 5, 200, 5, drop=(3, 17))
    rows = np.arange(len(tk))
    mask = np.ones(m.shape[1], dtype=bool)
    keys = [C.seed_key("P", 14, 20, "in_span", "idiosyncratic", C.LEVEL_FREE, r) for r in range(4)]
    got = S.in_span_signal([m], [rows], [rows], tk, mask, keys, C.ENTROPY_PRIMARY, scope, "raw_columns", arm="shared_xs_demeaned", date=dt_)[0]
    per_t = S.in_span_signal([m], [rows], [rows], tk, mask, keys, C.ENTROPY_PRIMARY, scope, "raw_columns", arm="idiosyncratic", date=dt_)[0]
    raw = S.in_span_signal([m], [rows], [rows], tk, mask, keys, C.ENTROPY_PRIMARY, scope, "raw_columns", arm="shared", date=dt_)[0]
    worst, worst_sum = 0.0, 0.0
    md = m - _date_mean(np, m, dt_)
    for i, key in enumerate(keys):
        w = S.unit_directions(S.rng_for(np.random.SeedSequence, C.ENTROPY_PRIMARY, key), m.shape[1], mask, 1)[0]
        pre = md @ w
        worst_sum = max(worst_sum, max(abs(float(pre[dt_ == d].sum())) for d in np.unique(dt_)))
        worst = max(worst, float(np.max(np.abs(got[i] - _std_rows(np, pre, tk)))))
    d_per, d_raw = float(np.max(np.abs(got - per_t))), float(np.max(np.abs(got - raw)))
    pooled_units = [c for c in (*C.POOLED_CONFIGS, *C.E5_PREDICTORS) if C.idiosyncratic_construction(c, "shared_xs_demeaned") == "shared_xs_demeaned"]
    per_ticker_units = [c for c in (*C.POOLED_CONFIGS, *C.E5_PREDICTORS) if C.idiosyncratic_construction(c, "shared_xs_demeaned") == "idiosyncratic"]
    map_ok = len(pooled_units) == 13 and per_ticker_units == ["t31_hist_mean", "t33_lag1_autocorr"] and all(C.idiosyncratic_construction(c, "shared_raw") == "shared" for c in pooled_units) and all(C.idiosyncratic_construction(c, "per_ticker") == "idiosyncratic" for c in pooled_units)
    R.add(
        "REV6-Q13B",
        "ruling L5V-Q13 B: one direction shared by the tickers over each row's columns less the date's mean over the tickers present (a date missing for one ticker tolerated); before standardization it sums to 0 on every date; equals a hand computation; differs from one direction per ticker and from a shared direction on raw columns; 13 pooled units (the LMU's 2, E5's 11) take it, T3.1 (i) and the lag-1 autocorrelation keep one per ticker",
        worst <= 1e-12 and worst_sum <= 1e-12 and d_per > 0.1 and d_raw > 0.1 and map_ok,
        inputs="5 tickers x 200 dates, ticker 3 lacking one date, 5 columns as in REV6-Q12A, 4 draws",
        seed=SEED + 8,
        max_diff_hand=worst,
        max_abs_date_sum_before_standardization=worst_sum,
        max_diff_vs_per_ticker=d_per,
        max_diff_vs_shared_raw=d_raw,
        pooled_units=pooled_units,
        per_ticker_units=per_ticker_units,
    )

    # ---------------------------------------------------------------- the fixed signs (L5-7.7: O1, L5TS-1)
    rng = np.random.default_rng(SEED + 9)
    n_t, n_d = 6, 150
    ticker = np.repeat(np.arange(n_t), n_d)
    date = np.tile(20200101 + np.arange(n_d), n_t)
    win = (0.5 * rng.standard_normal((n_d, 8))[np.tile(np.arange(n_d), n_t)] + rng.standard_normal((n_t * n_d, 8))) * 0.01
    rows = np.arange(len(ticker))
    one = np.ones(1, dtype=bool)
    keys = [C.seed_key("P", 5, 20, "in_span", "idiosyncratic", C.LEVEL_FREE, r) for r in range(40)]
    checks = {}
    for pred, arm, want_pre in (
        ("t31_hist_mean", "idiosyncratic", lambda f: f),
        ("t31_hist_mean", "common", lambda f: _date_mean(np, f, date)),
        ("t31_hist_mean", "shared", lambda f: f),
        ("t33_lag1_autocorr", "idiosyncratic", lambda f: -f),
        ("t33_lag1_autocorr", "common", lambda f: -_date_mean(np, f, date)),
        ("t33_xs_reversal", "shared_xs_demeaned", lambda f: -(f - _date_mean(np, f, date))),
        ("t33_xs_reversal", "common", lambda f: -_date_mean(np, f, date)),
    ):
        feats = S.e5_feature_matrix(pred, win, ticker, date, "window_end_r_t")
        sign = C.E5_PREDICTORS[pred]["fixed_sign"]
        got = S.in_span_signal([feats], [rows], [rows], ticker, one, keys, C.ENTROPY_PRIMARY, scope, "raw_columns", arm=arm, date=date, fixed_sign=sign)[0]
        want = _std_rows(np, want_pre(feats)[:, 0], ticker)
        drawn = S.in_span_signal([feats], [rows], [rows], ticker, one, keys, C.ENTROPY_PRIMARY, scope, "raw_columns", arm=arm, date=date)[0]
        wrong_draws = int(sum(1 for i in range(len(keys)) if float(np.max(np.abs(drawn[i] - want))) > 1e-9))
        checks[f"{pred}|{arm}"] = {"max_diff_every_draw": float(np.max(np.abs(got - want[None, :]))), "draws_identical": bool(np.all(got == got[:1])), "drawn_sign_draws_off_the_fixed_sign": wrong_draws}
    try:
        S.fixed_directions(3, np.ones(3, dtype=bool), 1, -1)
        refused_multi = False
    except ValueError:
        refused_multi = True
    signs = {p: C.E5_PREDICTORS[p]["fixed_sign"] for p in C.E5_PREDICTORS}
    ok = all(v["max_diff_every_draw"] <= 1e-12 and v["draws_identical"] and v["drawn_sign_draws_off_the_fixed_sign"] > 0 for v in checks.values()) and refused_multi
    ok = ok and signs == {p: (1 if p == "t31_hist_mean" else (-1 if p.startswith("t33") else None)) for p in C.E5_PREDICTORS}
    R.add("REV6-SIGNS", "L5-7.7's fixed signs: T3.1 (i) +1 and T3.3's two statistics -1 (the reversal), the column as each arm builds it, standardized, in every arm and every one of 40 draws; a drawn sign puts some draws off it (a wrong implementation differs); a fixed sign on more than one column is refused", ok, inputs="6 tickers x 150 dates, window returns 0.5 common + 1 own N(0,1) x 0.01", seed=SEED + 9, checks=checks, fixed_sign=signs)

    # ---------------------------------------------------------------- T3.4's builders and encodings (L5-7.4 (a), (b))
    rng = np.random.default_rng(SEED + 10)
    n_src, per_src, n_d, lb = 2, 5, 40, 24
    n_t = n_src * per_src
    days = _sessions(np, "2020-01-02", n_d + lb + 2)
    ymd_all = _yyyymmdd(np, days)
    gaps = np.diff(days.astype("datetime64[D]").astype(np.int64)).astype(float)
    xs, tks, dts, tdt = [], [], [], []
    for t in range(n_t):
        close = 50.0 * np.exp(np.cumsum(0.01 * rng.standard_normal(n_d + lb + 2)))
        openp = close * np.exp(0.003 * rng.standard_normal(close.shape))
        high = np.maximum(openp, close) * np.exp(np.abs(0.005 * rng.standard_normal(close.shape)))
        low = np.minimum(openp, close) * np.exp(-np.abs(0.005 * rng.standard_normal(close.shape)))
        vol = np.exp(14 + 0.4 * rng.standard_normal(close.shape))
        w52 = np.maximum.accumulate(close) * 1.01
        feats = np.zeros((close.shape[0], len(S.FEATURE_NAMES)))
        for name, col in (("open", openp), ("high", high), ("low", low), ("close", close), ("volume", vol), ("week52_high", w52)):
            feats[:, S.FEATURE_NAMES.index(name)] = col
        for w in range(n_d):
            if t == 7 and w == 11:
                continue  # ticker 7 lacks one date: the means run over the tickers present
            end = lb - 1 + w
            xs.append(feats[end - lb + 1 : end + 1])
            tks.append(t)
            dts.append(ymd_all[end])
            tdt.append(gaps[end])
    x_raw = np.asarray(xs)
    tk, dt_, tdt = np.asarray(tks), np.asarray(dts, dtype=np.int64), np.asarray(tdt)
    src = tk // C.POOLED_CODE_OFFSET
    ret = harness.transform_features(x_raw, "returns_min")[:, :, 0]
    with_last = S.e5_feature_matrix("t34_i_ridge_ar_with_last_day", ret, tk, dt_)
    without = S.e5_feature_matrix("t34_i_ridge_ar_without_last_day", ret, tk, dt_)
    eng = S.e5_feature_matrix("t34_iii_linear_engineered", ret, tk, dt_, x_raw=x_raw, target_dt=tdt)
    mkt = S.e5_feature_matrix("t34_iv_gbt_engineered_market", ret, tk, dt_, x_raw=x_raw, target_dt=tdt, source=src)
    ok_i = with_last.shape[1] == lb and without.shape[1] == lb - 1 and np.array_equal(with_last[:, 0], ret[:, -1]) and np.array_equal(with_last[:, -1], ret[:, 0]) and np.array_equal(without, with_last[:, 1:])
    # the harness's encoding: the window's first row open to close, the rest close to close
    ok_i = ok_i and np.allclose(ret[:, 0], np.log(x_raw[:, 0, 3] / x_raw[:, 0, 0]), rtol=0, atol=1e-14) and np.allclose(ret[:, 5], np.log(x_raw[:, 5, 3] / x_raw[:, 4, 3]), rtol=0, atol=1e-14)
    # arm (iii) by hand, row by row
    worst = 0.0
    for r_ in range(0, len(tk), 7):
        xw = x_raw[r_]
        lagret = [math.log(xw[-k, 3] / xw[-k - 1, 3]) for k in range(2, 22)]
        y, mo, d = int(dt_[r_]) // 10000, int(dt_[r_]) // 100 % 100, int(dt_[r_]) % 100
        wd = (datetime.date(y, mo, d) + datetime.timedelta(days=int(round(tdt[r_])))).weekday()
        want = lagret + [math.log(xw[-2, 1] / xw[-2, 2]), math.log(xw[-2, 4] / float(np.mean(xw[:-1, 4]))), math.log(xw[-2, 3] / xw[-2, 5])] + [1.0 if wd == k else 0.0 for k in (1, 2, 3, 4)]
        worst = max(worst, float(np.max(np.abs(eng[r_] - np.asarray(want)))))
    # arm (iv)'s ten columns by brute force; then the t - 1 cut: day t's prices changed, arm (iii)/(iv) unchanged
    worst_iv = 0.0
    for r_ in range(0, len(tk), 11):
        same_d = dt_ == dt_[r_]
        same_p = same_d & (src == src[r_])
        want = [float(np.mean(ret[same_d, -k])) for k in range(2, 7)] + [float(np.mean(ret[same_p, -k])) for k in range(2, 7)]
        worst_iv = max(worst_iv, float(np.max(np.abs(mkt[r_, 27:] - np.asarray(want)))))
    x_cut = x_raw.copy()
    x_cut[:, -1, :6] *= np.exp(0.05 * rng.standard_normal((x_cut.shape[0], 1)))
    ret_cut = harness.transform_features(x_cut, "returns_min")[:, :, 0]
    eng_cut = S.e5_feature_matrix("t34_iv_linear_engineered_market", ret_cut, tk, dt_, x_raw=x_cut, target_dt=tdt, source=src)
    with_cut = S.e5_feature_matrix("t34_i_ridge_ar_with_last_day", ret_cut, tk, dt_)
    without_cut = S.e5_feature_matrix("t34_i_ridge_ar_without_last_day", ret_cut, tk, dt_)
    cut_ok = np.array_equal(eng_cut, mkt) and np.array_equal(without_cut, without) and not np.array_equal(with_cut, with_last)
    wd_all = S.target_weekday(dt_, tdt)
    dow_ok = bool(np.all(eng[:, 23:27].sum(axis=1) == (wd_all != 0))) and set(np.unique(wd_all).tolist()) == {0, 1, 2, 3, 4}
    # under ruling L5V-Q13 B arm (iv)'s 20-ticker mean carries nothing (identical across tickers on a date)
    demeaned = mkt - _date_mean(np, mkt, dt_)
    q13_ok = float(np.max(np.abs(demeaned[:, 27:32]))) < 1e-15 and float(np.max(np.abs(demeaned[:, 32:37]))) > 1e-4
    ok = ok_i and worst <= 1e-12 and worst_iv <= 1e-15 and cut_ok and dow_ok and q13_ok and eng.shape[1] == 27 and mkt.shape[1] == 37 and len(S.T34_ENGINEERED_COLUMNS) == 27 and len(S.T34_MARKET_COLUMNS) == 10
    R.add(
        "REV6-T34",
        "T3.4's builders: (i) lags 1..L with, 2..L without the last day (returns_min encoding); (iii) 27 columns equal a hand computation (lags 2-21, range, volume change, distance to the 52-week high, weekday Tue-Fri); (iv) 37, its 20-ticker and source-pool means by brute force over the tickers present; day t's prices changed move only (i) with the last day; the weekday indicators read Monday as zero; demeaned per date, (iv)'s 20-ticker mean is 0 and its pool means are not",
        bool(ok),
        inputs=f"{n_t} tickers in {n_src} source pools x {n_d} business dates from 2020-01-02 (ticker 7 lacking one), look-back {lb}, made-up OHLCV and week52_high",
        seed=SEED + 10,
        columns={"i_with": int(with_last.shape[1]), "i_without": int(without.shape[1]), "iii": int(eng.shape[1]), "iv": int(mkt.shape[1])},
        max_diff_iii_hand=worst,
        max_diff_iv_brute=worst_iv,
        t_minus_1_cut=bool(cut_ok),
        weekdays_seen=sorted(np.unique(wd_all).tolist()),
    )

    # ---------------------------------------------------------------- the fit units (L5-7.1, L5-7.3, L5-7.4, L5-7.9 (b))
    units = {c: C.fit_unit(c) for c in (*C.POOLED_CONFIGS, *C.E5_PREDICTORS)}
    want_units = {c: ("per_ticker" if c in ("t31_hist_mean", "t33_lag1_autocorr") else "pool") for c in units}
    R.add("REV6-FITUNIT", "fit units: the LMU's two pooled configurations and T3.4's seven arms one coefficient set (pool); T3.1 (ii)-(iv) pooled; T3.1 (i) per ticker; T3.3's lag-1 autocorrelation per ticker and its cross-sectional reversal one sign per date (pool)", units == want_units, fit_units=units)

    # ---------------------------------------------------------------- R16's adapter: the checked table's form (synthetic table)
    catalog, _det, _table = synthetic_catalog()
    dict_table = {"meta": {}, "rows": {"T3.1(i)": {"entries": []}, "T3.1(ii)": {"entries": [{"catalog_effect_id": "e1"}, {"catalog_effect_id": "e3"}]}, "T3.3-lag1-autocorrelation": {"entries": [{"catalog_effect_id": "e2"}]}}}
    D = _load("l5v_driver_rev6", "l5v_driver.py")
    rows_, targets = D.v12_table_rows(dict_table)
    la, lb_ = A.v12_lists_a(catalog, rows_, C.GRID, targets), B.v12_lists_b(catalog, rows_, C.GRID, targets)
    old_a = A.v12_lists_a(catalog, rows_, C.GRID)
    ok = la == lb_ and len(la) == 3 * len(C.GRID) and all(la[f"T3.1(i)|{h}"] == "none detectable" for h in C.GRID) and [r["effect"] for r in la["T3.1(ii)|1"]] == ["e1", "e3"] and len(old_a) == 2 * len(C.GRID)
    R.add("REV6-R16", "R16: V12 reads the checked table's form (targets mapped to entries' catalog_effect_id); a target with no entry keeps its 8 lists, 'none detectable' (without the target list it would vanish: 16 lists, not 24); both extractions equal", bool(ok), inputs="the synthetic catalog and a 3-target table in TABLE_checked.json's form", lists=len(la), lists_without_targets=len(old_a))


def _rev6b_source(sid: str, authors: list[dict[str, Any]], family_names: list[str], eff: dict[str, Any] | None = None) -> dict[str, Any]:
    """A made-up source in line L1's catalog schema: 'authors' records (name, orcid) and 'author_group' (family names)."""
    effect = eff or {"id": f"{sid}-e", "metric": "oos_r2_vs_hist_mean", "mapping": {"mapped": True, "kind": "FITTED", "r2": 0.001, "r2_check": 0.001, "assumption": "synthetic"}, "classes": {str(h): 2 for h in C.GRID}, "kinds": ["cross-sectional"], "headline": True}
    return {"source_id": sid, "authors": [dict(a, name_basis="synthetic", orcid_basis="synthetic") for a in authors], "author_group": family_names, "effects": [effect]}


def _rev6b_groups(B: Any, sources: list[dict[str, Any]]) -> int | None:
    """The independent author groups path B's pes_b reports for one made-up cross-sectional cell of these sources."""
    catalog = {"sources": sources}
    det = {"pes_by_h_kind": {"1|cross-sectional": {"counted_effects": {s["source_id"]: {"effect": s["effects"][0]["id"], "class": 2} for s in sources}}}}
    out = B.pes_b(det, catalog, 0.5, {"p15_mean_cs_r2": "not_demeaned_form", "p9_even_median": "mean_of_two_middle"})
    return out["1|cross-sectional"]["groups"]


def unit_rev6b(R: Results, B: Any) -> None:
    """Lane L5VC6B: path B's two fixes (tmp/reeval/l5/values_run_diag/FINDINGS.md C1, C2). Made-up names, ORCIDs and
    statistics only; no real input is read."""
    # G1 (C1): a shared family name, different given names, no ORCID: two people (v1.5 PR-5.3, line 799).
    other = _rev6b_source("g1c", [{"name": "Ann Other", "orcid": None}], ["Other"])
    srcs = [_rev6b_source("g1a", [{"name": "Wei Liu", "orcid": None}], ["Liu"]), _rev6b_source("g1b", [{"name": "Yang Liu", "orcid": None}], ["Liu"]), other]
    try:
        got = _rev6b_groups(B, srcs)
    except Exception as exc:  # the unfixed code may fail on the records' form: a FAIL, not a crash of the suite
        got = f"error: {type(exc).__name__}"
    R.add("REV6B-GROUPS", "C1: two sources sharing only a family name (Wei Liu, Yang Liu; no ORCID) are not linked: 3 groups of 3 sources (PR-5.3)", got == 3, groups=got, expected=3)
    # G2 (C1): the same person with and without an ORCID (one source prints the diacritics, the other not) links; an
    # equal ORCID links two spellings of one name; two different ORCIDs on the same full name do not link.
    x, y = "0000-0002-1825-0097", "0000-0001-5109-3700"
    srcs = [_rev6b_source("g2a", [{"name": "María García", "orcid": x}], ["García"]), _rev6b_source("g2b", [{"name": "Maria Garcia", "orcid": None}], ["Garcia"]), _rev6b_source("g2c", [{"name": "Bo Chen", "orcid": None}], ["Chen"])]
    srcs_orcid = [_rev6b_source("g2d", [{"name": "Maria Garcia", "orcid": x}], ["Garcia"]), _rev6b_source("g2e", [{"name": "Maria Garcia-Ruiz", "orcid": "https://orcid.org/" + x}], ["Garcia-Ruiz"]), _rev6b_source("g2f", [{"name": "Bo Chen", "orcid": None}], ["Chen"])]
    srcs_two = [_rev6b_source("g2g", [{"name": "Maria Garcia", "orcid": x}], ["Garcia"]), _rev6b_source("g2h", [{"name": "Maria Garcia", "orcid": y}], ["Garcia"]), _rev6b_source("g2i", [{"name": "Bo Chen", "orcid": None}], ["Chen"])]
    got = {}
    for label, group in (("with_and_without_orcid", srcs), ("one_orcid_two_spellings", srcs_orcid), ("two_orcids_one_name", srcs_two)):
        try:
            got[label] = _rev6b_groups(B, group)
        except Exception as exc:
            got[label] = f"error: {type(exc).__name__}"
    want = {"with_and_without_orcid": 2, "one_orcid_two_spellings": 2, "two_orcids_one_name": 3}
    R.add("REV6B-GROUPS", "C1: the same person with and without an ORCID links (case and diacritics folded, P3-6); one ORCID on two spellings links; two ORCIDs on one full name do not", got == want, groups=got, expected=want)
    # G3 (C1, P3-6): an initial links to a compatible given name and not to another; a source with no 'authors' falls
    # back to its family names, linked conservatively (P3-6's ambiguous case). Controls: the unfixed code agrees here.
    try:
        g_init = _rev6b_groups(B, [_rev6b_source("g3a", [{"name": "W. Liu", "orcid": None}], ["Liu"]), _rev6b_source("g3b", [{"name": "Wei Liu", "orcid": None}], ["Liu"]), _rev6b_source("g3c", [{"name": "Ann Other", "orcid": None}], ["Other"])])
        g_fb = _rev6b_groups(B, [{"source_id": "g3d", "author_group": ["Liu"], "effects": [_rev6b_source("g3d", [], [])["effects"][0]]}, _rev6b_source("g3e", [{"name": "Yang Liu", "orcid": None}], ["Liu"]), _rev6b_source("g3f", [{"name": "Ann Other", "orcid": None}], ["Other"])])
    except Exception as exc:
        g_init = g_fb = f"error: {type(exc).__name__}"
    R.add("REV6B-GROUPS", "C1 control: W. Liu and Wei Liu link (compatible initial); a source without 'authors' links by family name (P3-6, conservative): 2 groups each", g_init == 2 and g_fb == 2, initial=g_init, fallback=g_fb)

    # M (C2): a median over specifications of a rank IC, each specification mapped first (PR-2.2, ruling R5).
    def rank_map(v: float) -> float:  # the known answer, written from v1.5 PR-2.3's text
        rho = 2.0 * math.sin(math.pi * v / 6.0)
        return math.copysign(rho * rho, rho)

    for label, specs in (("even (4)", [0.30, -0.10, 0.05, 0.02]), ("odd (5)", [0.30, -0.10, 0.05, 0.02, 0.08])):
        srt = sorted(specs)
        mid = len(srt) // 2
        med = srt[mid] if len(srt) % 2 else (srt[mid - 1] + srt[mid]) / 2.0
        rho_mtm = 2.0 * math.sin(math.pi * med / 6.0)  # the superseded median-then-map reading's rho (mapping.rho)
        mapped = sorted(rank_map(v) for v in specs)
        known = mapped[mid] if len(mapped) % 2 else (mapped[mid - 1] + mapped[mid]) / 2.0
        superseded = math.copysign(rho_mtm * rho_mtm, rho_mtm)
        eff = {"id": "m-median-rankic", "metric": "mean_cs_rank_ic", "median_of_specs": True, "n_specs": len(specs), "classes": {str(h): 2 for h in C.GRID}, "kinds": ["cross-sectional"], "headline": False,
               "mapping": {"mapped": True, "kind": "FITTED", "r2": known, "r2_check": known, "rho": rho_mtm, "assumption": "synthetic; R5", "rho_note": "synthetic", "r5": {"specifications": specs, "mapped_per_specification": [-2.0 * rank_map(v) for v in specs], "rule": "R5 (synthetic; the mapped list deliberately wrong: path B must map the raw specifications itself, L5VR6B-5 M14)"}}}
        srcs = [_rev6b_source("m1", [{"name": "Ann A", "orcid": None}], ["A"], eff), _rev6b_source("m2", [{"name": "Bob B", "orcid": None}], ["B"]), _rev6b_source("m3", [{"name": "Cy C", "orcid": None}], ["C"])]
        try:
            r2, route = B.effect_r2_b(eff)
            catalog = {"sources": srcs}
            det = {"pes_by_h_kind": {"1|cross-sectional": {"counted_effects": {s["source_id"]: {"effect": s["effects"][0]["id"], "class": 2} for s in srcs}}}}
            in_cell = B.pes_b(det, catalog, 0.5, {"p15_mean_cs_r2": "not_demeaned_form", "p9_even_median": "mean_of_two_middle"})["1|cross-sectional"]["effect_r2"]["m-median-rankic"]["r2"]
        except Exception as exc:
            r2, route, in_cell = None, f"error: {type(exc).__name__}", None
        orders_differ = not _rel_ok(known, superseded, 1e-9)
        ok = r2 is not None and _rel_ok(r2, known, 1e-12) and in_cell is not None and _rel_ok(in_cell, known, 1e-12)
        R.add("REV6B-MEDIAN", f"C2: {label} median of rank-IC specifications: map then median (R5), in effect_r2_b and in pes_b's cell; the two orders {'differ' if orders_differ else 'agree (PR-2.2: an odd count is the same in either order)'}", bool(ok), route=route, orders_differ=orders_differ, n_specs=len(specs))
    # M2 (C2): map_one_b's other PR-2.3 forms on made-up values, and the refusal of an even median with no specifications.
    try:
        p0 = 0.53
        e_hit = {"id": "h", "p0": p0}
        e_s = {"id": "s", "baseline_sharpe": 0.4, "gamma": 3.0}
        checks = [
            _rel_ok(B.map_one_b("pearson_ic", -0.05, {}), -0.0025, 1e-12),
            _rel_ok(B.map_one_b("hit_rate_zero_mean", 0.52, {}), math.sin(math.pi * 0.02) ** 2, 1e-12),
            _rel_ok(B.map_one_b("hit_rate_with_p0", 0.52, e_hit), -(math.sin(math.pi * (0.52 - p0)) ** 2), 1e-12),
            _rel_ok(B.map_one_b("sharpe_increment", 0.01, e_s), 0.01 / (1.0 + 0.16 + 0.01), 1e-12),
            _rel_ok(B.map_one_b("cer_gain", 0.002, e_s), 0.012 / (1.0 + 0.16 + 0.012), 1e-12),
        ]
        refused = False
        try:
            B.effect_r2_b({"id": "r", "metric": "rank_ic", "median_of_specs": True, "n_specs": 6, "mapping": {"mapped": True, "r2": 0.001, "r2_check": 0.001, "rho": 0.03}})
        except RuntimeError:
            refused = True
        ok = all(checks) and refused
        detail = {"forms": checks, "even_median_without_specifications_refused": refused}
    except Exception as exc:
        ok, detail = False, {"error": type(exc).__name__}
    R.add("REV6B-MEDIAN", "C2: map_one_b's Pearson, hit-rate (with and without p0), Sharpe and CER forms (PR-2.3, the sign kept); an even median with no recorded specifications is refused (PR-2.2, ruling Q4)", bool(ok), **detail)
    unit_rev6b_review(R, B)


def _rev6b_pair_linked(B: Any, a: dict[str, Any], b: dict[str, Any]) -> bool | str:
    """Whether path B joins two one-author made-up sources (one group of the two)."""
    try:
        return B.groups_b([B.identities_b({"authors": [a]}), B.identities_b({"authors": [b]})]) == 1
    except Exception as exc:
        return f"error: {type(exc).__name__}"


def unit_rev6b_review(R: Results, B: Any) -> None:
    """Lane L5VC6B's tests for lane L5VR6B's findings (tmp/reeval/l5/values_code_rev6b_review/findings.txt): L5VR6B-5's
    four surviving mutants, L5VR6B-2's name and ORCID forms read as P3-6 reads them, L5VR6B-4's listing of ambiguous
    links and L5VR6B-6's metric-keyed refusal. Made-up names, ORCIDs and statistics only."""
    x = "0000-0002-1825-0097"
    lone = _rev6b_source("r0", [{"name": "Ann Other", "orcid": None}], ["Other"])
    # M06: an incompatible initial does not link ('Y. Liu', 'Wei Liu'), a compatible one does.
    try:
        g_bad = _rev6b_groups(B, [_rev6b_source("r1", [{"name": "Y. Liu", "orcid": None}], ["Liu"]), _rev6b_source("r2", [{"name": "Wei Liu", "orcid": None}], ["Liu"]), lone])
    except Exception as exc:
        g_bad = f"error: {type(exc).__name__}"
    R.add("REV6B-REVIEW", "L5VR6B-5 (M06): Y. Liu and Wei Liu are two people (an incompatible initial, P3-6): 3 groups of 3 sources", g_bad == 3, groups=g_bad, expected=3)
    # M09: a triangle (each pair of three sources shares a different author) is one component; with an isolated fourth, 2.
    people = [{"name": n, "orcid": None} for n in ("Pia Park", "Quin Quay", "Rex Ray")]
    tri = [_rev6b_source("t1", [people[0], people[1]], ["Park", "Quay"]), _rev6b_source("t2", [people[1], people[2]], ["Quay", "Ray"]), _rev6b_source("t3", [people[2], people[0]], ["Ray", "Park"]), lone]
    try:
        g_tri = _rev6b_groups(B, tri)
    except Exception as exc:
        g_tri = f"error: {type(exc).__name__}"
    R.add("REV6B-REVIEW", "L5VR6B-5 (M09): three sources joined pairwise in a triangle plus one isolated source: 2 groups (connected components, not sources less links)", g_tri == 2, groups=g_tri, expected=2)
    # M20: an odd median with rho and no recorded specifications is the same in either order: rho |rho|, no refusal.
    try:
        r2, route = B.effect_r2_b({"id": "o5", "metric": "rank_ic", "median_of_specs": True, "n_specs": 5, "mapping": {"mapped": True, "r2": 0.0009, "r2_check": 0.0009, "rho": 0.03}})
        ok = route == "rho*|rho|" and _rel_ok(r2, 0.0009, 1e-12)
    except Exception as exc:
        ok, route = False, f"error: {type(exc).__name__}"
    R.add("REV6B-REVIEW", "L5VR6B-5 (M20): an odd (5) median with rho and no recorded specifications takes rho |rho| and is not refused (PR-2.2: an odd count is the same in either order)", bool(ok), route=route)
    # L5VR6B-2: the forms, as P3-6 reads each (True: one person, or the ambiguous case linked conservatively).
    forms = {
        "particle: 'Dick van Dijk' vs family 'van Dijk', given 'Dick'": ({"name": "Dick van Dijk"}, {"name": "Dick van Dijk", "family": "van Dijk", "given": "Dick"}, True),
        "particle in one only: 'Maria Cruz' vs 'Maria de la Cruz'": ({"name": "Maria Cruz"}, {"name": "Maria de la Cruz"}, True),
        "particle with a middle name in one only: 'Anna de Vries' vs 'Anna Maria de Vries'": ({"name": "Anna de Vries"}, {"name": "Anna Maria de Vries"}, True),
        "family field without particle read: family 'Garcia Lopez' vs name 'Ana Garcia Lopez'": ({"name": "Ana Garcia Lopez", "family": "Garcia Lopez", "given": "Ana"}, {"name": "Ana Garcia Lopez"}, True),
        "hyphen vs space: 'Ana Garcia-Lopez' vs 'Ana Garcia Lopez'": ({"name": "Ana Garcia-Lopez"}, {"name": "Ana Garcia Lopez"}, True),
        "hyphenated given vs initials: 'Jean-Pierre Roy' vs 'J.-P. Roy'": ({"name": "Jean-Pierre Roy"}, {"name": "J.-P. Roy"}, True),
        "initials without periods: 'J A Smith' vs 'John Smith'": ({"name": "J A Smith"}, {"name": "John Smith"}, True),
        "initials without periods, incompatible: 'J A Smith' vs 'Paul Smith'": ({"name": "J A Smith"}, {"name": "Paul Smith"}, False),
        "all-capitals two-letter word is a given name, not initials (round 4, NOTE L5VR6B2-6): 'JA Smith' vs 'John Smith'": ({"name": "JA Smith"}, {"name": "John Smith"}, False),
        "leading initial in one only (L5VR6B2-1): 'Albert Smith' vs 'J. Albert Smith'": ({"name": "Albert Smith"}, {"name": "J. Albert Smith"}, True),
        "middle initial in one only, not last (L5VR6B2-1): 'John A. B. Smith' vs 'John B. Smith'": ({"name": "John A. B. Smith"}, {"name": "John B. Smith"}, True),
        "middle name in one only, before a shared one (L5VR6B2-1): 'Anna Maria Rosa Bauer' vs 'Anna Rosa Bauer'": ({"name": "Anna Maria Rosa Bauer"}, {"name": "Anna Rosa Bauer"}, True),
        "a name in the shorter list matching none of the longer (L5VR6B2-1): 'John C. Smith' vs 'John A. B. Smith'": ({"name": "John C. Smith"}, {"name": "John A. B. Smith"}, False),
        "the order of given names counts (round 5, L5VR6B3-1): 'Maria Anna Bauer' vs 'Anna Maria Bauer'": ({"name": "Maria Anna Bauer"}, {"name": "Anna Maria Bauer"}, False),
        "a middle initial in one only, beside a whole name (round 5, L5VR6B3-1): 'John J. Smith' vs 'John Smith'": ({"name": "John J. Smith"}, {"name": "John Smith"}, True),
        "comma form: 'Smith, John' vs 'John Smith'": ({"name": "Smith, John"}, {"name": "John Smith"}, True),
        "comma form, different given: 'Smith, John' vs 'Paul Smith'": ({"name": "Smith, John"}, {"name": "Paul Smith"}, False),
        "middle initial in one only: 'John A. Smith' vs 'John Smith'": ({"name": "John A. Smith"}, {"name": "John Smith"}, True),
        "middle initials in both, different: 'John A. Smith' vs 'John B. Smith'": ({"name": "John A. Smith"}, {"name": "John B. Smith"}, False),
        "ORCID as a www resolver URL vs bare, different spellings": ({"name": "Ann Roe", "orcid": "https://www.orcid.org/" + x}, {"name": "Ann Roe-Doe", "orcid": x}, True),
        "placeholder ORCID 'none found' on both, different given names": ({"name": "Wei Liu", "orcid": "none found"}, {"name": "Yang Liu", "orcid": "none found"}, False),
        "malformed ORCID (bad check character) on both, different given names": ({"name": "Wei Liu", "orcid": "0000-0002-1825-0098"}, {"name": "Yang Liu", "orcid": "0000-0002-1825-0098"}, False),
        "all-zero ORCID on one, a valid one on the other, same full name": ({"name": "Wei Liu", "orcid": "0000-0000-0000-0000"}, {"name": "Wei Liu", "orcid": x}, True),
    }
    got = {k: _rev6b_pair_linked(B, a, b) for k, (a, b, _w) in forms.items()}
    want = {k: w for k, (_a, _b, w) in forms.items()}
    R.add("REV6B-REVIEW", "L5VR6B-2: particles, a family field matched to a name's tail, hyphens, initials with and without periods, the 'Family, Given' form, middle names (P3-6), ORCID resolver URLs, and placeholder or malformed ORCIDs refused as ORCIDs", got == want, differ=sorted(k for k in want if got[k] != want[k]), cases=len(want))
    # L5VR6B-4: a pool's source pairs joined only through an ambiguous identity are listed, by source id.
    srcs = [_rev6b_source("a1", [{"name": "W. Liu", "orcid": None}], ["Liu"]), _rev6b_source("a2", [{"name": "Wei Liu", "orcid": None}], ["Liu"]), _rev6b_source("a3", [{"name": "Bo Chen", "orcid": x}], ["Chen"]), _rev6b_source("a4", [{"name": "Bo Chen", "orcid": None}], ["Chen"]), lone]
    try:
        cat = {"sources": srcs}
        det = {"pes_by_h_kind": {"1|cross-sectional": {"counted_effects": {s["source_id"]: {"effect": s["effects"][0]["id"], "class": 2} for s in srcs}}}}
        cell = B.pes_b(det, cat, 0.5, {"p15_mean_cs_r2": "not_demeaned_form", "p9_even_median": "mean_of_two_middle"})["1|cross-sectional"]
        amb = cell.get("identity_ambiguous")
        ok = cell["groups"] == 3 and amb == {"count": 1, "source_pairs": [["a1", "a2"]]}
    except Exception as exc:
        ok, amb = False, f"error: {type(exc).__name__}"
    R.add("REV6B-REVIEW", "L5VR6B-4: pes_b lists the pair joined only by an initial (a1, a2) and not the pair joined by a full name (a3, a4): count 1; 3 groups of 5 sources", bool(ok), identity_ambiguous=amb)
    # L5VR6B-6: the refusal is keyed on the metric; an R2 maps to itself.
    checks = {}
    try:
        B.effect_r2_b({"id": "e6", "metric": "rank_ic", "median_of_specs": True, "n_specs": 6, "mapping": {"mapped": True, "r2": 0.001, "r2_check": 0.001}})
        checks["even rank-IC median, no rho, no specifications: refused"] = False
    except RuntimeError:
        checks["even rank-IC median, no rho, no specifications: refused"] = True
    except Exception as exc:
        checks["even rank-IC median, no rho, no specifications: refused"] = f"error: {type(exc).__name__}"
    try:
        r2, route = B.effect_r2_b({"id": "r2e", "metric": "oos_r2_vs_hist_mean", "median_of_specs": True, "n_specs": 4, "mapping": {"mapped": True, "r2": 0.002, "r2_check": 0.002}})
        checks["even R2 median, no specifications: not refused (maps to itself)"] = route == "r2_check" and _rel_ok(r2, 0.002, 1e-12)
        specs = [0.004, -0.001, 0.003, 0.0]
        r2, route = B.effect_r2_b({"id": "r2s", "metric": "oos_r2_vs_hist_mean", "median_of_specs": True, "n_specs": 4, "mapping": {"mapped": True, "r2": 0.0015, "r2_check": 0.0015, "r5": {"specifications": specs}}})
        checks["R2 specifications map to themselves"] = route == "r5_map_then_median" and _rel_ok(r2, 0.0015, 1e-12)
    except Exception as exc:
        checks["R2 metric"] = f"error: {type(exc).__name__}"
    R.add("REV6B-REVIEW", "L5VR6B-6: an even median of a statistic PR-2.3 does not map to itself is refused without its specifications, rho or not; an R2 median is not refused and its specifications map to themselves", all(v is True for v in checks.values()), checks=checks)
    unit_rev6b_review2(R, B)


def unit_rev6b_review2(R: Results, B: Any) -> None:
    """Lane L5VC6B's round-4 tests for lane L5VR6B2's L5VR6B2-3 (tmp/reeval/l5/values_code_rev6b_review2/findings.txt):
    the reviewer's checks KB1 to KB8, one test each, so that each of its surviving path-B mutants (B01, B03 to B08) fails
    one. Made-up names, ORCIDs and statistics only."""
    ox, o1 = "0000-0002-1694-233X", "0000-0002-1825-0097"  # ORCID's published example iD with check character X; another valid iD
    cases: dict[str, Any] = {}
    cases["KB1: an iD with check character X links across two spellings (upper / lower case x) of two different names"] = lambda: _rev6b_pair_linked(B, {"name": "Ann Roe", "orcid": ox}, {"name": "Ann Roe-Doe", "orcid": ox.lower()}) is True
    cases["KB2: an iD with check character X and another valid iD on the same full name: two people (P3-6: both carry ORCIDs and they differ)"] = lambda: _rev6b_pair_linked(B, {"name": "Ann Roe", "orcid": ox}, {"name": "Ann Roe", "orcid": o1}) is False
    cases["KB3: an http:// resolver URL is the same iD as the bare one"] = lambda: _rev6b_pair_linked(B, {"name": "Ann Roe", "orcid": "http://orcid.org/" + o1}, {"name": "Ann Roe-Doe", "orcid": o1}) is True

    def kb4() -> bool:
        r2, route = B.effect_r2_b({"id": "cs", "metric": "mean_cs_r2", "median_of_specs": True, "n_specs": 4, "mapping": {"mapped": True, "r2": 0.002, "r2_check": 0.002, "r5": {"specifications": [0.004, -0.001, 0.003, 0.0]}}})
        return route == "r5_map_then_median" and _rel_ok(r2, 0.0015, 1e-12)

    cases["KB4: an even mean_cs_r2 median with specifications maps each to itself, then the median (route r5_map_then_median)"] = kb4

    def kb5() -> bool:
        one = B.identities_b({"authors": [{"name": "J. Smith"}]})[0]
        return B.author_match_b(one, dict(one)) == "ambiguous"

    cases["KB5: 'J. Smith' against 'J. Smith' is P3-6's ambiguous case (only initials), not a full-name match"] = kb5

    def kb6() -> bool:
        ids = [B.identities_b({"authors": [{"name": "W. Liu"}, {"name": "Bo Chen"}]}), B.identities_b({"authors": [{"name": "Wei Liu"}, {"name": "Bo Chen"}]})]
        return B.groups_detail_b(ids) == (1, [])

    cases["KB6: a pair joined by a full name and also by an initial is not listed as ambiguous (listed only when joined only through an ambiguous case)"] = kb6
    cases["KB7: an iD followed by '/x' is refused as an ORCID, so different given names are two people"] = lambda: _rev6b_pair_linked(B, {"name": "Wei Liu", "orcid": o1 + "/x"}, {"name": "Yang Liu", "orcid": o1 + "/x"}) is False
    cases["KB8: family 'van Dijk' with no given field reads the given name from its name ('Dick van Dijk'): not 'Anna van Dijk'"] = lambda: _rev6b_pair_linked(B, {"name": "Dick van Dijk", "family": "van Dijk"}, {"name": "Anna van Dijk"}) is False
    # Round 4: with the subsequence rule (L5VR6B2-1) the particle reading still decides one shape, pinned here (it kills
    # the lane's own mutant X02): two family names differing by a particle inside them ('van Dijk', 'van de Dijk'),
    # neither the trailing words of the other's name, are two family names (path B's reading; a doubt, see LOG.md).
    cases["X02 (lane's own): 'Anna van Dijk' and 'Anna van de Dijk' are two family names, not linked; 'Anna Dijk' and 'Anna van Dijk' link (a particle in one only, before the family name)"] = lambda: _rev6b_pair_linked(B, {"name": "Anna van Dijk"}, {"name": "Anna van de Dijk"}) is False and _rev6b_pair_linked(B, {"name": "Anna Dijk"}, {"name": "Anna van Dijk"}) is True

    def r5_name_over_ambiguous() -> bool:
        a = B.identities_b({"authors": [{"name": "John J. Smith"}]})
        b = B.identities_b({"authors": [{"name": "John Smith"}]})
        return B.author_match_b(a[0], b[0]) == "name" and B.groups_detail_b([a, b]) == (1, [])

    cases["L5VR6B3-1 (round 5): 'John J. Smith' / 'John Smith' is a whole-name match (an alignment by whole names ranks above one by an initial), not listed as ambiguous"] = r5_name_over_ambiguous
    for label, fn in cases.items():
        try:
            ok = bool(fn())
        except Exception as exc:
            ok = False
            label = f"{label} (error: {type(exc).__name__})"
        R.add("REV6B-REVIEW2", f"L5VR6B2-3 {label}", ok)


def _q15_nf_path(nu: float, ll: float, f: float, f_other: float) -> dict[str, Any]:
    """A made-up V10 fit record of one path (NF_h at h 1)."""
    return {"nu": nu, "loglik": ll, "omega_over_var": 0.03, "alpha": 0.07, "beta": 0.9, "F": {"1": f}, "F_at_other": {"1": f_other}, "interval": {"1": [0.2, 0.6]}, "nu_below_table_count": 0}


def _q15_judge(D: Any, nf_units: dict[str, Any], g_a: dict[str, Any], g_b: dict[str, Any], baseline_disagrees: bool) -> dict[str, Any]:
    """The driver's own V10 and V11 judging (_compare_nf, _compare_q) on made-up fit outputs of one two-ticker dataset
    at h 1 (tickers T0, T1; fold 0 holds every q row). Returns q's record and m_U3."""
    with open(HERE.parent / "TOLERANCES.json", encoding="utf-8") as fh:
        tol = json.load(fh)["values"]
    runner = D.Runner.__new__(D.Runner)
    runner.tol, runner.duplicates, runner.values, runner.outputs = tol, [], {}, {}
    runner.options = {"param_delta_3": "0.02", "g2_har_variant": "full"}
    runner.A, runner.B, runner.out_dir = D._load("a"), D._load("b"), HERE.parent / "tests" / "scratch" / "q15_unused"
    runner.partial = lambda stage, obj: None  # no file is written by these tests
    agree_sf = {"a_reported_at_a": 4000.0, "b_function_at_a": 4000.0, "b_reported_at_b": 4000.0, "a_function_at_b": 4000.0, "higher": "a"}
    apart_sf = {"a_reported_at_a": 3999.0, "b_function_at_a": 3999.0, "b_reported_at_b": 4000.0, "a_function_at_b": 4000.0, "higher": "b"}
    pa = [[0.03, 0.07, 0.9, 5.0], [0.03, 0.07, 0.9, 5.0]]
    pb = [[0.03, 0.05, 0.9, 6.0] if baseline_disagrees else [0.03, 0.07, 0.9, 5.0], [0.03, 0.07, 0.9, 5.0]]
    base = {"n_rows": 10, "dropped_rv0": 0, "L_garch": 0.70, "L_garch_at_higher": 0.70}

    def per_fit(gp: dict[str, Any]) -> dict[str, Any]:
        # round 6 (L5R7C-6): per-fit loss sums matching L_garch 0.70 at every fit, unless the caller gives its own
        sums = [[0.70 * c for c in row] for row in gp.get("nf_kept_rows") or []]
        return {"L_garch_sum_by_fit": sums, "L_garch_at_higher_sum_by_fit": sums}

    path_a = {**base, **per_fit(g_a), **g_a, "garch_params": [pa] + [[None, None]] * 4, "garch_loglik": [[3999.0 if baseline_disagrees else 4000.0, 4000.0]] + [[None, None]] * 4}
    path_b = {**base, **per_fit(g_b), **g_b, "garch_params": [pb] + [[None, None]] * 4, "garch_loglik": [[4000.0, 4000.0]] + [[None, None]] * 4}
    rows = {"n_rows": 10, "dropped_rv0": 0, "rows_sha256": "x"}
    gq = {"rows": rows, "tickers": ["T0", "T1"], "nf_pool": "row_own_ticker", "path_a": path_a, "path_b": path_b, "same_function": [[apart_sf if baseline_disagrees else agree_sf, agree_sf]] + [[None, None]] * 4}
    har_path = {"L_trainmean": 1.0, "L_har_full": 0.8, "L_har_lagged": 0.85, "n_rows": 10, "dropped_rv0": 0, "har_coef": None}
    nf_h = {"syn": {sym: {"unit": "dataset_ticker_eval_rows", "n_used": 100, "dropped_zero": 0, "folds": None, **u} for sym, u in nf_units.items()}}
    runner._compare_nf({"nf_h": nf_h})
    runner._compare_q({"nf_h": nf_h, "q": {"syn": {"1": gq}}}, {"q": {"syn": {"1": {"rows": rows, "path_a": har_path, "path_b": har_path}}}})
    return {"q": runner.values["q"]["syn"]["1"], "m_u3": runner.values["m_u3"]["syn"]["1"]}


def unit_rev6b_q15(R: Results, D: Any = None) -> None:
    """Lane L5VC6B for lane L5Q15C's L5Q15C-1 (tmp/reeval/l5/q15_check/findings.txt): q reads NF_h ticker by ticker as
    V10 decided it (v1.5 PR-2.1, VALUES_SPEC V10 and G2, draft L5-1.11), whatever q's GARCH baseline fits needed, and a q
    that reads an NF_h V10 withheld is withheld. Made-up fit outputs only; the driver's own judging code."""
    if D is None:
        D = _load("l5v_driver_q15", "l5v_driver.py")
    agree_sf = {"a_reported_at_a": 4000.0, "b_function_at_a": 4000.0, "b_reported_at_b": 4000.0, "a_function_at_b": 4000.0, "higher": "b"}
    apart_sf = {"a_reported_at_a": 3999.0, "b_function_at_a": 3999.0, "b_reported_at_b": 4000.0, "a_function_at_b": 4000.0, "higher": "b"}
    expected = (0.70 - 0.30) / (1.0 - 0.30)
    # (1) q's baseline fits disagree (resolved at the higher maximum); V10's NF fits: T0 agree (own F), T1 resolved at
    # the higher maximum. Path A's F of T0 at the other estimate is made different, so reading it moves q.
    units = {
        "T0": {"path_a": _q15_nf_path(5.0, 4000.0, 0.30, 0.32), "path_b": _q15_nf_path(5.0, 4000.0, 0.30, 0.30), "same_function": agree_sf},
        "T1": {"path_a": _q15_nf_path(4.0, 3999.0, 0.40, 0.30), "path_b": _q15_nf_path(5.0, 4000.0, 0.30, 0.40), "same_function": apart_sf},
    }
    kept = {"nf_kept_rows": [[6, 4]] + [[0, 0]] * 4}
    g_a = {**kept, "nf_by_fold": [[0.30, 0.40]] * 5, "nf_at_higher_by_fold": [[0.32, 0.30]] * 5, "NF_mean": (6 * 0.30 + 4 * 0.40) / 10, "NF_mean_at_higher": (6 * 0.32 + 4 * 0.30) / 10}
    g_b = {**kept, "nf_by_fold": [[0.30, 0.30]] * 5, "nf_at_higher_by_fold": [[0.30, 0.30]] * 5, "NF_mean": 0.30, "NF_mean_at_higher": 0.30}
    try:
        got = _q15_judge(D, units, g_a, g_b, True)
        ok = got["q"]["q"] is not None and _rel_ok(got["q"]["q"], expected, 1e-12) and got["m_u3"] is not None and got["q"].get("nf_read") == {"own": 1, "at_higher": 1} and _rel_ok((got["q"].get("nf_own") or {}).get("path_a", float("nan")), 0.30, 1e-12)
        detail = {"resolution": got["q"].get("resolution"), "nf_read": got["q"].get("nf_read"), "q_written": got["q"]["q"] is not None}
    except Exception as exc:
        ok, detail = False, {"error": type(exc).__name__}
    R.add("REV6B-Q15", "L5Q15C-1: q's baseline fits resolved at the higher maximum, one ticker's V10 NF fits agreeing: q reads that ticker's own F and the other's F at the higher maximum (V10's decisions), not every ticker at the higher maximum", bool(ok), **detail)
    # (2) every baseline fit agrees; V10 withholds T1's NF_h (its two F values disagree): q and m_U3 are withheld.
    units = {
        "T0": {"path_a": _q15_nf_path(5.0, 4000.0, 0.30, 0.30), "path_b": _q15_nf_path(5.0, 4000.0, 0.30, 0.30), "same_function": agree_sf},
        "T1": {"path_a": _q15_nf_path(5.0, 4000.0, 0.30, 0.30), "path_b": _q15_nf_path(5.0, 4000.0, 0.50, 0.50), "same_function": agree_sf},
    }
    g_same = {**kept, "nf_by_fold": [[0.30, 0.30]] * 5, "nf_at_higher_by_fold": [[0.30, 0.30]] * 5, "NF_mean": 0.30, "NF_mean_at_higher": 0.30}
    try:
        got = _q15_judge(D, units, g_same, g_same, False)
        ok = got["q"]["q"] is None and got["m_u3"] is None and got["q"].get("nf_withheld") == ["T1|all"]
        detail = {"resolution": got["q"].get("resolution"), "q_written": got["q"]["q"] is not None}
    except Exception as exc:
        ok, detail = False, {"error": type(exc).__name__}
    R.add("REV6B-Q15", "L5Q15C-1: V10 withholds one ticker's NF_h: q and m_U3 that read it are withheld (null)", bool(ok), **detail)
    # (3) control: every fit agrees, both tickers own: q from each path's NF_mean as the fit wrote it.
    units["T1"] = units["T0"]
    try:
        got = _q15_judge(D, units, g_same, g_same, False)
        ok = got["q"]["q"] is not None and _rel_ok(got["q"]["q"], expected, 1e-12) and got["q"]["resolution"] == "paths_agree"
        detail = {"resolution": got["q"].get("resolution")}
    except Exception as exc:
        ok, detail = False, {"error": type(exc).__name__}
    R.add("REV6B-Q15", "L5Q15C-1 control: every fit agrees: q from each path's own NF_mean, resolution paths_agree", bool(ok), **detail)
    unit_rev6b_q15_review2(R, D)
    unit_rev6b_q15_ruling_a(R, D)
    unit_rev6b_l_garch(R, D)


def unit_rev6b_l_garch(R: Results, D: Any) -> None:
    """Lane L5VC6B round 6, for lane L5R7C's L5R7C-6 (tmp/reeval/l5/rev7_check/findings.txt): q's L_garch is resolved fit
    by fit (draft L5-1.11, VALUES_SPEC G2 under ruling L5V-Q7 A; L5-2.4 (b) and the Overtoad's ruling L5V-Q15 of
    2026-12-24T00:54:06Z (A) judge NF_h once, in V10): a baseline fit takes the higher-maximum estimate only if its own
    maxima disagree and its same-function check passes; every other fit keeps each path's own. Made-up fit outputs
    only (two tickers, fold 0: T0 6 rows, T1 4 rows); the driver's own judging code."""
    agree_sf = {"a_reported_at_a": 4000.0, "b_function_at_a": 4000.0, "b_reported_at_b": 4000.0, "a_function_at_b": 4000.0, "higher": "b"}
    apart_sf = {"a_reported_at_a": 3999.0, "b_function_at_a": 3999.0, "b_reported_at_b": 4000.0, "a_function_at_b": 4000.0, "higher": "b"}
    kept = [[6, 4]] + [[0, 0]] * 4
    nf_rec = {"nf_kept_rows": kept, "nf_by_fold": [[0.30, 0.30]] * 5, "nf_at_higher_by_fold": [[0.30, 0.30]] * 5, "NF_mean": 0.30, "NF_mean_at_higher": 0.30}

    def sums(t0: float, t1: float) -> list[list[float]]:
        return [[6 * t0, 4 * t1]] + [[0.0, 0.0]] * 4

    # Per-fit mean losses: at the higher estimate T0 0.70 and T1 0.90 (T1's set at "higher" is made different only so
    # that reading it moves q); own estimates: T0 0.75 (path A) / 0.70 (path B), T1 0.60 (both).
    hi = sums(0.70, 0.90)
    whole = {"L_garch_at_higher": (6 * 0.70 + 4 * 0.90) / 10}
    g_a = {**nf_rec, **whole, "L_garch": (6 * 0.75 + 4 * 0.60) / 10, "L_garch_sum_by_fit": sums(0.75, 0.60), "L_garch_at_higher_sum_by_fit": hi}
    g_b = {**nf_rec, **whole, "L_garch": (6 * 0.70 + 4 * 0.60) / 10, "L_garch_sum_by_fit": sums(0.70, 0.60), "L_garch_at_higher_sum_by_fit": hi}
    agree_units = {s: {"path_a": _q15_nf_path(5.0, 4000.0, 0.30, 0.30), "path_b": _q15_nf_path(5.0, 4000.0, 0.30, 0.30), "same_function": agree_sf} for s in ("T0", "T1")}
    # (1) T0's baseline fit disagrees (resolved: same function), T1's agrees: L_garch = (T0 at higher + T1 own) / rows
    per_fit = (6 * 0.70 + 4 * 0.60) / 10
    try:
        got = _q15_judge(D, agree_units, g_a, g_b, True)
        ok = got["q"]["q"] is not None and _rel_ok(got["q"]["q"], (per_fit - 0.30) / (1.0 - 0.30), 1e-12) and got["q"]["resolution"] == "higher_maximum" and got["q"].get("fits_at_higher") == 1
        detail = {"resolution": got["q"].get("resolution"), "fits_at_higher": got["q"].get("fits_at_higher"), "q_written": got["q"]["q"] is not None}
    except Exception as exc:
        ok, detail = False, {"error": type(exc).__name__}
    R.add("REV6B-LGARCH", "L5R7C-6: one disagreeing baseline fit (same function) beside an agreeing one: only that fit is read at the higher maximum; the agreeing fit keeps each path's own estimate (q from the per-fit sums)", bool(ok), **detail)
    # (2) every baseline fit agrees, but V10 resolved T1's NF_h fit by L5-1.11: L_garch at each path's own estimates
    # (no tie to the NF_h fits); q at NF_h's printed value; resolution paths_agree
    nf_units = {"T0": agree_units["T0"], "T1": {"path_a": _q15_nf_path(4.0, 3999.0, 0.30, 0.30), "path_b": _q15_nf_path(5.0, 4000.0, 0.30, 0.30), "same_function": apart_sf}}
    g_same = {**nf_rec, **whole, "L_garch": per_fit, "L_garch_sum_by_fit": sums(0.70, 0.60), "L_garch_at_higher_sum_by_fit": hi}
    try:
        got = _q15_judge(D, nf_units, g_same, g_same, False)
        ok = got["q"]["q"] is not None and _rel_ok(got["q"]["q"], (per_fit - 0.30) / (1.0 - 0.30), 1e-12) and got["q"]["resolution"] == "paths_agree" and got["q"].get("fits_at_higher") == 0 and got["q"].get("nf_read") == {"own": 1, "at_higher": 1}
        detail = {"resolution": got["q"].get("resolution"), "fits_at_higher": got["q"].get("fits_at_higher"), "q_written": got["q"]["q"] is not None}
    except Exception as exc:
        ok, detail = False, {"error": type(exc).__name__}
    R.add("REV6B-LGARCH", "L5R7C-6: an NF_h fit resolved by L5-1.11 while every baseline fit agrees: L_garch at each path's own estimates (no tie to NF_h), resolution paths_agree", bool(ok), **detail)
    # (3) as (1) with fit outputs that carry no per-fit sums: q withheld, resolution blocked_no_per_fit_losses
    strip = {"L_garch_sum_by_fit": None, "L_garch_at_higher_sum_by_fit": None}  # null, as a fit output without them reads
    try:
        got = _q15_judge(D, agree_units, {**g_a, **strip}, {**g_b, **strip}, True)
        ok = got["q"]["q"] is None and got["m_u3"] is None and got["q"].get("resolution") == "blocked_no_per_fit_losses"
        detail = {"resolution": got["q"].get("resolution")}
    except Exception as exc:
        ok, detail = False, {"error": type(exc).__name__}
    R.add("REV6B-LGARCH", "L5R7C-6: a mixed unit (one fit resolved, one not) whose fit outputs carry no per-fit losses: q withheld (never a whole-unit set in their place)", bool(ok), **detail)
    # (4) path B forms its mixed L_garch on its own: path B's T0 own estimate made far from path A's, so a path B that read
    # its own sum for the resolved fit (or path A's mean) disagrees with path A past V11_q and q is withheld
    g_b4 = {**g_b, "L_garch": (6 * 0.50 + 4 * 0.60) / 10, "L_garch_sum_by_fit": sums(0.50, 0.60)}
    try:
        got = _q15_judge(D, agree_units, g_a, g_b4, True)
        ok = got["q"]["q"] is not None and _rel_ok(got["q"]["q"], (per_fit - 0.30) / (1.0 - 0.30), 1e-12)
        detail = {"q_written": got["q"]["q"] is not None}
    except Exception as exc:
        ok, detail = False, {"error": type(exc).__name__}
    R.add("REV6B-LGARCH", "L5R7C-6: each path reads the higher-maximum sum for the resolved fit, whatever its own estimate's sum there", bool(ok), **detail)

    unit_rev6b_l_garch_review4(R, D)
    unit_rev6b_q16_ruling_a(R, D)


#: Lane L5VC6B round 8: a baseline fit's kind -> (path A's maximum, path B's maximum, alpha A, alpha B, same-function
#: check). agree: maxima and estimates within tolerance; apart: maxima apart, check passes; weak: equal maxima at
#: estimates apart beyond V11_garch_params, check passes; fail: maxima apart, check fails.
_LG_KINDS = {
    "agree": (4000.0, 4000.0, 0.07, 0.07, {"a_reported_at_a": 4000.0, "b_function_at_a": 4000.0, "b_reported_at_b": 4000.0, "a_function_at_b": 4000.0, "higher": "a"}),
    "apart": (3999.0, 4000.0, 0.07, 0.05, {"a_reported_at_a": 3999.0, "b_function_at_a": 3999.0, "b_reported_at_b": 4000.0, "a_function_at_b": 4000.0, "higher": "b"}),
    "weak": (4000.0, 4000.0, 0.07, 0.05, {"a_reported_at_a": 4000.0, "b_function_at_a": 4000.0, "b_reported_at_b": 4000.0, "a_function_at_b": 4000.0, "higher": "a"}),
    "fail": (3999.0, 4000.0, 0.07, 0.05, {"a_reported_at_a": 3999.0, "b_function_at_a": 3990.0, "b_reported_at_b": 4000.0, "a_function_at_b": 4000.0, "higher": "b"}),
}


def _lg_judge(D: Any, kinds: dict[tuple[int, int], str], kept: list[list[int]], loss: dict[str, dict[tuple[int, int], float]], whole: dict[str, float] | None = None, nf: tuple[float, float] = (0.30, 0.30), har_b: dict[str, Any] | None = None, nf_kept_b: list[list[int]] | None = None, har_a: dict[str, Any] | None = None) -> dict[str, Any]:
    """The driver's own V10 and V11 judging on a made-up two-ticker dataset at h 1 over five folds (lane L5VC6B round 8,
    lane L5VR6B4's L5VR6B4-2). kinds: (fold, ticker code) -> a key of _LG_KINDS for each fit with rows; kept: rows per
    (fold, ticker); loss: per-fit MEAN losses 'own_a', 'own_b', 'hi' (both paths' sums are mean x rows); whole: written
    whole-unit values that override the ones formed from the sums (L_garch_at_higher, L_garch_at_other_a/_b); nf: V10's
    agreeing NF_h of T0 and T1; har_a: path A's HAR record fields where they differ from the default (round 10: HAR
    coefficients, L_har_full); har_b: path B's HAR fields where they differ from path A's (round 9); nf_kept_b: path B's
    kept rows for its noise-floor pooling where they differ from `kept` (round 9, L5Q16C-1's kept-count fault). Returns
    q's record, m_U3, the blocking disagreements (value, key) and every duplicate's (key, tolerance, agree, blocking)."""
    with open(HERE.parent / "TOLERANCES.json", encoding="utf-8") as fh:
        tol = json.load(fh)["values"]
    runner = D.Runner.__new__(D.Runner)
    runner.tol, runner.duplicates, runner.values, runner.outputs = tol, [], {}, {}
    runner.options = {"param_delta_3": "0.02", "g2_har_variant": "full"}
    runner.A, runner.B, runner.out_dir = D._load("a"), D._load("b"), HERE.parent / "tests" / "scratch" / "q15_unused"
    runner.partial = lambda stage, obj: None  # no file is written by these tests
    n = sum(sum(r) for r in kept)
    whole = whole or {}

    def sums(which: str) -> list[list[float]]:
        return [[loss[which].get((k, j), 0.0) * kept[k][j] for j in range(2)] for k in range(5)]

    def path(own: str, ab: int) -> dict[str, Any]:
        rec: dict[str, Any] = {"n_rows": n, "dropped_rv0": 0, "nf_kept_rows": kept, "nf_by_fold": [list(nf)] * 5, "nf_at_higher_by_fold": [list(nf)] * 5, "NF_mean": 0.3, "NF_mean_at_higher": 0.3}
        rec["L_garch_sum_by_fit"], rec["L_garch_at_higher_sum_by_fit"] = sums(own), sums("hi")
        rec["L_garch"] = math.fsum(v for row in rec["L_garch_sum_by_fit"] for v in row) / n
        rec["L_garch_at_higher"] = whole.get("L_garch_at_higher", math.fsum(v for row in rec["L_garch_at_higher_sum_by_fit"] for v in row) / n)
        rec["L_garch_at_other"] = whole.get("L_garch_at_other_" + own[-1], rec["L_garch"])
        rec["garch_loglik"] = [[None if (k, j) not in kinds else _LG_KINDS[kinds[(k, j)]][ab] for j in range(2)] for k in range(5)]
        rec["garch_params"] = [[None if (k, j) not in kinds else [0.03, _LG_KINDS[kinds[(k, j)]][2 + ab], 0.9, 5.0] for j in range(2)] for k in range(5)]
        return rec

    rows = {"n_rows": n, "dropped_rv0": 0, "rows_sha256": "x"}
    gq = {"rows": rows, "tickers": ["T0", "T1"], "nf_pool": "row_own_ticker", "path_a": path("own_a", 0), "path_b": path("own_b", 1), "same_function": [[None if (k, j) not in kinds else _LG_KINDS[kinds[(k, j)]][4] for j in range(2)] for k in range(5)]}
    if nf_kept_b is not None:
        gq["path_b"]["nf_kept_rows"] = nf_kept_b
    har_path = {"L_trainmean": 1.0, "L_har_full": 0.8, "L_har_lagged": 0.85, "n_rows": n, "dropped_rv0": 0, "har_coef": None}
    har_path = {**har_path, **(har_a or {})}
    har_path_b = {**har_path, **(har_b or {})}
    agree_sf = _LG_KINDS["agree"][4]
    nf_h = {"syn": {sym: {"unit": "dataset_ticker_eval_rows", "n_used": 100, "dropped_zero": 0, "folds": None, "path_a": _q15_nf_path(5.0, 4000.0, f, f), "path_b": _q15_nf_path(5.0, 4000.0, f, f), "same_function": agree_sf} for sym, f in zip(("T0", "T1"), nf)}}
    runner._compare_nf({"nf_h": nf_h})
    runner._compare_q({"nf_h": nf_h, "q": {"syn": {"1": gq}}}, {"q": {"syn": {"1": {"rows": rows, "path_a": har_path, "path_b": har_path_b}}}})
    blocking = [(d["value"], d["key"]) for d in runner.duplicates if not d["agree"] and d.get("blocking", True)]
    dups = [(d["key"], d["tolerance"], bool(d["agree"]), bool(d.get("blocking", True))) for d in runner.duplicates if d["value"] == "V11"]
    return {"q": runner.values["q"]["syn"]["1"], "m_u3": runner.values["m_u3"]["syn"]["1"], "blocking": blocking, "dups": dups}


def unit_rev6b_l_garch_review4(R: Results, D: Any) -> None:
    """Lane L5VC6B round 8, for lane L5VR6B4's L5VR6B4-1 and -2 (tmp/reeval/l5/values_code_rev6b_review4/findings.txt):
    the four per-fit cases (an asymmetric resolved key with unequal rows, a weakly identified fit, every fit with rows
    resolved, a fit failing the same-function check), and the two paths' own pooling and per-fit combination
    (l5v_path_a.py q_printed_nf_a / q_l_garch_a; l5v_path_b.py q_printed_nf_b / q_l_garch_b) judged as duplicates: a
    unit whose q is written must show no blocking disagreement, so a fault in one path's combination fails as a
    disagreement and not only against a known answer. Made-up fit outputs only; the driver's own judging code."""

    def q_of(l_garch: float, nf: float = 0.30) -> float:
        return (min(l_garch, 0.8) - nf) / (1.0 - nf)

    no_dis: dict[str, list[Any]] = {}
    cases: list[tuple[str, Any]] = []
    # (5) the resolved fit at (fold 1, ticker 0), (fold 0, ticker 1) agreeing, unequal rows (6 and 4); a transposed key
    # would read (fold 0, ticker 1) at the higher maximum instead
    loss5 = {"own_a": {(1, 0): 0.75, (0, 1): 0.60}, "own_b": {(1, 0): 0.70, (0, 1): 0.60}, "hi": {(1, 0): 0.70, (0, 1): 0.90}}
    kept5 = [[0, 4], [6, 0], [0, 0], [0, 0], [0, 0]]

    def c5() -> tuple[bool, dict[str, Any]]:
        got = _lg_judge(D, {(1, 0): "apart", (0, 1): "agree"}, kept5, loss5)
        no_dis["5"] = got["blocking"]
        qr = got["q"]
        ok = qr["q"] is not None and _rel_ok(qr["q"], q_of((6 * 0.70 + 4 * 0.60) / 10), 1e-12) and qr["resolution"] == "higher_maximum" and qr.get("fits_at_higher") == 1 and qr.get("fits_at_higher_keys") == ["fold1|ticker0"]
        return ok, {"resolution": qr.get("resolution"), "fits_at_higher_keys": qr.get("fits_at_higher_keys"), "q_written": qr["q"] is not None}

    cases.append(("(5) L5VR6B4-2: the resolved fit at (fold 1, ticker 0) beside an agreeing (fold 0, ticker 1), rows 6 and 4: only (fold 1, ticker 0) at the higher maximum; fits_at_higher_keys names it", c5))
    # (6) a weakly identified fit (equal maxima, estimates apart beyond V11_garch_params) is read at the higher maximum
    loss6 = {"own_a": {(0, 0): 0.75, (0, 1): 0.60}, "own_b": {(0, 0): 0.70, (0, 1): 0.60}, "hi": {(0, 0): 0.70, (0, 1): 0.90}}

    def c6() -> tuple[bool, dict[str, Any]]:
        got = _lg_judge(D, {(0, 0): "weak", (0, 1): "agree"}, [[6, 4]] + [[0, 0]] * 4, loss6)
        no_dis["6"] = got["blocking"]
        qr = got["q"]
        ok = qr["q"] is not None and _rel_ok(qr["q"], q_of((6 * 0.70 + 4 * 0.60) / 10), 1e-12) and str(qr["resolution"]).startswith("weakly_identified") and qr.get("fits_weakly_identified") == 1 and qr.get("fits_at_higher") == 1 and qr.get("fits_at_higher_keys") == ["fold0|ticker0"]
        return ok, {"resolution": qr.get("resolution"), "fits_weakly_identified": qr.get("fits_weakly_identified"), "fits_at_higher": qr.get("fits_at_higher")}

    cases.append(("(6) L5VR6B4-2: a weakly identified baseline fit (equal maxima, estimates apart) read at the higher maximum: resolution weakly_identified, fits_weakly_identified 1, fits_at_higher 1", c6))
    # (7) every fit with rows resolved: L_garch_at_higher as written (0.68), different from each path's own L_garch
    # and from L_garch_at_other
    loss7 = {"own_a": {(0, 0): 0.74, (0, 1): 0.69}, "own_b": {(0, 0): 0.72, (0, 1): 0.70}, "hi": {(0, 0): 0.70, (0, 1): 0.65}}

    def c7() -> tuple[bool, dict[str, Any]]:
        got = _lg_judge(D, {(0, 0): "apart", (0, 1): "apart"}, [[6, 4]] + [[0, 0]] * 4, loss7, whole={"L_garch_at_higher": 0.68, "L_garch_at_other_a": 0.76, "L_garch_at_other_b": 0.77})
        no_dis["7"] = got["blocking"]
        qr = got["q"]
        ok = qr["q"] is not None and _rel_ok(qr["q"], q_of(0.68), 1e-12) and qr["resolution"] == "higher_maximum" and qr.get("fits_at_higher") == 2
        return ok, {"resolution": qr.get("resolution"), "fits_at_higher": qr.get("fits_at_higher"), "q_written": qr["q"] is not None}

    cases.append(("(7) L5VR6B4-2: every fit with rows resolved: q at L_garch_at_higher as written, not at either path's own L_garch or L_garch_at_other", c7))

    # (8) one fit failing the same-function check: q null, resolution blocked_same_function_failed, no fit counted
    def c8() -> tuple[bool, dict[str, Any]]:
        got = _lg_judge(D, {(0, 0): "fail", (0, 1): "agree"}, [[6, 4]] + [[0, 0]] * 4, loss6)
        qr = got["q"]
        ok = qr["q"] is None and got["m_u3"] is None and qr["resolution"] == "blocked_same_function_failed" and qr.get("fits_at_higher") == 0 and qr.get("fits_at_higher_keys") == []
        return ok, {"resolution": qr.get("resolution"), "fits_at_higher": qr.get("fits_at_higher")}

    cases.append(("(8) L5VR6B4-2: a disagreeing fit whose same-function check fails: q and m_U3 null, resolution blocked_same_function_failed, fits_at_higher 0", c8))

    # (9) the printed pooling with unequal rows and distinct printed values (T0 0.30, T1 0.20; every fit agreeing)
    def c9() -> tuple[bool, dict[str, Any]]:
        loss9 = {"own_a": {(0, 0): 0.70, (0, 1): 0.60}, "own_b": {(0, 0): 0.70, (0, 1): 0.60}, "hi": {(0, 0): 0.70, (0, 1): 0.60}}
        got = _lg_judge(D, {(0, 0): "agree", (0, 1): "agree"}, [[6, 4]] + [[0, 0]] * 4, loss9, nf=(0.30, 0.20))
        no_dis["9"] = got["blocking"]
        qr = got["q"]
        ok = qr["q"] is not None and _rel_ok(qr["q"], q_of((6 * 0.70 + 4 * 0.60) / 10, (6 * 0.30 + 4 * 0.20) / 10), 1e-12) and qr["resolution"] == "paths_agree"
        return ok, {"resolution": qr.get("resolution"), "q_written": qr["q"] is not None}

    cases.append(("(9) L5VR6B4-1: q at the row-weighted mean of V10's printed NF_h (0.30 on 6 rows, 0.20 on 4), every baseline fit agreeing", c9))
    for label, fn in cases:
        try:
            ok, detail = fn()
        except Exception as exc:
            ok, detail = False, {"error": type(exc).__name__}
        R.add("REV6B-LGARCH-R4", label, bool(ok), **detail)
    blocking = sorted({key for v in no_dis.values() for _val, key in v})
    R.add("REV6B-LGARCH-R4", "L5VR6B4-1: in cases (5), (6), (7) and (9), whose q is written, path A's and path B's own pooling and per-fit combination agree as duplicates: no blocking disagreement", sorted(no_dis) == ["5", "6", "7", "9"] and not blocking, blocking_keys=blocking, cases_run=sorted(no_dis))


def unit_rev6b_q16_ruling_a(R: Results, D: Any) -> None:
    """Lane L5VC6B round 9, for the Overtoad's ruling L5V-Q16 of 2026-12-24T10:25:30Z (A), "Check q by its parts"
    (tmp/reeval/s14/ANSWERS_L5V_dialog9.txt; tmp/reeval/l5/q16_check/candidate_fixes_checked_A_*.json; lane L5Q16C's
    L5Q16C-1 and -6): q's duplicate passes when the stronger baseline is the same, L_garch agrees within V11_l_garch in
    every unit, L_har within V11_har where HAR is the stronger, L_trainmean within V11_trainmean_qlike, the noise floor
    each path's q reads within V11_q_nf_read and the two formulas on the same inputs within V11_q_formula; q's and
    m_U3's own gaps are recorded, not blocking. Each case fails on round 8's judging (q judged by V11_q). Made-up fit
    outputs only; the driver's own judging code."""
    every = {(0, 0): "agree", (0, 1): "agree"}
    kept = [[600, 600]] + [[0, 0]] * 4

    def flat(a: float, b: float) -> dict[str, dict[tuple[int, int], float]]:
        return {"own_a": {(0, 0): a, (0, 1): a}, "own_b": {(0, 0): b, (0, 1): b}, "hi": {(0, 0): a, (0, 1): a}}

    def keys(got: dict[str, Any]) -> dict[str, tuple[str, bool, bool]]:
        return {k.split("|", 2)[2]: (tol, agree, blocking) for k, tol, agree, blocking in got["dups"] if k.startswith("syn|h1|")}

    cases: list[tuple[str, Any]] = []

    # (1) the near-zero q (lane L5QZ): L_garch 0.3001 against 0.3001003 (relative 1e-6, inside V11_l_garch) with
    # NF_h 0.30: q about 1.4e-4 in both paths, apart by about 3e-3 relative (past V11_q's 1e-3). Round 8: q null and
    # a blocking V11 q. Ruling A: q and m_U3 written, no blocking disagreement, q's gap recorded (q_rel_diff, a
    # non-blocking V11_q duplicate), every part present and agreeing.
    def c1() -> tuple[bool, dict[str, Any]]:
        got = _lg_judge(D, every, kept, flat(0.3001, 0.3001003))
        qr, kk = got["q"], keys(got)
        parts = {"L_garch": "V11_l_garch", "strong": "V11_strong_choice", "q_nf_read": "V11_q_nf_read", "q_formula": "V11_q_formula", "m_u3_formula": "V11_q_formula", "L_trainmean": "V11_trainmean_qlike"}
        parts_ok = all(kk.get(k) == (t, True, True) for k, t in parts.items())
        recorded = kk.get("q") == ("V11_q", False, False) and kk.get("m_u3") == ("V11_m_u3", False, False)
        gap = qr.get("q_rel_diff")
        ok = qr["q"] is not None and got["m_u3"] is not None and not got["blocking"] and parts_ok and recorded and gap is not None and gap > 1e-3 and "L_har" not in kk
        return ok, {"q_written": qr["q"] is not None, "blocking": len(got["blocking"]), "parts_ok": parts_ok, "q_recorded_not_blocking": recorded, "q_gap_past_V11_q": bool(gap is not None and gap > 1e-3)}

    cases.append(("(1) L5V-Q16 A: a near-zero q whose own gap passes V11_q's 1e-3 while every part agrees: q and m_U3 written, no blocking disagreement, q's gap recorded (q_rel_diff, V11_q non-blocking); GARCH stronger, so no L_har check", c1))

    # (2) HAR the stronger (L_garch 0.90 > L_har 0.80); path B's L_har_full 0.80 x (1 + 1e-5): past V11_har (1e-6), while
    # q's gap (about 1.6e-5) is inside V11_q. Round 8: q written. Ruling A: blocking L_har, q and m_U3 null.
    def c2() -> tuple[bool, dict[str, Any]]:
        got = _lg_judge(D, every, kept, flat(0.90, 0.90), har_b={"L_har_full": 0.8 * (1 + 1e-5)})
        qr = got["q"]
        ok = qr["q"] is None and got["m_u3"] is None and got["blocking"] == [("V11", "syn|h1|L_har")] and qr.get("strong") == "har"
        return ok, {"q_written": qr["q"] is not None, "blocking_keys": [k for _v, k in got["blocking"]]}

    cases.append(("(2) L5V-Q16 A: HAR the stronger, path B's L_har apart by 1e-5 relative (past V11_har, inside V11_q for q): blocking L_har, q and m_U3 null", c2))

    # (3) L5Q16C-1's kept-count fault: printed NF_h T0 0.30, T1 0.20; path A pools over (600, 600) rows, path B over
    # (601, 599), the same total: q's gap about 7e-5 relative passes V11_q, the noise floors read differ by about 3e-4
    # relative. Round 8: q written. Ruling A: blocking q_nf_read (the comparison, not a known answer), q null.
    def c3() -> tuple[bool, dict[str, Any]]:
        got = _lg_judge(D, every, kept, flat(0.70, 0.70), nf=(0.30, 0.20), nf_kept_b=[[601, 599]] + [[0, 0]] * 4)
        qr = got["q"]
        ok = qr["q"] is None and got["m_u3"] is None and got["blocking"] == [("V11", "syn|h1|q_nf_read")]
        return ok, {"q_written": qr["q"] is not None, "blocking_keys": [k for _v, k in got["blocking"]]}

    cases.append(("(3) L5V-Q16 A, L5Q16C-1: path B pools the printed NF_h over (601, 599) kept rows against path A's (600, 600), same total, q's gap inside V11_q: blocking q_nf_read, q and m_U3 null", c3))

    # (4) L5Q16C-6: L_garch compared in every unit, also where HAR is the stronger: L_garch 0.90 against 0.91 (past
    # V11_l_garch); q (HAR's) agrees exactly. Blocking L_garch, q null.
    def c4() -> tuple[bool, dict[str, Any]]:
        got = _lg_judge(D, every, kept, flat(0.90, 0.91))
        qr = got["q"]
        ok = qr["q"] is None and got["m_u3"] is None and got["blocking"] == [("V11", "syn|h1|L_garch")] and qr.get("strong") == "har" and qr.get("q_rel_diff") == 0.0
        return ok, {"q_written": qr["q"] is not None, "blocking_keys": [k for _v, k in got["blocking"]]}

    cases.append(("(4) L5V-Q16 A, L5Q16C-6: HAR the stronger and q equal in both paths, L_garch apart past V11_l_garch: blocking L_garch, q and m_U3 null", c4))

    # (6) the formula check: path B's q formula applied to path A's inputs; a path B whose q_combine_b is off by one part
    # in 1e9 (a made-up wrapper, this test only) fails V11_q_formula while q's gap (1e-9) is inside V11_q.
    def c5() -> tuple[bool, dict[str, Any]]:
        real_b = D._load("b")

        class SkewedB:
            def __getattr__(self, name: str) -> Any:
                return getattr(real_b, name)

            @staticmethod
            def q_combine_b(*args: Any) -> dict[str, Any]:
                out = dict(real_b.q_combine_b(*args))
                out["q"] *= 1 + 1e-9
                return out

        load = D._load
        D._load = lambda which: SkewedB() if which == "b" else load(which)
        try:
            got = _lg_judge(D, every, kept, flat(0.70, 0.70))
        finally:
            D._load = load
        qr = got["q"]
        ok = qr["q"] is None and got["m_u3"] is None and got["blocking"] == [("V11", "syn|h1|q_formula")]
        return ok, {"q_written": qr["q"] is not None, "blocking_keys": [k for _v, k in got["blocking"]]}

    # (5) the comparison alone (no known answer): printed NF_h T0 0.30, T1 0.20, both paths over (600, 600) kept rows,
    # every part equal: q written, no blocking disagreement, q_nf_read present and agreeing. A one-path pooling fault
    # (L5Q16C-1's kept-count fault) fails here as a disagreement.
    def c6() -> tuple[bool, dict[str, Any]]:
        got = _lg_judge(D, every, kept, flat(0.70, 0.70), nf=(0.30, 0.20))
        kk = keys(got)
        ok = got["q"]["q"] is not None and got["m_u3"] is not None and not got["blocking"] and kk.get("q_nf_read") == ("V11_q_nf_read", True, True) and kk.get("q_formula") == ("V11_q_formula", True, True)
        return ok, {"q_written": got["q"]["q"] is not None, "blocking_keys": [k for _v, k in got["blocking"]]}

    cases.append(("(5) L5V-Q16 A, L5Q16C-1: printed NF_h 0.30 and 0.20 pooled over the same (600, 600) kept rows by both paths: q written, no blocking disagreement, q_nf_read and q_formula present and agreeing (judged by comparison, no known answer)", c6))

    cases.append(("(6) L5V-Q16 A: path B's q formula off by 1e-9 relative (a made-up wrapper; q's gap inside V11_q): blocking q_formula on the same inputs, q and m_U3 null", c5))

    # (7) round 10, lane L5VR6B5's L5VR6B5-1 (CE1): GARCH the stronger, every ruled part equal, one HAR coefficient 1e-5
    # relative apart (past V11_har's 1e-6). Ruling A names q's parts exhaustively and HAR's coefficients are not among
    # them: q and m_U3 written; the coefficient disagreement blocks the run on its own key (V11's least-squares duplicate).
    def c7() -> tuple[bool, dict[str, Any]]:
        coef = [[0.1, 0.3, 0.4]]
        got = _lg_judge(D, every, kept, flat(0.70, 0.70), har_a={"har_coef": coef}, har_b={"har_coef": [[0.1 * (1 + 1e-5), 0.3, 0.4]]})
        bk = [k for _v, k in got["blocking"]]
        ok = got["q"]["q"] is not None and got["m_u3"] is not None and len(bk) == 1 and bk[0].startswith("syn|h1|har_coef|") and got["q"].get("strong") == "garch"
        return ok, {"q_written": got["q"]["q"] is not None, "blocking_keys": bk}

    cases.append(("(7) L5V-Q16 A, L5VR6B5-1: GARCH the stronger, every ruled part equal, one HAR coefficient past V11_har: q and m_U3 written; exactly one blocking key, the coefficients' own (har_coef)", c7))

    # (8) round 10, L5VR6B5-2 (CE6): path B's L_trainmean 1e-9 relative off (past V11_trainmean_qlike's 1e-12; q's gap
    # inside 1e-3): q and m_U3 null, exactly one blocking key, L_trainmean
    def c8() -> tuple[bool, dict[str, Any]]:
        got = _lg_judge(D, every, kept, flat(0.70, 0.70), har_b={"L_trainmean": 1.0 * (1 + 1e-9)})
        bk = [k for _v, k in got["blocking"]]
        ok = got["q"]["q"] is None and got["m_u3"] is None and bk == ["syn|h1|L_trainmean"]
        return ok, {"q_written": got["q"]["q"] is not None, "blocking_keys": bk}

    cases.append(("(8) L5V-Q16 A, L5VR6B5-2: path B's L_trainmean 1e-9 relative off, q's gap inside V11_q: q and m_U3 null, exactly one blocking key (L_trainmean)", c8))

    # (9) round 10, L5VR6B5-2 (CE7): a near-tie flip of the stronger baseline: path A's L_har equals L_garch (0.70; HAR by
    # its <=), path B's L_har 1e-9 above (GARCH); every loss within its tolerance: q and m_U3 null, exactly one blocking
    # key, strong
    def c9() -> tuple[bool, dict[str, Any]]:
        got = _lg_judge(D, every, kept, flat(0.70, 0.70), har_a={"L_har_full": 0.70}, har_b={"L_har_full": 0.70 * (1 + 1e-9)})
        bk = [k for _v, k in got["blocking"]]
        ok = got["q"]["q"] is None and got["m_u3"] is None and bk == ["syn|h1|strong"]
        return ok, {"q_written": got["q"]["q"] is not None, "blocking_keys": bk}

    cases.append(("(9) L5V-Q16 A, L5VR6B5-2: a near-tie flip of the stronger baseline (path A HAR, path B GARCH; every loss within its tolerance): q and m_U3 null, exactly one blocking key (strong)", c9))
    for label, fn in cases:
        try:
            ok, detail = fn()
        except Exception as exc:
            ok, detail = False, {"error": type(exc).__name__}
        R.add("REV6B-Q16-RULING-A", label, bool(ok), **detail)


def unit_rev6b_q15_ruling_a(R: Results, D: Any) -> None:
    """Lane L5VC6B for the Overtoad's ruling L5V-Q15 of 2026-12-24T00:54:06Z (A) (tmp/reeval/s14/ANSWERS_L5V_dialog8.txt;
    tmp/reeval/l5/q15_check/candidate_fixes_checked_v2_A_*.json): both paths' q read NF_h's printed value, ticker by
    ticker; each path's own NF_h is recorded beside q, not compared. Made-up fit outputs only."""
    agree_b = {"a_reported_at_a": 4000.0, "b_function_at_a": 4000.0, "b_reported_at_b": 4000.0, "a_function_at_b": 4000.0, "higher": "b"}
    # (1) Both NF fits agree within V10_F (relative 5e-4 < 1e-3), so V10 prints path A's F; q's form, with L_garch (0.70)
    # near NF_h (0.69), magnifies the accepted difference about 67-fold, past V11_q (1e-3), when each path reads its own.
    fa, fb = 0.69, 0.69 * (1 + 5e-4)
    units = {s: {"path_a": _q15_nf_path(5.0, 4000.0, fa, fa), "path_b": _q15_nf_path(5.0, 4000.0, fb, fb), "same_function": agree_b} for s in ("T0", "T1")}
    kept = {"nf_kept_rows": [[6, 4]] + [[0, 0]] * 4}
    g_a = {**kept, "nf_by_fold": [[fa, fa]] * 5, "nf_at_higher_by_fold": [[fa, fa]] * 5, "NF_mean": fa, "NF_mean_at_higher": fa}
    g_b = {**kept, "nf_by_fold": [[fb, fb]] * 5, "nf_at_higher_by_fold": [[fb, fb]] * 5, "NF_mean": fb, "NF_mean_at_higher": fb}
    try:
        got = _q15_judge(D, units, g_a, g_b, False)
        own = got["q"].get("nf_own") or {}
        ok = got["q"]["q"] is not None and _rel_ok(got["q"]["q"], (0.70 - fa) / (1.0 - fa), 1e-12) and got["m_u3"] is not None and _rel_ok(own.get("path_a", float("nan")), fa, 1e-12) and _rel_ok(own.get("path_b", float("nan")), fb, 1e-12)
        detail = {"q_written": got["q"]["q"] is not None, "resolution": got["q"].get("resolution"), "nf_own_recorded": sorted(own)}
    except Exception as exc:
        ok, detail = False, {"error": type(exc).__name__}
    R.add("REV6B-Q15-RULING-A", "L5V-Q15 A: both NF fits agree within V10_F but differ; q's form would magnify that past V11_q: both paths' q read NF_h's printed value, so q and m_U3 are written; each path's own NF_h recorded beside q (nf_own)", bool(ok), **detail)
    # (2) _q_nf_as_decided's printed_b: path B's row-weighted mean of V10's printed NF_h (T0 0.30 own, T1 0.20 resolved),
    # (6 x 0.30 + 4 x 0.20) / 10, while its own NF_h (path_b, from its own record) stays (6 x 0.31 + 4 x 0.21) / 10.
    kr = [[6, 4]] + [[0, 0]] * 4
    g = {"tickers": ["T0", "T1"], "nf_pool": "row_own_ticker",
         "path_a": {"nf_kept_rows": kr, "nf_by_fold": [[0.30, 0.40]] * 5, "nf_at_higher_by_fold": [[0.32, 0.20]] * 5, "NF_mean": 0.34, "NF_mean_at_higher": 0.272},
         "path_b": {"nf_kept_rows": kr, "nf_by_fold": [[0.31, 0.21]] * 5, "nf_at_higher_by_fold": [[0.33, 0.21]] * 5, "NF_mean": 0.27, "NF_mean_at_higher": 0.282}}
    try:
        r = _q15_direct(D, {"T0": {"all": _q15_part("paths_agree", 0.30)}, "T1": {"all": _q15_part("higher_maximum", 0.20)}}, g)
        ok = _rel_ok(r["printed_b"], (6 * 0.30 + 4 * 0.20) / 10, 1e-12) and _rel_ok(r["path_b"], (6 * 0.31 + 4 * 0.21) / 10, 1e-12) and _rel_ok(r["path_a"], (6 * 0.30 + 4 * 0.20) / 10, 1e-12)
    except Exception as exc:
        ok = False
        r = {"error": type(exc).__name__}
    R.add("REV6B-Q15-RULING-A", "L5V-Q15 A: path B's q input is its own row-weighted mean of V10's printed NF_h (printed_b); its own NF_h stays recorded (path_b); path A's equals its mean of the printed values", bool(ok), keys=sorted(r))
    # (3) round 5 (lane L5VR6B3's L5VR6B3-3): path A's q reads the printed values themselves. The made-up q fit record
    # gives path A an own NF (0.32) that is not V10's printed value (0.30, from the NF fit units): q must be written at
    # 0.30 by both paths, nf_own recording path A's 0.32. Reading path A's own NF would make the paths' q disagree.
    units = {s: {"path_a": _q15_nf_path(5.0, 4000.0, 0.30, 0.30), "path_b": _q15_nf_path(5.0, 4000.0, 0.30, 0.30), "same_function": agree_b} for s in ("T0", "T1")}
    g_a = {**kept, "nf_by_fold": [[0.32, 0.32]] * 5, "nf_at_higher_by_fold": [[0.32, 0.32]] * 5, "NF_mean": 0.32, "NF_mean_at_higher": 0.32}
    g_b = {**kept, "nf_by_fold": [[0.30, 0.30]] * 5, "nf_at_higher_by_fold": [[0.30, 0.30]] * 5, "NF_mean": 0.30, "NF_mean_at_higher": 0.30}
    try:
        got = _q15_judge(D, units, g_a, g_b, False)
        own = got["q"].get("nf_own") or {}
        ok = got["q"]["q"] is not None and _rel_ok(got["q"]["q"], (0.70 - 0.30) / (1.0 - 0.30), 1e-12) and _rel_ok(own.get("path_a", float("nan")), 0.32, 1e-12)
        detail = {"q_written": got["q"]["q"] is not None}
    except Exception as exc:
        ok, detail = False, {"error": type(exc).__name__}
    R.add("REV6B-Q15-RULING-A", "L5V-Q15 A (round 5, L5VR6B3-3): path A's q reads V10's printed values (printed_a), not its own NF record, even where the two differ", bool(ok), **detail)


def _q15_direct(D: Any, parts: dict[str, dict[str, Any]], g: dict[str, Any]) -> dict[str, Any]:
    """The driver's _q_nf_as_decided on made-up V10 decisions (dataset 'syn', h 1: ticker -> by_part) and q fit record."""
    runner = D.Runner.__new__(D.Runner)
    runner.values = {"nf_h": {"syn": {sym: {"by_part": by_part} for sym, by_part in parts.items()}}}
    runner.A, runner.B = D._load("a"), D._load("b")  # round 8 (L5VR6B4-1): the printed pooling is each path's own
    return runner._q_nf_as_decided("syn", "1", g)


def _q15_part(resolution: str, nf: float | None) -> dict[str, Any]:
    return {"resolution": resolution, "by_h": {"1": {"nf": nf}}}


def unit_rev6b_q15_review2(R: Results, D: Any) -> None:
    """Lane L5VC6B's round-4 tests for lane L5VR6B2's L5VR6B2-2 (tmp/reeval/l5/values_code_rev6b_review2/findings.txt):
    the reviewer's checks K1 to K4, X1, Y1, Y2 and Z1, made-up values whose known answers make each wrong reading of
    V10's decisions visible (draft L5-2.4 (b): q's NF is the row-weighted mean of its tickers' NF_h)."""

    def nf_q(nf: float) -> float:
        return (0.70 - nf) / (1.0 - nf)  # q's form at L_garch 0.70, L_trainmean 1.0

    agree_b = {"a_reported_at_a": 4000.0, "b_function_at_a": 4000.0, "b_reported_at_b": 4000.0, "a_function_at_b": 4000.0, "higher": "b"}
    apart_b = {"a_reported_at_a": 3999.0, "b_function_at_a": 3999.0, "b_reported_at_b": 4000.0, "a_function_at_b": 4000.0, "higher": "b"}
    kept = {"nf_kept_rows": [[6, 4]] + [[0, 0]] * 4}
    g_a = {**kept, "nf_by_fold": [[0.30, 0.40]] * 5, "nf_at_higher_by_fold": [[0.32, 0.20]] * 5, "NF_mean": 0.34, "NF_mean_at_higher": (6 * 0.32 + 4 * 0.20) / 10}
    g_b = {**kept, "nf_by_fold": [[0.30, 0.20]] * 5, "nf_at_higher_by_fold": [[0.30, 0.20]] * 5, "NF_mean": 0.26, "NF_mean_at_higher": 0.26}
    cases: dict[str, Any] = {}

    def own_ok(got: dict[str, Any], want: float) -> bool:
        # round 5: q reads the printed values (printed_a, printed_b), so the decided reading of each path's own NF_h is
        # pinned through nf_own, the record beside q (each path's own mean as V10 decided each ticker's estimate)
        own = got["q"].get("nf_own") or {}
        return all(_rel_ok(own.get(p, float("nan")), want, 1e-12) for p in ("path_a", "path_b"))

    def k1() -> bool:
        # T0 agrees (own 0.30), T1 resolved at the higher maximum (b): NF = (6 x 0.30 + 4 x 0.20) / 10 in both paths
        units = {"T0": {"path_a": _q15_nf_path(5.0, 4000.0, 0.30, 0.32), "path_b": _q15_nf_path(5.0, 4000.0, 0.30, 0.30), "same_function": agree_b},
                 "T1": {"path_a": _q15_nf_path(4.0, 3999.0, 0.40, 0.20), "path_b": _q15_nf_path(5.0, 4000.0, 0.20, 0.40), "same_function": apart_b}}
        got = _q15_judge(D, units, g_a, g_b, True)
        return got["q"]["q"] is not None and _rel_ok(got["q"]["q"], nf_q(0.26), 1e-12) and own_ok(got, 0.26)

    cases["K1: mixed decisions, distinct values, unequal row weights (6, 4): q from the row-weighted mean of V10's decided NF_h"] = k1

    def k2() -> bool:
        units = {s: {"path_a": _q15_nf_path(4.0, 3999.0, 0.40, 0.25), "path_b": _q15_nf_path(5.0, 4000.0, 0.25, 0.40), "same_function": apart_b} for s in ("T0", "T1")}
        ga = {**kept, "nf_by_fold": [[0.40, 0.40]] * 5, "nf_at_higher_by_fold": [[0.25, 0.25]] * 5, "NF_mean": 0.40, "NF_mean_at_higher": 0.25}
        gb = {**kept, "nf_by_fold": [[0.25, 0.25]] * 5, "nf_at_higher_by_fold": [[0.25, 0.25]] * 5, "NF_mean": 0.25, "NF_mean_at_higher": 0.25}
        got = _q15_judge(D, units, ga, gb, False)
        return got["q"]["q"] is not None and _rel_ok(got["q"]["q"], nf_q(0.25), 1e-12) and own_ok(got, 0.25)

    cases["K2: every NF_h fit resolved at the higher maximum: each path's NF_mean_at_higher as written, not NF_mean"] = k2

    def k3() -> bool:
        # T1's maxima equal at different estimates (nu 4 vs 5): V10 weakly identified, read at the higher maximum
        units = {"T0": {"path_a": _q15_nf_path(5.0, 4000.0, 0.30, 0.32), "path_b": _q15_nf_path(5.0, 4000.0, 0.30, 0.30), "same_function": agree_b},
                 "T1": {"path_a": _q15_nf_path(4.0, 4000.0, 0.40, 0.20), "path_b": _q15_nf_path(5.0, 4000.0, 0.20, 0.40), "same_function": dict(agree_b)}}
        got = _q15_judge(D, units, g_a, g_b, True)
        return got["q"]["q"] is not None and _rel_ok(got["q"]["q"], nf_q(0.26), 1e-12) and own_ok(got, 0.26)

    cases["K3: V10 weakly identified: the ticker's NF_h read at the higher maximum, not as its own F"] = k3

    def k4() -> bool:
        units = {"T0": {"path_a": _q15_nf_path(5.0, 4000.0, 0.30, 0.30), "path_b": _q15_nf_path(5.0, 4000.0, 0.30, 0.30), "same_function": agree_b},
                 "T1": {"path_a": _q15_nf_path(5.0, 4000.0, 0.30, 0.30), "path_b": _q15_nf_path(5.0, 4000.0, 0.50, 0.50), "same_function": agree_b}}
        g4 = {"nf_kept_rows": [[10, 0]] + [[0, 0]] * 4, "nf_by_fold": [[0.30, 0.30]] * 5, "nf_at_higher_by_fold": [[0.30, 0.30]] * 5, "NF_mean": 0.30, "NF_mean_at_higher": 0.30}
        got = _q15_judge(D, units, g4, g4, False)
        return got["q"]["q"] is not None and _rel_ok(got["q"]["q"], nf_q(0.30), 1e-12)

    cases["K4: row_own_ticker: a ticker with no kept row is not read, so V10 withholding its NF_h does not block q"] = k4
    decided = {"T0": {"all": _q15_part("paths_agree", 0.3)}, "T1": {"all": _q15_part("higher_maximum", 0.2)}}

    def x1() -> bool:
        kr = [[6, 4]] + [[0, 0]] * 4
        g = {"tickers": ["T0", "T1"], "nf_pool": "row_own_ticker",
             "path_a": {"nf_kept_rows": kr, "nf_by_fold": [[0.30, 0.40]] * 5, "nf_at_higher_by_fold": [[0.32, 0.20]] * 5, "NF_mean": 0.34, "NF_mean_at_higher": 0.272},
             "path_b": {"nf_kept_rows": kr, "nf_by_fold": [[0.31, 0.21]] * 5, "nf_at_higher_by_fold": [[0.33, 0.21]] * 5, "NF_mean": 0.27, "NF_mean_at_higher": 0.282}}
        r = _q15_direct(D, decided, g)
        return _rel_ok(r["path_a"], (6 * 0.30 + 4 * 0.20) / 10, 1e-12) and _rel_ok(r["path_b"], (6 * 0.31 + 4 * 0.21) / 10, 1e-12)

    cases["X1: each path's mixed NF from its own record (path A's and path B's records differ)"] = x1

    def y_rec() -> dict[str, Any]:
        rec = {"nf_kept_rows": [[10, 0]] + [[0, 0]] * 4, "nf_by_fold": [[0.30, 0.40]] * 5, "nf_at_higher_by_fold": [[0.32, 0.20]] * 5, "NF_mean": 0.35, "NF_mean_at_higher": 0.26}
        return {"tickers": ["T0", "T1"], "nf_pool": "dataset_mean_of_tickers", "path_a": rec, "path_b": dict(rec)}

    def y1() -> bool:
        r = _q15_direct(D, decided, y_rec())
        # round 5 (L5VR6B3-4): printed_a and printed_b, the per-row dataset mean of V10's printed values (0.30 + 0.20) / 2
        return _rel_ok(r["path_a"], 0.25, 1e-12) and _rel_ok(r["path_b"], 0.25, 1e-12) and r["read"] == {"own": 1, "at_higher": 1} and _rel_ok(r["printed_a"], 0.25, 1e-12) and _rel_ok(r["printed_b"], 0.25, 1e-12)

    cases["Y1: dataset_mean_of_tickers: every ticker of a fold with rows is read, the mixed mean the per-row dataset mean (0.30 + 0.20) / 2"] = y1

    def y2() -> bool:
        parts = {"T0": decided["T0"], "T1": {"all": _q15_part("higher_maximum", None)}}
        return _q15_direct(D, parts, y_rec())["withheld"] == ["T1|all"]

    cases["Y2: dataset_mean_of_tickers: a ticker without own rows whose NF_h V10 withheld is read, so q is withheld"] = y2

    def z1() -> bool:
        parts = {"T0": {f"fold{k}": _q15_part("paths_agree", 0.3) for k in range(5)}}
        parts["T0"]["fold1"] = _q15_part("higher_maximum", 0.2)
        rec = {"nf_kept_rows": [[5], [5], [0], [0], [0]], "nf_by_fold": [[0.30], [0.40], [0.3], [0.3], [0.3]], "nf_at_higher_by_fold": [[0.31], [0.20], [0.3], [0.3], [0.3]], "NF_mean": 0.35, "NF_mean_at_higher": 0.255}
        r = _q15_direct(D, parts, {"tickers": ["T0"], "nf_pool": "row_own_ticker", "path_a": rec, "path_b": dict(rec)})
        return _rel_ok(r["path_a"], 0.25, 1e-12)

    cases["Z1: per-fold V10 decisions: each fold's NF_h read by that fold's decision (fold 0 own, fold 1 at the higher maximum)"] = z1
    for label, fn in cases.items():
        try:
            ok = bool(fn())
        except Exception as exc:
            ok = False
            label = f"{label} (error: {type(exc).__name__})"
        R.add("REV6B-Q15-REVIEW2", f"L5VR6B2-2 {label}", ok)


def cmd_unit(root: Path, out: Path) -> int:
    t0 = time.time()
    _pinned, harness, record = _activate()
    import numpy as np
    from juniper_recurrence._folds import build_folds, yyyymmdd_to_days
    from juniper_recurrence_model import sequence_data_from_arrays
    from juniper_recurrence_model.units.lmu_varstep import VariableStepLMUMemory

    A = _load("l5v_path_a", "l5v_path_a.py")
    B = _load("l5v_path_b", "l5v_path_b.py")
    S = _load("l5v_signals", "l5v_signals.py")
    R = Results()
    timings = {}
    for label, fn in (("arith", lambda: unit_arith(R, A, B)), ("data", lambda: unit_data(R, np, A, B, harness, sequence_data_from_arrays, build_folds, yyyymmdd_to_days, root)), ("share", lambda: unit_share(R, np, A, B)), ("p_h", lambda: unit_p_h(R, np, A, B, S, harness, VariableStepLMUMemory)), ("arms", lambda: unit_arms(R, np, S)), ("catalog", lambda: unit_catalog(R, A, B)), ("repin", lambda: unit_repin(R, np, S)), ("rev6", lambda: unit_rev6(R, np, A, B, S, harness)), ("rev6b", lambda: unit_rev6b(R, B)), ("rev6b_q15", lambda: unit_rev6b_q15(R))):
        t = time.process_time()
        fn()
        timings[label + "_cpu_s"] = time.process_time() - t
    with open(root / "manifest.json", encoding="utf-8") as fh:
        man = json.load(fh)
    seeds = {"synthetic_root_build": man.get("seed"), "DATA-iid": SEED + 1, "DATA-equicorr": SEED + 2, "MEMORY-p_h": SEED + 3, "MEMORY-arms": SEED + 4, "REPIN-R9": SEED + 5, "REPIN-R9 row permutation (L5VR6-2)": SEED + 13, "REV6-*": f"{SEED + 6} to {SEED + 12} (one per test group, in unit_rev6)", "MEMORY-p_h signal draws": f"SeedSequence(entropy={C.ENTROPY_PRIMARY}, spawn_key=v0_3_l5t keys of block A, configuration 0, dataset 0, level {C.LEVEL_FREE})"}
    inputs = {"synthetic_root": C.rel(root), "manifest_sha256": C.sha256_file(root / "manifest.json"), "returns": man.get("returns"), "npz_sha256": {k: v["npz_sha256"] for k, v in man["registry"].items()}}
    doc = {"what": "lane L5VP's known-answer tests of paths A and B (synthetic inputs only)", "utc": C.utc_now(), "code_sha256": _code_sha256(), "seed": SEED, "seeds": seeds, "inputs": inputs, "activate": record, "timings": timings, "wall_s": time.time() - t0, "tests": R.tests, "passed": sum(t["verdict"] == "PASS" for t in R.tests), "failed": sum(t["verdict"] == "FAIL" for t in R.tests)}
    sha = C.write_json(out, doc)
    print(f"{doc['passed']} passed, {doc['failed']} failed; {out} sha256 {sha}")
    return 0 if doc["failed"] == 0 else 1


# --------------------------------------------------------------------------------------------------------------------
# driver: end to end, and the refusals
# --------------------------------------------------------------------------------------------------------------------

#: Lane L5VC6B round 8 (lane L5VR6B4's L5VR6B4-3): the synthetic end-to-end run's known blocking disagreements and their
#: reasons; the end-to-end test requires the blocking set to equal exactly these keys, so any other disagreement fails it.
#: Round 8 held one: ("V11", "aapl_2015-2022_lb32|h1|q"), a q near zero judged by V11_q (relative, no absolute floor),
#: pending ruling L5V-Q16. Round 9: the Overtoad's ruling L5V-Q16 of 2026-12-24T10:25:30Z (A) judges q by its parts and
#: records q's own gap without blocking (TOLERANCES.json revision 5), so that key must now pass: the set is empty, and the
#: end-to-end run must show 0 blocking disagreements and exit 0.
E2E_KNOWN_BLOCKING: dict[tuple[str, str], str] = {}


def e2e_blocking_verdict(duplicates: list[dict[str, Any]], exit_code: int) -> tuple[bool, dict[str, Any]]:
    """The end-to-end verdict (round 8, L5VR6B4-3): the run's blocking disagreements, as (value, key) in order, equal
    exactly E2E_KNOWN_BLOCKING's keys (each once), and the driver's exit is 3 if any is known, else 0. The detail lists
    the blocking keys found, the unexpected and the missing ones, and each known key's reason."""
    blocking = sorted((d["value"], d["key"]) for d in duplicates if not d["agree"] and d.get("blocking", True))
    known = sorted(E2E_KNOWN_BLOCKING)
    ok = blocking == known and exit_code == (3 if known else 0)
    return ok, {"blocking_keys": [list(x) for x in blocking], "unexpected_blocking": [list(x) for x in blocking if x not in E2E_KNOWN_BLOCKING], "missing_known": [list(x) for x in known if x not in blocking], "known_blocking_reasons": {f"{v}|{k}": r for (v, k), r in E2E_KNOWN_BLOCKING.items()}}


NAMED = {
    "p4-estimator": "one_minus_mean_pairwise_corr", "p4-returns": "y1_daily", "p4-dates": "all_pool_rows", "p4-lookback-combination": "per_lookback",
    "p5-draws": "level_free", "p6-block-g-arms": "both_arms", "p6-e5-cells": "pooled_both_arms_and_confirmation_every_h", "p7-pooled-lookbacks": "32",
    "p8a-fit-unit": "dataset_ticker_eval_rows", "p8b-B": "20", "p8b-b-rule": "max_2_15_bpw", "p8b-b-and-2b": "wider_of_b_and_2b",
    "p8c-table-read": "linear_in_inv_nu", "p8d-pool-nf": "row_own_ticker", "p8e-pooled-fits": "reuse_where_rows_equal",
    "p9-even-median": "mean_of_two_middle", "p14-mh-unit": "per_block", "p15-mean-cs-r2": "not_demeaned_form",
    "g1-garch-convention": "l2_floor_m2_sample_variance_start", "g2-har-variant": "stronger_of_both", "g2-h1-target": "rv1", "g3-har-pooling": "per_ticker",
    "g4-signal-standardization": "per_ticker_pool_rows", "g4-column-scaling": "raw_columns", "g4-common-arm": "xs_mean_memory", "g4-direction-sharing": "shared_across_tickers", "g7-seed-key": "v0_3_l5t", "e5-t33-xs-feature": "window_end_r_t",
    "g4-pooled-idiosyncratic-arm": "shared_xs_demeaned",
}
PARAMS_SYNTHETIC = ["--param-cost-round-trip", "0.001", "--param-sharpe-a", "0.5", "--param-delta-s2-a", "0.1", "--param-sessions-per-year", "252", "--param-delta-3", "0.03"]


def _driver_cmd(root: Path, out_dir: Path, extra: list[str], named: dict[str, str] | None = None, table: Path | None = None) -> list[str]:
    cmd = [sys.executable, "-B", str(HERE / "l5v_driver.py")]
    for k, v in (NAMED if named is None else named).items():
        cmd += [f"--{k}", v]
    if table is not None:
        cmd += ["--g8-v12-match", f"manual_table:{table}"]
    return cmd + extra + ["--out-dir", str(out_dir)]


def _run(cmd: list[str]) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(cmd, env=env, capture_output=True, text=True, check=False)


def cmd_driver(root: Path, out: Path, only_refusals: bool, with_e2e: bool = True) -> int:
    R = Results()
    runs = out.parent / "driver_runs"
    table = root / "v12_table_synthetic.json"
    syn = ["--synthetic-root", str(root), "--n-draws", "20"] + PARAMS_SYNTHETIC
    # refusals (none passes the real-input flag: a run on real inputs is the values lane's alone)
    p = _run(_driver_cmd(root, runs / "r_unnamed", ["--synthetic-root", str(root)], named={}))
    n_opt = len(C.OPTIONS)
    R.add("REFUSALS", f"every option unnamed: exit 2, all {n_opt} options, 5 parameters and the draw count listed", p.returncode == 2 and p.stderr.count("is not named") == n_opt + 5 + 1, exit=p.returncode, listed=p.stderr.count("is not named"))
    one_missing = dict(NAMED)
    one_missing.pop("p14-mh-unit")
    p = _run(_driver_cmd(root, runs / "r_one", syn, named=one_missing, table=table))
    R.add("REFUSALS", "one option (P14) unnamed: exit 2 naming open point P14", p.returncode == 2 and "open point P14" in p.stderr, exit=p.returncode)
    p = _run(_driver_cmd(root, runs / "r_nomode", ["--n-draws", "20"] + PARAMS_SYNTHETIC, table=table))
    R.add("REFUSALS", "neither --synthetic-root nor the values lane's flag: exit 2", p.returncode == 2 and "values lane" in p.stderr, exit=p.returncode)
    bad = dict(NAMED)
    bad["p9-even-median"] = "midpoint"
    p = _run(_driver_cmd(root, runs / "r_bad", syn, named=bad, table=table))
    R.add("REFUSALS", "an invalid choice for P9: exit 2", p.returncode == 2 and "P9" in p.stderr, exit=p.returncode)
    # V0 not 0, and a synthetic NPZ whose sha256 differs from its manifest: two variant roots beside the built one
    with open(root / "manifest.json", encoding="utf-8") as fh:
        man = json.load(fh)
    for variant in ("v0_one", "bad_sha"):
        vroot = root.parent / f"synthetic_root_{variant}"
        vroot.mkdir(parents=True, exist_ok=True)
        vman = json.loads(json.dumps(man))
        for key in ("catalogue", "determinability", "floor_table", "v0", "ld_rulings", "v12_table"):
            vman[key] = f"../{root.name}/{man[key]}"
        for entry in vman["registry"].values():
            entry["path"] = f"../{root.name}/{entry['path']}"
        if variant == "v0_one":
            C.write_json(vroot / "v0_one.json", {"V0": 1, "lane": "synthetic", "utc": C.utc_now(), "agreement": "synthetic"})
            vman["v0"] = "v0_one.json"
        else:
            first = sorted(vman["registry"])[0]
            vman["registry"][first]["npz_sha256"] = "0" * 64
        C.write_json(vroot / "manifest.json", vman)
    vsyn = ["--n-draws", "20"] + PARAMS_SYNTHETIC
    p = _run(_driver_cmd(root, runs / "r_v0", ["--synthetic-root", str(root.parent / "synthetic_root_v0_one")] + vsyn + ["--values", "V0,V2,V7,V8,V9"], table=table))
    refused_pes = False
    if (runs / "r_v0" / "values.json").is_file():
        with open(runs / "r_v0" / "values.json", encoding="utf-8") as fh:
            refused_pes = "refused" in (json.load(fh).get("pes") or {})
    R.add("REFUSALS", "V0 = 1: V8 and V9 refused (L5-12.3 (k)), the rest written", p.returncode == 0 and refused_pes, exit=p.returncode)
    p = _run(_driver_cmd(root, runs / "r_sha", ["--synthetic-root", str(root.parent / "synthetic_root_bad_sha")] + vsyn, table=table))
    R.add("REFUSALS", "a synthetic NPZ whose sha256 differs from its manifest: exit 2 before any computation", p.returncode == 2 and "sha256" in p.stderr, exit=p.returncode)
    # R3/R15: a copy of this code whose DRAFT (then VALUES_SPEC) names a superseded file exits 2 before reading anything
    import shutil

    for label, const, path in (
        ("draft", "DRAFT", "tmp/reeval/l5/prereg_v0_3_pass2/l5_preregistration_DRAFT_v0_3_pass3.md"),
        ("draft_v0_2", "DRAFT", "tmp/reeval/l5/prereg_v0_2/l5_preregistration_DRAFT_v0_2.md"),
        ("values_spec", "VALUES_SPEC", "tmp/reeval/l5/prereg_v0_3_rev/VALUES_SPEC_v0_3_rev3.txt"),
        ("draft_rev4", "DRAFT", "tmp/reeval/s11/l5_preregistration_DRAFT_v0_3_rev4.md"),
        ("values_spec_rev4", "VALUES_SPEC", "tmp/reeval/s11/VALUES_SPEC_v0_3_rev4.txt"),
        ("draft_rev5", "DRAFT", "tmp/reeval/s12/l5_preregistration_DRAFT_v0_3_rev5.md"),
        ("values_spec_rev5", "VALUES_SPEC", "tmp/reeval/s12/VALUES_SPEC_v0_3_rev5.txt"),
        ("draft_rev6_candidate", "DRAFT", "tmp/reeval/l5/rev6_edit/l5_preregistration_DRAFT_v0_3_rev6_candidate.md"),
        ("values_spec_rev6_candidate", "VALUES_SPEC", "tmp/reeval/l5/rev6_edit/VALUES_SPEC_v0_3_rev6_candidate.txt"),
        # lane L5VC6B round 6 (re-pin to rev7 as landed): rev6 as landed, lane L5F7's candidate and base, and lane L5R7C's
        # checked copy (refused by path only; it carries the landed rev7's sha256)
        ("draft_rev6", "DRAFT", "tmp/reeval/s13/l5_preregistration_DRAFT_v0_3_rev6.md"),
        ("values_spec_rev6", "VALUES_SPEC", "tmp/reeval/s13/VALUES_SPEC_v0_3_rev6.txt"),
        ("draft_rev7_candidate", "DRAFT", "tmp/reeval/l5/rev7_edit/l5_preregistration_DRAFT_v0_3_rev7_candidate.md"),
        ("values_spec_rev7_base", "VALUES_SPEC", "tmp/reeval/l5/rev7_edit/VALUES_SPEC_v0_3_rev7_base.txt"),
        ("draft_rev7_checked_copy", "DRAFT", "tmp/reeval/l5/rev7_check/rev7_checked_draft.md"),
        # round 8 (L5VR6B4-4): rev6's base
        ("draft_rev6_base", "DRAFT", "tmp/reeval/s12/l5_preregistration_DRAFT_v0_3_rev6_base.md"),
        # round 11 (re-pin to rev8 as landed): rev7 as landed, lane L5F8F's draft candidate, and lane L5R8FC's checked
        # copy (refused by path only; it carries the landed rev8's sha256)
        ("draft_rev7", "DRAFT", "tmp/reeval/s14/l5_preregistration_DRAFT_v0_3_rev7.md"),
        ("values_spec_rev7", "VALUES_SPEC", "tmp/reeval/s14/VALUES_SPEC_v0_3_rev7.txt"),
        ("draft_rev8_candidate", "DRAFT", "tmp/reeval/l5/rev8f_edit/l5_preregistration_DRAFT_v0_3_rev8_candidate.md"),
        ("draft_rev8f_checked_copy", "DRAFT", "tmp/reeval/l5/rev8f_check/rev8f_checked_draft.md"),
    ):
        copy = runs / f"code_superseded_{label}"
        if copy.exists():
            shutil.rmtree(copy)
        shutil.copytree(HERE, copy, ignore=shutil.ignore_patterns("__pycache__"))
        src = (copy / "l5v_common.py").read_text(encoding="utf-8")
        line = next(x for x in src.splitlines() if x.startswith(f"{const} = ("))
        sha = C.SUPERSEDED.get(path, C.DRAFT[2])  # a path-only refusal (SUPERSEDED_DIRS) carries the pinned draft's sha256 (rev8's since round 11)
        new_line = f'{const} = ("{path}", "superseded (test)", "{sha}")' if const == "DRAFT" else f'{const} = ("{path}", "{sha}")'
        (copy / "l5v_common.py").write_text(src.replace(line, new_line, 1), encoding="utf-8")
        cmd = _driver_cmd(root, runs / f"r_superseded_{label}", syn, table=table)
        cmd[2] = str(copy / "l5v_driver.py")
        p = _run(cmd)
        R.add("REFUSALS", f"R3/R15: the code pinned to the superseded {path}: exit 2 before any input is read", p.returncode == 2 and "superseded" in p.stderr and not (runs / f"r_superseded_{label}" / "values.json").exists(), exit=p.returncode, stderr_tail=p.stderr[-400:])
    if not only_refusals and with_e2e:
        # the end-to-end run (every value class; V3 limited to 2 units per block for time)
        t0 = time.time()
        p = _run(_driver_cmd(root, runs / "e2e", syn + ["--test-cells-limit", "2"], table=table))
        wall = time.time() - t0
        doc = {}
        if (runs / "e2e" / "values.json").is_file():
            with open(runs / "e2e" / "values.json", encoding="utf-8") as fh:
                doc = json.load(fh)
        summ = (doc.get("meta") or {}).get("duplicates_summary", {})
        # round 8 (lane L5VR6B4's L5VR6B4-3): the blocking set must equal E2E_KNOWN_BLOCKING exactly (each with its
        # reason), so a new disagreement fails this test. Round 9 (the Overtoad's ruling L5V-Q16 of 2026-12-24T10:25:30Z
        # (A)): the set is empty, so the run must show 0 blocking disagreements and exit 0
        e2e_ok, e2e_detail = e2e_blocking_verdict(doc.get("duplicates") or [], p.returncode)
        title = f"except exactly the known blocking set {sorted(E2E_KNOWN_BLOCKING)} (exit 3)" if E2E_KNOWN_BLOCKING else "0 blocking disagreements, exit 0 (q judged by its parts, the Overtoad's ruling L5V-Q16 of 2026-12-24T10:25:30Z (A))"
        R.add("DRIVER", f"end to end, every value class: every comparison agrees, {title} ({summ})", e2e_ok and summ.get("compared", 0) > 0, exit=p.returncode, wall_s=wall, **e2e_detail, stderr_tail=p.stderr[-1500:], stdout_tail=p.stdout[-800:])
        e5 = {k: v for k, v in (doc.get("p_h") or {}).items() if k.split("|")[1] in C.E5_PREDICTORS}
        R.add("DRIVER", f"R8/R9 through the driver: E5 cells computed by both paths ({sorted(e5)})", bool(e5) and all(v.get("p_h") is not None and (v.get("e5_feature") or {}).get("predictor") == k.split("|")[1] for k, v in e5.items()), cells={k: {"p_h": v.get("p_h"), "e5_feature": v.get("e5_feature")} for k, v in e5.items()})
        nf = (doc.get("nf_h") or {})
        res = sorted({p["resolution"] for per in nf.values() for e in per.values() for p in e["by_part"].values()})
        below = {f"{ds}|{sym}": e["nu_below_table_count"] for ds, per in nf.items() for sym, e in per.items()}
        R.add("DRIVER", f"R11/R13 through the driver: V10 resolutions {res}; below-table counts written per (dataset, ticker)", bool(nf) and "blocked_same_function_failed" not in res and all(set(v) == {"path_a", "path_b"} for v in below.values()), resolutions=res, nu_below_table_count=below, q_resolutions=sorted({v.get("resolution") for per in (doc.get("q") or {}).values() for v in per.values()} - {None}))
        # L5VR6B2-4 (P3-6: "Each ambiguous case is listed"): every pes cell of values.json carries path B's listing
        pes_cells = doc.get("pes") or {}
        listing = {c: v.get("identity_ambiguous") for c, v in pes_cells.items()}
        listed_ok = bool(pes_cells) and all(isinstance(a, dict) and set(a) == {"count", "source_pairs"} and a["count"] == len(a["source_pairs"]) for a in listing.values())
        R.add("DRIVER", f"L5VR6B2-4: every pes cell of values.json ({len(pes_cells)}) carries identity_ambiguous (a count and source-id pairs)", listed_ok, counts={c: (a or {}).get("count") for c, a in listing.items()})
    if not only_refusals and with_e2e:
        driver_rev6(R, root, runs, syn, table)
    if not only_refusals:
        for inj in ("V2", "V7", "V8"):
            p = _run(_driver_cmd(root, runs / f"inj_{inj}", syn + ["--test-inject-disagreement", inj, "--values", "V0,V1,V2,V7,V8,V9", "--test-cells-limit", "1"], table=table))
            nulls = 0
            if (runs / f"inj_{inj}" / "values.json").is_file():
                with open(runs / f"inj_{inj}" / "values.json", encoding="utf-8") as fh:
                    d = json.load(fh)
                nulls = sum(1 for x in d["duplicates"] if not x["agree"] and x["value"] == inj)
            R.add("REFUSALS", f"a path B disagreement injected in {inj}: exit 3 and the value written null", p.returncode == 3 and nulls > 0, exit=p.returncode, disagreements=nulls)
    doc = {"what": "lane L5VP's driver tests (synthetic inputs only; the real-input flag is never passed)", "utc": C.utc_now(), "code_sha256": _code_sha256(), "tests": R.tests, "passed": sum(t["verdict"] == "PASS" for t in R.tests), "failed": sum(t["verdict"] == "FAIL" for t in R.tests)}
    sha = C.write_json(out, doc)
    print(f"{doc['passed']} passed, {doc['failed']} failed; {out} sha256 {sha}")
    return 0 if doc["failed"] == 0 else 1


#: Lane L5VC6 (review finding L5VR6-1): each rev6 construction as the rulings fix it, written here and not read from
#: l5v_common.py, so that a driver that records one construction and builds another is caught. The idiosyncratic arm of
#: the pooled design: ruling L5V-Q13 B (shared over date-demeaned columns for a pooled unit; one direction per ticker
#: for T3.1 (i) and the lag-1 autocorrelation, draft L5-7.7, L5-7.9 (c)). Column scaling: ruling L5V-Q12 A (T3.4's
#: (iii) and (iv) standardized on fold k's training rows; everything else the run's --g4-column-scaling, raw_columns).
#: Fixed signs: draft L5-7.7 (T3.1 (i) +1, T3.3's two statistics -1).
REV6_PER_TICKER = ("t31_hist_mean", "t33_lag1_autocorr")
REV6_STANDARDIZED = ("t34_iii_linear_engineered", "t34_iii_gbt_engineered", "t34_iv_linear_engineered_market", "t34_iv_gbt_engineered_market")
REV6_FIXED_SIGN = {"t31_hist_mean": 1, "t33_lag1_autocorr": -1, "t33_xs_reversal": -1}


def _rebuild_rev6_signals(root: Path, ph: dict[str, Any], n_draws: int) -> tuple[int, list[str], list[str]]:
    """Review finding L5VR6-1: rebuild, outside the driver, every E5 predictor's and pooled configuration's signal the
    run saved, from the same synthetic NPZs and seed keys, with the ruled arguments above, and compare each fold's
    array to the driver's saved one with exact equality. The NPZs are read here (sha256 against the manifest) and the
    pooled design concatenated here; the folds are path B's. Returns (units compared, problems, constructions seen)."""
    _pinned, harness, _record = _activate()  # before the model package is imported (the pinned env's rule)
    import numpy as np
    from juniper_recurrence_model import sequence_data_from_arrays

    A = _load("l5v_path_a_rebuild", "l5v_path_a.py")
    B = _load("l5v_path_b_rebuild", "l5v_path_b.py")
    S = _load("l5v_signals_rebuild", "l5v_signals.py")
    with open(root / "manifest.json", encoding="utf-8") as fh:
        reg = json.load(fh)["registry"]

    def npz(name: str) -> dict[str, Any]:
        path = root / reg[name]["path"]
        if C.sha256_file(path) != reg[name]["npz_sha256"]:
            raise RuntimeError(f"{name}: sha256 differs from the manifest")
        with np.load(path, allow_pickle=False) as z:
            return {k: z[k] for k in z.files}

    def arrays_of(ds: str) -> dict[str, Any]:
        if not ds.startswith("pooled_"):
            return npz(ds)
        parts = [npz(f"{src}_lb{C.lookback_of(ds)}") for src in C.POOLED_SOURCES]
        out: dict[str, Any] = {"ticker_vocab": np.concatenate([q["ticker_vocab"] for q in parts])}
        for split in ("train", "val", "test"):
            for base in ("X", "y", "y_reg", "date", "dt", "target_dt", "window_end_date", "observed_mask"):
                if all(f"{base}_{split}" in q for q in parts):
                    out[f"{base}_{split}"] = np.concatenate([q[f"{base}_{split}"] for q in parts], axis=0)
            out[f"ticker_code_{split}"] = np.concatenate([np.asarray(q[f"ticker_code_{split}"]) + 5 * i for i, q in enumerate(parts)], axis=0).astype(np.int32)
        return out

    level = C.level_index(NAMED["p5-draws"])
    std, col_opt = NAMED["g4-signal-standardization"], NAMED["g4-column-scaling"]
    problems: list[str] = []
    seen: set[str] = set()
    n = 0
    keys_by_ds: dict[str, list[str]] = {}
    for key in sorted(ph):
        cfg = key.split("|")[1]
        if cfg in C.E5_PREDICTORS or (cfg in C.POOLED_CONFIGS and key.split("|")[2].startswith("pooled_")):
            keys_by_ds.setdefault(key.split("|")[2], []).append(key)
    for ds, keys in keys_by_ds.items():
        arrays = arrays_of(ds)
        pa, pb = A.pool_a(arrays, sequence_data_from_arrays), B.pool_b(arrays)
        x_raw = np.asarray(pa["seq"].X, dtype=float)
        dt = np.asarray(pa["seq"].dt, dtype=float)
        ticker, date = pb["ticker"], pb["date"]
        ret_window = harness.transform_features(x_raw, "returns_min")[:, :, 0]
        for key in keys:
            block, cfg, _ds, _st, cell_arm, hs = key.split("|")
            folds = B.folds_b(pb, int(hs[1:]))
            trs, evs = [f["train"] for f in folds], [f["eval"] for f in folds]
            if cell_arm == "common":
                arm = "common"
            elif cell_arm == "idiosyncratic":
                arm = "idiosyncratic" if cfg in REV6_PER_TICKER else "shared_xs_demeaned"
            else:
                arm = "shared"  # outside the pooled arms: --g4-direction-sharing shared_across_tickers
            sign = REV6_FIXED_SIGN.get(cfg)
            scaling = "standardized_columns" if cfg in REV6_STANDARDIZED else col_opt
            if cfg in C.POOLED_CONFIGS or cfg == "t34_ii_gbt_memory":
                spec = C.CONFIGS["returns_min" if cfg == "t34_ii_gbt_memory" else cfg]
                xt = harness.transform_features(x_raw, spec["features"])
                mask = S.memory_column_mask(xt.shape[2], spec["d"], S.allowed_feature_columns(spec["features"], None))
                feats = [harness._BlockCache(xt, dt).block(spec["d"], S.theta_for_fold(dt, tr), spec["alignment"], None) for tr in trs]
            else:
                source = ticker // C.POOLED_CODE_OFFSET if ds.startswith("pooled_") else None
                f = S.e5_feature_matrix(cfg, ret_window, ticker, date, NAMED["e5-t33-xs-feature"], x_raw=x_raw, target_dt=pb["target_dt"], source=source)
                feats, mask = [f] * len(trs), np.ones(f.shape[1], dtype=bool)
            seeds = [C.seed_key(block, C.config_index(cfg), C.dataset_index(ds), "in_span", cell_arm, level, r) for r in range(n_draws)]
            rebuilt = S.in_span_signal(feats, trs, evs, ticker, mask, seeds, C.ENTROPY_PRIMARY, std, scaling, arm=arm, date=date, fixed_sign=sign)
            with np.load(C.REPO / ph[key]["signal_file"], allow_pickle=False) as z:
                saved = [z[f"f{k}"] for k in range(len(folds))]
            n += 1
            seen.add(f"{arm}/{scaling}/sign {sign}/{'memory' if cfg in C.POOLED_CONFIGS or cfg == 't34_ii_gbt_memory' else 'feature_matrix'}")
            if len(saved) != len(rebuilt) or not all(np.array_equal(a, b) for a, b in zip(saved, rebuilt)):
                problems.append(f"{key}: the saved signal differs from the ruled build ({arm}, {scaling}, sign {sign})")
        del arrays, pa, pb, x_raw
    return n, problems, sorted(seen)


def driver_rev6(R: Results, root: Path, runs: Path, syn: list[str], table: Path) -> None:
    """Lane L5VC6: every pooled configuration and E5 predictor (T3.4's seven arms included) through the driver on the
    synthetic pooled design (look-back 32) and the confirmation datasets, at h 1 and 2, both arms."""
    configs = [*C.POOLED_CONFIGS, *C.E5_PREDICTORS]
    t0 = time.time()
    p = _run(_driver_cmd(root, runs / "e5_rev6", syn + ["--values", "V0,V2,V3", "--test-cells-configs", ",".join(configs), "--test-cells-max-h", "2"], table=table))
    wall = time.time() - t0
    doc: dict[str, Any] = {}
    if (runs / "e5_rev6" / "values.json").is_file():
        with open(runs / "e5_rev6" / "values.json", encoding="utf-8") as fh:
            doc = json.load(fh)
    ph = doc.get("p_h") or {}
    summ = (doc.get("meta") or {}).get("duplicates_summary", {})
    want_cols = {"t34_i_ridge_ar_with_last_day": 32, "t34_i_ridge_ar_without_last_day": 31, "t34_ii_gbt_memory": 16, "t34_iii_linear_engineered": 27, "t34_iii_gbt_engineered": 27, "t34_iv_linear_engineered_market": 37, "t34_iv_gbt_engineered_market": 37}
    problems = []
    for key, v in ph.items():
        _blk, cfg, _ds, _st, arm, _h = key.split("|")
        con = v.get("construction") or {}
        if v.get("p_h") is None:
            problems.append(f"{key}: p_h null")
        if arm == "idiosyncratic":
            want_arm = "idiosyncratic" if cfg in ("t31_hist_mean", "t33_lag1_autocorr") else "shared_xs_demeaned"
            if con.get("arm") != want_arm:
                problems.append(f"{key}: arm {con.get('arm')} not {want_arm}")
        if cfg in C.E5_PREDICTORS:
            want_scale = "standardized_columns" if cfg.startswith(("t34_iii", "t34_iv")) else "raw_columns"
            if con.get("column_scaling") != want_scale or con.get("fixed_sign") != C.E5_PREDICTORS[cfg]["fixed_sign"]:
                problems.append(f"{key}: construction {con}")
            if cfg in want_cols and (v.get("e5_feature") or {}).get("columns") != want_cols[cfg]:
                problems.append(f"{key}: {v.get('e5_feature')} columns, not {want_cols[cfg]}")
            if cfg == "t34_ii_gbt_memory" and not (v.get("memory_check") or {}).get("equal"):
                problems.append(f"{key}: memory check {v.get('memory_check')}")
    # the expected units: cells_v3 at the run's named options, cut as the driver cuts them (configurations, h <= 2,
    # datasets the synthetic root holds; the pooled design where all four sources are present). returns_min and
    # volctl_return are block A configurations too, so their blocks A, B, E and G cells count as well.
    with open(root / "manifest.json", encoding="utf-8") as fh:
        reg = json.load(fh)["registry"]
    opts = {k.replace("-", "_"): v for k, v in NAMED.items()}
    present = set(reg) | {pn for pn in C.pooled_names(C.pooled_lookbacks(opts)) if all(f"{src}_lb{C.lookback_of(pn)}" in reg for src in C.POOLED_SOURCES)}
    n_want = sum(1 for c in C.cells_v3(opts) if c["config"] in configs and c["h"] <= 2 and c["dataset"] in present)
    t34 = sorted(k for k in ph if k.split("|")[1].startswith("t34"))
    R.add(
        "DRIVER",
        f"lane L5VC6 through the driver: the pooled configurations and E5's 13 predictors on the pooled design (lb 32, both arms) and T3.1's four on C1/C2 (lb 32), h 1 and 2: {len(ph)} units ({n_want} expected), every p_h by both paths, each unit's construction as ruled (L5V-Q13 B arm by fit unit, L5V-Q12 A scaling, fixed signs), T3.4's column counts, T3.4 (ii)'s memory block equal to the model API's",
        p.returncode == 0 and len(ph) == n_want and not problems and summ.get("disagree") == 0 and len(t34) == 7 * 2 * 2,
        exit=p.returncode,
        wall_s=wall,
        problems=problems[:20],
        duplicates_summary=summ,
        t34_units={k: {"p_h": ph[k].get("p_h"), "construction": ph[k].get("construction"), "columns": (ph[k].get("e5_feature") or {}).get("columns")} for k in t34},
        stderr_tail=p.stderr[-1500:],
    )
    # review finding L5VR6-1: the signal built, not only the construction recorded
    n_cmp, sig_problems, seen = _rebuild_rev6_signals(root, ph, 20) if ph else (0, ["no p_h written"], [])
    n_want_cmp = sum(1 for k in ph if k.split("|")[1] in C.E5_PREDICTORS or (k.split("|")[1] in C.POOLED_CONFIGS and k.split("|")[2].startswith("pooled_")))
    R.add(
        "DRIVER",
        f"L5VR6-1: every E5 predictor's and pooled configuration's signal the driver saved ({n_cmp} units) equals, fold by fold and exactly, the signal rebuilt outside the driver from the same NPZs and seed keys with the ruled construction (L5V-Q13 B arm by fit unit, L5V-Q12 A scaling, L5-7.7's fixed signs)",
        n_cmp > 0 and n_cmp == n_want_cmp and not sig_problems,
        compared=n_cmp,
        expected=n_want_cmp,
        constructions=seen,
        problems=sig_problems[:20],
    )


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
    p.add_argument("cmd", choices=("build", "unit", "driver"))
    p.add_argument("--root", required=True)
    p.add_argument("--out", default=None)
    p.add_argument("--only-refusals", action="store_true")
    p.add_argument("--no-e2e", action="store_true", help="skip the end-to-end run (the refusals and injected disagreements still run)")
    a = p.parse_args(argv)
    root = Path(a.root).resolve()
    if a.cmd == "build":
        return cmd_build(root)
    out = Path(a.out).resolve()
    if a.cmd == "unit":
        return cmd_unit(root, out)
    return cmd_driver(root, out, a.only_refusals, with_e2e=not a.no_e2e)


if __name__ == "__main__":
    raise SystemExit(main())
