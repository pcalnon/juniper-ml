#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'tx_tool_cmds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33B probe: print, for the given 1-based lines of a transcript, the record's type and timestamp and, for
each tool_use part in its message content, the part's `name` and its `command` input, and nothing else (the common
brief allows exactly these fields at the lines round 32's record and the archive record's Round 31 section cite).

Usage: python3 tx_tool_cmds.py <transcript.jsonl> <line> [<line> ...]
"""
import json
import sys

path = sys.argv[1]
want = {int(x) for x in sys.argv[2:]}
with open(path, encoding="utf-8") as fh:
    for n, raw in enumerate(fh, 1):
        if n not in want:
            continue
        try:
            rec = json.loads(raw)
        except ValueError:
            print(f"== line {n}: not JSON")
            continue
        print(f"== line {n}: type={rec.get('type')} timestamp={rec.get('timestamp')}")
        msg = rec.get("message") or {}
        content = msg.get("content") if isinstance(msg, dict) else None
        if not isinstance(content, list):
            print("   (no tool_use parts)")
            continue
        found = False
        for part in content:
            if isinstance(part, dict) and part.get("type") == "tool_use":
                found = True
                inp = part.get("input") or {}
                print(f"   tool_use name={part.get('name')}")
                print("   command=" + str(inp.get("command")))
        if not found:
            print("   (no tool_use parts)")
