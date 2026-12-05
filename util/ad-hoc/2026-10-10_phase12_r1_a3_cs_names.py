# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A3.NUjtl1/work/cs_names.py
# Written by Lane 12-A3 (instrument adequacy), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Compare inline clientside functions' sha256 names (dash: function_name = sha256(js source)) between captures."""
import json, sys


def key(e):
    return json.dumps({"o": str(e["output"]).split("@")[0], "i": [(d["id"], d["property"]) for d in e["inputs"]], "s": [(d["id"], d["property"]) for d in e.get("state", [])]}, sort_keys=True)


def cs(path):
    out = {}
    with open(path) as fh:
        entries = json.load(fh)
    for e in entries:
        f = e.get("clientside_function")
        if f:
            out.setdefault(key(e), []).append(f.get("function_name"))
    return out

a, b = cs(sys.argv[1]), cs(sys.argv[2])
print("clientside callbacks:", len(a), len(b))
same = diff = 0
for k in sorted(set(a) & set(b)):
    if sorted(a[k]) == sorted(b[k]):
        same += 1
    else:
        diff += 1
        print("JS DIFFERS:", k[:200], a[k], b[k])
print("same JS", same, "different JS", diff, "only in first", len(set(a) - set(b)), "only in second", len(set(b) - set(a)))
for k in sorted(set(b) - set(a)):
    print("  only second:", k[:160], [x[:12] for x in b[k]])
for k in sorted(set(a) - set(b)):
    print("  only first:", k[:160], [x[:12] for x in a[k]])
