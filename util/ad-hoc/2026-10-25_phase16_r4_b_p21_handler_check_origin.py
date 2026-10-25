#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p21_handler_check_origin.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 21: where the full-history classification check ("none of the merge's 80 requests or the
parent's 55 disagrees") came from on 2026-10-10.

Searches the ten 2026-10-10 round report archives (from the reports tar), the port source text, and the evidence
README for the 80/55 figures near "handler"/"gate"/"disagree", printing file:line and a trimmed line.
"""
import re
import sys
import tarfile
from pathlib import Path

D = Path(sys.argv[1])
pat = re.compile(r"(\b80\b.{0,80}\b55\b)|(disagree)|(handler'?s? gate)")
with tarfile.open(D / "freeze/reports_45f3.tar") as t:
    for m in t.getmembers():
        n = m.name
        if not m.isfile():
            continue
        if not (re.search(r"consensus/2026-10-10_validator_reports_phase12_round\d+\.md$", n)
                or n.endswith("phase16-port/port_source_2026-10-10_text.md")
                or n.endswith("pacer-merged-live/README.md")):
            continue
        lines = t.extractfile(m).read().decode("utf-8", errors="replace").splitlines()
        for i, ln in enumerate(lines, 1):
            if pat.search(ln) and ("80" in ln or "disagree" in ln):
                print(f"{n.split('/')[-1]}:{i}: {ln.strip()[:220]}")
