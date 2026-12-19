#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/commit_tree_parent.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print only the tree and parent lines, and the message's first line, of raw commit objects (never author/committer)."""
import sys

for path in sys.argv[1:]:
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    head, _, msg = text.partition("\n\n")
    keep = [ln for ln in head.splitlines() if ln.startswith(("tree ", "parent "))]
    first = msg.splitlines()[0] if msg else ""
    print(path.rsplit("/", 1)[-1], "|", " | ".join(keep), "| msg1:", first[:80])
