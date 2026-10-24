# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A3.NUjtl1/work/at_check.py
# Written by Lane 12-A3 (instrument adequacy), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
import json, sys, collections
for p in sys.argv[1:]:
    with open(p) as fh:
        deps = json.load(fh)
    trunc = [str(e["output"]) for e in deps if "@" in str(e["output"]) and str(e["output"]).split("@", 1)[1].find("...") != -1]
    keys = collections.Counter(json.dumps({"o": str(e["output"]).split("@")[0], "i": [(d["id"], d["property"]) for d in e["inputs"]], "s": [(d["id"], d["property"]) for d in e.get("state", [])], "r": bool(e.get("running"))}, sort_keys=True) for e in deps)
    dup = {k: v for k, v in keys.items() if v > 1}
    print(p.split("/")[-1], "n", len(deps), "outputs truncated by split('@')[0]:", len(trunc), "| normalised keys occurring >1:", len(dup))
    for t in trunc[:5]:
        print("   trunc:", t[:200])
    for k, v in list(dup.items())[:5]:
        print("   dup x%d:" % v, k[:200])
