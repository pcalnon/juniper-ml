#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_record/fe_line_types.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Item 6(e): print only the `type` and `timestamp` keys of given lines of a transcript (no text).

usage: fe_line_types.py <transcript.jsonl> <line> [<line> ...]
       fe_line_types.py <transcript.jsonl> --range A B
Also prints the file's line count.
"""
import json
import sys


def main():
    path = sys.argv[1]
    args = sys.argv[2:]
    if args and args[0] == "--range":
        wanted = set(range(int(args[1]), int(args[2]) + 1))
    else:
        wanted = {int(a) for a in args}
    total = 0
    with open(path, encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            total = n
            if n not in wanted:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                print(n, "unparsed")
                continue
            print(n, rec.get("type"), rec.get("timestamp"))
    print("lines:", total)


if __name__ == "__main__":
    main()
