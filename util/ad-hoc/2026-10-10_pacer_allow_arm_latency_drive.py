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
"""F-CANOPY-025's allow arm through canopy#731's paced status bar, on a page where the old 1 s lane provably fails.

WHY. F-CANOPY-055's fix is verified by its census "plus a Live Switch allow-arm drive on a leg whose training may
be started", and the ledger's Phase 9 item 0 asks for that drive "on a leg where the old code fails". The
2026-09-23 drive (``2026-09-23_f055_f025_allow_arm_demo_drive.py``) ran on demo legs, where the old lane also got
responses through, so it did not discriminate (Phase 9). The trio legs, where the old lane NEVER applies, cannot
start a training run.

HOW THIS ONE DISCRIMINATES. Each page gets a fixed network latency from Chromium's own emulation
(``Network.emulateNetworkConditions`` over CDP, set BEFORE the first navigation, so the mount's requests carry it
too). With every ``_dash-update-component`` round trip above the old lane's 1 s tick, the parent's status-bar feeder
(Input ``fast-update-interval``, no guard) is re-requested over itself on every tick, so the renderer discards every
response: F-CANOPY-055's mechanism, set by the harness instead of by a slow page. The pacer asks again only once
its ack has landed, so its responses apply at the slower cadence. Demo legs supply the training run, with no cascor
and no juniper-data behind them.

Legs (``2026-09-04_canopy_verify_instance.bash`` with ``CANOPY_VERIFY_DEMO_MODE=1`` and both service URLs pointed
at nothing): the pacer is canopy ``25c5c887`` (canopy#731's merge) and the parent is ``4f69524b``, the merge's
first parent, so the two differ by canopy#731 alone.

PROCEDURE, per leg, one fresh browser each, the 2026-09-23 drive's steps with the latency added:
  1. POST /api/admin/experimental_functions {"enabled": true}, and read it back.
  2. Confirm /api/status reports is_running (the demo auto-start); if not, POST /api/train/start.
  3. Open the dashboard with the latency already applied; the fresh mount reads the flag. Sample once a second
     for --allow-seconds: the button's ``disabled``, the bar's status and step text (DOM), and the server's
     is_running and flag.
  4. POST /api/train/stop. Sample for --deny-seconds.
  5. Cleanup: the flag goes back off.
Every status-bar request's round trip is recorded from Playwright's ``request.timing`` (``responseEnd``).

VERDICT RULE (fixed before the first run). ALLOW, DENY and BAR exactly as the 2026-09-23 drive defines them (its
``_verdicts``, imported, not copied). Plus a validity condition per leg:
  REGIME  HELD    the median status-bar round trip is at least 1,000 ms (the old lane's tick), so the old lane
                  cannot apply a response;
          NOT-HELD otherwise: the leg did not test the regime, and its ALLOW/BAR verdicts are reported but do not
                  count.

PREDICTIONS (fixed before the first run), at --latency-ms 2500:
  pacer   REGIME HELD; ALLOW LANDS; DENY RETURNS; BAR APPLIES.
  parent  REGIME HELD; ALLOW NEVER; BAR FROZEN (DENY then N/A).
If the parent lands too, the drive does not discriminate, and that is reported, not hidden.

HARD RULES: never touches :8051, the trio's cascor (:8202) or its juniper-data (:8101); one browser at a time.

Usage (JuniperCanopy1, with LD_LIBRARY_PATH / LIBTORCH / LIBTORCH_LIB unset):
    python util/ad-hoc/2026-10-10_pacer_allow_arm_latency_drive.py --leg pacer=http://127.0.0.1:8058 \\
        --leg parent=http://127.0.0.1:8059 --out <transcript.json>
"""

import argparse
import importlib.util
import json
import statistics
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def drive_leg(pw, label, base, args, old, redrive):
    rec = {"label": label, "base": base}
    _c, health = old._http(base, "GET", "/v1/health")
    rec["served"] = {k: health.get(k) for k in ("git_sha", "build_date")} if isinstance(health, dict) else health
    rec["flag_on"] = old._http(base, "POST", "/api/admin/experimental_functions", {"enabled": True})
    if not old._server(base)["is_running"]:
        rec["start"] = old._http(base, "POST", "/api/train/start")
        t = time.time()
        while time.time() - t < 15 and not old._server(base)["is_running"]:
            time.sleep(0.5)
    rec["server_before_page"] = old._server(base)
    print(f"[{time.strftime('%H:%M:%S')}] {label} {base} serves {rec['served']}; server {rec['server_before_page']}", flush=True)

    rtts = []

    def on_finished(request):
        if "_dash-update-component" not in request.url:
            return
        body = request.post_data or ""
        if "top-status-display.children" not in body:
            return
        timing = request.timing or {}
        rtts.append({"t": round(time.time(), 3), "response_end_ms": timing.get("responseEnd")})

    browser = pw.chromium.launch(headless=True)
    allow, deny = [], []
    try:
        ctx = browser.new_context(viewport={"width": 1600, "height": 1100})
        page = ctx.new_page()
        cdp = ctx.new_cdp_session(page)
        cdp.send("Network.enable")
        cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": args.latency_ms, "downloadThroughput": -1, "uploadThroughput": -1})
        page.on("requestfinished", on_finished)
        page.goto(base + "/dashboard/", wait_until="domcontentloaded", timeout=120000)
        page.wait_for_timeout(5000)
        redrive.ensure_no_modal(page)
        t0 = time.time()
        rec["page_open_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        while time.time() - t0 < args.allow_seconds:
            allow.append(old._sample(page, base, t0))
            page.wait_for_timeout(1000)
        rec["stop"] = old._http(base, "POST", "/api/train/stop")
        t1 = time.time()
        while time.time() - t1 < args.deny_seconds:
            deny.append(old._sample(page, base, t1))
            page.wait_for_timeout(1000)
    finally:
        browser.close()
        rec["flag_off"] = old._http(base, "POST", "/api/admin/experimental_functions", {"enabled": False})
    rec["allow_samples"], rec["deny_samples"] = allow, deny
    rec["status_bar_round_trips"] = rtts
    ends = [r["response_end_ms"] for r in rtts if isinstance(r.get("response_end_ms"), (int, float)) and r["response_end_ms"] >= 0]
    rec["round_trip_ms"] = {"n": len(ends), "median": round(statistics.median(ends), 1) if ends else None, "min": round(min(ends), 1) if ends else None, "max": round(max(ends), 1) if ends else None}
    v = old._verdicts(allow, deny)
    v["REGIME"] = "HELD" if ends and statistics.median(ends) >= 1000.0 else "NOT-HELD"
    rec["verdicts"] = v
    print(f"[{time.strftime('%H:%M:%S')}]   {label}: {json.dumps(v)} round trips {json.dumps(rec['round_trip_ms'])}", flush=True)
    return rec


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--leg", action="append", required=True, metavar="pacer|parent=URL")
    ap.add_argument("--latency-ms", type=int, default=2500)
    ap.add_argument("--allow-seconds", type=float, default=90.0)
    ap.add_argument("--deny-seconds", type=float, default=60.0)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    legs = []
    for spec in args.leg:
        label, _, url = spec.partition("=")
        if label not in ("pacer", "parent") or not url or any(p in url for p in (":8051", ":8202", ":8101")):
            raise SystemExit(f"bad --leg {spec!r}: label pacer|parent, and never the trio's ports")
        legs.append((label, url.rstrip("/")))
    old = _load("f055_f025_allow_arm_demo_drive", "2026-09-23_f055_f025_allow_arm_demo_drive.py")
    redrive = _load("e2e_f027_redrive", "e2e_f027_redrive.py")
    from playwright.sync_api import sync_playwright

    res = {"probe": Path(__file__).name, "args": vars(args), "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "legs": []}
    with sync_playwright() as pw:
        for label, url in legs:
            res["legs"].append(drive_leg(pw, label, url, args, old, redrive))
    res["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
    print(f"-> {args.out}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
