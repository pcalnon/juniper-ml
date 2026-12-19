# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 3 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R3A.LICwzA/bin/inflight.py
# Written by Lane 12-R3A (measurement re-creation, on round 2's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round3.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""List requests in flight longer than a threshold within a window, from a census v2 JSON's raw.req (W = watched entry, A = answer)."""
import json
import sys

with open(sys.argv[1]) as fh:
    d = json.load(fh)
lo, hi = float(sys.argv[2]), float(sys.argv[3])
thr = float(sys.argv[4]) if len(sys.argv) > 4 else 1500.0
w, a = {}, {}
for t, kind, n, extra in d["raw"]["req"]:
    if kind == "W":
        w.setdefault(n, t)
    elif kind == "A":
        a.setdefault(n, t)
rows = []
for n, t in w.items():
    end = a.get(n)
    if end is None:
        continue
    dur = end - t
    # overlap of [t + thr, end] with [lo, hi]
    if dur > thr and end > lo and t < hi:
        rows.append((n, t, end, dur, dur - thr))
print("requests in flight >", thr, "ms overlapping", lo, hi)
for r in rows:
    print("  req %d: W %d -> A %d, in flight %d ms, past threshold for %d ms; past-threshold span [%d, %d]" % (r[0], r[1], r[2], r[3], r[4], r[1] + thr, r[2]))
durs = sorted(((a[n] - t), n) for n, t in w.items() if n in a and lo <= t <= hi)
print("longest in window:", durs[-5:])
print("unanswered W:", [n for n in w if n not in a][:10])
