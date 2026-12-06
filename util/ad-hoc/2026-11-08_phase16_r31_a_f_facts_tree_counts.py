#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/tree_counts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Counts over a tree listing: markdown files the link checker would scan (by its excludes), and util/ad-hoc archives."""
import re
import sys

EXCL_DIRS = {"templates", "history", "legacy", "pull_requests", "releases", "analysis", "fixes", "development", "tmp"}
EXCL_FILES = {"CHANGELOG.md"}


def md_count(paths):
    n = 0
    for p in paths:
        if not p.endswith(".md"):
            continue
        parts = p.split("/")
        if any(c in EXCL_DIRS for c in parts[:-1]) or parts[-1] in EXCL_FILES or parts[-1] in EXCL_DIRS:
            continue
        n += 1
    return n


def adhoc(paths):
    ad = [p for p in paths if p.startswith("util/ad-hoc/") and "/" not in p[len("util/ad-hoc/"):]]
    py = [p for p in ad if p.endswith(".py")]
    bash = [p for p in ad if p.endswith(".bash")]
    ph16 = [p for p in py if "_phase16_" in p]
    ph16_r = [p for p in ph16 if re.search(r"_phase16_r\d+_", p)]
    return ad, py, bash, ph16, ph16_r


for listing in sys.argv[1:]:
    with open(listing, encoding="utf-8") as fh:
        paths = [ln.rstrip("\n") for ln in fh if ln.strip()]
    ad, py, bash, ph16, ph16_r = adhoc(paths)
    print(f"{listing.rsplit('/', 1)[-1]}: files={len(paths)} md_scanned={md_count(paths)} util/ad-hoc top-level={len(ad)} "
          f".py={len(py)} .bash={len(bash)} phase16 .py={len(ph16)} phase16_rNN .py={len(ph16_r)}")
    # bash names
    for b in bash:
        print("   bash:", b)
