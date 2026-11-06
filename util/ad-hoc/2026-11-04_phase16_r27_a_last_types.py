# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27A (replay and re-derivation of round 26's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o, its two hand-archived gate scripts and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'last_types.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27A: for one transcript, print the last line of each record type, and the type and timestamp of the
last ten lines. Prints no content.
Usage: python3 last_types.py <session id>
"""
import json
import sys
from pathlib import Path

p = Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml" / f"{sys.argv[1]}.jsonl"
last = {}
rows = []
with p.open(encoding="utf-8") as fh:
    for n, line in enumerate(fh, 1):
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            rows.append((n, "<bad>", ""))
            continue
        t = rec.get("type")
        last[t] = (n, rec.get("timestamp"))
        rows.append((n, t, rec.get("timestamp")))
for t, (n, ts) in sorted(last.items(), key=lambda kv: kv[1][0]):
    print(f"last {t}: line {n} {ts}")
for n, t, ts in rows[-10:]:
    print(f"  {n} {t} {ts}")
