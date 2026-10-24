#!/usr/bin/env python3
# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 6 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R6B.kagHIq/census_props.py
# Written by Lane 12-R6B (analysis review, adversarial, on round 5's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round6.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens; py/unused-global-variable: a module-level binding nothing reads is gone),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Per census transcript: the A records' props distribution, and which answers carried props (and when)."""
import collections
import json
import os
import sys

D = sys.argv[1]
for f in sorted(os.listdir(D)):
    if not f.startswith("reports__e2e-canopy-2026-09-02__pacer-merged-live__f058-census"):
        continue
    with open(os.path.join(D, f)) as fh:
        d = json.load(fh)
    raw = d["raw"]
    recs = {}
    for t, kind, rid, props in raw["req"]:
        r = recs.setdefault(rid, {"tW": None, "end": None, "tEnd": None, "props": None})
        if kind == "W":
            if r["tW"] is None:
                r["tW"] = t
        elif kind == "R":
            continue
        elif r["end"] is None:
            r["end"], r["tEnd"], r["props"] = kind, t, props
    ends = collections.Counter(r["end"] for r in recs.values())
    ans = [r for r in recs.values() if r["end"] == "A"]
    pd = collections.Counter(r["props"] for r in ans)
    print(f.split("__")[-1], "served", d.get("served_sha", "")[:8], "canopy", d.get("canopy"))
    print("   ends:", dict(ends), " answered props distribution:", dict(sorted(pd.items())))
    first = min((r["tW"] for r in recs.values() if r["tW"] is not None), default=None)
    print("   answers with props:", [(rid, r["tW"], r["props"]) for rid, r in sorted(recs.items()) if r["end"] == "A" and r["props"]][:12])
    print("   first tW", first, "triggers", [t.get("name") if isinstance(t, dict) else t for t in d.get("triggers", [])][:6])
