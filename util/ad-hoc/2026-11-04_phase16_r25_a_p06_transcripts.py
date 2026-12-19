#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25A (replay and re-derivation of round 24's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p06_transcripts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25A probe 06: for each named session transcript, print only what the common brief allows:
its size and times (os.stat), the first and last record timestamps and the count of each record type, and, for
each `user` record whose message content is a plain string, its line number, timestamp, length, whether
isCompactSummary is true and whether the string contains 'merge approval granted'. No prompt text is printed.
Usage: python3 p06_transcripts.py <session-id> [<session-id> ...]"""
import collections
import datetime as dt
import json
import os
import sys
from pathlib import Path

D = Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml"
PHRASE = "merge approval granted"


def utc(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3] + "Z"


for sid in sys.argv[1:]:
    f = D / f"{sid}.jsonl"
    st = os.stat(f)
    print(f"== {f.name}: size {st.st_size}, mtime {utc(st.st_mtime)}, ctime {utc(st.st_ctime)}")
    types = collections.Counter()
    first = last = None
    with f.open(encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                types["(unparsed)"] += 1
                continue
            types[rec.get("type")] += 1
            ts = rec.get("timestamp")
            if ts:
                first = first or ts
                last = ts
            if rec.get("type") == "user":
                msg = rec.get("message") or {}
                content = msg.get("content") if isinstance(msg, dict) else None
                if isinstance(content, str):
                    print(f"   line {n}: user plain-string, ts {ts}, len {len(content)}, isCompactSummary {bool(rec.get('isCompactSummary'))}, contains phrase: exact {PHRASE in content}, any case {PHRASE in content.lower()}")
    print(f"   first ts {first}, last ts {last}; types {dict(types)}")
