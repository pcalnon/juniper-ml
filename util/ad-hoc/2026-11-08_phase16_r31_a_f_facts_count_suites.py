#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/count_suites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count `python3 -m unittest` lines in ci.yml copies and the suite-count figures stated in AGENTS.md copies."""
import re
import sys

for path in sys.argv[1:]:
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    name = path.rsplit("/", 1)[-1]
    if name.startswith("ci_"):
        n = sum(1 for ln in text.splitlines() if "python3 -m unittest" in ln)
        markers = sum(1 for ln in text.splitlines() if ln.startswith(("<<<<<<<", "=======", ">>>>>>>")))
        print(f"{name}: unittest lines={n} conflict-marker lines={markers}")
    else:
        figs = re.findall(r"(\d+) `python3 -m unittest`", text)
        markers = sum(1 for ln in text.splitlines() if ln.startswith(("<<<<<<<", "=======", ">>>>>>>")))
        lu = re.findall(r"\*\*Last Updated\*\*: ([0-9-]+)", text)
        print(f"{name}: stated counts={figs} last-updated={lu} conflict-marker lines={markers}")
