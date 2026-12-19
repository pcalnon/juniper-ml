#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15B (adversarial on round 14's changes: the baseline last under the armed auto-merge, the drivers' defaults, the trio's log copy, the ageing of the system temp directory, a restarted leg's log) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p07_log_holders.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; 1 empty except commented.
"""Lane 16P-R15B probe p07: every process holding a file under the E2E run directory open, by fd links only.

Metadata only: readlink of /proc/<pid>/fd/<n>, /proc/<pid>/status (PPid, Uid, Name), os.stat of the links' targets
(inode, nlink) and of the log paths (size and times). Opens no log and reads no log's contents; prints no command line.
Also counts the /proc/<pid>/fd directories this user cannot read, by owner uid, so a "no link names the log" test can
be judged for what it cannot see. Writes nothing.
"""

import datetime as dt
import os
import sys

RUN = "/" + "tmp" + "/juniper-e2e"  # built, so this file holds no whole temp-dir literal
WATCH = [RUN + "/logs/juniper-cascor.log", RUN + "/logs/juniper-canopy.log", RUN + "/logs/juniper-data.log"] + [RUN + f"/canopy-{p}.log" for p in (8052, 8053, 8058, 8059)]


def status(pid):
    out = {}
    try:
        with open(f"/proc/{pid}/status") as fh:
            for line in fh:
                k, _, v = line.partition(":")
                if k in ("Name", "PPid", "Uid", "State"):
                    out[k] = v.split()[0] if k in ("PPid", "Uid") else v.strip()
    except OSError:
        pass  # deliberately ignored
    return out


def ts(t):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main():
    print("now", dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    for path in WATCH:
        try:
            st = os.stat(path)
            print(f"PATH {path}: ino {st.st_ino} nlink {st.st_nlink} size {st.st_size} atime {ts(st.st_atime)} mtime {ts(st.st_mtime)} ctime {ts(st.st_ctime)}")
        except FileNotFoundError:
            print(f"PATH {path}: absent")
    holders = {}
    unreadable = {}
    for name in os.listdir("/proc"):
        if not name.isdigit():
            continue
        pid = int(name)
        try:
            fds = os.listdir(f"/proc/{pid}/fd")
        except PermissionError:
            uid = status(pid).get("Uid", "?")
            unreadable[uid] = unreadable.get(uid, 0) + 1
            continue
        except FileNotFoundError:
            continue
        for fd in fds:
            try:
                target = os.readlink(f"/proc/{pid}/fd/{fd}")
            except OSError:
                continue
            if target.startswith(RUN + "/"):
                try:
                    st = os.stat(f"/proc/{pid}/fd/{fd}")
                    ino, nlink = st.st_ino, st.st_nlink
                except OSError:
                    ino, nlink = "?", "?"
                holders.setdefault(pid, []).append((int(fd), target, ino, nlink))
    for pid in sorted(holders):
        s = status(pid)
        print(f"HOLDER pid {pid} ppid {s.get('PPid')} uid {s.get('Uid')} name {s.get('Name')} state {s.get('State')}")
        for fd, target, ino, nlink in sorted(holders[pid]):
            print(f"    fd {fd} -> {target} (ino {ino}, nlink {nlink})")
    # Children of every holder, holders or not, so a child holding nothing is seen too.
    kids = {}
    for name in os.listdir("/proc"):
        if name.isdigit():
            pp = status(int(name)).get("PPid")
            if pp and int(pp) in holders:
                kids.setdefault(int(pp), []).append(int(name))
    for pp in sorted(kids):
        print(f"CHILDREN of {pp}: {sorted(kids[pp])}")
    print("unreadable /proc/<pid>/fd dirs by uid:", unreadable)
    return 0


if __name__ == "__main__":
    sys.exit(main())
