#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'tmeta.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Transcript metadata, within the common brief's allowance: for a transcript, its records' line numbers, `type` and
`timestamp` only; and, with --prompts (allowed only for the nine named transcripts and this round's session's), for
each `user` record whose message content is a plain string: its line, timestamp, length, whether `isCompactSummary`
is true and whether the string contains 'merge approval granted'. Never prints any other key or any text.

    python3 tmeta.py <jsonl> lines L1,L2,...           type and timestamp of those lines
    python3 tmeta.py <jsonl> window <from-ISO> <to-ISO>  every record's line, type and timestamp in that window
    python3 tmeta.py <jsonl> summary                     record count, first and last timestamps
    python3 tmeta.py <jsonl> prompts                     the plain-string user records' metadata
"""
import json
import sys
from pathlib import Path

path, mode = Path(sys.argv[1]).expanduser(), sys.argv[2]
recs = []
with path.open(encoding="utf-8") as fh:
    for n, raw in enumerate(fh, 1):
        try:
            r = json.loads(raw)
        except json.JSONDecodeError:
            recs.append((n, "<unparsable>", None, None))
            continue
        recs.append((n, r.get("type"), r.get("timestamp"), r))
if mode == "summary":
    ts = [t for _n, _ty, t, _r in recs if t]
    print(f"{path.name}: {len(recs)} records; first {min(ts) if ts else None}; last {max(ts) if ts else None}")
elif mode == "lines":
    want = [int(x) for x in sys.argv[3].split(",")]
    for n, ty, t, _r in recs:
        if n in want:
            print(f"line {n}: type={ty} timestamp={t}")
elif mode == "window":
    lo, hi = sys.argv[3], sys.argv[4]
    for n, ty, t, _r in recs:
        if t and lo <= t <= hi:
            print(f"line {n}: type={ty} timestamp={t}")
elif mode == "prompts":
    for n, ty, t, r in recs:
        if ty != "user" or not isinstance(r, dict):
            continue
        msg = r.get("message") or {}
        c = msg.get("content") if isinstance(msg, dict) else None
        if isinstance(c, str):
            print(f"line {n}: timestamp={t} length={len(c)} isCompactSummary={bool(r.get('isCompactSummary'))} "
                  f"merge_approval_granted={'merge approval granted' in c}")
