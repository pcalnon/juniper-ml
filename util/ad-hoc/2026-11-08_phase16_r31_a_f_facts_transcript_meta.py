#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/transcript_meta.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print only metadata of a session transcript (JSONL): its line count; the type and timestamp of the lines named
(or of the last N lines); and, for each `user` record whose message content is a plain string, its line, timestamp,
length, isCompactSummary flag and whether it contains 'merge approval granted' (case-sensitive and -insensitive).
Never prints any prompt or message text."""
import json
import sys

path = sys.argv[1]
want = {int(x) for x in sys.argv[2].split(",") if x} if len(sys.argv) > 2 and sys.argv[2] else set()
last_n = int(sys.argv[3]) if len(sys.argv) > 3 else 0
with open(path, encoding="utf-8", errors="replace") as fh:
    lines = fh.read().splitlines()
n = len(lines)
print(f"lines {n}")
tail = set(range(max(1, n - last_n + 1), n + 1)) if last_n else set()
for i, ln in enumerate(lines, 1):
    try:
        rec = json.loads(ln)
    except json.JSONDecodeError:
        if i in want or i in tail:
            print(f"{i}: (not JSON)")
        continue
    typ = rec.get("type")
    ts = rec.get("timestamp")
    if i in want or i in tail:
        print(f"{i}: type={typ} timestamp={ts}")
    if typ == "user":
        msg = rec.get("message") or {}
        content = msg.get("content") if isinstance(msg, dict) else None
        if isinstance(content, str):
            print(f"  plain user {i}: timestamp={ts} len={len(content)} compact={rec.get('isCompactSummary') is True} "
                  f"approval_exact={'merge approval granted' in content} "
                  f"approval_ci={'merge approval granted' in content.lower()}")
