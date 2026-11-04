#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25A (replay and re-derivation of round 24's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p07_types_times.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25A probe 07: print only each record's line number, `type` and `timestamp` keys for a line range of a
session transcript (the common brief allows these keys). Usage: python3 p07_types_times.py <session-id> <first> <last>"""
import json
import sys
from pathlib import Path

D = Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml"
sid, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
with (D / f"{sid}.jsonl").open(encoding="utf-8") as fh:
    for n, line in enumerate(fh, 1):
        if n < a:
            continue
        if n > b:
            break
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            print(f"{n}: (unparsed)")
            continue
        print(f"{n}: {rec.get('type')} {rec.get('timestamp')}")
