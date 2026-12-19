# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26A (replay and re-derivation of round 25's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'leg_env.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26A: for the four legs only, print each pid's JUNIPER_CANOPY_BUILD_DATE, JUNIPER_CANOPY_DEMO_MODE and
JUNIPER_CANOPY_JUNIPER_DATA_URL from /proc/<pid>/environ (the three the common brief allows), and nothing else.

Usage: python3 leg_env.py <port>=<pid> ...
"""

import sys
from pathlib import Path

ALLOWED = ("JUNIPER_CANOPY_BUILD_DATE", "JUNIPER_CANOPY_DEMO_MODE", "JUNIPER_CANOPY_JUNIPER_DATA_URL")

for arg in sys.argv[1:]:
    port, pid = arg.split("=")
    with open(Path("/proc") / pid / "environ", "rb") as fh:
        raw = fh.read()
    found = {}
    for item in raw.split(b"\0"):
        key, _, val = item.partition(b"=")
        name = key.decode("utf-8", "replace")
        if name in ALLOWED:
            found[name] = val.decode("utf-8", "replace")
    print(port, pid, " ".join(f"{k}={found.get(k, '<unset>')}" for k in ALLOWED))
