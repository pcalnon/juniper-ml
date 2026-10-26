#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6B (adversarial on round 5's changes, the provenance refs, the trio and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p02_classify.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6B probe p02: classify every cited hex token by where each repository holds it.

Inputs (../out/): p01_tokens.tsv; ml_catfile.txt (cat-file --batch-check over the tokens);
ml_revlist_{all,remotes_tags,branches,reflog}.txt; cn_resolved.txt (canopy log --no-walk
--ignore-missing --stdin over the tokens); cn_revlist_{all,remotes_tags,branches,reflog}.txt.

For each token resolving to a commit, prints the repository and its class:
  REMOTE   reachable from a remote-tracking ref or a tag
  BRANCH   reachable from a local branch, not from a remote or tag
  OTHERREF reachable from --all (worktree HEADs, stash, other refs) but not a branch/remote/tag
  REFLOG   reachable from reflogs alone
  DANGLING the object exists but nothing above reaches it
Output: ../out/p02_classes.tsv and a summary on stdout of every non-REMOTE commit.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "out"


def lines(name):
    with open(OUT / name, encoding="utf-8") as fh:
        return [ln.strip() for ln in fh if ln.strip()]


tokens = {}
for ln in lines("p01_tokens.tsv"):
    t, n, cites = ln.split("\t")
    tokens[t] = cites.split(",")

ml_commit = {}
for ln in lines("ml_catfile.txt"):
    parts = ln.split()
    if len(parts) >= 2 and parts[1] == "commit":
        ml_commit[parts[0]] = True
ml_sets = {k: set(lines(f"ml_revlist_{k}.txt")) for k in ("all", "remotes_tags", "branches", "reflog")}
cn_resolved = set(lines("cn_resolved.txt"))
cn_sets = {k: set(lines(f"cn_revlist_{k}.txt")) for k in ("all", "remotes_tags", "branches", "reflog")}


def klass(full, sets):
    if full in sets["remotes_tags"]:
        return "REMOTE"
    if full in sets["branches"]:
        return "BRANCH"
    if full in sets["all"]:
        return "OTHERREF"
    if full in sets["reflog"]:
        return "REFLOG"
    return "DANGLING"


rows = []
for t in sorted(tokens):
    ml_full = [f for f in ml_commit if f.startswith(t)]
    cn_full = [f for f in cn_resolved if f.startswith(t)]
    for f in ml_full:
        rows.append((t, "juniper-ml", f, klass(f, ml_sets), tokens[t]))
    for f in cn_full:
        rows.append((t, "canopy", f, klass(f, cn_sets), tokens[t]))
    if len(ml_full) > 1 or len(cn_full) > 1:
        print("AMBIGUOUS", t, ml_full, cn_full)

with open(OUT / "p02_classes.tsv", "w", encoding="utf-8") as fh:
    for t, repo, f, k, cites in rows:
        fh.write(f"{t}\t{repo}\t{f}\t{k}\t{','.join(cites)}\n")

from collections import Counter
print("commits resolved:", Counter(r[1] for r in rows))
print("classes:", Counter((r[1], r[3]) for r in rows))
print()
for t, repo, f, k, cites in rows:
    if k != "REMOTE":
        short = ",".join(cites[:6]) + (" …" if len(cites) > 6 else "")
        print(f"{repo:10} {k:8} {f[:12]} {short}")
unresolved = [t for t in tokens if not any(r[0] == t for r in rows)]
print()
print("tokens resolving in neither repository:", len(unresolved))
