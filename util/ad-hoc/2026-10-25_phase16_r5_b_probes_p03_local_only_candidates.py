# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5B (adversarial on round 4's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p03_local_only_candidates.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R5B p03: from p02's census, list the cited commits that no remote-tracking ref or tag reaches on this host
(local-only candidates), in juniper-ml and in canopy, with the ledger lines that cite them and whether A6 (parent
handoff lines 288-307) names them. Also print the NOT-HERE tokens with their citing lines, for a reading by hand.

Usage: python3 -I p03_local_only_candidates.py <lane_dir>
"""
import sys
from pathlib import Path

d = Path(sys.argv[1])
ml_rt = set((d / "ml_revlist_remotes_tags.txt").read_text().split())
cp_rt = set((d / "canopy_log_remotes_tags.txt").read_text().split())
cp_all = set((d / "canopy_log_all.txt").read_text().split()) | set((d / "canopy_log_reflog.txt").read_text().split())
ml_full = {}
for line in (d / "ml_catfile.txt").read_text().splitlines():
    p = line.split()
    if len(p) == 3 and p[1] == "commit":
        ml_full[p[0][:7]] = ml_full.get(p[0][:7], []) + [p[0]]
parent = (d / "ext" / "parent_handoff.md").read_text(encoding="utf-8").splitlines()
a6 = "\n".join(parent[287:307])
rows = [line.split("\t") for line in (d / "holder_census.tsv").read_text(encoding="utf-8").splitlines()]
print("== local-only candidates (no remote/tag reaches them) ==")
for t, s, w in rows:
    full = None
    if s.startswith("ML-"):
        for f in ml_full.get(t[:7], []):
            if f.startswith(t):
                full = f
        if full and full not in ml_rt:
            print("ML", s, t, full, "A6" if t in a6 else "-", w[:150])
    elif s.startswith("CANOPY-"):
        fulls = [x for x in cp_all if x.startswith(t)]
        for f in fulls:
            if f not in cp_rt:
                print("CANOPY", s, t, f, "A6" if t in a6 else "-", w[:150])
print("== NOT-HERE tokens ==")
for t, s, w in rows:
    if s == "NOT-HERE":
        print(t, "A6" if t in a6 else "-", w[:150])
