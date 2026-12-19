# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27A (replay and re-derivation of round 26's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o, its two hand-archived gate scripts and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'ts_window.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27A: print the line, type and timestamp of every record of one transcript whose timestamp falls in a
UTC window (ISO prefixes compared as strings). Prints no content.
Usage: python3 ts_window.py <session id> <from ISO> <to ISO>
"""
import json
import sys
from pathlib import Path

p = Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml" / f"{sys.argv[1]}.jsonl"
lo, hi = sys.argv[2], sys.argv[3]
with p.open(encoding="utf-8") as fh:
    for n, line in enumerate(fh, 1):
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        ts = rec.get("timestamp") or ""
        if lo <= ts <= hi:
            print(f"{n} {rec.get('type')} {ts}")
