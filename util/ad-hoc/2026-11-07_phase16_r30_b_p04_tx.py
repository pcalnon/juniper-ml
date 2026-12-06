#!/usr/bin/env python3
# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30B (adversarial on round 29's changes: O13 and h1025's step 7 with v1.15.13 merged, canopy#788 and the pulls, item 37, the records as corrected, the one-off and the archive record, the banners and r29f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p04_tx.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Transcript metadata reader: prints ONLY line numbers, record `type` and `timestamp`,
and for `user` records whose message content is a plain string: its length, whether
isCompactSummary is true, and whether it contains 'merge approval granted'.
Never prints any content.

Usage:
  p04_tx.py FILE lines 2552 2575 ...      # the named lines
  p04_tx.py FILE window 2540-2580         # every line in a range
  p04_tx.py FILE plain                    # every user plain-string record
  p04_tx.py FILE tail 5                   # the last N records
  p04_tx.py FILE find-ts 2026-11-06T14:52 # records whose timestamp starts with this
  p04_tx.py FILE summary                  # count, first/last timestamps, relocated lines
"""
import json
import sys

path, mode = sys.argv[1], sys.argv[2]
args = sys.argv[3:]
recs = []
with open(path, encoding="utf-8", errors="replace") as fh:
    for n, line in enumerate(fh, 1):
        try:
            j = json.loads(line)
        except ValueError:
            recs.append((n, "<unparsed>", "", None))
            continue
        t = j.get("type")
        ts = j.get("timestamp") or ""
        info = None
        if t == "user":
            c = (j.get("message") or {}).get("content")
            if isinstance(c, str):
                info = (len(c), bool(j.get("isCompactSummary")), "merge approval granted" in c)
        recs.append((n, t, ts, info))


def show(r):
    n, t, ts, info = r
    extra = ""
    if info is not None:
        extra = f"  PLAIN len={info[0]} compact={info[1]} merge_approval={info[2]}"
    print(f"L{n} type={t} ts={ts}{extra}")


if mode == "lines":
    want = {int(a) for a in args}
    for r in recs:
        if r[0] in want:
            show(r)
elif mode == "window":
    a, b = (int(x) for x in args[0].split("-"))
    for r in recs:
        if a <= r[0] <= b:
            show(r)
elif mode == "plain":
    for r in recs:
        if r[3] is not None:
            show(r)
elif mode == "tail":
    for r in recs[-int(args[0]):]:
        show(r)
elif mode == "find-ts":
    for r in recs:
        if r[2].startswith(args[0]):
            show(r)
elif mode == "summary":
    tss = [r[2] for r in recs if r[2]]
    print("records", len(recs), "first", min(tss) if tss else None, "last", max(tss) if tss else None)
    for r in recs:
        if r[1] == "relocated":
            show(r)
