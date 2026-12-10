#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'long_rewraps.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For each GROW block of round 30's spec, compare its old and new lines: how many leading and trailing lines are
identical (a window that ran past the point where its breaks resynced would end in identical lines), and, for each
asked-to-grown extension, the first line from which the new wrap's breaks match the old's. Run from this directory."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORCH = HERE.parent.parent / "phase16-round30/orch"
spec = importlib.util.spec_from_file_location("b30", HERE / "arch_spec_build.py")
b30 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b30)

src = b30.parse(ORCH / "r30_spec_src.txt")
built = b30.parse(ORCH / "r30_spec.txt")
for s, e in zip(src, built):
    if s["head"][0] != "GROW":
        continue
    body = [ln for ln in e["body"] if not ln.startswith("{{+ ")]
    while body and not body[-1].strip():
        body.pop()
    i, j = body.index("<<<"), body.index(">>>")
    old, new = body[i + 1:j], body[j + 1:]
    lead = 0
    while lead < min(len(old), len(new)) and old[lead] == new[lead]:
        lead += 1
    trail = 0
    while trail < min(len(old), len(new)) - lead and old[-1 - trail] == new[-1 - trail]:
        trail += 1
    print(f"{s['head'][1]:12s} {s['head'][2]}-{s['head'][3]} (asked): old {len(old)} new {len(new)}; identical leading {lead}, trailing {trail}")
