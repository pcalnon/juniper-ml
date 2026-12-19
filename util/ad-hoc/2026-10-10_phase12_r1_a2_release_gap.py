# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 1 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12a2.a3XwwV/bin/release_gap.py
# Written by Lane 12-A2 (measurement re-creation, raw-evidence-first), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round1.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Parent demo leg: for each lane release (true->false, innermost/first record per ms-cluster), the delay to the next A,
and which requests were open at the release.  Tests whether 255093 is an outlier."""
import json
import statistics
import sys

with open(sys.argv[1]) as fh:
    d = json.load(fh)
raw = d["raw"]
req = raw["req"]
lane = raw["lane"]
# releases: records with before True, after False; cluster duplicates within 3 ms
rel = sorted(t for t, b, a, ty in lane if b is True and a is False)
clusters = []
for t in rel:
    if clusters and t - clusters[-1][-1] <= 3:
        clusters[-1].append(t)
    else:
        clusters.append([t])
starts = [c[0] for c in clusters]
A = sorted((t, rid) for t, k, rid, p in req if k == "A")
W = {rid: t for t, k, rid, p in req if k == "W"}
ends = {}
for t, k, rid, p in req:
    if k in ("A", "X") and rid not in ends:
        ends[rid] = (t, k)
delays = []
rows = []
import bisect
At = [a[0] for a in A]
for s in starts:
    i = bisect.bisect_left(At, s)
    nxt = A[i] if i < len(A) else None
    open_now = [rid for rid, tw in W.items() if tw <= s and (rid not in ends or ends[rid][0] > s)]
    dl = nxt[0] - s if nxt else None
    delays.append(dl)
    rows.append((s, nxt, dl, open_now))
ds = sorted(x for x in delays if x is not None)
print("releases:", len(starts), "delay to next A: median", statistics.median(ds), "p90", ds[int(len(ds) * 0.9)], "max", ds[-1], "min", ds[0])
print("top 8 delays:", sorted(((r[2], r[0], r[1], r[3]) for r in rows if r[2] is not None), reverse=True)[:8])
print("releases with no request open:", [(r[0], r[1]) for r in rows if not r[3]][:10])
print("releases with >1 request open:", [(r[0], r[3]) for r in rows if len(r[3]) > 1][:10])
for r in rows:
    if 250000 <= r[0] <= 258000:
        print("  ", r)
