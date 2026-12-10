# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A3.NUjtl1/work/latency_probe.py
# Written by Lane 12-A3 (instrument adequacy), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/unused-local-variable: a binding nothing reads is gone or marked unread; py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Known answer for 2026-10-10_pacer_allow_arm_latency_drive.py's emulation: does CDP latency set as the drive sets it
(new_cdp_session(page) -> Network.enable -> Network.emulateNetworkConditions, BEFORE page.goto) reach the first
navigation's document request and the mount's callback requests? Three sequential browsers on one demo leg:
  before  latency L set before goto (the drive's order)
  none    latency 0
  after   latency L set only after goto + 3 s (a mutation: the drive's order broken)
Records each finished request's Playwright timing (responseEnd = loadingFinished - requestWillBeSent, ms).
Never posts anything; opens /dashboard/ only."""
import json, statistics, sys, time
from playwright.sync_api import sync_playwright

base = sys.argv[1].rstrip("/")
L = int(sys.argv[2])
out = sys.argv[3]
if any(p in base for p in (":8051", ":8202", ":8101")):
    raise SystemExit("never the trio's ports")


def run(pw, mode):
    recs = []
    browser = pw.chromium.launch(headless=True)
    try:
        ctx = browser.new_context(viewport={"width": 1600, "height": 1100})
        page = ctx.new_page()
        cdp = ctx.new_cdp_session(page)
        cdp.send("Network.enable")
        if mode == "before":
            cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": L, "downloadThroughput": -1, "uploadThroughput": -1})

        def on_finished(req):
            t = req.timing or {}
            kind = "document" if req.resource_type == "document" else ("callback" if "_dash-update-component" in req.url else ("dash-meta" if "/_dash-" in req.url else "other"))
            recs.append({"kind": kind, "url": req.url.replace(base, "")[:60], "startTime": t.get("startTime"), "responseStart": t.get("responseStart"), "responseEnd": t.get("responseEnd"), "t_py": time.time()})

        page.on("requestfinished", on_finished)
        page.goto(base + "/dashboard/", wait_until="domcontentloaded", timeout=120000)
        if mode == "after":
            page.wait_for_timeout(3000)
            cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": L, "downloadThroughput": -1, "uploadThroughput": -1})
        page.wait_for_timeout(15000)
    finally:
        browser.close()
    doc = [r for r in recs if r["kind"] == "document"]
    cb = [r["responseEnd"] for r in recs if r["kind"] == "callback" and isinstance(r["responseEnd"], (int, float)) and r["responseEnd"] >= 0]
    meta = [r for r in recs if r["kind"] == "dash-meta"]
    summary = {
        "mode": mode,
        "document": doc[:1],
        "dash_meta_first3": meta[:3],
        "callbacks": {"n": len(cb), "min": min(cb) if cb else None, "median": statistics.median(cb) if cb else None, "max": max(cb) if cb else None},
        "first_callbacks_responseEnd": [round(x, 1) for x in cb[:8]],
    }
    print(json.dumps(summary), flush=True)
    return {"summary": summary, "recs": recs}

res = {"base": base, "latency_ms": L, "runs": []}
with sync_playwright() as pw:
    for mode in ("before", "none", "after"):
        res["runs"].append(run(pw, mode))
with open(out, "w") as fh:
    json.dump(res, fh, indent=1)
