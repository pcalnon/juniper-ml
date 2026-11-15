#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkN/transcript_meta.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork N (Lane 16P-R34A): the little of a session transcript the common brief lets a lane read.

For each transcript given: its name, size, mtime and ctime (stat, UTC); its line count; the counts of its records'
`type` values; the line, type and timestamp of its first and last records and of every record whose `type` is
"relocated" (if that is a type) ; and, for each `user` record whose message content is a plain string: its line, its
timestamp, the string's length, whether `isCompactSummary` is true, and whether the string contains
`merge approval granted` (exactly, and ignoring case). No text of any record is printed.

usage: transcript_meta.py <transcript.jsonl> [...]
"""
import collections
import datetime as dt
import json
import os
import sys


def utc(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")[:-4] + "Z"


for path in sys.argv[1:]:
    st = os.stat(path)
    print(f"== {os.path.basename(os.path.dirname(path))[-40:]}/{os.path.basename(path)}")
    print(f"   size {st.st_size} bytes; mtime {utc(st.st_mtime)}; ctime {utc(st.st_ctime)}")
    types = collections.Counter()
    recs = []
    users = []
    with open(path, encoding="utf-8") as fh:
        for n, raw in enumerate(fh, 1):
            try:
                rec = json.loads(raw)
            except json.JSONDecodeError:
                types["<unparsed>"] += 1
                recs.append((n, "<unparsed>", None))
                continue
            t = rec.get("type")
            ts = rec.get("timestamp")
            types[t] += 1
            recs.append((n, t, ts))
            if t == "user":
                msg = rec.get("message")
                content = msg.get("content") if isinstance(msg, dict) else None
                if isinstance(content, str):
                    users.append((n, ts, len(content), rec.get("isCompactSummary") is True,
                                  "merge approval granted" in content, "merge approval granted" in content.lower()))
    print(f"   lines {len(recs)}; types {dict(types)}")
    print(f"   first: line {recs[0][0]} {recs[0][1]} {recs[0][2]}; last: line {recs[-1][0]} {recs[-1][1]} {recs[-1][2]}")
    firsts = [r for r in recs if r[2]][:1]
    lasts = [r for r in recs if r[2]][-1:]
    print(f"   first timestamped: {firsts}; last timestamped: {lasts}")
    rel = [r for r in recs if r[1] == "relocated"]
    print(f"   records of type 'relocated': {len(rel)}; last three: {rel[-3:]}")
    print(f"   plain-string user records: {len(users)}")
    for n, ts, ln, comp, exact, anycase in users:
        print(f"     line {n} {ts} len {ln} compact {comp} 'merge approval granted' exact {exact} any-case {anycase}")
