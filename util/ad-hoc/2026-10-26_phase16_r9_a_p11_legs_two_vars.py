#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 9, Lane 16P-R9A (replay and re-derivation of round 8's pass, records, probes, archiver change and fifth helper) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p11_legs_two_vars.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R9A probe p11: for the four verify legs only, read two variables from /proc/<pid>/environ,
JUNIPER_CANOPY_JUNIPER_DATA_URL and JUNIPER_CANOPY_DEMO_MODE, and print only the data URL's port and the demo flag.
No other variable is decoded or printed. Pids come from `ss -ltnpH` for each leg's port.
"""
import re
import subprocess
import sys

LEGS = (8052, 8053, 8058, 8059)
WANT = (b"JUNIPER_CANOPY_JUNIPER_DATA_URL=", b"JUNIPER_CANOPY_DEMO_MODE=")


def pid_for(port):
    out = subprocess.run(["ss", "-ltnpH", f"sport = :{port}"], capture_output=True, text=True, check=False).stdout
    pids = sorted(set(re.findall(r"pid=(\d+)", out)))
    return int(pids[0]) if len(pids) == 1 else None


def main():
    for port in LEGS:
        pid = pid_for(port)
        if pid is None:
            print(f":{port}: no single listener")
            continue
        with open(f"/proc/{pid}/environ", "rb") as fh:
            entries = fh.read().split(b"\0")
        data_port, demo = "<unset>", "<unset>"
        for e in entries:
            if e.startswith(WANT[0]):
                m = re.search(rb":(\d+)/?$", e[len(WANT[0]):])
                data_port = m.group(1).decode() if m else "<no port>"
            elif e.startswith(WANT[1]):
                v = e[len(WANT[1]):].decode(errors="replace")
                demo = v if v in ("0", "1") else "<other>"
        print(f":{port} pid {pid}: data URL port {data_port}; demo flag {demo}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
