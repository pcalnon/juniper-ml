#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'prompt_records.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33B probe: for each `user` record whose message content is a plain string, print its line, timestamp,
length, isCompactSummary, and whether it contains 'merge approval granted' (case-sensitive and -insensitive).
No prompt text is printed.

Usage: python3 prompt_records.py <transcript.jsonl>
"""
import json
import sys

with open(sys.argv[1], encoding="utf-8") as fh:
    for n, raw in enumerate(fh, 1):
        try:
            rec = json.loads(raw)
        except ValueError:
            continue
        if rec.get("type") != "user":
            continue
        msg = rec.get("message") or {}
        c = msg.get("content") if isinstance(msg, dict) else None
        if not isinstance(c, str):
            continue
        print(n, rec.get("timestamp"), len(c), bool(rec.get("isCompactSummary")),
              "merge approval granted" in c, "merge approval granted" in c.lower())
