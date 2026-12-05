# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12a2.a3XwwV/bin/allow_reader.py
# Written by Lane 12-A2 (measurement re-creation, raw-evidence-first), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Lane 12-A2's own reader of the allow-arm latency drive transcript (rule re-implemented, not imported)."""
import json
import statistics
import sys
from collections import Counter

with open(sys.argv[1]) as fh:
    d = json.load(fh)
print("args:", d["args"], "| started", d.get("started_utc"), "finished", d.get("finished_utc"))
for leg in d["legs"]:
    print("=" * 100)
    print("LEG", leg["label"], leg["base"], "served", leg.get("served"))
    print("  flag_on", leg.get("flag_on"), "| start", leg.get("start"), "| server_before_page", leg.get("server_before_page"), "| stop", leg.get("stop"), "| flag_off", leg.get("flag_off"), "| page_open_utc", leg.get("page_open_utc"))
    A, D = leg["allow_samples"], leg["deny_samples"]
    print(f"  allow samples {len(A)}, deny samples {len(D)}")
    for name, S in (("allow", A), ("deny", D)):
        c = Counter((s["button_disabled"], s["status_text"], s["is_running"], s["flag"]) for s in S)
        print(f"  {name}: (disabled, bar, is_running, flag) -> counts {dict(c)}")
        print(f"     step texts first/last: {S[0]['step_text'] if S else None!r} / {S[-1]['step_text'] if S else None!r}; t_s first/last {S[0]['t_s'] if S else None}/{S[-1]['t_s'] if S else None}")
    live = [s for s in A if s["is_running"] and s["flag"]]
    enabled_live = [s for s in live if s["button_disabled"] is False]
    enabled_any = [s for s in A if s["button_disabled"] is False]
    if enabled_live:
        allow = "LANDS"
    elif live and len(live) == len(A):
        allow = "NEVER"
    else:
        allow = "VOID"
    deny = "N/A" if allow != "LANDS" else ("RETURNS" if any(s["button_disabled"] is True for s in D) else "STUCK")
    running = [s for s in A if s["is_running"]]
    bar = "APPLIES" if any(s["status_text"] not in ("Stopped", None) for s in running) else "FROZEN"
    print(f"  MY verdicts: ALLOW={allow} DENY={deny} BAR={bar}; first enabled live sample t_s={enabled_live[0]['t_s'] if enabled_live else None}; enabled samples (live)={len(enabled_live)} (any)={len(enabled_any)} of {len(A)}")
    print(f"  deny first disabled t_s={next((s['t_s'] for s in D if s['button_disabled'] is True), None)}; deny enabled samples={sum(1 for s in D if s['button_disabled'] is False)}")
    # bar texts in order of change
    seq = []
    for s in A + D:
        if not seq or seq[-1][1] != s["status_text"]:
            seq.append((s["t_s"], s["status_text"]))
    print("  bar text changes (t_s, text) over allow+deny (t resets at deny):", seq[:20])
    dseq = []
    for s in A + D:
        if not dseq or dseq[-1][1] != s["button_disabled"]:
            dseq.append((s["t_s"], s["button_disabled"]))
    print("  button changes:", dseq[:20])
    print("  recorded verdicts:", leg.get("verdicts"))
    rt = leg.get("status_bar_round_trips") or []
    ends = [r["response_end_ms"] for r in rt if isinstance(r.get("response_end_ms"), (int, float)) and r["response_end_ms"] >= 0]
    bad = [r for r in rt if not (isinstance(r.get("response_end_ms"), (int, float)) and r["response_end_ms"] >= 0)]
    print(f"  round trips: records={len(rt)} valid={len(ends)} invalid={len(bad)} median={statistics.median(ends) if ends else None} min={min(ends) if ends else None} max={max(ends) if ends else None}")
    if ends:
        n = len(ends)
        thirds = [ends[: n // 3], ends[n // 3: 2 * n // 3], ends[2 * n // 3:]]
        print("   trend by thirds (median):", [round(statistics.median(x), 1) for x in thirds if x], "| first 5:", [round(x) for x in ends[:5]], "| last 5:", [round(x) for x in ends[-5:]])
        ts = [r["t"] for r in rt]
        g = [round(b - a, 3) for a, b in zip(ts, ts[1:])]
        print("   inter-finish gaps: median", statistics.median(g) if g else None, "min", min(g) if g else None, "max", max(g) if g else None)
    print("  recorded round_trip_ms:", leg.get("round_trip_ms"))
