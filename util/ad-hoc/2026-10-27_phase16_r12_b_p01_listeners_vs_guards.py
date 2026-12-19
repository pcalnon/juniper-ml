#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12B (adversarial on round 11's changes: the kill rule's narrowed exception, copy-first removals, the G-TMP step under a DIRTY #2360, the leg restart) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p01_listeners_vs_guards.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12B probe 01: each live listener's pid against its guard file, read-only.

Prints ports, pids, booleans, start times and working directories only -- never a command line. For the four legs
it reads exactly two variables from /proc/<pid>/environ, as the common brief permits.
"""

import re
import subprocess
from pathlib import Path

HOME = Path.home()
ROOT = HOME / ".local" / "state" / "juniper-experiments"
GUARDS = {
    8051: ROOT / "e2e-trio-2026-09-22" / "juniper-canopy.pid",
    8202: ROOT / "e2e-trio-2026-09-22" / "juniper-cascor.pid",
    8101: ROOT / "e2e-trio-2026-09-22" / "juniper-data.pid",
    8052: ROOT / "e2e-legs-2026-10-10" / "canopy-8052.pid",
    8053: ROOT / "e2e-legs-2026-10-10" / "canopy-8053.pid",
    8058: ROOT / "e2e-legs-2026-10-10" / "canopy-8058.pid",
    8059: ROOT / "e2e-legs-2026-10-10" / "canopy-8059.pid",
}
LEGS = {8052, 8053, 8058, 8059}
KEEP_ENV = ("JUNIPER_CANOPY_JUNIPER_DATA_URL", "JUNIPER_CANOPY_DEMO_MODE")


def listener_pids(port):
    out = subprocess.run(["ss", "-ltnpH", f"sport = :{port}"], capture_output=True, text=True, check=False).stdout
    return sorted(set(re.findall(r"pid=(\d+)", out))), bool(out.strip())


def main():
    for port in (8051, 8052, 8053, 8058, 8059, 8101, 8202, 8211):
        pids, listening = listener_pids(port)
        guard = GUARDS.get(port)
        gpid = None
        if guard is not None and guard.exists():
            lines = guard.read_text(encoding="utf-8").splitlines()
            gpid = lines[0].strip() if lines else ""
        match = gpid is not None and pids == [gpid]
        print(f"port {port}: listening={listening} listener_pids={pids} guard_first_line={gpid} match={match}")
        for pid in pids:
            st = subprocess.run(["ps", "-o", "pid=,ppid=,lstart=", "-p", pid], capture_output=True, text=True, check=False).stdout.strip()
            print(f"    ps: {st}")
            if port in LEGS:
                try:
                    cwd = Path(f"/proc/{pid}/cwd").readlink()
                except OSError as exc:
                    cwd = f"<unreadable: {exc.__class__.__name__}>"
                print(f"    cwd: {cwd}")
                try:
                    raw = Path(f"/proc/{pid}/environ").read_bytes().split(b"\0")
                except OSError as exc:
                    print(f"    environ unreadable: {exc.__class__.__name__}")
                    continue
                for item in raw:
                    key, _, val = item.partition(b"=")
                    if key.decode(errors="replace") in KEEP_ENV:
                        print(f"    {key.decode()}={val.decode(errors='replace')}")


if __name__ == "__main__":
    main()
