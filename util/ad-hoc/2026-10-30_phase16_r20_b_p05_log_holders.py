#!/usr/bin/env python3
# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20B (adversarial on round 19's changes, and on what the trio's stop and main's move make of the artifact: the f039 relaunch's bar, revert with apply, the census's screenshots and TMPDIR, the reads of #2360's request and the re-arm, option 3's precondition, the G5 account, the banners and the citations by section) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p05_log_holders.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-10-30 by hand for gate G5 (decision D12): line 15's canopy primary log path derives from Path.home() (the rewrite tool refuses a path inside a list), and line 12 imports Path; as archived line 13 read "<home>/Development/python/Juniper/juniper-canopy/logs/system.log",
"""Lane 16P-R20B probe p05: which pids hold the named log files open, read-only.

For every /proc/<pid>/fd/<n> this user can read, prints the pid (and its cwd) whose link
names one of the target files. Prints no command line, no environment, no file content.
"""
import os
from pathlib import Path

TARGETS = [
    str(Path.home()) + "/Development/python/Juniper/juniper-canopy/logs/system.log",
    "/tmp/juniper-e2e/logs/juniper-canopy.log",
    "/tmp/juniper-e2e/logs/juniper-cascor.log",
    "/tmp/juniper-e2e/canopy-8052.log",
    "/tmp/juniper-e2e/canopy-8053.log",
    "/tmp/juniper-e2e/canopy-8058.log",
    "/tmp/juniper-e2e/canopy-8059.log",
]


def main():
    hits = {t: set() for t in TARGETS}
    for pid in os.listdir("/proc"):
        if not pid.isdigit():
            continue
        fd_dir = f"/proc/{pid}/fd"
        try:
            fds = os.listdir(fd_dir)
        except OSError:
            continue
        for fd in fds:
            try:
                tgt = os.readlink(f"{fd_dir}/{fd}")
            except OSError:
                continue
            base = tgt[:-10] if tgt.endswith(" (deleted)") else tgt
            if base in hits:
                hits[base].add(int(pid))
    for t, pids in hits.items():
        out = []
        for p in sorted(pids):
            try:
                cwd = os.readlink(f"/proc/{p}/cwd")
            except OSError:
                cwd = "?"
            out.append(f"{p} (cwd {cwd})")
        print(f"{t}: {out if out else 'no holder'}")


if __name__ == "__main__":
    main()
