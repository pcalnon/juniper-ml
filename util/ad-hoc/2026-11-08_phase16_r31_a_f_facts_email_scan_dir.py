#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/email_scan_dir.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List the files under a directory holding an email shape, with the count of such lines; prints no line text."""
import os
import re
import sys

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
TARGET = "git" + "@" + "github.com"
for root, _dirs, files in os.walk(sys.argv[1]):
    for name in sorted(files):
        p = os.path.join(root, name)
        try:
            with open(p, encoding="utf-8", errors="replace") as fh:
                hits = [m.group(0) for ln in fh for m in EMAIL.finditer(ln)]
        except OSError:
            continue
        if hits:
            non_target = sum(1 for h in hits if not h.startswith(TARGET))
            print(f"{os.path.relpath(p, sys.argv[1])}: email shapes {len(hits)}, not GitHub's ssh target {non_target}")
