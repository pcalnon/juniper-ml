# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12a2.a3XwwV/bin/cadence_reader.py
# Written by Lane 12-A2 (measurement re-creation, raw-evidence-first), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Lane 12-A2's reader of the full-mode cadence transcript: my own fetch prediction (modulus 5) from the fields."""
import json
import statistics
import sys

M = 5
with open(sys.argv[1]) as fh:
    d = json.load(fh)
for leg in d["legs"]:
    rs = leg["requests"]
    print("=" * 90)
    print("LEG", leg["label"], leg["served"], "mode", leg["mode_before"], "->", leg["mode_during"], "n requests in window", len(rs))
    mine = []
    for r in rs:
        if "seq" in r:
            if r["reason"] == "extra":
                f, why = True, "switch(extra)"
            elif r["reason"] in ("tick", "stale") and r["seq"] % M == 0:
                f, why = True, "modulus"
            else:
                f, why = False, "skip"
        else:
            if any(str(c).startswith("metrics-panel-display-mode-store") for c in (r.get("changed") or [])):
                f, why = True, "switch(mode change)"
            elif r["n_intervals"] > 0 and r["n_intervals"] % M == 0:
                f, why = True, "modulus"
            else:
                f, why = False, "skip"
        mine.append((r, f, why))
    disagree = [(r.get("seq", r.get("n_intervals")), f, r["fetch"]) for r, f, _ in mine if f != r["fetch"]]
    print("  my prediction disagrees with recorded `fetch` on:", disagree)
    starts = [r["start_ms"] for r in rs]
    gaps = [b - a for a, b in zip(starts, starts[1:])]
    print(f"  cycle: n={len(gaps)} median={statistics.median(gaps):.1f} min={min(gaps):.1f} max={max(gaps):.1f}")
    fr = [r["rtt_ms"] for r, f, _ in mine if f]
    sk = [r["rtt_ms"] for r, f, _ in mine if not f]
    print(f"  fetch rtt: n={len(fr)} median={statistics.median(fr):.1f} min={min(fr):.1f} max={max(fr):.1f}")
    print(f"  skip  rtt: n={len(sk)} median={statistics.median(sk):.1f} min={min(sk):.1f} max={max(sk):.1f}")
    print(f"  ranges overlap: {not (min(fr) > max(sk) or max(fr) < min(sk))}; separation min(fetch)-max(skip) = {min(fr) - max(sk):.1f} ms")
    mod = [r["start_ms"] for r, f, why in mine if why == "modulus"]
    mg = [(b - a) / 1000 for a, b in zip(mod, mod[1:])]
    print(f"  modulus fetches at t_s {[r['t_s'] for r, f, why in mine if why == 'modulus']}")
    print(f"  full-refetch period: n={len(mg)} gaps={[round(x, 3) for x in mg]} median={statistics.median(mg):.3f} min={min(mg):.3f} max={max(mg):.3f}")
    sw = [r for r, f, why in mine if why.startswith("switch")]
    print(f"  switch request(s): {[(r.get('seq', r.get('n_intervals')), r['t_s'], r['rtt_ms']) for r in sw]}")
    print("  recorded:", {k: leg[k] for k in ("cycle_ms", "rtt_fetch_ms", "rtt_skip_ms", "full_refetch_period_s", "verdict")})
    # how many requests per modulus period on average
    print(f"  requests per modulus period (cycle x 5) = {statistics.median(gaps) * 5 / 1000:.1f} s")
