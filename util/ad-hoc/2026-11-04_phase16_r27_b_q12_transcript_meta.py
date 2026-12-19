#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27B (adversarial on round 26's changes: C6 and O13, the archive record's Round 25 corrections, the gate scripts' hand archive, #2360's fetch before merge-tree, a stopped leg's .sha time, the bar's f008 step, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q12_transcript_meta.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27B probe: for each named session transcript, print its size and mtime (UTC),
its first and last timestamped records, and, for each `user` record whose message content is a
plain string: its line, timestamp, length, isCompactSummary and whether it contains
"merge approval granted". Prints no prompt text.

Usage: q12_transcript_meta.py <session-id> [...]
"""
import datetime
import json
import os
import sys
from pathlib import Path

DIR = Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml"
PHRASE = "merge approval granted"


def main():
    for sid in sys.argv[1:]:
        p = DIR / f"{sid}.jsonl"
        st = os.stat(p)
        mt = datetime.datetime.fromtimestamp(st.st_mtime, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        print(f"== {sid}: {st.st_size} bytes, mtime {mt}")
        first = last = None
        n = 0
        with p.open("r", encoding="utf-8", errors="replace") as fh:
            for lineno, line in enumerate(fh, 1):
                n = lineno
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                ts = rec.get("timestamp")
                if ts:
                    if first is None:
                        first = (lineno, ts, rec.get("type"))
                    last = (lineno, ts, rec.get("type"))
                if rec.get("type") != "user":
                    continue
                msg = rec.get("message") or {}
                content = msg.get("content")
                if isinstance(content, str):
                    print(f"  user-str line {lineno} ts {ts} len {len(content)} compact={bool(rec.get('isCompactSummary'))} approval={PHRASE in content}")
        print(f"  lines {n}; first ts {first}; last ts {last}")


if __name__ == "__main__":
    main()
