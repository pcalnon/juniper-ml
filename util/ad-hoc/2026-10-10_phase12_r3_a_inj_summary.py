# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 3 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R3A.LICwzA/bin/inj_summary.py
# Written by Lane 12-R3A (measurement re-creation, on round 2's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round3.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Summarize failure injections: per leg, per injection, next request gap (any reason), next stale gap, next tick gap."""
import json
import sys

for f in sys.argv[1:]:
    with open(f) as fh:
        d = json.load(fh)
    print("##", f.rsplit("/", 1)[-1], "started", d.get("started_utc"), "finished", d.get("finished_utc"))
    print("   args", {k: v for k, v in d["args"].items() if k not in ("adhoc_dir",)})
    for leg in d["legs"]:
        print("== leg", leg["label"], (leg.get("served") or {}).get("git_sha", "")[:8], "keys", sorted(leg.keys()))
        for i, inj in enumerate(leg["injections"]):
            after = inj.get("after") or []
            first = after[0]["dt_s"] if after else None
            stale = next((a["dt_s"] for a in after if a.get("reason") == "stale"), None)
            tick = next((a["dt_s"] for a in after if a.get("reason") == "tick"), None)
            extra = {k: v for k, v in inj.items() if k not in ("after", "fail", "next")}
            print(f"  inj{i} lane={inj['lane']:7s} kind={inj['kind']:5s} first_after={first} stale={stale} tick={tick} gap_s={inj.get('gap_s')} n_after={len(after)}")
            print("      fail", inj.get("fail"))
            print("      extra", extra)
