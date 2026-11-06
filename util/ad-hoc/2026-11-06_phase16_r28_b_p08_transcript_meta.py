#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28B (adversarial on round 27's changes: O13 and C6 with the owner's answer of 2026-11-06, round 26's record as corrected, item 29's .sha time, the G5 account at 97, the banners, the records, the pre-freeze HEAD move and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p08_transcript_meta.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R28B probe p08: transcript metadata only (no prompt text is printed).

Modes:
  lines <file> <n> [<n> ...]    print each line's record `type` and `timestamp`, and for a `user` record whether
                                its content is a plain string or a list, and if a list, the kinds of its items
  plain <file>                  for each `user` record whose message content is a plain string: line, timestamp,
                                length, isCompactSummary, contains 'merge approval granted'
  window <file> <from> <to>     every record's line, type and timestamp with from <= timestamp <= to (ISO strings)

Usage: python3 -I p08_transcript_meta.py <mode> <file> ...
"""
import json
import sys


def records(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        for i, line in enumerate(fh, 1):
            try:
                yield i, json.loads(line)
            except ValueError:
                yield i, None


def main():
    mode, path = sys.argv[1], sys.argv[2]
    if mode == "lines":
        want = set(int(x) for x in sys.argv[3:])
        for i, r in records(path):
            if i in want:
                if r is None:
                    print(i, "unparsable")
                    continue
                kind = ""
                if r.get("type") == "user":
                    c = (r.get("message") or {}).get("content")
                    if isinstance(c, str):
                        kind = "plain-string"
                    elif isinstance(c, list):
                        kind = "list:" + ",".join(sorted(set(str(x.get("type")) for x in c if isinstance(x, dict))))
                elif r.get("type") == "assistant":
                    c = (r.get("message") or {}).get("content")
                    if isinstance(c, list):
                        kind = "list:" + ",".join(sorted(set(str(x.get("type")) + ("=" + str(x.get("name")) if x.get("type") == "tool_use" else "") for x in c if isinstance(x, dict))))
                print(i, r.get("type"), r.get("timestamp"), kind)
    elif mode == "plain":
        for i, r in records(path):
            if not r or r.get("type") != "user":
                continue
            c = (r.get("message") or {}).get("content")
            if isinstance(c, str):
                print(i, r.get("timestamp"), len(c), bool(r.get("isCompactSummary")), "merge approval granted" in c)
    elif mode == "window":
        lo, hi = sys.argv[3], sys.argv[4]
        for i, r in records(path):
            if r and lo <= str(r.get("timestamp") or "") <= hi:
                print(i, r.get("type"), r.get("timestamp"))


if __name__ == "__main__":
    main()
