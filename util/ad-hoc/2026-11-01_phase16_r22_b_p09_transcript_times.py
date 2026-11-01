#!/usr/bin/env python3
# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22B (adversarial on round 21's changes: the trio-stop copies' retention, the bar on the drivers' defaults and the menu, the reply and the stop, diff -q -Z, items 25 and 28 and the legs' backends, the texts once written for a live trio, O13 and its pulls' sweeps, the demo legs' copy, the records, the banners and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p09_transcript_times.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22B p09: the two transcripts' names, sizes and times (stat), and of the first only each record's
`type` and `timestamp` keys, as the common brief allows. No other key, and no content, is read out or printed.
Prints the first and last timestamp per record type, and counts.
"""
import datetime as dt
import json
import os

PROJ = os.path.expanduser("~/.claude/projects")
FIRST = os.path.join(PROJ, "-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-mighty-stirring-acorn",
                     "5242d4f8-a2f9-4032-ae71-7f7574e06a52.jsonl")
SECOND = os.path.join(PROJ,
                      "-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke",
                      "916ad374-16e5-4bfe-9f20-2d68681d1e8a.jsonl")


def utc(ts):
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def main():
    for p in (FIRST, SECOND):
        st = os.stat(p)
        print(f"{os.path.basename(p)} size={st.st_size} mtime={utc(st.st_mtime)} ctime={utc(st.st_ctime)}"
              + (f" btime={utc(st.st_birthtime)}" if hasattr(st, "st_birthtime") else ""))
    by_type = {}
    n = 0
    with open(FIRST, encoding="utf-8") as fh:
        for line in fh:
            n += 1
            rec = json.loads(line)
            t = rec.get("type")
            ts = rec.get("timestamp")
            del rec
            d = by_type.setdefault(t, [0, None, None])
            d[0] += 1
            if ts:
                d[1] = ts if d[1] is None or ts < d[1] else d[1]
                d[2] = ts if d[2] is None or ts > d[2] else d[2]
    print(f"{os.path.basename(FIRST)}: {n} records")
    for t, (c, lo, hi) in sorted(by_type.items(), key=lambda kv: str(kv[0])):
        print(f"   type={t!s:24s} count={c:5d} first={lo} last={hi}")


if __name__ == "__main__":
    main()
