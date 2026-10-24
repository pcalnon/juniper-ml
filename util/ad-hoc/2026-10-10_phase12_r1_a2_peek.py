# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12a2.a3XwwV/bin/peek.py
# Written by Lane 12-A2 (measurement re-creation, raw-evidence-first), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Peek at a JSON transcript's structure: top-level keys, scalars, and list lengths (no long dumps)."""
import json
import sys


def summarize(v, depth=0, maxdepth=2):
    pad = "  " * depth
    if isinstance(v, dict):
        for k, x in v.items():
            if isinstance(x, (dict, list)) and depth < maxdepth:
                n = len(x)
                print(f"{pad}{k}: {type(x).__name__}[{n}]")
                if isinstance(x, dict):
                    summarize(x, depth + 1, maxdepth)
                elif x and isinstance(x[0], (dict,)):
                    print(f"{pad}  [0] keys: {list(x[0].keys())}")
                elif x:
                    s = json.dumps(x[0])
                    print(f"{pad}  [0]: {s[:200]}")
            else:
                s = json.dumps(x, default=str)
                print(f"{pad}{k}: {s[:300]}")
    elif isinstance(v, list):
        print(f"{pad}list[{len(v)}]")
        if v:
            print(f"{pad}[0]: {json.dumps(v[0])[:300]}")


for p in sys.argv[1:]:
    print("=====", p.rsplit("/", 1)[-1])
    with open(p) as fh:
        d = json.load(fh)
    summarize(d, 0, int(__import__("os").environ.get("PEEK_DEPTH", "2")))
