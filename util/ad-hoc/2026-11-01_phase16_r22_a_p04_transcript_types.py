# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22A (replay and re-derivation of round 21's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p04_transcript_types.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22A probe 04: print ONLY each record's ``type`` and ``timestamp`` keys of one transcript (the common
brief allows exactly these two keys of 5242d4f8's transcript), as run-length groups, with line numbers.

Usage: python3 p04_transcript_types.py <transcript.jsonl>
"""

import json
import sys
from pathlib import Path


def main():
    groups = []
    for n, raw in enumerate(Path(sys.argv[1]).read_text(encoding="utf-8").split("\n"), 1):
        if not raw.strip():
            continue
        try:
            rec = json.loads(raw)
        except json.JSONDecodeError:
            groups.append([n, n, "<unparseable>", None, None])
            continue
        typ = rec.get("type") if isinstance(rec, dict) else None
        ts = rec.get("timestamp") if isinstance(rec, dict) else None
        if groups and groups[-1][2] == typ:
            groups[-1][1] = n
            if ts:
                groups[-1][4] = ts
                groups[-1][3] = groups[-1][3] or ts
        else:
            groups.append([n, n, typ, ts, ts])
    for a, b, typ, t0, t1 in groups:
        print(f"lines {a}-{b}: type={typ} first_ts={t0} last_ts={t1}")


if __name__ == "__main__":
    main()
