# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/reflog_read.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Read reflog files as files and print, for entries from a given UTC time on, only each entry's old and new sha, its
UTC time and its message's first words (never the identity or e-mail). Usage:
    python3 -B reflog_read.py <since YYYY-MM-DDTHH:MM:SS> <until or -> <reflog file> [...]
"""
import datetime as dt
import re
import sys
from pathlib import Path

since = dt.datetime.fromisoformat(sys.argv[1]).replace(tzinfo=dt.timezone.utc)
until = None if sys.argv[2] == "-" else dt.datetime.fromisoformat(sys.argv[2]).replace(tzinfo=dt.timezone.utc)
LINE = re.compile(r"^([0-9a-f]{40}) ([0-9a-f]{40}) .*> (\d+) ([+-]\d{4})\t?(.*)$")
for name in sys.argv[3:]:
    p = Path(name)
    print(f"== {p}")
    if not p.exists():
        print("   (missing)")
        continue
    for raw in p.read_text(encoding="utf-8", errors="replace").splitlines():
        m = LINE.match(raw)
        if not m:
            print("   (unparsed line)")
            continue
        old, new, ts, _tz, msg = m.groups()
        t = dt.datetime.fromtimestamp(int(ts), dt.timezone.utc)
        if t < since or (until and t > until):
            continue
        words = " ".join(msg.split()[:4])
        print(f"   {old[:8]} -> {new[:8]}  {t.strftime('%Y-%m-%d %H:%M:%SZ')}  {words}")
