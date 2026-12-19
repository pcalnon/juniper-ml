# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/rec_types_at.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print ONLY each named line's record `type` and `timestamp` keys (and whether the timestamp key is present) from a
transcript, read as a file. Prints no message content (Lane 16P-R32A fork; the common brief allows type and timestamp).

Usage: python3 -B rec_types_at.py <transcript.jsonl> <line> [<line> ...]
       python3 -B rec_types_at.py <transcript.jsonl> --range <a> <b>
"""

import json
import sys
from pathlib import Path


def main():
    path = Path(sys.argv[1])
    args = sys.argv[2:]
    if args and args[0] == "--range":
        want = set(range(int(args[1]), int(args[2]) + 1))
    else:
        want = {int(a) for a in args}
    total = 0
    with path.open(encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            total = n
            if n not in want:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                print(f"{n}: not JSON")
                continue
            print(f"{n}: type={rec.get('type')!r} has_timestamp={'timestamp' in rec} timestamp={rec.get('timestamp')!r}")
    print(f"lines in file: {total}")


if __name__ == "__main__":
    main()
