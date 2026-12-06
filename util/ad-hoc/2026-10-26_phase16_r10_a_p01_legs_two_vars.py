#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 10, Lane 16P-R10A (replay and re-derivation of round 9's pass, records, probes and docstring changes) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p01_legs_two_vars.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R10A probe: for the four verify legs only, print two environment variables
(JUNIPER_CANOPY_JUNIPER_DATA_URL, JUNIPER_CANOPY_DEMO_MODE), each leg's cwd, start time and ppid.
Prints no other variable and no command line."""
import os
import subprocess
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


LEGS = {8052: 2902773, 8053: 2913427, 8058: 2913613, 8059: 2913899}
KEEP = ("JUNIPER_CANOPY_JUNIPER_DATA_URL", "JUNIPER_CANOPY_DEMO_MODE")


def main():
    for port, pid in LEGS.items():
        try:
            raw = _p16_read(f"/proc/{pid}/environ", "rb").split(b"\0")
        except OSError as exc:
            print(port, pid, "environ unreadable:", type(exc).__name__)
            continue
        env = {}
        for item in raw:
            if b"=" in item:
                k, _, v = item.partition(b"=")
                k = k.decode("utf-8", "replace")
                if k in KEEP:
                    env[k] = v.decode("utf-8", "replace")
        cwd = os.readlink(f"/proc/{pid}/cwd")
        ps = subprocess.run(["ps", "-o", "pid=,ppid=,lstart=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
        print(f":{port} pid={pid} {KEEP[0]}={env.get(KEEP[0])!r} {KEEP[1]}={env.get(KEEP[1])!r}")
        print(f"    cwd={cwd}")
        print(f"    ps={ps}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
