#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29B (adversarial on round 28's changes: O13 and C6 with v1.15.12 merged and the plan's arc told, h1025's step 7, round 27's and round 26's records as corrected, the nine pulls, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q17_user_strings.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For a transcript (argv[1]), print for each `user` record whose message content is a plain string, at or after
argv[2] (ISO, Z): its line, timestamp, the string's length, whether isCompactSummary is true, and whether the string
contains 'merge approval granted'. Prints no text of any prompt."""
import json
import sys
from pathlib import Path

since = sys.argv[2] if len(sys.argv) > 2 else ""
with Path(sys.argv[1]).expanduser().open("r", errors="replace") as fh:
    for n, line in enumerate(fh, 1):
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        if rec.get("type") != "user":
            continue
        msg = rec.get("message") or {}
        content = msg.get("content") if isinstance(msg, dict) else None
        if not isinstance(content, str):
            continue
        ts = rec.get("timestamp") or ""
        if ts < since:
            continue
        print(n, ts, "len", len(content), "compact", bool(rec.get("isCompactSummary")), "approval",
              "merge approval granted" in content)
