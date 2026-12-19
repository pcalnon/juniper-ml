#!/usr/bin/env python
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A3.NUjtl1/frozen/util/ad-hoc/lane12A3_fi_variant.py
# Written by Lane 12-A3 (instrument adequacy), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-10
# Status      : ad-hoc — instrument for one fix; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""The cost canopy#731 discloses, measured on a live page: how long does a paced feeder take to ask again after a
request fails outside its ``try``?

canopy#731 (F-CANOPY-055, -058, -068) paces the top status bar and the metrics store by request/ack. Its disclosed
cost: "a failure OUTSIDE the feeder's own ``try`` (a non-OK HTTP reply from Dash or a middleware, a network
failure) lands no ack, so the lane waits out the stale bound, >= 30 s, where canopy#613's guard retried on the
next tick after a non-OK reply" (``dashboard_manager.py``, the comment above ``_METRICS_STORE_REQUEST``, at
``25c5c887``). Before this instrument, no live run had injected a failure; only the scratch app of
``2026-10-08_f055_f058_f068_pacer_renderer_check.py`` stranded a request.

METHOD. One headless Chromium page per leg. ``page.route`` sees every ``_dash-update-component`` POST, classifies
it by its body (``output`` and ``inputs``), stamps it, and lets it through, except the ONE request it is armed to
fail. That request is answered in the browser, never reaching canopy, with either

  500    ``route.fulfill(status=500)``: what dash-renderer sees from a non-OK reply by Dash or a middleware;
  abort  ``route.abort("failed")``: a network-level failure (``fetch`` rejects).

The two lanes:
  metrics  ``update_metrics_store`` (Output ``metrics-panel-metrics-store.data``; Input ``metrics-store-request``
           on the pacer, ``metrics-store-interval`` on the parent). The WS append callback, which shares the
           Output, is excluded by its ``ws-metrics-buffer`` Input.
  status   ``update_unified_status_bar`` (Output ``top-status-display.children``).

Schedule, per page, fixed before the first run: settle 45 s (the welcome modal closed at 5 s), then four
injections in this order, each armed on the lane's next request and followed by a 60 s observation window:
metrics/500, status/500, metrics/abort, status/abort.

What is recorded for each injection:
  * ``gap_s``: from the failed request reaching the route to the lane's next request reaching it;
  * that next request's request-store value on the pacer (``seq``, ``reason``, ``stale``), or its Interval's
    ``n_intervals`` on the parent;
  * on the pacer, ``window.__junPollPacerMaxRtt`` for the lane's request store, read just before the injection,
    and so the stale bound the pacer will use: ``min(120 s, max(30 s, 3 x maxRtt))`` (``poll_pacer_js``);
  * every request of the lane in the window after recovery, with its reason, so a recovered lane is one whose
    requests read ``tick`` again: the pacer only writes ``tick`` once it has read the ack of the request before.

PREDICTIONS (fixed before the first run), from source at ``25c5c887`` and its parent ``4f69524b``:
  pacer (``25c5c887``), every lane and both kinds: the next request comes when the failed one passes its stale
      bound, ``bound - 1 s <= gap_s <= bound + 3 s`` (the pacer ages a request from its ``issued_at``, a little
      before it reaches the route, and runs only on its lane's 1 s ticks), carries ``stale: true``, and is
      followed by ``tick`` requests.
  parent (``4f69524b``):
    metrics/500    dash-renderer's ``completeJob()`` releases the ``running=`` guard on a non-OK reply, so the lane
                   asks again on its next tick: ``gap_s < 3``.
    status/500     no guard, a 1 s lane: ``gap_s < 3``.
    metrics/abort  a rejected ``fetch`` never reaches ``completeJob()``, so the guard holds the lane until the
                   strand watchdog (5 s samples, 30 s) re-enables it: ``30 <= gap_s <= 41``.
    status/abort   ``gap_s < 3``.

VERDICT RULE (fixed before the first run). Per injection: AS-PREDICTED if the gap and, on the pacer, the
``stale`` flag and the recovery to ``tick`` match the prediction above; else DIFFERS, with the record. An injection
whose arm never fired within 60 s is MISSED. The instrument CAN fail: the parent's predictions differ from the
pacer's on three of the four injections, so a leg that served the wrong code, or a route that did not fail the
request, shows up as DIFFERS.

HARD RULES: it never POSTs or PATCHes cascor or juniper-data, never touches :8051, drives one browser per leg,
and reads each leg's ``/v1/health`` for the commit it serves.

ADDED AFTER THE FIRST RUN (2026-10-10, 06:46 CDT), both opt-in, so the first run's behaviour is unchanged:
  ``--shim``      installs the F-CANOPY-058 census shim (``2026-10-04_f058_census_v2_shim.py``) before the page's
                  own scripts, and records, for each injection, the strand watchdog's fires and every change of the
                  metrics lane's ``disabled`` between the failure and the lane's next request. The first run's
                  parent metrics/abort asked again after 7.1 s, not the 30-41 s predicted. dash 4.2.0 releases a
                  ``running=`` guard only from ``completeJob()`` (``dash_renderer.dev.js:931``, ``:1038``,
                  ``:1113``), which a rejected ``fetch`` never reaches (``handleError``, ``:987-998``; the outer
                  error path ``:1363-1449`` dispatches no release either). So only the watchdog could have
                  re-enabled the lane, and only if its clock was already running before the abort, as F-CANOPY-068
                  describes. This option observes that instead of inferring it.
  ``--schedule``  replaces the four injections with a comma-separated list of ``lane/kind`` items (for example
                  ``metrics/abort,metrics/abort,metrics/500``), so one failure can be repeated and its spread seen.
The verdict rule and its thresholds are unchanged; the shim's records are reported beside each verdict.

Usage (JuniperCanopy1, with LD_LIBRARY_PATH / LIBTORCH / LIBTORCH_LIB unset):
    python util/ad-hoc/2026-10-10_pacer_failure_injection.py --leg pacer=http://127.0.0.1:8054 \\
        --leg parent=http://127.0.0.1:8053 --out <transcript.json> [--shim] [--schedule metrics/abort,...]
"""

import argparse
import importlib.util
import json
import sys
import threading
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCHEDULE = (("metrics", "500"), ("status", "500"), ("metrics", "abort"), ("status", "abort"))
# The census shim's feeder key for each leg (``--shim``): the paced feeder has a second Output, its ack.
SHIM_FEED = {"pacer": "..metrics-panel-metrics-store.data...metrics-store-ack.data..", "parent": "metrics-panel-metrics-store.data"}
STALE_FLOOR_MS = 30000
STALE_CAP_MS = 120000
STALE_RTT_FACTOR = 3
REQUEST_STORE = {"metrics": "metrics-store-request", "status": "status-bar-request"}
INTERVAL = {"metrics": "metrics-store-interval", "status": "fast-update-interval"}
LANE12A3_FETCH_JS = r"""
(() => {
  const L = window.__lane12A3fetch = [];
  const orig = window.fetch;
  window.fetch = function (input, init) {
    const url = (typeof input === 'string') ? input : ((input && input.url) || '');
    const p = orig.apply(this, arguments);
    if (url.indexOf('_dash-update-component') !== -1) {
      let out = '', ids = [], seq = null, n = null, reason = null, stale = null;
      try {
        const b = JSON.parse((init && init.body) || '{}');
        out = String(b.output || '');
        for (const i of (b.inputs || [])) {
          if (!i || !i.id) continue;
          ids.push(i.id);
          if (i.id === 'metrics-store-request' || i.id === 'status-bar-request') { seq = i.value ? i.value.seq : null; reason = i.value ? i.value.reason : null; stale = i.value ? i.value.stale : null; }
          if ((i.id === 'metrics-store-interval' || i.id === 'fast-update-interval') && i.property === 'n_intervals') n = i.value;
        }
      } catch (e) {}
      const metrics = out.indexOf('metrics-panel-metrics-store.data') !== -1 && (ids.indexOf('metrics-store-request') !== -1 || ids.indexOf('metrics-store-interval') !== -1);
      const status = out.indexOf('top-status-display.children') !== -1 && (ids.indexOf('status-bar-request') !== -1 || ids.indexOf('fast-update-interval') !== -1);
      if (metrics || status) {
        const rec = {t: Date.now(), lane: metrics ? 'metrics' : 'status', seq: seq, n: n, reason: reason, stale: stale};
        L.push(rec);
        p.then((r) => { rec.status = r.status; rec.tEnd = Date.now(); }, (e) => { rec.err = String(e); rec.tEnd = Date.now(); });
      }
    }
    return p;
  };
})();
"""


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


def classify(body):
    """Return (lane, detail) for a callback POST body, or (None, None).

    A lane is named only when the callback writes the lane's Output AND takes the lane's own Input (its request
    store on the pacer, its Interval on the parent), so the WS append callback, which shares the metrics store's
    Output, is never counted as the feeder.
    """
    try:
        payload = json.loads(body or "{}")
    except ValueError:
        return None, None
    output = str(payload.get("output", ""))
    inputs = payload.get("inputs") or []
    ids = {i.get("id") for i in inputs if isinstance(i, dict)}
    if "metrics-panel-metrics-store.data" in output and ids & {REQUEST_STORE["metrics"], INTERVAL["metrics"]}:
        lane = "metrics"
    elif "top-status-display.children" in output and ids & {REQUEST_STORE["status"], INTERVAL["status"]}:
        lane = "status"
    else:
        return None, None
    detail = {}
    for i in inputs:
        if not isinstance(i, dict):
            continue
        if i.get("id") == REQUEST_STORE[lane]:
            v = i.get("value") or {}
            detail = {"seq": v.get("seq"), "reason": v.get("reason"), "stale": v.get("stale")}
        elif i.get("id") == INTERVAL[lane] and i.get("property") == "n_intervals":
            detail = {"n_intervals": i.get("value")}
    return lane, detail


def drive_leg(pw, label, base, args, redrive):
    state = {"armed": None, "fails": [], "reqs": []}
    lock = threading.Lock()

    def handler(route, request):
        lane, detail = classify(request.post_data)
        if lane is None:
            route.continue_()
            return
        now = time.time()
        with lock:
            state["reqs"].append({"t": now, "lane": lane, **detail})
            armed = state["armed"]
            fire = armed is not None and armed[0] == lane
            if fire:
                state["armed"] = None
                state["fails"].append({"t": now, "lane": lane, "kind": armed[1], **detail})
        if fire and armed[1] == "500":
            route.fulfill(status=500, content_type="text/plain", body="injected by 2026-10-10_pacer_failure_injection.py")
        elif fire:
            route.abort("failed")
        else:
            route.continue_()

    rec = {"label": label, "base": base, "served": served(base), "injections": [], "shim": bool(args.shim)}
    browser = pw.chromium.launch(headless=True)
    try:
        ctx = browser.new_context(viewport={"width": 1600, "height": 1000})
        if args.shim:
            ctx.add_init_script(script=f"window.__f058cfg = {json.dumps({'feed': SHIM_FEED[label], 'lane': INTERVAL['metrics']})};")
            ctx.add_init_script(script=_load("f058_census_v2_shim", "2026-10-04_f058_census_v2_shim.py").SHIM)
        # LANE 12-A3 VARIANT: the page's OWN view of every lane fetch (start time on page Date.now(), status or rejection).
        ctx.add_init_script(script=LANE12A3_FETCH_JS)
        page = ctx.new_page()
        page.route("**/_dash-update-component", handler)
        t_open = time.time()
        page.goto(base + "/dashboard/", wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(5000)
        redrive.ensure_no_modal(page)
        page.wait_for_timeout(int(max(args.settle - (time.time() - t_open), 0) * 1000))
        for lane, kind in args.schedule_items:
            inj = {"lane": lane, "kind": kind}
            inj["max_rtt_ms_before"] = page.evaluate("(k) => (window.__junPollPacerMaxRtt || {})[k] === undefined ? null : window.__junPollPacerMaxRtt[k]", REQUEST_STORE[lane])
            with lock:
                n_fails = len(state["fails"])
                state["armed"] = (lane, kind)
            t_arm = time.time()
            while time.time() - t_arm < 60:
                with lock:
                    if len(state["fails"]) > n_fails:
                        break
                page.wait_for_timeout(50)
            with lock:
                fired = len(state["fails"]) > n_fails
                if not fired:
                    state["armed"] = None
            if not fired:
                inj["verdict"] = "MISSED"
                rec["injections"].append(inj)
                continue
            fail = state["fails"][-1]
            inj["fail"] = fail
            page.wait_for_timeout(int(args.observe * 1000))
            with lock:
                after = [r for r in state["reqs"] if r["lane"] == lane and r["t"] > fail["t"]]
            inj["after"] = [dict(r, dt_s=round(r["t"] - fail["t"], 3)) for r in after]
            inj["gap_s"] = round(after[0]["t"] - fail["t"], 3) if after else None
            inj["next"] = inj["after"][0] if after else None
            if args.shim:
                # The shim stamps page records in ms since its own Date.now() at init (T0): convert to seconds after
                # the failure. Fires and lane changes are kept from the failure to the lane's next request.
                sh = page.evaluate("() => window.__f058v2 ? {t0: window.__f058v2.t0, installed: window.__f058v2.installed, fires: window.__f058v2.fires, lane: window.__f058v2.lane} : null")
                if sh and sh.get("installed"):
                    t_fail_ms = fail["t"] * 1000.0 - sh["t0"]
                    t_next_ms = (after[0]["t"] * 1000.0 - sh["t0"]) if after else t_fail_ms + args.observe * 1000.0
                    inj["fires_s"] = [round((f[0] - t_fail_ms) / 1000.0, 3) for f in sh["fires"] if t_fail_ms <= f[0] <= t_next_ms]
                    inj["lane_changes"] = [{"dt_s": round((c[0] - t_fail_ms) / 1000.0, 3), "before": c[1], "after": c[2], "actions": c[3]} for c in sh["lane"] if t_fail_ms - 5000 <= c[0] <= t_next_ms]
                else:
                    inj["fires_s"] = None
                    inj["shim_error"] = "shim not installed"
            rec["injections"].append(inj)
        rec["max_rtt_ms_end"] = page.evaluate("() => window.__junPollPacerMaxRtt || null")
        # LANE 12-A3 VARIANT: dump the page-side records for the time-base and failure-reach checks.
        rec["lane12A3_fetch"] = page.evaluate("() => window.__lane12A3fetch || null")
        rec["lane12A3_shim"] = page.evaluate("() => window.__f058v2 ? {t0: window.__f058v2.t0, req: window.__f058v2.req, lane: window.__f058v2.lane, fires: window.__f058v2.fires} : null")
    finally:
        browser.close()
    rec["requests"] = [dict(r, t=round(r["t"], 3)) for r in state["reqs"]]
    return rec


def judge(label_kind, inj):
    """Apply the fixed verdict rule. ``label_kind`` is 'pacer' or 'parent'."""
    if inj.get("verdict") == "MISSED":
        return "MISSED", None
    gap = inj.get("gap_s")
    if gap is None:
        return "DIFFERS", "no request after the failure"
    if label_kind == "pacer":
        rtt = inj.get("max_rtt_ms_before") or 0
        bound_s = min(STALE_CAP_MS, max(STALE_FLOOR_MS, STALE_RTT_FACTOR * rtt)) / 1000.0
        nxt = inj.get("next") or {}
        later = [r for r in inj.get("after", [])[1:]]
        ok_gap = bound_s - 1.0 <= gap <= bound_s + 3.0
        ok_stale = nxt.get("stale") is True
        ok_recovered = any(r.get("reason") == "tick" for r in later)
        why = f"bound {bound_s:.1f} s, gap {gap:.1f} s, next stale={nxt.get('stale')} reason={nxt.get('reason')}, later tick={ok_recovered}"
        return ("AS-PREDICTED" if (ok_gap and ok_stale and ok_recovered) else "DIFFERS"), why
    if inj["lane"] == "metrics" and inj["kind"] == "abort":
        return ("AS-PREDICTED" if 30.0 <= gap <= 41.0 else "DIFFERS"), f"gap {gap:.1f} s (watchdog window 30-41 s)"
    return ("AS-PREDICTED" if gap < 3.0 else "DIFFERS"), f"gap {gap:.1f} s (next tick, < 3 s)"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--leg", action="append", required=True, metavar="pacer|parent=URL")
    ap.add_argument("--settle", type=float, default=45.0)
    ap.add_argument("--observe", type=float, default=60.0)
    ap.add_argument("--adhoc-dir", default=str(HERE))
    ap.add_argument("--shim", action="store_true", help="install the F-058 census shim and record watchdog fires and lane changes (added after the first run)")
    ap.add_argument("--schedule", default=None, help="comma-separated lane/kind items replacing the default four (added after the first run)")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    if args.schedule:
        items = []
        for it in args.schedule.split(","):
            lane, _, kind = it.strip().partition("/")
            if lane not in REQUEST_STORE or kind not in ("500", "abort"):
                raise SystemExit(f"bad --schedule item {it!r}: lane metrics|status, kind 500|abort")
            items.append((lane, kind))
        args.schedule_items = tuple(items)
    else:
        args.schedule_items = SCHEDULE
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
            print(f"[{time.strftime('%H:%M:%S')}] {label} {url} serves {served(url)}", flush=True)
            rec = drive_leg(pw, label, url, args, redrive)
            for inj in rec["injections"]:
                inj["verdict"], inj["why"] = judge(label, inj)
                print(f"[{time.strftime('%H:%M:%S')}]   {label} {inj['lane']}/{inj['kind']}: {inj['verdict']} ({inj['why']})", flush=True)
            res["legs"].append(rec)
    res["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
    print(f"-> {args.out}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
