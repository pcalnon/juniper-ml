# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/tx_meta.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Transcript metadata only: line count, the lines and times of records of a given type, and the first and last
record times (Lane 16P-R33A facts fork). Reads only each record's ``type`` and ``timestamp`` keys; prints no content.

Usage: python3 -B tx_meta.py <type> <transcript.jsonl> [...]
"""

import json
import sys
from pathlib import Path


def main():
    want = sys.argv[1]
    for p in sys.argv[2:]:
        lines = Path(p).read_text(encoding="utf-8", errors="replace").splitlines()
        hits, first, last = [], None, None
        for i, ln in enumerate(lines, 1):
            try:
                rec = json.loads(ln)
            except ValueError:
                continue
            ts = rec.get("timestamp") if isinstance(rec, dict) else None
            if ts:
                first = first or ts
                last = ts
            if isinstance(rec, dict) and rec.get("type") == want:
                hits.append((i, ts))
        print(f"{Path(p).name}: {len(lines)} lines; {want} records {len(hits)}; last {hits[-1] if hits else None}; first ts {first}; last ts {last}")


if __name__ == "__main__":
    main()
