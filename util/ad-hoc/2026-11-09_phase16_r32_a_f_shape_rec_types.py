# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/rec_types.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print the ``type`` and ``timestamp`` of given lines of session transcripts, and each file's line count
(Lane 16P-R32A fork, item 7 (4): the transcript lines round 31's text cites).

Usage: python3 -B rec_types.py <transcript.jsonl> <line> [<line> ...]

Prints only each named line's ``type`` and ``timestamp`` keys (and, for a ``user`` record whose message content is a
plain string, its length and whether it is a compaction summary), nothing of any message's text.
"""

import json
import sys
from pathlib import Path


def main():
    path = Path(sys.argv[1])
    want = {int(a) for a in sys.argv[2:]}
    n = 0
    with path.open(encoding="utf-8") as fh:
        for n, raw in enumerate(fh, 1):
            if n not in want:
                continue
            try:
                rec = json.loads(raw)
            except ValueError:
                print(f"{path.name}:{n}: not JSON")
                continue
            extra = ""
            if rec.get("type") == "user":
                content = (rec.get("message") or {}).get("content")
                if isinstance(content, str):
                    extra = f" plain-string len={len(content)} compact={bool(rec.get('isCompactSummary'))}"
            print(f"{path.name}:{n}: type={rec.get('type')} timestamp={rec.get('timestamp')}{extra}")
    print(f"{path.name}: {n} lines")


if __name__ == "__main__":
    main()
