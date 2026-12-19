# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/rec_types_window.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print ONLY the line, `type` and `timestamp` of each record of a transcript whose timestamp lies in [a, b] (ISO, UTC),
read as a file. Prints no content (Lane 16P-R32A fork; the common brief allows type and timestamp).

Usage: python3 -B rec_types_window.py <transcript.jsonl> <a> <b>
"""

import json
import sys
from pathlib import Path


def main():
    path, a, b = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    n_in = 0
    with path.open(encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            ts = rec.get("timestamp")
            if isinstance(ts, str) and a <= ts <= b:
                n_in += 1
                print(f"{n}: {rec.get('type')} {ts}")
    print(f"records in window: {n_in}")


if __name__ == "__main__":
    main()
