#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/md_exclusion_breakdown.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Break down a tree listing's .md files by which exclusion (if any) removes them, under two readings: any path
component named X, or only the top-level directory named X."""
import sys
from collections import Counter

EXCL = ["templates", "history", "legacy", "pull_requests", "releases", "analysis", "fixes", "development", "tmp"]
with open(sys.argv[1], encoding="utf-8") as fh:
    md = [ln.rstrip("\n") for ln in fh if ln.rstrip("\n").endswith(".md")]
print("md total", len(md))
any_c, top_c = Counter(), Counter()
for p in md:
    parts = p.split("/")
    hit = next((x for x in EXCL if x in parts[:-1]), None)
    if parts[-1] == "CHANGELOG.md":
        hit = hit or "CHANGELOG.md"
    any_c[hit] += 1
    top = parts[0] if parts[0] in EXCL else None
    if parts[-1] == "CHANGELOG.md" and len(parts) == 1:
        top = "CHANGELOG.md"
    top_c[top] += 1
print("any-component reading:", dict(any_c))
print("top-level reading:", dict(top_c))
print("CHANGELOG.md files anywhere:", sum(1 for p in md if p.rsplit('/', 1)[-1] == "CHANGELOG.md"))
