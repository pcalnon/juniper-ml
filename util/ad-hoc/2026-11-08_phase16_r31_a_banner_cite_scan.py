#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'banner_cite_scan.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""In the living documents (frozen copies), find every paragraph that names the round-25 frozen, round-28 reports-in
or round-29 reports-in handoff (by role or file name) and also holds a backticked line cite (`:N` or `:N-M`); for
each such cite print its paragraph's location, the nearest handoff name before it (within 300 characters) and
whether a dating phrase ("at `<sha>`", "as written", "with its banner at") follows it within 60 characters.
Run from this lane's frozen/ directory: python3 ../banner_cite_scan.py ../living_docs.txt"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from para_sweep import paragraphs  # noqa: E402  (the round-30 sweep's own paragraph rule)

NAMES = re.compile(r"round-25 frozen handoff|round25-frozen-round26-next|round-28 reports-in handoff|round28-reports-in-pass-next|"
                   r"round-29 reports-in handoff|round29-reports-in-pass-next|\br25f\b|\br28rp\b|\br29rp\b")
CITE = re.compile(r"`:(\d+)(?:-(\d+))?`")
DATED = re.compile(r"^.{0,60}?(at `[0-9a-f]{8}`|as written|`[0-9a-f]{8}`'s)")
for p in Path(sys.argv[1]).read_text(encoding="utf-8").split():
    lines = Path(p).read_text(encoding="utf-8").split("\n")
    for a, b, text in paragraphs(lines):
        if not NAMES.search(text):
            continue
        for m in CITE.finditer(text):
            before = text[max(0, m.start() - 300):m.start()]
            names = list(NAMES.finditer(before))
            if not names:
                continue
            near = names[-1].group(0)
            after = text[m.end():m.end() + 80]
            dated = bool(DATED.match(after))
            print(f"{p.rsplit('/', 1)[-1][:28]}:{a}-{b} {m.group(0)} near '{near}' dated={dated} :: …{text[max(0, m.start() - 70):m.end() + 50]}…")
