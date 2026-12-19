# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28A (replay and re-derivation of round 27's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o archived twice, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'ts_window.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R28A: print the line, type and timestamp of a transcript's records whose timestamp falls in a window
(ISO prefixes compared as strings). Nothing else of any record is printed.
Usage: python3 ts_window.py <session id> <from ISO> <to ISO>
"""

import json
import sys
from pathlib import Path

D = Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml"
sid, a, b = sys.argv[1:4]
with open(D / f"{sid}.jsonl", encoding="utf-8") as fh:
    for n, raw in enumerate(fh, 1):
        try:
            rec = json.loads(raw)
        except json.JSONDecodeError:
            continue
        ts = rec.get("timestamp") or ""
        if a <= ts <= b:
            print(n, rec.get("type"), ts)
