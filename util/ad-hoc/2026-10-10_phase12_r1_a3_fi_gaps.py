# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A3.NUjtl1/work/fi_gaps.py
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
for leg in d["legs"]:
    if leg["label"] != "pacer":
        continue
    reqs = leg["requests"]
    t_first = reqs[0]["t"]
    first_fail = min(i["fail"]["t"] for i in leg["injections"] if "fail" in i)
    for lane in ("metrics", "status"):
        rs = [r for r in reqs if r["lane"] == lane]
        print(f"== {lane}: first request at +0.0 (page-relative to the first lane request of the leg: {rs[0]['t'] - t_first:.1f} s)")
        for a, b in zip(rs, rs[1:]):
            if a["t"] >= first_fail:
                break
            print(f"   seq {a.get('seq')} ({a.get('reason')}) at {a['t'] - t_first:6.1f} s -> next gap {b['t'] - a['t']:5.1f} s")
