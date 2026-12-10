# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12a2.a3XwwV/bin/inj_early.py
# Written by Lane 12-A2 (measurement re-creation, raw-evidence-first), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Pacer leg: per lane, every request before the first injection, with the gap to the next request of the lane."""
import json
import sys

with open(sys.argv[1]) as fh:
    d = json.load(fh)
label = sys.argv[2] if len(sys.argv) > 2 else "pacer"
for leg in d["legs"]:
    if leg["label"] != label:
        continue
    reqs = leg["requests"]
    t0 = min(r["t"] for r in reqs)
    first_fail = min(inj["fail"]["t"] for inj in leg["injections"] if inj.get("fail"))
    print("leg", label, "t0 (first lane request) =", t0, "first fail at +%.3f s" % (first_fail - t0))
    for ln in ("metrics", "status"):
        rs = [r for r in reqs if r["lane"] == ln]
        print(" lane", ln)
        for a, b in zip(rs, rs[1:] + [None]):
            if a["t"] > first_fail + 0.01:
                break
            gap = round(b["t"] - a["t"], 3) if b else None
            print(f"   +{a['t'] - t0:7.3f}s seq={a.get('seq', a.get('n_intervals'))} reason={a.get('reason')} stale={a.get('stale')} -> next gap {gap}")
