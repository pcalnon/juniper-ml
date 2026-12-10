#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p20_log_holders.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p20: which processes hold a file under the E2E run directory's logs/ (the trio's
juniper-{cascor,canopy,data}.log) or the legs' canopy-<port>.log open, by fd link only (os.readlink on /proc/<pid>/fd/*),
with each holder's parent pid from /proc/<pid>/status. Prints pids, ppids, fd numbers and file names; never a command
line, never an environment, never a file's contents. Writes nothing.
"""

import os
import sys

RUN = "/" + "tmp" + "/juniper-e2e/"


def ppid(pid):
    try:
        with open(f"/proc/{pid}/status", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("PPid:"):
                    return int(line.split()[1])
    except OSError:
        return None
    return None


def main():
    holders = {}
    for pid in sorted(int(p) for p in os.listdir("/proc") if p.isdigit()):
        fd_dir = f"/proc/{pid}/fd"
        try:
            fds = os.listdir(fd_dir)
        except OSError:
            continue
        for fd in fds:
            try:
                target = os.readlink(f"{fd_dir}/{fd}")
            except OSError:
                continue
            if target.startswith(RUN):
                holders.setdefault(target, []).append((pid, ppid(pid), int(fd)))
    for target in sorted(holders):
        print(target.replace(RUN, "<run dir>/"))
        for pid, pp, fd in sorted(holders[target]):
            print(f"    pid {pid} ppid {pp} fd {fd}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
