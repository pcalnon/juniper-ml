#!/usr/bin/env python3
# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23B (adversarial on round 22's changes: O13's pulls, the relaunch bar, the trio-stop copies' retention and who cites them, the legs' control stream, the outputs rule's new drivers, the banners, the demo copies, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p09_legs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23B probe 09: the four legs' and the trio's ports, read-only.

Runs `ss -ltnpH`, keeps only the seven ports, and for each listener pid prints: port, pid, its guard file's first line
(when one exists), its start time (ps lstart), its cwd (readlink), its fd 1 target (readlink), and from
/proc/<pid>/environ ONLY JUNIPER_CANOPY_JUNIPER_DATA_URL and JUNIPER_CANOPY_DEMO_MODE (the four legs only). Prints no
command line and no other variable.
"""

import os
import re
import subprocess

PORTS = ["8051", "8052", "8053", "8058", "8059", "8101", "8202"]
LEGS = {"8052", "8053", "8058", "8059"}
GUARD = os.path.expanduser("~/.local/state/juniper-experiments/e2e-legs-2026-10-10")
TRIO_GUARD = os.path.expanduser("~/.local/state/juniper-experiments/e2e-trio-2026-09-22")
ALLOWED = ("JUNIPER_CANOPY_JUNIPER_DATA_URL", "JUNIPER_CANOPY_DEMO_MODE")


def main():
    out = subprocess.run(["ss", "-ltnpH"], capture_output=True, text=True).stdout
    seen = {}
    for ln in out.splitlines():
        m = re.search(r":(\d+)\s", ln.split()[3] + " ")
        if not m or m.group(1) not in PORTS:
            continue
        pm = re.search(r"pid=(\d+)", ln)
        seen[m.group(1)] = pm.group(1) if pm else "?"
    for port in PORTS:
        pid = seen.get(port)
        if not pid:
            print(f":{port} no listener")
            continue
        guard = os.path.join(GUARD, f"canopy-{port}.pid")
        gfirst = None
        if os.path.exists(guard):
            with open(guard) as fh:
                gfirst = fh.readline().strip()
        lstart = subprocess.run(["ps", "-o", "lstart=", "-p", pid], capture_output=True, text=True).stdout.strip()
        cwd = os.readlink(f"/proc/{pid}/cwd")
        fd1 = os.readlink(f"/proc/{pid}/fd/1")
        env = {}
        if port in LEGS:
            with open(f"/proc/{pid}/environ", "rb") as fh:
                for kv in fh.read().split(b"\0"):
                    k, _, v = kv.partition(b"=")
                    if k.decode(errors="replace") in ALLOWED:
                        env[k.decode()] = v.decode(errors="replace")
        print(f":{port} pid={pid} guard={gfirst} guard_match={gfirst == pid} lstart='{lstart}' cwd={cwd} fd1={fd1} env={env}")
    print("TRIO_GUARD_ENTRIES", sorted(os.listdir(TRIO_GUARD)) if os.path.isdir(TRIO_GUARD) else "NO DIR")


if __name__ == "__main__":
    main()
