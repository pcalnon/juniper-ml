#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14B (adversarial on round 13's changes: the G-TMP step's signed path through a DIRTY #2360, the log copies, the trio's run directory per command and 8211, canopy#776) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p05_fd_holders.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14B probe p05: which processes hold a file under /tmp/juniper-e2e open, by fd link only.

Reads ``/proc/<pid>/fd/*`` links (``os.readlink``) for every process this user can read, keeps the links whose
target starts with ``/tmp/juniper-e2e``, and prints pid, ppid, start time (from ``ps -o lstart=``, which prints no
command line), fd number, the link target, and for a deleted target the size and mtime of the open file by
``os.stat`` of the fd link (metadata only; nothing is read from any file). Prints no command line and no
environment. Also prints the guarded pids' parents.
"""

import os
import subprocess
import sys
import time

GUARDS = {"8101": 2856834, "8202": 2857489, "8051": 2858037, "8052": 2902773, "8053": 2913427, "8058": 2913613, "8059": 2913899}


def ppid_of(pid):
    try:
        with open(f"/proc/{pid}/status", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("PPid:"):
                    return int(line.split()[1])
    except OSError:
        return None
    return None


def lstart(pid):
    proc = subprocess.run(["ps", "-o", "lstart=", "-p", str(pid)], capture_output=True, text=True, check=False)
    return proc.stdout.strip()


def main():
    rows = []
    for name in os.listdir("/proc"):
        if not name.isdigit():
            continue
        pid = int(name)
        fddir = f"/proc/{pid}/fd"
        try:
            fds = os.listdir(fddir)
        except OSError:
            continue
        for fd in fds:
            try:
                target = os.readlink(f"{fddir}/{fd}")
            except OSError:
                continue
            if target.startswith("/tmp/juniper-e2e"):
                extra = ""
                if target.endswith("(deleted)"):
                    try:
                        st = os.stat(f"{fddir}/{fd}")
                        extra = f" size={st.st_size} mtime={time.strftime('%Y-%m-%d %H:%M:%SZ', time.gmtime(st.st_mtime))} nlink={st.st_nlink}"
                    except OSError as exc:
                        extra = f" stat-failed={exc.errno}"
                rows.append((pid, int(fd), target, extra))
    rows.sort()
    seen = set()
    for pid, fd, target, extra in rows:
        if pid not in seen:
            seen.add(pid)
            port = [p for p, g in GUARDS.items() if g == pid]
            print(f"pid {pid} ppid {ppid_of(pid)} start [{lstart(pid)}] guard-port {port or '-'}")
        print(f"   fd {fd} -> {target}{extra}")
    print("holders:", len(seen), "pids; guarded pids among them:", sorted(p for p in seen if p in GUARDS.values()))
    print("guard parents:", {p: ppid_of(g) for p, g in GUARDS.items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
