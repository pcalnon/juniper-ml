# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_sessions/rec_types_window.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print each record's line, `type` and `timestamp` for the records whose timestamp lies in [t0, t1] (ISO, Z), and
nothing else (Lane 16P-R33A, sessions fork; the common brief permits records' `type` and `timestamp` keys).

Usage: python3 -B rec_types_window.py <transcript.jsonl> <t0> <t1>
"""

import json
import sys


def main():
    path, t0, t1 = sys.argv[1], sys.argv[2].rstrip("Z"), sys.argv[3].rstrip("Z")
    with open(path, encoding="utf-8") as fh:
        for n, raw in enumerate(fh, 1):
            try:
                rec = json.loads(raw)
            except ValueError:
                continue
            ts = (rec.get("timestamp") or "").rstrip("Z")
            if ts and t0 <= ts <= t1:
                print(f"{n} {rec.get('type')} {rec.get('timestamp')}")


if __name__ == "__main__":
    main()
