# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'tx_window.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A: record types and timestamps of a transcript within a UTC window, and nothing else.

Usage: python3 -B tx_window.py <transcript.jsonl> <from, e.g. 2026-11-09T10:36:00> <to>
"""

import json
import sys


def main():
    path, lo, hi = sys.argv[1], sys.argv[2], sys.argv[3]
    with open(path, encoding="utf-8") as fh:
        for n, raw in enumerate(fh, 1):
            try:
                rec = json.loads(raw)
            except ValueError:
                continue
            ts = rec.get("timestamp") or ""
            if lo <= ts[:19] <= hi:
                print(n, rec.get("type"), ts)


if __name__ == "__main__":
    main()
