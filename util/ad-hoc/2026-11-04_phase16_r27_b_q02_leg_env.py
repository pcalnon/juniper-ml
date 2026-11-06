#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27B (adversarial on round 26's changes: C6 and O13, the archive record's Round 25 corrections, the gate scripts' hand archive, #2360's fetch before merge-tree, a stopped leg's .sha time, the bar's f008 step, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q02_leg_env.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27B probe: for the four verify legs only, read JUNIPER_CANOPY_BUILD_DATE from
/proc/<pid>/environ (the one variable this check needs; prints no other) and the process's
UTC start from `TZ=UTC ps -o lstart=`, its cwd, and the guard file's first line. Never prints
a command line or any other environment value.
"""
import os
import subprocess
from pathlib import Path

LEGS = {8052: 2902773, 8053: 2913427, 8058: 2913613, 8059: 2913899}
GUARD_DIR = Path.home() / ".local/state/juniper-experiments/e2e-legs-2026-10-10"
WANT = b"JUNIPER_CANOPY_BUILD_DATE="


def build_date(pid):
    try:
        with open(f"/proc/{pid}/environ", "rb") as fh:
            data = fh.read()
    except OSError as exc:
        return f"<unreadable: {exc.__class__.__name__}>"
    for item in data.split(b"\0"):
        if item.startswith(WANT):
            return item[len(WANT):].decode("ascii", "replace")
    return "<unset>"


def lstart(pid):
    env = dict(os.environ)
    env["TZ"] = "UTC"
    res = subprocess.run(["ps", "-o", "lstart=", "-p", str(pid)], capture_output=True, text=True, env=env, check=False)
    return res.stdout.strip()


def main():
    for port, pid in LEGS.items():
        cwd = ""
        try:
            cwd = os.readlink(f"/proc/{pid}/cwd")
        except OSError as exc:
            cwd = f"<{exc.__class__.__name__}>"
        guard = GUARD_DIR / f"canopy-{port}.pid"
        first = "<none>"
        if guard.is_file():
            with guard.open("r", encoding="ascii", errors="replace") as fh:
                first = fh.readline().strip()
        sha_files = sorted(p.name for p in GUARD_DIR.glob(f"canopy-{port}*.sha")) if GUARD_DIR.is_dir() else []
        print(f":{port} pid={pid} build_date={build_date(pid)} lstart_utc='{lstart(pid)}' cwd={cwd} guard_first={first} guard_dir_sha={sha_files}")


if __name__ == "__main__":
    main()
