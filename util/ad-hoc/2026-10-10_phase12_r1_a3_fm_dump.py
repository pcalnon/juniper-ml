# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A3.NUjtl1/work/fm_dump.py
# Written by Lane 12-A3 (instrument adequacy), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
import json, sys
with open(sys.argv[1]) as fh:
    d = json.load(fh)
print("args", d["args"])
for leg in d["legs"]:
    print("== leg", leg["label"], leg["served"], "verdict", leg.get("verdict"), "mode_before", leg.get("mode_before"), "mode_during", leg.get("mode_during"))
    print("   switch_ms", leg["switch_ms"], "cycle", leg["cycle_ms"], "fetch rtt", leg["rtt_fetch_ms"], "skip rtt", leg["rtt_skip_ms"], "period", leg["full_refetch_period_s"])
    for r in leg["requests"]:
        cnt = r.get("seq", r.get("n_intervals"))
        print(f"   t={r['t_s']:8.3f} cnt={cnt} reason={r.get('reason')} stale={r.get('stale')} changed={r.get('changed')} fetch={r['fetch']} rtt={r['rtt_ms']:.1f}")
