# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'approval_find.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A: in the named session transcripts, find plain-string `user` records at given (line, timestamp
prefix) pairs and print the session, line, timestamp, length and whether the string holds 'merge approval granted'
(case-insensitive). Nothing else.
Usage: python3 -B approval_find.py <projects dir> <session ids comma-separated> <line:stamp> [...]
"""

import json
import sys
from pathlib import Path

d, sids, wants = Path(sys.argv[1]), sys.argv[2].split(","), sys.argv[3:]
targets = [(int(w.split(":", 1)[0]), w.split(":", 1)[1]) for w in wants]
for sid in sids:
    matches = list(d.glob(sid + "*.jsonl"))
    if not matches:
        continue
    with open(matches[0], encoding="utf-8") as fh:
        for n, raw in enumerate(fh, 1):
            for line, stamp in targets:
                if n != line:
                    continue
                try:
                    rec = json.loads(raw)
                except json.JSONDecodeError:
                    continue
                c = (rec.get("message") or {}).get("content")
                ts = str(rec.get("timestamp"))
                if rec.get("type") == "user" and isinstance(c, str) and ts.startswith(stamp):
                    print(f"{sid} line {n} {ts} len={len(c)} approval={'merge approval granted' in c.lower()}")
