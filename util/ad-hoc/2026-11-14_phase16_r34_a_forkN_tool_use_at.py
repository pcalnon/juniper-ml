#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkN/tool_use_at.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork N (Lane 16P-R34A): for session 6290230e's transcript ONLY, at lines the common brief allows (those round
33's record and r33_findings_rederived.md cite: 1195-1201, 1421, 1439, 1481, 1506, 1608, 1625, 1631, 1649, 1673,
1696, 1755, 1778, 1883, 1901, 1907, 1932, 1936 and 3142), print the `name` and the `command` input of each tool_use
part, and the `file_path` input of an Edit or Write call, and nothing else. Any other line is refused.

usage: tool_use_at.py <transcript.jsonl> <line> [<line> ...]
"""
import json
import sys

ALLOWED = set(range(1195, 1202)) | {1421, 1439, 1481, 1506, 1608, 1625, 1631, 1649, 1673, 1696, 1755, 1778, 1883, 1901, 1907, 1932, 1936, 3142}
path = sys.argv[1]
if "6290230e-773d-4556-9e85-5789e2958b57.jsonl" not in path:
    sys.exit("only session 6290230e's transcript")
want = set(int(x) for x in sys.argv[2:])
if not want <= ALLOWED:
    sys.exit(f"lines not allowed: {sorted(want - ALLOWED)}")
with open(path, encoding="utf-8") as fh:
    for n, raw in enumerate(fh, 1):
        if n not in want:
            continue
        rec = json.loads(raw)
        msg = rec.get("message")
        content = msg.get("content") if isinstance(msg, dict) else None
        print(f"line {n}: type {rec.get('type')} timestamp {rec.get('timestamp')}")
        if isinstance(content, list):
            for part in content:
                if isinstance(part, dict) and part.get("type") == "tool_use":
                    inp = part.get("input") or {}
                    print(f"   tool_use name: {part.get('name')}")
                    if "command" in inp:
                        print(f"   command: {inp['command']}")
                    if part.get("name") in ("Edit", "Write") and "file_path" in inp:
                        print(f"   file_path: {inp['file_path']}")
