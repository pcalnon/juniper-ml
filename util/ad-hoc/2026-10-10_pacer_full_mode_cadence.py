#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-10
# Status      : ad-hoc — instrument for one fix; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""How often does the metrics store refetch the full history in a full display mode, on canopy#731's pacer and on
its parent?

canopy's ``update_metrics_store`` fetches the complete history (``/api/metrics/history?limit=0``, up to 10k rows) in
the ``full`` and ``hidden_units`` display modes, but only on every ``FULL_HISTORY_POLL_TICK_MODULUS``-th (5th)
interval-driven request; the other requests answer ``no_update`` without fetching. canopy#731 changed what is
counted: on the parent (``4f69524b``) it is the lane Interval's ``n_intervals`` under the ``running=`` guard, and on
the pacer (``25c5c887``) it is the request's ``seq``, one per acknowledged request. canopy's comment on the constant
says the change makes a full refetch "expected roughly every 5-10 s" and "Not measured"
(``canopy_constants.py:500-506`` at ``25c5c887``); canopy#731's PR body says the same. The ledger's Phase 7 measured the
parent's predecessor at 32.4 s (p50, n = 3) on a page whose lane cycled every 6.5 s.

METHOD. One headless Chromium page per leg. After a 45 s settle in the default window mode, the page's display mode
is set to ``full`` (``set_props`` on ``metrics-panel-display-mode-store``, the way the F-058 census sets it for
T-mode), and every feeder request that finishes in the next ``--window`` seconds is recorded from Playwright's
``requestfinished``: its start (``timing.startTime``), its round trip (``timing.responseEnd``), and its count, which
is ``seq`` (and ``reason``) on the pacer and ``n_intervals`` on the parent, read from the request body. The mode is
set back to ``window`` at the end.

A request is PREDICTED to fetch when the handler's gate lets it through: on the pacer, a ``tick`` or ``stale``
request whose ``seq`` is a multiple of 5, or an ``extra`` request (the mode switch); on the parent, a request whose
``n_intervals`` is a multiple of 5, or the request the mode switch itself made. The rest are predicted to skip. The
prediction is checked against the round trips: a fetch calls back into canopy for the history and a skip does not,
so on a page whose round trip is not dominated by the renderer the two should separate.

REPORTED, per leg: the lane's cycle (median gap between consecutive requests), the round trips of the predicted
fetches and skips, and the full-refetch period (median gap between consecutive predicted fetches, the switch's own
excluded).

PREDICTIONS (fixed before the first run): the pacer's full-refetch period falls in 5-10 s, as canopy's comment
expects; the parent's is about 5 x its own cycle. VERDICT: canopy's "5-10 s" HOLDS if the pacer's median full-refetch
period is within [5, 10] s, else it does NOT HOLD, with the measured figure. No leg is judged on fewer than 3
full-refetch gaps (VOID).

HARD RULES: never touches :8051, never writes cascor or juniper-data; one browser at a time.

Usage (JuniperCanopy1, with LD_LIBRARY_PATH / LIBTORCH / LIBTORCH_LIB unset):
    python util/ad-hoc/2026-10-10_pacer_full_mode_cadence.py --leg pacer=http://127.0.0.1:8052 \\
        --leg parent=http://127.0.0.1:8053 --out <transcript.json>
"""

import argparse
import importlib.util
import json
import statistics
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODULUS = 5
MODE_STORE = "metrics-panel-display-mode-store"
SETPROPS = "([id, props]) => { window.dash_clientside.set_props(id, props); return performance.timeOrigin + performance.now(); }"
# The F-058 census's own reader of the mode store (``2026-10-04_f058_census_v2_live.py``), by the renderer's path index.
MODE_NOW = """() => { const s = window.store.getState(); const p = s.paths && s.paths.strs ? s.paths.strs['metrics-panel-display-mode-store'] : null;
  let n = s.layout; if (!p) return null; for (const k of p) { if (n == null) return null; n = n[k]; } return n && n.props ? n.props.data : null; }"""


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def served(base):
    try:
        with urllib.request.urlopen(base + "/v1/health", timeout=5) as r:  # nosec B310 - loopback test leg
            body = json.loads(r.read().decode("utf-8"))
        return {"git_sha": body.get("git_sha"), "build_date": body.get("build_date")}
    except Exception as exc:  # noqa: BLE001 - recorded, never raised
        return {"error": f"{type(exc).__name__}: {exc}"[:200]}


def feeder_count(body):
    """Return the feeder request's count fields, or None if the body is not the metrics-store feeder."""
    try:
        payload = json.loads(body or "{}")
    except ValueError:
        return None
    if "metrics-panel-metrics-store.data" not in str(payload.get("output", "")):
        return None
    out = None
    for i in payload.get("inputs") or []:
        if not isinstance(i, dict):
            continue
        if i.get("id") == "metrics-store-request":
            v = i.get("value") or {}
            out = {"seq": v.get("seq"), "reason": v.get("reason"), "stale": v.get("stale")}
        elif i.get("id") == "metrics-store-interval" and i.get("property") == "n_intervals":
            out = {"n_intervals": i.get("value")}
    if out is not None:
        out["changed"] = payload.get("changedPropIds")
    return out


def predicted_fetch(r):
    if "seq" in r:
        if r.get("reason") == "extra":
            return True
        return r.get("reason") in ("tick", "stale") and isinstance(r.get("seq"), int) and r["seq"] % MODULUS == 0
    changed = r.get("changed") or []
    if any(str(c).startswith(MODE_STORE) for c in changed):
        return True
    n = r.get("n_intervals")
    return isinstance(n, int) and n > 0 and n % MODULUS == 0


def summary(xs):
    xs = [x for x in xs if isinstance(x, (int, float))]
    if not xs:
        return {"n": 0}
    return {"n": len(xs), "median": round(statistics.median(xs), 1), "min": round(min(xs), 1), "max": round(max(xs), 1)}


def drive_leg(pw, label, base, args, redrive):
    recs = []
    t_switch = {"t": None}

    def on_finished(request):
        if "_dash-update-component" not in request.url:
            return
        c = feeder_count(request.post_data)
        if c is None:
            return
        timing = request.timing or {}
        start = timing.get("startTime")
        recs.append(dict(c, start_ms=start, rtt_ms=timing.get("responseEnd")))

    rec = {"label": label, "base": base, "served": served(base)}
    browser = pw.chromium.launch(headless=True)
    try:
        ctx = browser.new_context(viewport={"width": 1600, "height": 1000})
        page = ctx.new_page()
        page.on("requestfinished", on_finished)
        t_open = time.time()
        page.goto(base + "/dashboard/", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(5000)
        redrive.ensure_no_modal(page)
        page.wait_for_timeout(int(max(args.settle - (time.time() - t_open), 0) * 1000))
        mode = page.evaluate(MODE_NOW) or {"mode": "window", "window_size": 100}
        rec["mode_before"] = mode
        t_switch["t"] = page.evaluate(SETPROPS, [MODE_STORE, {"data": dict(mode, mode="full")}])
        page.wait_for_timeout(int(args.window * 1000))
        rec["mode_during"] = page.evaluate(MODE_NOW)
        page.evaluate(SETPROPS, [MODE_STORE, {"data": dict(mode, mode="window")}])
        page.wait_for_timeout(3000)
    finally:
        browser.close()
    t0 = t_switch["t"]
    rec["switch_ms"] = t0
    window = [r for r in recs if isinstance(r.get("start_ms"), (int, float)) and t0 <= r["start_ms"] <= t0 + args.window * 1000]
    for r in window:
        r["fetch"] = predicted_fetch(r)
        r["t_s"] = round((r["start_ms"] - t0) / 1000.0, 3)
    rec["requests"] = window
    starts = [r["start_ms"] for r in window]
    rec["cycle_ms"] = summary([b - a for a, b in zip(starts, starts[1:])])
    rec["rtt_fetch_ms"] = summary([r["rtt_ms"] for r in window if r["fetch"]])
    rec["rtt_skip_ms"] = summary([r["rtt_ms"] for r in window if not r["fetch"]])
    # The mode switch's own fetch is not a modulus fetch: the period is read from the modulus fetches only.
    modfetch = [r["start_ms"] for r in window if r["fetch"] and r.get("reason") != "extra" and not any(str(c).startswith(MODE_STORE) for c in (r.get("changed") or []))]
    gaps = [(b - a) / 1000.0 for a, b in zip(modfetch, modfetch[1:])]
    rec["full_refetch_period_s"] = summary(gaps)
    return rec


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--leg", action="append", required=True, metavar="pacer|parent=URL")
    ap.add_argument("--settle", type=float, default=45.0)
    ap.add_argument("--window", type=float, default=150.0)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    legs = []
    for spec in args.leg:
        label, _, url = spec.partition("=")
        if label not in ("pacer", "parent") or not url or ":8051" in url:
            raise SystemExit(f"bad --leg {spec!r}: label pacer|parent, and never :8051")
        legs.append((label, url.rstrip("/")))
    redrive = _load("e2e_f027_redrive", "e2e_f027_redrive.py")
    from playwright.sync_api import sync_playwright

    res = {"probe": Path(__file__).name, "args": vars(args), "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "legs": []}
    with sync_playwright() as pw:
        for label, url in legs:
            rec = drive_leg(pw, label, url, args, redrive)
            per = rec["full_refetch_period_s"]
            if per.get("n", 0) < 3:
                rec["verdict"] = "VOID"
            elif label == "pacer":
                rec["verdict"] = "HOLDS" if 5.0 <= per["median"] <= 10.0 else "DOES-NOT-HOLD"
            else:
                rec["verdict"] = "REPORTED"
            print(f"[{time.strftime('%H:%M:%S')}] {label} {url} serves {rec['served']}: cycle {rec['cycle_ms']} fetch rtt {rec['rtt_fetch_ms']} skip rtt {rec['rtt_skip_ms']} full-refetch period {per} -> {rec['verdict']}", flush=True)
            res["legs"].append(rec)
    res["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
    print(f"-> {args.out}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
