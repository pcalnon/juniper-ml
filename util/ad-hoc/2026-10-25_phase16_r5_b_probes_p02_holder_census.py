# Archived 2026-10-25: Phase 16 review, round 5, Lane 16P-R5B (adversarial on round 4's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p02_holder_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R5B p02: for every hex token cited in the five documents, classify it in juniper-ml (by git cat-file output)
and in juniper-canopy (by membership of `git log --all` and `git log --reflog` lists), and report the commits that are
held by a reflog alone, or by nothing, in either repo.

Usage: python3 -I p02_holder_census.py <lane_dir>
"""
import sys
from pathlib import Path

d = Path(sys.argv[1])
where = {}
for line in (d / "cited_tokens_where.tsv").read_text(encoding="utf-8").splitlines():
    t, w = line.split("\t", 1)
    where[t] = w
ml_all = set((d / "ml_revlist_all.txt").read_text().split())
ml_ref = set((d / "ml_revlist_reflog.txt").read_text().split())
cp_all = (d / "canopy_log_all.txt").read_text().split()
cp_ref = (d / "canopy_log_reflog.txt").read_text().split()
cp_all_set, cp_ref_set = set(cp_all), set(cp_ref)

ml = {}
for line in (d / "ml_catfile.txt").read_text().splitlines():
    parts = line.split()
    if len(parts) == 3:
        ml[parts[0]] = parts[1]
# map token -> juniper-ml (sha, type)
tok_ml = {}
for t in where:
    for sha, typ in ml.items():
        if sha.startswith(t):
            tok_ml[t] = (sha, typ)
            break


def prefix_hits(t, pool):
    return [s for s in pool if s.startswith(t)]


rows = []
for t in sorted(where):
    if t in tok_ml and tok_ml[t][1] == "commit":
        sha = tok_ml[t][0]
        a, r = sha in ml_all, sha in ml_ref
        state = "ML-REF" if a else ("ML-REFLOG-ONLY" if r else "ML-NO-HOLDER")
        rows.append((t, state, where[t]))
        continue
    ca = prefix_hits(t, cp_all_set)
    cr = prefix_hits(t, cp_ref_set)
    if ca:
        rows.append((t, "CANOPY-REF", where[t]))
    elif cr:
        rows.append((t, "CANOPY-REFLOG-ONLY", where[t]))
    elif t in tok_ml:
        rows.append((t, "ML-" + tok_ml[t][1].upper(), where[t]))
    else:
        rows.append((t, "NOT-HERE", where[t]))

counts = {}
for _t, s, _w in rows:
    counts[s] = counts.get(s, 0) + 1
print("counts:", counts)
for t, s, w in rows:
    if s in ("ML-REFLOG-ONLY", "ML-NO-HOLDER", "CANOPY-REFLOG-ONLY"):
        print(s, t, w[:160])
with (d / "holder_census.tsv").open("w", encoding="utf-8") as fh:
    for t, s, w in rows:
        fh.write(f"{t}\t{s}\t{w}\n")
