# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'rec_window.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print the line number, ``type`` and ``timestamp`` of each record of a transcript whose timestamp lies in a window
(Lane 16P-R32A). Prints nothing else: no content, no other key.

Usage: python3 -B rec_window.py <transcript.jsonl> <from ISO> <to ISO>
    e.g. python3 -B rec_window.py ~/.claude/projects/.../4f56e8ee-....jsonl 2026-11-08T14:48:00Z 2026-11-08T14:49:30Z
"""

import json
import sys
from pathlib import Path


def main():
    path, lo, hi = Path(sys.argv[1]).expanduser(), sys.argv[2], sys.argv[3]
    with path.open(encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            ts = rec.get("timestamp")
            if isinstance(ts, str) and lo <= ts <= hi:
                print(n, rec.get("type"), ts)


if __name__ == "__main__":
    main()
