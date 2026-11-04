#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26B (adversarial on round 25's changes: O13's ruling, a restarted leg's start and copy, the restart recipe, the classes and their greps, #2360's step, item 35, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p06_tail_types.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26B probe p06: the `type` and `timestamp` keys of a transcript's records from a given line on.

Usage: p06_tail_types.py <session-id> <from-line>. Prints line, type, timestamp only."""
import json
import sys
from pathlib import Path

PROJ = Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml"


def main(argv):
    sid, start = argv[1], int(argv[2])
    with (PROJ / f"{sid}.jsonl").open(encoding="utf-8") as fh:
        for i, line in enumerate(fh, 1):
            if i < start:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                print(f"{i}: <not json>")
                continue
            print(f"{i}: type={rec.get('type')} timestamp={rec.get('timestamp')}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
