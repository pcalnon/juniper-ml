# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 10 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R10B.BoAldf/bin/peek_json.py
# Written by Lane 12-R10B (analysis review, adversarial, on round 9's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round10.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Print a JSON file's structure: keys, list lengths, and short scalar values, to a given depth."""
import json
import sys


def walk(obj, depth, maxdepth, prefix=""):
    pad = "  " * depth
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, (dict, list)):
                n = len(v)
                print(f"{pad}{prefix}{k}: {type(v).__name__}[{n}]")
                if depth < maxdepth:
                    walk(v, depth + 1, maxdepth)
            else:
                s = repr(v)
                print(f"{pad}{prefix}{k}: {s[:200]}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj[:3]):
            if isinstance(v, (dict, list)):
                print(f"{pad}[{i}]: {type(v).__name__}[{len(v)}]")
                if depth < maxdepth:
                    walk(v, depth + 1, maxdepth)
            else:
                print(f"{pad}[{i}]: {repr(v)[:200]}")
        if len(obj) > 3:
            print(f"{pad}... ({len(obj)} items)")


with open(sys.argv[1], encoding="utf-8") as fh:
    data = json.load(fh)
walk(data, 0, int(sys.argv[2]) if len(sys.argv) > 2 else 2)
