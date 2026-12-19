# Archived 2026-10-30: Phase 16 review, round 20, The orchestrator of round 20 (its assembly of the round-20 common brief, its runs of the report and lane archives with their excludes, the prescreen and one hook on a path list, its re-derivation of #2360's conflicts with main, the branch's overlap with main and the primaries' reflogs, and its building of the round-20 pass from a span-safe spec) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r20_primary_fetch_reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print the last entries of each primary checkout's origin/main reflog, in UTC, without running git, to re-derive
the fetch times Lane 16P-R19B's NIT 8 named (round 20, Lanes 16P-R20A's MINOR 1 and 16P-R20B's MINOR 6).
Run from anywhere: python3 tmp/phase16-round20/o/r20_primary_fetch_reflogs.py [entries per repo, default 4]
"""

import datetime
import sys
from pathlib import Path

ECO = Path.home() / "Development" / "python" / "Juniper"
n = int(sys.argv[1]) if len(sys.argv) > 1 else 4
for repo in ("juniper-cascor", "juniper-data", "juniper-canopy"):
    log = ECO / repo / ".git" / "logs" / "refs" / "remotes" / "origin" / "main"
    print(f"== {repo}")
    for line in log.read_text(encoding="utf-8").splitlines()[-n:]:
        head, _, msg = line.partition("\t")
        parts = head.split()
        ts = datetime.datetime.fromtimestamp(int(parts[-2]), datetime.timezone.utc)
        print(ts.strftime("%Y-%m-%dT%H:%M:%SZ"), parts[0][:8], "->", parts[1][:8], msg.strip()[:60])
