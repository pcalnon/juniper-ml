# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12A3.NUjtl1/work/full_diff.py
# Written by Lane 12-A3 (instrument adequacy), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""A full-fidelity diff of two _dash-dependencies captures: every output kept (each @hash stripped, not truncated),
Inputs, States, running, prevent_initial_call, and the clientside function's sha256 name."""
import collections, json, re, sys

HASH = re.compile(r"@[0-9a-f]{64}")


def norm(entries):
    out = []
    for e in entries:
        out.append(json.dumps({
            "o": HASH.sub("", str(e["output"])),
            "i": [(d["id"], d["property"]) for d in e["inputs"]],
            "s": [(d["id"], d["property"]) for d in e.get("state", [])],
            "r": e.get("running"),
            "pic": e.get("prevent_initial_call"),
            "cs": (e.get("clientside_function") or {}).get("function_name"),
        }, sort_keys=True))
    return collections.Counter(out)

with open(sys.argv[1]) as fh:
    a = norm(json.load(fh))
with open(sys.argv[2]) as fh:
    b = norm(json.load(fh))
gone = a - b
new = b - a
print(f"first={sum(a.values())} second={sum(b.values())} removed={sum(gone.values())} added={sum(new.values())}")
for k in gone:
    print("-", k[:300])
for k in new:
    print("+", k[:300])
