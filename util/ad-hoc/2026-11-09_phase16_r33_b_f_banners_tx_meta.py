#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_banners/tx_meta.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33B (banners fork) probe: a transcript's metadata only. Prints its stat times (UTC), size, line count, the
count of each record `type`, the last three lines whose `type` mentions 'reloc' (with their timestamps), the type and
timestamp of named lines, and, if asked, the byte offset at which the first record later than a given UTC time begins
(the file's size at that time, from line lengths only). Prints no record content.

Usage: python3 tx_meta.py <transcript.jsonl> [--lines N,N,...] [--size-at ISO_UTC]
"""
import collections
import datetime as dt
import json
import os
import sys

path = sys.argv[1]
want = []
size_at = None
args = sys.argv[2:]
while args:
    a = args.pop(0)
    if a == "--lines":
        want = [int(x) for x in args.pop(0).split(",")]
    elif a == "--size-at":
        size_at = dt.datetime.fromisoformat(args.pop(0)).replace(tzinfo=dt.timezone.utc)
st = os.stat(path)


def utc(t):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


print("mtime", utc(st.st_mtime), "ctime", utc(st.st_ctime), "size", st.st_size)
types = collections.Counter()
reloc = []
named = {}
offset = 0
size_hit = None
last_ts_before = None
n = 0
with open(path, "rb") as fh:
    for n, raw in enumerate(fh, 1):
        try:
            rec = json.loads(raw)
        except ValueError:
            rec = {}
        typ = rec.get("type") if isinstance(rec, dict) else None
        ts = rec.get("timestamp") if isinstance(rec, dict) else None
        types[typ] += 1
        if typ and "reloc" in str(typ):
            reloc.append((n, ts))
        if n in want:
            named[n] = (typ, ts)
        if size_at and size_hit is None and ts:
            t = dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))
            if t > size_at:
                size_hit = (offset, n, last_ts_before)
            else:
                last_ts_before = ts
        offset += len(raw)
print("lines", n)
print("types", dict(types))
print("last reloc records", reloc[-3:], "count", len(reloc))
for k in want:
    print("line", k, named.get(k))
if size_at:
    print("size before first record after", size_at.isoformat(), size_hit)
