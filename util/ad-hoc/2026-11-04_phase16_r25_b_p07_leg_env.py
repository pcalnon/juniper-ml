#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25B (adversarial on round 24's changes: the demo copies' records, a restarted leg's copy and the restart recipe, item 35, the bar on the trio's ports, O13, the banners, #2360's new head, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p07_leg_env.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R25B probe: for the four legs' pids only, print JUNIPER_CANOPY_JUNIPER_DATA_URL and
JUNIPER_CANOPY_DEMO_MODE from /proc/<pid>/environ, and the cwd. Prints no other variable.

Usage: p07_leg_env.py <port>=<pid> ...
"""
import os
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


KEEP = ("JUNIPER_CANOPY_JUNIPER_DATA_URL", "JUNIPER_CANOPY_DEMO_MODE")


def main():
    for arg in sys.argv[1:]:
        port, pid = arg.split("=", 1)
        try:
            raw = _p16_read(f"/proc/{pid}/environ", "rb").split(b"\0")
        except OSError as exc:
            print(f":{port} pid {pid}: unreadable ({exc.__class__.__name__})")
            continue
        found = {}
        for item in raw:
            k, _, v = item.partition(b"=")
            name = k.decode(errors="replace")
            if name in KEEP:
                found[name] = v.decode(errors="replace")
        cwd = os.readlink(f"/proc/{pid}/cwd")
        print(f":{port} pid {pid}: " + ", ".join(f"{k}={found.get(k, '<unset>')}" for k in KEEP) + f"; cwd={cwd}")


if __name__ == "__main__":
    main()
