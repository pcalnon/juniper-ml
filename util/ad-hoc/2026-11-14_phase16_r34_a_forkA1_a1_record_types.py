#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA1/a1_record_types.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A1 of Lane 16P-R34A: the ``type`` and ``timestamp`` keys of a transcript's records over a line range, and,
for a ``user`` record whose message content is a plain string, its length, whether ``isCompactSummary`` is true and
whether it holds the approval phrase. Prints no text of any record (the common brief's allowance).

usage: a1_record_types.py <transcript.jsonl> <first line> <last line>
"""
import json
import sys

path, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
with open(path, encoding="utf-8") as fh:
    for lineno, raw in enumerate(fh, 1):
        if lineno < a:
            continue
        if lineno > b:
            break
        try:
            rec = json.loads(raw)
        except json.JSONDecodeError:
            print(lineno, "(not JSON)")
            continue
        extra = ""
        msg = rec.get("message")
        if rec.get("type") == "user" and isinstance(msg, dict) and isinstance(msg.get("content"), str):
            s = msg["content"]
            extra = f" plain-string user record: length {len(s)}, isCompactSummary {rec.get('isCompactSummary') is True}, approval phrase {'merge approval granted' in s}"
        print(lineno, rec.get("type"), rec.get("timestamp"), extra)
