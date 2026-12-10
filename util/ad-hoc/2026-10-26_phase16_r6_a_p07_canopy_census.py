#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 6, Lane 16P-R6A (replay and re-derivation of round 5's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p07_canopy_census.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R6A probe 07: classify every hex token a markdown file cites against canopy's reachability sets.

Usage: p07_canopy_census.py <file> <refs.txt> <all.txt> <reflog.txt> [--tokens-out <path>]
  refs.txt   = `rev-list --glob=refs/*`   (held by a ref)
  all.txt    = `rev-list --all`           (refs plus every worktree HEAD)
  reflog.txt = `rev-list --reflog --all`  (plus every reflog entry)
A token (7-40 hex chars, at least one letter, bounded by non-hex) is matched by prefix against reflog.txt.
Prints, per class, the matched commit, the token(s) and the lines citing it. With --tokens-out, writes every
distinct token that matched nothing, for a later `rev-list --stdin --ignore-missing` pass.
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

TOK = re.compile(r"(?<![0-9A-Za-z])([0-9a-f]{7,40})(?![0-9A-Za-z])")


def main() -> int:
    args = sys.argv[1:]
    out = None
    if "--tokens-out" in args:
        i = args.index("--tokens-out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    path, refs_f, all_f, reflog_f = args
    refs = set(Path(refs_f).read_text().split())
    allc = set(Path(all_f).read_text().split())
    reflog = sorted(set(Path(reflog_f).read_text().split()))
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    cites = defaultdict(list)
    for no, ln in enumerate(lines, 1):
        for m in TOK.finditer(ln):
            t = m.group(1)
            if not re.search(r"[a-f]", t):
                continue
            cites[t].append(no)
    by_commit = defaultdict(lambda: {"tokens": set(), "lines": set()})
    unmatched = []
    for t, nos in cites.items():
        hits = [c for c in reflog if c.startswith(t)]
        if len(hits) == 1:
            by_commit[hits[0]]["tokens"].add(t)
            by_commit[hits[0]]["lines"].update(nos)
        elif not hits:
            unmatched.append(t)
        else:
            print(f"AMBIGUOUS {t}: {len(hits)} commits")
    classes = {"ref": [], "head-only": [], "reflog-only": []}
    for c, d in by_commit.items():
        cls = "ref" if c in refs else ("head-only" if c in allc else "reflog-only")
        classes[cls].append((c, d))
    print(f"tokens={len(cites)} matched_commits={len(by_commit)} unmatched_tokens={len(unmatched)}")
    for cls in ("ref", "head-only", "reflog-only"):
        print(f"== {cls}: {len(classes[cls])}")
        if cls == "ref":
            continue
        for c, d in sorted(classes[cls], key=lambda x: min(x[1]["lines"])):
            ls = sorted(d["lines"])
            print(f"  {c[:8]} tokens={sorted(d['tokens'])} lines={ls[:12]}{' ...' if len(ls) > 12 else ''} n={len(ls)}")
    if out is not None:
        out.write_text("\n".join(sorted(unmatched)) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
