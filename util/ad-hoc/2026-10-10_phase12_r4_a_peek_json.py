# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 4 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R4A.B86lgL/bin/peek_json.py
# Written by Lane 12-R4A (measurement re-creation, on round 3's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round4.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Print a JSON file's structure: top-level keys with scalar values, list lengths, nested dict keys (depth 2).

usage: python3 -B peek_json.py <file> [<dotted.key> ...]
"""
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
                elif x and isinstance(x[0], dict):
                    print(f"{pad}  [0] keys: {list(x[0].keys())[:30]}")
            else:
                s = json.dumps(x)
                print(f"{pad}{k}: {s[:160]}")


path, *keys = sys.argv[1:]
with open(path) as fh:
    d = json.load(fh)
if not keys:
    summarize(d)
for k in keys:
    v = d
    for part in k.split("."):
        v = v[int(part)] if isinstance(v, list) else v[part]
    print(f"== {k}")
    print(json.dumps(v, indent=1)[:4000])
