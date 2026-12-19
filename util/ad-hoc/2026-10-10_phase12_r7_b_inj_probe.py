# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 7 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R7B.YMiD9P/inj_probe.py
# Written by Lane 12-R7B (analysis review, adversarial, on round 6's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round7.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R7B: in the failure-injection transcripts, did any metrics-feeder answer on :8052/:8053 write the store?

Prints each leg's keys, one injection record's keys, and every key path whose name suggests output/props/store
writes, with value tallies.
"""
import json
import os
from collections import Counter

SCR = os.path.dirname(os.path.abspath(__file__))


def paths(o, p="$", out=None, depth=0):
    if out is None:
        out = Counter()
    if depth > 8:
        return out
    if isinstance(o, dict):
        for k, v in o.items():
            paths(v, f"{p}.{k}", out, depth + 1)
    elif isinstance(o, list):
        for v in o[:5000]:
            paths(v, f"{p}[]", out, depth + 1)
    else:
        out[p] += 1
    return out


for fn in ("2026-10-10_failure_injection.json", "2026-10-10_failure_injection_run2_shim.json"):
    with open(os.path.join(SCR, "ev", fn), encoding="utf-8") as f:
        d = json.load(f)
    print("==", fn)
    leg = d["legs"][0]
    print(" leg keys:", list(leg.keys()))
    inj = leg["injections"][0]
    print(" injection keys:", list(inj.keys()))
    pc = paths(d)
    for k, n in sorted(pc.items()):
        if any(s in k.lower() for s in ("prop", "output", "store", "wrote", "changed", "applied", "outputs")):
            print("  path", k, n)
