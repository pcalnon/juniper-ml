#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/supersedes_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count the round handoffs h1025's Supersedes line names after its 'round handoffs' phrase, and check each exists in a
tree listing; also list the HANDOFF names in a given line range (for the Changed list)."""
import re
import sys

path, listing = sys.argv[1], sys.argv[2]
a, b = int(sys.argv[3]), int(sys.argv[4])
with open(path, encoding="utf-8") as fh:
    lines = fh.read().split("\n")
with open(listing, encoding="utf-8") as fh:
    tree = {ln.rstrip("\n").rsplit("/", 1)[-1] for ln in fh if ln.strip()}
text = " ".join(lines[a - 1:b])
m = re.search(r"the ([a-z-]+) round\s+handoffs,", text)
print("word:", m.group(1) if m else None)
after = text[m.end():] if m else text
end = after.find("which each carry")
seg = after[:end] if end >= 0 else after
names = re.findall(r"HANDOFF_[0-9A-Za-z_.-]+\.md", seg)
print(f"names after the phrase: {len(names)}; distinct {len(set(names))}; missing from tree: {[n for n in names if n not in tree]}")
print("last two:", names[-2:])
rounds = [n for n in names if "phase16-round" in n]
print("phase16-round names:", len(rounds))
