#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_cites/tx_at_times.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33B fork f_cites: print ONLY the line number, `type` and `timestamp` of a transcript's records whose
timestamp starts with any of the given prefixes (e.g. 2026-11-08T15:25:53). Nothing else is printed.

Usage: python3 tx_at_times.py <transcript.jsonl> <prefix> [<prefix> ...]
"""
import json
import sys

prefixes = tuple(sys.argv[2:])
with open(sys.argv[1], encoding="utf-8") as fh:
    for n, line in enumerate(fh, 1):
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if not isinstance(rec, dict):
            continue
        ts = rec.get("timestamp") or ""
        if ts.startswith(prefixes):
            print(n, rec.get("type"), ts)
