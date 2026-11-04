#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26B (adversarial on round 25's changes: O13's ruling, a restarted leg's start and copy, the restart recipe, the classes and their greps, #2360's step, item 35, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p01b_leg_env.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26B probe p01: each leg's start by three sources, read-only.

For the four legs only: the guard's first line, the listener pid given on the command line, `ps -o lstart=` under
TZ=UTC and under the session's zone, and the one environ variable JUNIPER_CANOPY_BUILD_DATE (the build_date
/v1/health serves; no service is contacted). Also the leg's cwd, fd/1 target name, and whether a .sha file exists in
the guard directory or in /tmp/juniper-e2e (stat only: mtime, never a read of /tmp content).
Prints only pids, times, booleans and file names.
"""
import os
import subprocess
import sys
from pathlib import Path

GUARD_DIR = Path.home() / ".local/state/juniper-experiments/e2e-legs-2026-10-10"
TMP_RUN = Path("/tmp/juniper-e2e")
LEGS = {8052: 2902773, 8053: 2913427, 8058: 2913613, 8059: 2913899}
ALLOWED = {"JUNIPER_CANOPY_BUILD_DATE", "JUNIPER_CANOPY_JUNIPER_DATA_URL", "JUNIPER_CANOPY_DEMO_MODE"}


def utc(ts):
    import datetime as dt

    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def lstart(pid, tz):
    env = dict(os.environ)
    if tz is not None:
        env["TZ"] = tz
    r = subprocess.run(["ps", "-o", "lstart=", "-p", str(pid)], capture_output=True, text=True, env=env)
    return r.stdout.strip()


def environ_var(pid):
    raw = Path(f"/proc/{pid}/environ").read_bytes()
    out = {}
    for item in raw.split(b"\0"):
        k, _, v = item.partition(b"=")
        name = k.decode("utf-8", "replace")
        if name in ALLOWED:
            out[name] = v.decode("utf-8", "replace")
    return out


def main():
    for port, pid in LEGS.items():
        guard = GUARD_DIR / f"canopy-{port}.pid"
        first = guard.read_text().splitlines()[0].strip() if guard.exists() else None
        print(f"port {port}: guard_first_line={first} expected_pid={pid} match={first == str(pid)}")
        print(f"  lstart TZ=UTC : {lstart(pid, 'UTC')}")
        print(f"  lstart local  : {lstart(pid, None)}")
        ev = environ_var(pid)
        print(f"  environ: {sorted(ev.items())}")
        print(f"  cwd: {os.readlink(f'/proc/{pid}/cwd')}")
        fd1 = os.readlink(f"/proc/{pid}/fd/1")
        print(f"  fd/1: {fd1}")
        for d in (GUARD_DIR, TMP_RUN):
            sha = d / f"canopy-{port}.sha"
            # os.stat on a /tmp path reads metadata only and does not change atime.
            if sha.exists():
                s = os.stat(sha)
                print(f"  {sha}: exists mtime={utc(s.st_mtime)}")
            else:
                print(f"  {sha}: absent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
