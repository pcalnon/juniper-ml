# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'rec_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print the ``type`` and ``timestamp`` of given lines of a transcript, and nothing else (Lane 16P-R32A).

Usage: python3 -B rec_lines.py <transcript.jsonl> <line> [<line> ...]
"""

import json
import sys
from pathlib import Path


def main():
    path = Path(sys.argv[1]).expanduser()
    want = {int(a) for a in sys.argv[2:]}
    with path.open(encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            if n in want:
                try:
                    rec = json.loads(line)
                    print(n, rec.get("type"), rec.get("timestamp"))
                except json.JSONDecodeError:
                    print(n, "(not JSON)")


if __name__ == "__main__":
    main()
