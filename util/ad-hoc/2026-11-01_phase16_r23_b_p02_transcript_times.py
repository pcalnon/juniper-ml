#!/usr/bin/env python3
# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23B (adversarial on round 22's changes: O13's pulls, the relaunch bar, the trio-stop copies' retention and who cites them, the legs' control stream, the outputs rule's new drivers, the banners, the demo copies, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p02_transcript_times.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23B probe 02: print only the `type` and `timestamp` keys of a transcript's first and last records.

Reads a .jsonl file record by record; prints, for the first N and last M records, the record index, its `type` and its
`timestamp` (or '-' when absent). Prints nothing else from any record. Usage:
    python3 p02_transcript_times.py <file.jsonl> [N] [M]
"""

import json
import sys


def main():
    path = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    m = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    rows = []
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for i, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                rows.append((i, "UNPARSEABLE", "-"))
                continue
            if not isinstance(rec, dict):
                rows.append((i, "NONDICT", "-"))
                continue
            rows.append((i, str(rec.get("type", "-")), str(rec.get("timestamp", "-"))))
    print("RECORDS", len(rows))
    for r in rows[:n]:
        print("FIRST", *r)
    for r in rows[-m:]:
        print("LAST", *r)
    stamped = [r for r in rows if r[2] != "-"]
    if stamped:
        print("FIRST_STAMPED", *stamped[0])
        print("LAST_STAMPED", *stamped[-1])
        print("MAX_STAMP", max(r[2] for r in stamped))


if __name__ == "__main__":
    main()
