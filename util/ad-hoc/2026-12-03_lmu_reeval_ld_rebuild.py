#!/usr/bin/env python3
"""
Line LD, path B: an independent rebuild of every study dataset's per-row values from the archived equities cache
(``csv.DictReader``, per-row Python loops, a two-pointer as-of join), compared value for value with the NPZ, and an
independent recount of the audit's headline numbers (plan Part 4.4: every headline number computed twice by
independent paths). Path A is ``2026-12-03_lmu_reeval_ld_checks.py`` (vectorised numpy on the NPZ windows); this
script reads path A's outputs only AFTER computing its own numbers, then compares them exactly.

It shares no check logic with path A: the NPZ rows are extracted by chaining each window to its predecessor (path A
uses a sliding-window view), the 52-week extremes by explicit loops, the share series by a reverse-scan dedup and a
merge walk (path A uses dict indexes and ``searchsorted``), and the target by ``math.log`` per row.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line LD: plan Part 5A; pre-registration Part 4)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_ld_checks.py (path A); util/ad-hoc/2026-12-03_lmu_reeval_ld_common.py;
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-EQUITIES-DATASET-AUDIT.md

Usage (PYTHONDONTWRITEBYTECODE=1):
    /opt/miniforge3/envs/JuniperCascor1/bin/python -B util/ad-hoc/2026-12-03_lmu_reeval_ld_rebuild.py [--publish]
    (without --publish it writes into a new directory under tmp/reeval/ld/runs/, never reports/.../ld/)
"""

from __future__ import annotations

import argparse
import csv
import datetime as _dt
import importlib.util
import json
import math
import statistics
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve()
_spec = importlib.util.spec_from_file_location("lmu_reeval_ld_common", HERE.parent / "2026-12-03_lmu_reeval_ld_common.py")
assert _spec is not None and _spec.loader is not None
common = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = common
_spec.loader.exec_module(common)

np: Any = None


def d2o(iso: str) -> int:
    return _dt.date.fromisoformat(iso[:10]).toordinal()


def read_csv_b(path: Path) -> list[dict[str, Any]]:
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        first = reader.fieldnames[0] if reader.fieldnames else "Date"
        for r in reader:
            row = {"date": r[first][:10]}
            for k in ("open", "high", "low", "close", "adj_close", "volume", "dividend", "split_ratio"):
                row[k] = float(r[k]) if r.get(k, "") != "" else float("nan")
            rows.append(row)
    return rows


def shares_b(path: Path) -> list[tuple[int, float]]:
    """(filed ordinal, shares) as the 0.17.1 generator keeps them, by another route than path A's."""
    data = json.loads(path.read_text(encoding="utf-8"))
    pts = [(p["end"][:10], p.get("filed") or None, float(p["val"])) for lst in data["units"].values() for p in lst if p.get("val") is not None and p.get("end")]
    seen, rev = set(), []
    for p in reversed(pts):  # drop_duplicates(keep="last") == keep the first seen scanning backwards
        if (p[0], p[1]) not in seen:
            seen.add((p[0], p[1]))
            rev.append(p)
    pts = rev[::-1]
    pts = sorted((p for p in pts if p[1] is None), key=lambda p: p[0]) + sorted((p for p in pts if p[1] is not None), key=lambda p: (p[1], p[0]))
    pts = [p for p in pts if 1.0e5 <= p[2] <= 1.0e11]
    accepted, seen_vals = [], []
    for p in pts:
        if seen_vals:
            ordered = sorted(seen_vals)
            basis = ordered[(len(ordered) - 1) // 2]
            if basis <= 0 or basis / 100.0 <= p[2] <= basis * 100.0:
                accepted.append(p)
        else:
            accepted.append(p)
        seen_vals.append(p[2])
    last_by_filed: dict[str, tuple] = {}
    for p in sorted((p for p in accepted if p[1]), key=lambda p: (p[1], p[0])):
        last_by_filed[p[1][:10]] = p
    return [(d2o(f), last_by_filed[f][2]) for f in sorted(last_by_filed)]


def rebuild_rows(cache: list[dict[str, Any]], filings: list[tuple[int, float]]) -> list[list[float]]:
    """The 15 feature values (float64) of every cache row but the last two (the rows the windows use)."""
    n_all = len(cache)
    highs = [r["high"] for r in cache]
    lows = [r["low"] for r in cache]
    out = []
    j = -1
    for i in range(n_all - 2):
        lo_i = max(0, i - 251)
        best_h, at_h, best_l, at_l = -math.inf, lo_i, math.inf, lo_i
        for k in range(lo_i, i + 1):
            if highs[k] > best_h:
                best_h, at_h = highs[k], k
            if lows[k] < best_l:
                best_l, at_l = lows[k], k
        o = d2o(cache[i]["date"])
        while j + 1 < len(filings) and filings[j + 1][0] <= o:
            j += 1
        sh = filings[j][1] if j >= 0 else 0.0
        mc = cache[i]["close"] * filings[j][1] if j >= 0 else 0.0
        dsr = float(o - filings[j][0]) if j >= 0 else 0.0
        r = cache[i]
        out.append([r["open"], r["high"], r["low"], r["close"], r["volume"], best_h, best_l, sh, mc, cache[0]["close"], r["dividend"], r["split_ratio"], float(i - at_h), float(i - at_l), dsr])
    return out


def npz_rows_b(npz: str, code: int) -> tuple[list[int], Any, dict[int, float], bool]:
    """Rows by chaining windows: the first window's rows, then each later window's last row, each window checked
    against its predecessor shifted by one row (bitwise)."""
    with np.load(npz, allow_pickle=False) as z:
        X = np.concatenate([z[f"X_{s}"][z[f"ticker_code_{s}"] == code] for s in common.SPLITS])
        D = np.concatenate([z[f"date_{s}"][z[f"ticker_code_{s}"] == code] for s in common.SPLITS])
        Y = np.concatenate([z[f"y_reg_{s}"][z[f"ticker_code_{s}"] == code][:, 0] for s in common.SPLITS])
        WE = np.concatenate([z[f"window_end_date_{s}"][z[f"ticker_code_{s}"] == code] for s in common.SPLITS])
    order = sorted(range(len(WE)), key=lambda w: int(WE[w]))
    X, D, Y, WE = X[order], D[order], Y[order], WE[order]
    ok = True
    for w in range(1, len(WE)):
        if not (np.array_equal(X[w, :-1].view(np.uint32), X[w - 1, 1:].view(np.uint32)) and np.array_equal(D[w, :-1], D[w - 1, 1:])):
            ok = False
    dates = [int(d) for d in D[0]] + [int(D[w, -1]) for w in range(1, len(WE))]
    rows = np.concatenate([X[0], X[1:, -1, :]], axis=0) if len(WE) > 1 else X[0]
    return dates, rows, {int(WE[w]): float(Y[w]) for w in range(len(WE))}, ok


def main(argv: list[str] | None = None) -> int:
    global np
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--publish", action="store_true", help=common.PUBLISH_HELP)
    args = ap.parse_args(argv)
    record = common.activate_pinned()
    import numpy  # noqa: PLC0415 - after activate()

    np = numpy
    paths = common.archive()
    entries = common.load_registries(paths)
    ciks = common.ticker_ciks()
    root = Path(paths["equities_cache"])
    csv_cache: dict[str, list] = {}
    sec: dict[str, list] = {}
    head = {"datasets": 0, "ticker_dataset_pairs": 0, "ld1_ruled_steps_total_shares": 0, "ld1_ruled_steps_market_cap": 0, "ld1_unruled_steps": 0, "ld2_zero_share_rows": 0, "ld2_placeholder_rows": 0,
            "ld3_exdiv_rows": 0, "ld3_exdiv_missing": 0, "ld4_target_fail": 0, "ld4_adj_fail_rows": 0, "ld4_ohlc_violations": 0, "ld5_unexplained_gaps": 0, "ld5_duplicates": 0, "ld6_dsr_negative": 0,
            "ld6_recompute_mismatch_columns": 0, "windows_inconsistent": 0}
    steps_b: dict[str, dict[str, list]] = {}
    zero_b: dict[str, dict[str, list]] = {}
    value_mismatch: list[str] = []
    target_max = 0.0
    closures = set(json.loads((common.OUT_DIR / "nyse_closures_2014_2026.json").read_text(encoding="utf-8"))["closures"])
    gaps_seen: set[str] = set()
    for e in entries.values():  # every cache file first, so each ticker's split union is complete
        p = e["params"]
        for tkr in p["symbols"]:
            key = f"{tkr}_{p['start_date']}_{p['end_date']}"
            if key not in csv_cache:
                csv_cache[key] = read_csv_b(root / "ohlcv" / f"{key}.csv")
                cdates = [r["date"] for r in csv_cache[key]]
                head["ld5_duplicates"] += len(cdates) - len(set(cdates))
                for a, b in zip(cdates[:-1], cdates[1:]):
                    x = _dt.date.fromisoformat(a) + _dt.timedelta(days=1)
                    while x < _dt.date.fromisoformat(b):
                        if x.weekday() < 5 and x.isoformat() not in closures:
                            gaps_seen.add(f"{key}:{x.isoformat()}")
                        x += _dt.timedelta(days=1)
            if tkr not in sec:
                sec[tkr] = shares_b(root / "shares" / "v2" / f"{ciks[tkr]:010d}.json")
    rebuilt = {key: rebuild_rows(rows_, sec[key.split("_")[0]]) for key, rows_ in csv_cache.items()}
    for name in sorted(entries):
        e = entries[name]
        p = e["params"]
        head["datasets"] += 1
        with np.load(e["path"], allow_pickle=False) as z:
            vocab = [str(t) for t in z["ticker_vocab"]]
        for code, tkr in enumerate(vocab):
            head["ticker_dataset_pairs"] += 1
            key = f"{tkr}_{p['start_date']}_{p['end_date']}"
            cache = csv_cache[key]
            dates, rows, yb, ok = npz_rows_b(e["path"], code)
            head["windows_inconsistent"] += int(not ok)
            want = rebuilt[key]
            if [int(r["date"].replace("-", "")) for r in cache[: len(cache) - 2]] != dates:
                value_mismatch.append(f"{name}:{tkr}: row dates differ from the cache")
            bad_cols = set()
            for i, vals in enumerate(want):
                got = rows[i]
                for j, v in enumerate(vals):
                    if numpy.float32(v).tobytes() != got[j].tobytes():
                        bad_cols.add(common.FEATURES[j])
            head["ld6_recompute_mismatch_columns"] += len(bad_cols)
            if bad_cols:
                value_mismatch.append(f"{name}:{tkr}: {sorted(bad_cols)}")
            # LD1 (steps), LD2 (zero rows), LD6 (negative age) on the NPZ's own values, by loop
            events = [(r["date"], r["split_ratio"]) for k2, rows2 in csv_cache.items() if k2.startswith(tkr + "_") for r in rows2 if r["split_ratio"] != 0]
            cal = sorted({r["date"] for k2, rows2 in csv_cache.items() if k2.startswith(tkr + "_") for r in rows2})
            for col, j, implied in (("total_shares", 7, False), ("market_cap", 8, True)):
                for i in range(1, len(dates)):
                    a, b = float(rows[i - 1][j]), float(rows[i][j])
                    if a <= 0 or b <= 0:
                        continue
                    f = b / a
                    if implied:
                        f /= float(rows[i][3]) / float(rows[i - 1][3])
                    if 1 / 1.2 < f < 1.2:
                        continue
                    d = f"{dates[i] // 10000:04d}-{(dates[i] // 100) % 100:02d}-{dates[i] % 100:02d}"
                    ruled = False
                    for ed, er in events:
                        if max(er, 1 / er) < 1.2 or ed > d:
                            continue
                        n_between = sum(1 for x in cal if ed < x <= d)
                        if n_between <= 130 and (abs(f / er - 1) <= 0.05 or abs(f * er - 1) <= 0.05):
                            ruled = True
                    if ruled:
                        head[f"ld1_ruled_steps_{col}"] += 1
                        steps_b.setdefault(name, {}).setdefault(tkr, []).append([col, d, round(f, 6)])
                    else:
                        head["ld1_unruled_steps"] += 1
            zeros = [dates[i] for i in range(len(dates)) if float(rows[i][7]) <= 0]
            head["ld2_zero_share_rows"] += len(zeros)
            head["ld2_placeholder_rows"] += sum(1 for i in range(len(dates)) if 0 < float(rows[i][7]) < 1e5)
            if zeros:
                zero_b.setdefault(name, {})[tkr] = [zeros[0], zeros[-1], len(zeros)]
            head["ld6_dsr_negative"] += sum(1 for i in range(len(dates)) if float(rows[i][14]) < 0)
            # LD3 / LD4 by loop over the cache
            div_on = {dates[i]: float(rows[i][10]) for i in range(len(dates))}
            for i in range(1, len(cache)):
                r0, r1 = cache[i - 1], cache[i]
                dd = math.log(r1["close"] / r0["close"]) - math.log(r1["adj_close"] / r0["adj_close"])
                dkey = int(r1["date"].replace("-", ""))
                if abs(dd) > 1e-5:
                    head["ld3_exdiv_rows"] += 1
                    if div_on.get(dkey, r1["dividend"]) == 0:
                        head["ld3_exdiv_missing"] += 1
                elif abs(dd) > 5e-6 and dkey not in (int(cache[-1]["date"].replace("-", "")),):
                    if int(r0["date"].replace("-", "")) in yb:
                        head["ld4_adj_fail_rows"] += 1
            for i in range(len(cache) - 1):
                dkey = int(cache[i]["date"].replace("-", ""))
                if dkey in yb:
                    rec = float(numpy.float32(math.log(cache[i + 1]["close"] / cache[i]["close"])))
                    dif = abs(yb[dkey] - rec)
                    target_max = max(target_max, dif)
                    head["ld4_target_fail"] += int(dif > 1e-6)
            for r in cache:
                mx, mn = max(r["open"], r["close"]), min(r["open"], r["close"])
                ulp_hi = float(numpy.spacing(numpy.float32(mx)))
                ulp_lo = float(numpy.spacing(numpy.float32(mn)))
                head["ld4_ohlc_violations"] += int(r["high"] < mx - ulp_hi) + int(r["low"] > mn + ulp_lo)
    head["ld5_unexplained_gaps"] = len(gaps_seen)
    # LD7 extra (listed, not a headline): volume across each in-cache SPLIT (median of 20 sessions after / before)
    volume_check = []
    for key, rows_ in sorted(csv_cache.items()):
        for i, r in enumerate(rows_):
            if r["split_ratio"] != 0 and max(r["split_ratio"], 1 / r["split_ratio"]) >= 1.2 and 20 <= i <= len(rows_) - 20:
                before = statistics.median(x["volume"] for x in rows_[i - 20 : i])
                after = statistics.median(x["volume"] for x in rows_[i : i + 20])
                volume_check.append({"file": key, "split_date": r["date"], "ratio": r["split_ratio"], "median_volume_after_over_before": after / before})
    # compare with path A (read only now)
    a_sum = json.loads((common.OUT_DIR / "checks_summary.json").read_text(encoding="utf-8"))["headline"]
    a_ld1 = json.loads((common.OUT_DIR / "ld1.json").read_text(encoding="utf-8"))["results"]
    a_ld2 = json.loads((common.OUT_DIR / "ld2.json").read_text(encoding="utf-8"))["results"]
    steps_a = {}
    for n_, tks in a_ld1.items():
        for t_, v in tks.items():
            for col in ("total_shares", "market_cap"):
                for s_ in v["steps"][col]["steps"]:
                    if s_["ruled_split_defect"]:
                        steps_a.setdefault(n_, {}).setdefault(t_, []).append([col, s_["date"], round(s_["factor"], 6)])
    zero_a = {n_: {t_: [int(v["zero_runs"][0][0].replace("-", "")), int(v["zero_runs"][-1][1].replace("-", "")), v["shares_le0"]] for t_, v in tks.items() if v["shares_le0"]} for n_, tks in a_ld2.items()}
    zero_a = {k: v for k, v in zero_a.items() if v}
    compare = {k: {"path_a": a_sum.get(k), "path_b": v, "equal": a_sum.get(k) == v} for k, v in head.items()}
    compare["ld1_ruled_step_lists"] = {"equal": steps_a == steps_b, "n_a": sum(len(x) for d in steps_a.values() for x in d.values()), "n_b": sum(len(x) for d in steps_b.values() for x in d.values())}
    compare["ld2_zero_runs"] = {"equal": zero_a == zero_b, "path_a": zero_a, "path_b": zero_b}
    all_equal = all(v["equal"] for v in compare.values())
    payload = {"what": "path B: independent rebuild from the cache and recount of the headline numbers; compared with path A after both were computed",
               "headline_b": head, "ld4_target_max_abs_diff_b": target_max, "value_mismatches": value_mismatch, "comparison": compare, "all_equal": all_equal,
               "ld7_volume_across_splits": volume_check}
    out = common.output_dir(args.publish)
    digest = common.write_json(out / "rebuild_and_compare.json", payload, common.provenance(record, __file__, {"archive_sha256": paths["archive_sha256"]}))
    print(json.dumps({"all_equal": all_equal, "value_mismatches": value_mismatch[:10], "unequal": {k: v for k, v in compare.items() if not v["equal"]}}, indent=1, default=str)[:3000])
    print("rebuild_and_compare.json", digest)
    return 0 if all_equal and not value_mismatch else 1


if __name__ == "__main__":
    raise SystemExit(main())
