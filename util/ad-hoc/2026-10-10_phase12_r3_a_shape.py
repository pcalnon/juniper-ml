# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 3 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R3A.LICwzA/bin/shape.py
# Written by Lane 12-R3A (measurement re-creation, on round 2's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round3.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Print the shape of a JSON file: keys, list lengths, scalar samples, to a depth."""
import json
import sys

def shape(o, d=0, maxd=4, name="$"):
    pad = "  " * d
    if isinstance(o, dict):
        print(f"{pad}{name}: dict({len(o)})")
        if d < maxd:
            for k, v in o.items():
                shape(v, d + 1, maxd, k)
    elif isinstance(o, list):
        print(f"{pad}{name}: list({len(o)})")
        if o and d < maxd:
            shape(o[0], d + 1, maxd, "[0]")
    else:
        s = repr(o)
        print(f"{pad}{name}: {s[:140]}")

with open(sys.argv[1]) as fh:
    data = json.load(fh)
shape(data, maxd=int(sys.argv[2]) if len(sys.argv) > 2 else 4)
