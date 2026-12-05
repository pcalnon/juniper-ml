#!/usr/bin/env python3
# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20B (adversarial on round 19's changes, and on what the trio's stop and main's move make of the artifact: the f039 relaunch's bar, revert with apply, the census's screenshots and TMPDIR, the reads of #2360's request and the re-arm, option 3's precondition, the G5 account, the banners and the citations by section) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p02_legs_state.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; 1 empty except commented; renamed: lport -> _lport.
"""Lane 16P-R20B probe p02: the four legs' state, read-only.

Prints, for each leg pid: start time (ps lstart), ppid, cwd, the two permitted environ
variables (JUNIPER_CANOPY_JUNIPER_DATA_URL, JUNIPER_CANOPY_DEMO_MODE) and nothing else,
the names (never contents) of the files its fds 1 and 2 point at, and whether any of
its fds is a socket connected to :8202 or :8101 (from /proc/net/tcp, by inode).
For the trio's old pids it prints only whether each still exists.
"""
import os
import subprocess

LEGS = {8052: 2902773, 8053: 2913427, 8058: 2913613, 8059: 2913899}
TRIO_OLD = {"data": 2856834, "cascor": 2857489, "canopy": 2858037, "rtracker": 2904570, "forkserver": 2904571}
ALLOWED = ("JUNIPER_CANOPY_JUNIPER_DATA_URL", "JUNIPER_CANOPY_DEMO_MODE")


def remote_ports_by_inode():
    """Map socket inode -> (local port, remote port, state) from /proc/net/tcp{,6}."""
    out = {}
    for fn in ("/proc/net/tcp", "/proc/net/tcp6"):
        try:
            with open(fn) as fh:
                next(fh)
                for line in fh:
                    p = line.split()
                    lport = int(p[1].rsplit(":", 1)[1], 16)
                    rport = int(p[2].rsplit(":", 1)[1], 16)
                    out[p[9]] = (lport, rport, p[3])
        except OSError:
            pass  # deliberately ignored
    return out


def main():
    socks = remote_ports_by_inode()
    for port, pid in LEGS.items():
        print(f"== leg :{port} pid {pid} exists={os.path.exists(f'/proc/{pid}')}")
        if not os.path.exists(f"/proc/{pid}"):
            continue
        ps = subprocess.run(["ps", "-o", "ppid=,lstart=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
        print(f"   ppid,lstart: {ps}")
        print(f"   cwd: {os.readlink(f'/proc/{pid}/cwd')}")
        with open(f"/proc/{pid}/environ", "rb") as fh:
            env = fh.read().split(b"\0")
        for item in env:
            k, _, v = item.partition(b"=")
            if k.decode(errors="replace") in ALLOWED:
                print(f"   {k.decode()}={v.decode(errors='replace')}")
        for fd in ("1", "2"):
            try:
                print(f"   fd{fd} -> {os.readlink(f'/proc/{pid}/fd/{fd}')}")
            except OSError as exc:
                print(f"   fd{fd} unreadable: {exc.__class__.__name__}")
        remote = []
        for fd in os.listdir(f"/proc/{pid}/fd"):
            try:
                tgt = os.readlink(f"/proc/{pid}/fd/{fd}")
            except OSError:
                continue
            if tgt.startswith("socket:["):
                ino = tgt[8:-1]
                if ino in socks:
                    _lport, rport, st = socks[ino]
                    if rport in (8202, 8101, 9):
                        remote.append((rport, st))
        print(f"   sockets to 8202/8101/9 (remote port, tcp state hex): {sorted(remote)}")
    for name, pid in TRIO_OLD.items():
        print(f"trio old {name} pid {pid} exists={os.path.exists(f'/proc/{pid}')}")


if __name__ == "__main__":
    main()
