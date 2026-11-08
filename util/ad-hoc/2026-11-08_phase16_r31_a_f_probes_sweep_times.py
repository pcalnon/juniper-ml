# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/sweep_times.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print, from an ask-sweep output, each line's leading time stamps and session ids only (no question or answer
text), plus whether the line holds each word asked for. Usage: python3 -B sweep_times.py <sweep file> [word ...]"""
import re
import sys
from pathlib import Path

TS = re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?Z?")
SID = re.compile(r"\b[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\b|\b[0-9a-f]{8}\b")
words = sys.argv[2:]
for n, line in enumerate(Path(sys.argv[1]).read_text(encoding="utf-8").splitlines(), 1):
    ts = TS.findall(line)
    sid = [s[:8] for s in SID.findall(line)]
    flags = {w: (w in line) for w in words}
    if ts or sid or any(flags.values()):
        print(f"{n}: len {len(line)} ts {ts} sid {sorted(set(sid))} {flags if words else ''}")
