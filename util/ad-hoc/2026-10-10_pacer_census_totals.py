#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-10
# Status      : ad-hoc — reader for one phase's census transcripts; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Totals for F-CANOPY-058 census v2 transcripts, read with the census's own fold.

For each transcript (``f058-census-*.json``) it folds the page's request log with the shim's ``classify`` and
counts with its ``window_stats`` (``2026-10-04_f058_census_v2_shim.py``), so its numbers are the census's own:

  * the whole transcript: every request that entered ``watched`` and ended, answered (A) or evicted (X), and the
    requests still open when the page closed;
  * the scored windows (baseline, each fired trigger's window, idle), summed;
  * per window: the median gap between answers (the lane's cycle);
  * each request's time in flight, from entering ``watched`` to its end: median and maximum;
  * the watchdog fires the census caught, and the served commit it read off the leg.

    python3 util/ad-hoc/2026-10-10_pacer_census_totals.py <transcript.json> [...]
"""

import importlib.util
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def totals(path, shim):
    res = json.loads(Path(path).read_text(encoding="utf-8"))
    recs = shim.classify(res["raw"]["req"])
    ended = [r for r in recs.values() if r["tW"] is not None and r["end"] is not None]
    still_open = [r for r in recs.values() if r["tW"] is not None and r["end"] is None]
    flight = [r["tEnd"] - r["tW"] for r in ended]
    windows = [("baseline", *res["baseline_window_ms"])]
    win_s = res["args"]["window"] * 1000
    for trig in res.get("triggers", []):
        if trig.get("verdict") == "MISSED" or "t_ms" not in trig:
            continue
        windows.append((trig["name"], trig["t_ms"], trig["t_ms"] + win_s))
    windows.append(("idle", *res["idle_window_ms"]))
    per = {}
    in_res = in_ev = 0
    for name, lo, hi in windows:
        st = shim.window_stats(recs, lo, hi)
        per[name] = {"resolved": st["resolved"], "evicted": st["evicted"], "cadence_ms_median": st["cadence_ms_median"]}
        in_res += st["resolved"]
        in_ev += st["evicted"]
    cad = [v["cadence_ms_median"] for v in per.values() if v["cadence_ms_median"] is not None]
    return {
        "file": str(path),
        "served_sha": res.get("served_sha"),
        "whole": {"answered": sum(1 for r in ended if r["end"] == "A"), "evicted": sum(1 for r in ended if r["end"] == "X"), "open_at_close": len(still_open)},
        "windows_sum": {"resolved": in_res, "evicted": in_ev},
        "cycle_by_window_ms": {"min": min(cad) if cad else None, "max": max(cad) if cad else None},
        "per_window": per,
        "in_flight_ms": {"median": round(statistics.median(flight)) if flight else None, "max": max(flight) if flight else None},
        "fires": len(res.get("all_fires") or []),
        "trigger_verdicts": {t["name"]: (t.get("stats") or {}).get("verdict", t.get("verdict")) for t in res.get("triggers", [])},
        "baseline_verdict": (res.get("baseline") or {}).get("verdict"),
    }


def main(argv):
    shim = _load("f058_census_v2_shim", "2026-10-04_f058_census_v2_shim.py")
    grand = {"answered": 0, "evicted": 0, "windows_resolved": 0, "windows_evicted": 0}
    for p in argv:
        t = totals(p, shim)
        print(json.dumps(t))
        grand["answered"] += t["whole"]["answered"]
        grand["evicted"] += t["whole"]["evicted"]
        grand["windows_resolved"] += t["windows_sum"]["resolved"]
        grand["windows_evicted"] += t["windows_sum"]["evicted"]
    print("TOTAL", json.dumps(grand))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
