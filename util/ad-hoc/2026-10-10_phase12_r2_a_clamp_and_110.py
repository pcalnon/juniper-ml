# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 2 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R2A.LFK2b7/bin/clamp_and_110.py
# Written by Lane 12-R2A (measurement re-creation, on round 1's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round2.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""My own reads of: the requests in flight when each census's Apply clamp was set (gate write of true), when they
ended, and when the lane was next enabled; and the parent demo census's requests 108-111 with every lane change, fire
and gate write between 250 s and 256 s."""
import json
import sys

base = sys.argv[1]
for f in ("f058-census-25c5c887-run1.json", "f058-census-25c5c887-run2.json", "f058-census-demo-training-merge-25c5c887.json", "f058-census-4f69524b-control.json"):
    with open(f"{base}/{f}") as fh:
        d = json.load(fh)
    raw = d["raw"]
    reqs = {}
    for t, k, rid, _p in raw["req"]:
        r = reqs.setdefault(rid, {"W": None, "end": None, "tEnd": None})
        if k == "W" and r["W"] is None:
            r["W"] = t
        elif k in ("A", "X") and r["end"] is None:
            r["end"], r["tEnd"] = k, t
    sets = [g[0] for g in raw["gate"] if g[2] is True]
    inner = sorted((t, a) for t, b, a, ty in raw["lane"] if ty in ("", "SET_LAYOUT"))
    for s in sets:
        infl = [(rid, r["W"], r["end"], r["tEnd"], round((r["tEnd"] - s) / 1000, 3) if r["tEnd"] else None) for rid, r in reqs.items() if r["W"] is not None and r["W"] <= s and (r["tEnd"] is None or r["tEnd"] > s)]
        next_en = next((t for t, a in inner if t > s and a is False), None)
        rel_gate = next((g[0] for g in raw["gate"] if g[0] > s and g[2] is False), None)
        lane_changes_between = [(t, a) for t, a in inner if s <= t <= (next_en or s)]
        print(f"{f}: clamp set (gate true) @{s}; in flight {infl}; lane next enabled @{next_en} ({(next_en - s) / 1000 if next_en else None} s after the set); next gate false @{rel_gate}; innermost lane changes set..enable {lane_changes_between}")

with open(f"{base}/f058-census-demo-training-parent-4f69524b.json") as fh:
    d = json.load(fh)
raw = d["raw"]
for t, k, rid, p in raw["req"]:
    if rid in (108, 109, 110, 111):
        print("  req", t, k, rid, p)
inner = sorted((t, b, a, ty) for t, b, a, ty in raw["lane"] if ty in ("", "SET_LAYOUT"))
print("  innermost lane changes 249000-256000:", [(t, b, a) for t, b, a, ty in inner if 249000 <= t <= 256000])
print("  fires:", raw["fires"])
print("  gate writes 245000-260000:", [g for g in raw["gate"] if 245000 <= g[0] <= 260000])
print("  T-tab:", [(tr["name"], tr.get("t_ms"), tr.get("took"), tr.get("clicks_ms"), tr.get("open_request")) for tr in d["triggers"]])
