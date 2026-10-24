# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12a2.a3XwwV/bin/census_totals_mine.py
# Written by Lane 12-A2 (measurement re-creation, raw-evidence-first), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Totals across census transcripts with my own fold (census_reader.fold/window)."""
import importlib.util
import json
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("cr", Path(__file__).with_name("census_reader.py"))
cr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cr)

tot = {"answered": 0, "evicted": 0, "open": 0, "scored": 0, "scored_ev": 0, "requests": 0}
for p in sys.argv[1:]:
    with open(p) as fh:
        d = json.load(fh)
    recs, order, kinds, anomalies = cr.fold(d["raw"]["req"])
    A = sum(1 for r in recs.values() if r["end"] == "A")
    X = sum(1 for r in recs.values() if r["end"] == "X")
    O = sum(1 for r in recs.values() if r["end"] is None)
    wins = [d["baseline_window_ms"]]
    W = d["args"]["window"] * 1000
    for tr in d["triggers"]:
        if "t_ms" in tr:
            wins.append([tr["t_ms"], tr["t_ms"] + W])
    wins.append(d["idle_window_ms"])
    sc = sev = 0
    for lo, hi in wins:
        st = cr.window(recs, lo, hi, None)
        sc += st["resolved"]
        sev += st["evicted"]
    print(f"{Path(p).name}: served={d.get('served_sha', '')[:12]} requests={len(recs)} answered={A} evicted={X} open={O} scored={sc} scored_evicted={sev} kinds={dict(kinds)} triggers={[(t['name'], t.get('stats', {}).get('verdict', t.get('verdict'))) for t in d['triggers']]}")
    tot["answered"] += A
    tot["evicted"] += X
    tot["open"] += O
    tot["scored"] += sc
    tot["scored_ev"] += sev
    tot["requests"] += len(recs)
print("TOTAL", tot)
