# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12a2.a3XwwV/bin/deps_diff.py
# Written by Lane 12-A2 (measurement re-creation, raw-evidence-first), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Diff two _dash-dependencies captures callback by callback (keyed by output); my own reader."""
import json
import sys
from collections import Counter

with open(sys.argv[1]) as fh:
    a = json.load(fh)
with open(sys.argv[2]) as fh:
    b = json.load(fh)


def key(cb):
    return cb["output"]


def norm(cb):
    return json.dumps(cb, sort_keys=True)


ca, cb_ = Counter(key(x) for x in a), Counter(key(x) for x in b)
print("dup outputs A:", [k for k, v in ca.items() if v > 1], "| dup outputs B:", [k for k, v in cb_.items() if v > 1])
A = {key(x): x for x in a}
B = {key(x): x for x in b}
only_a = sorted(set(A) - set(B))
only_b = sorted(set(B) - set(A))
common = sorted(set(A) & set(B))
changed = [k for k in common if norm(A[k]) != norm(B[k])]
print(f"A={len(a)} B={len(b)} | only in A: {len(only_a)} | only in B: {len(only_b)} | common: {len(common)} | changed: {len(changed)}")


def short(cb):
    return {"output": cb["output"], "inputs": [(i.get("id"), i.get("property")) for i in cb.get("inputs", [])], "state": [(i.get("id"), i.get("property")) for i in cb.get("state", [])], "clientside": bool(cb.get("clientside_function")), "pic": cb.get("prevent_initial_call")}


for k in only_a:
    print("ONLY A:", json.dumps(short(A[k])))
for k in only_b:
    print("ONLY B:", json.dumps(short(B[k])))
for k in changed:
    da, db = A[k], B[k]
    diffs = {f: (da.get(f), db.get(f)) for f in set(da) | set(db) if json.dumps(da.get(f), sort_keys=True) != json.dumps(db.get(f), sort_keys=True)}
    print("CHANGED:", k)
    for f, (x, y) in diffs.items():
        print("    ", f, "A=", json.dumps(x)[:400])
        print("    ", f, "B=", json.dumps(y)[:400])
# also check if any callback's clientside function source differs
cs_a = {key(x): x.get("clientside_function") for x in a if x.get("clientside_function")}
cs_b = {key(x): x.get("clientside_function") for x in b if x.get("clientside_function")}
print("clientside callbacks: A", len(cs_a), "B", len(cs_b))
