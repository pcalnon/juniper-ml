#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-10
# Status      : ad-hoc — probe for one phase's live checks; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Is a canopy page's metrics stream LIVE? Read ``ws-liveness-store`` off the page, once a second.

canopy's metrics-store feeder skips its REST fetch in the window view while ``ws-liveness-store.data.metrics_live``
is true (``_update_metrics_store_handler``, ``if ws_live and not full_fetch: return dash.no_update``), so a census
that claims to have run in that regime must show the flag true on its page. A fast lane cycle does not show it: a
demo backend answers the history fetch in-process, so a fetching feeder is fast too.

This opens one headless page on the leg, waits ``--settle`` seconds, then reads the store's value from the
renderer's own layout (by ``paths.strs``, as the F-058 census reads the mode store) once a second for
``--seconds``, and prints each reading and a summary: how many readings had ``metrics_live`` true.

    python util/ad-hoc/2026-10-10_ws_liveness_probe.py --url http://127.0.0.1:8058 --out <transcript.json>
"""

import argparse
import json
import sys
import time
from pathlib import Path

STORE = "ws-liveness-store"
READ = """(id) => { const s = window.store && window.store.getState(); if (!s) return {error: 'no store'};
  const p = s.paths && s.paths.strs ? s.paths.strs[id] : null; let n = s.layout; if (!p) return {error: 'no path'};
  for (const k of p) { if (n == null) return {error: 'broken path'}; n = n[k]; } return {data: n && n.props ? n.props.data : null}; }"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", required=True)
    ap.add_argument("--settle", type=float, default=20.0)
    ap.add_argument("--seconds", type=float, default=20.0)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    if any(p in args.url for p in (":8051", ":8202", ":8101")):
        raise SystemExit("never the trio's ports")
    from playwright.sync_api import sync_playwright

    readings = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        try:
            page = browser.new_context(viewport={"width": 1600, "height": 1000}).new_page()
            page.goto(args.url.rstrip("/") + "/dashboard/", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(int(args.settle * 1000))
            t0 = time.time()
            while time.time() - t0 < args.seconds:
                r = page.evaluate(READ, STORE)
                readings.append({"t_s": round(time.time() - t0, 1), **r})
                page.wait_for_timeout(1000)
        finally:
            browser.close()
    live = [r for r in readings if isinstance(r.get("data"), dict) and r["data"].get("metrics_live") is True]
    res = {"probe": Path(__file__).name, "url": args.url, "read_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "readings": readings, "metrics_live_true": len(live), "n": len(readings)}
    for r in readings:
        print(json.dumps(r), flush=True)
    print(f"metrics_live true at {len(live)} of {len(readings)} readings", flush=True)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(res, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
