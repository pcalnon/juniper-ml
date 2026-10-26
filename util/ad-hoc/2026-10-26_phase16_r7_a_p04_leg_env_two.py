#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 7, Lane 16P-R7A (replay and re-derivation of round 6's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p04_leg_env_two.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R7A probe: for the four verify legs ONLY, print two variables from /proc/<pid>/environ:
JUNIPER_CANOPY_JUNIPER_DATA_URL and JUNIPER_CANOPY_DEMO_MODE. Nothing else is printed. Also prints each leg's
working directory (readlink /proc/<pid>/cwd) and start time (ps -o lstart=), both permitted by the brief.

usage: p04_leg_env_two.py <port>=<pid> [...]
"""

import os
import subprocess
import sys

WANT = ("JUNIPER_CANOPY_JUNIPER_DATA_URL", "JUNIPER_CANOPY_DEMO_MODE")
LEG_PORTS = {"8052", "8053", "8058", "8059"}


def main():
    for arg in sys.argv[1:]:
        port, pid = arg.split("=", 1)
        if port not in LEG_PORTS:
            print(f"{port}: refused (not a leg)")
            continue
        with open(f"/proc/{pid}/environ", "rb") as fh:
            raw = fh.read().split(b"\0")
        vals = {}
        for item in raw:
            k, _, v = item.partition(b"=")
            k = k.decode("utf-8", "replace")
            if k in WANT:
                vals[k] = v.decode("utf-8", "replace")
        cwd = os.readlink(f"/proc/{pid}/cwd")
        lstart = subprocess.run(["ps", "-o", "lstart=", "-p", pid], capture_output=True, text=True).stdout.strip()
        print(f":{port} pid={pid} lstart={lstart!r} cwd={cwd}")
        for k in WANT:
            print(f"    {k}={vals.get(k, '<unset>')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
