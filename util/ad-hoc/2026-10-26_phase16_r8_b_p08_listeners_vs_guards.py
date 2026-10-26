#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8B (adversarial on round 7's changes: the guard rule, O13, the canopy removal and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p08_listeners_vs_guards.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8B probe p08: the seven listeners against their guard files, read-only.

For each port it runs `ss -ltnpH 'sport = :<port>'`, takes the listener pid, and prints the pid, its parent pid, start
time (`ps -o lstart=`), working directory (`readlink /proc/<pid>/cwd`), whether its exe is a deleted file, and whether
the first line of its guard file under ~/.local/state/juniper-experiments equals that pid. Prints no command line and
no environment value."""
import os
import re
import subprocess  # nosec B404
import sys
from pathlib import Path

ROOT = Path.home() / ".local/state/juniper-experiments"
GUARDS = {
    8101: ROOT / "e2e-trio-2026-09-22/juniper-data.pid",
    8202: ROOT / "e2e-trio-2026-09-22/juniper-cascor.pid",
    8051: ROOT / "e2e-trio-2026-09-22/juniper-canopy.pid",
    8052: ROOT / "e2e-legs-2026-10-10/canopy-8052.pid",
    8053: ROOT / "e2e-legs-2026-10-10/canopy-8053.pid",
    8058: ROOT / "e2e-legs-2026-10-10/canopy-8058.pid",
    8059: ROOT / "e2e-legs-2026-10-10/canopy-8059.pid",
}
for port, guard in GUARDS.items():
    out = subprocess.run(["ss", "-ltnpH", f"sport = :{port}"], capture_output=True, text=True, check=False).stdout  # nosec
    pids = sorted(set(re.findall(r"pid=(\d+)", out)))
    if len(pids) != 1:
        print(f":{port} listeners={pids}")
        continue
    pid = pids[0]
    st = subprocess.run(["ps", "-o", "ppid=,lstart=", "-p", pid], capture_output=True, text=True, check=False).stdout.strip()  # nosec
    try:
        cwd = os.readlink(f"/proc/{pid}/cwd")
    except OSError as e:
        cwd = f"<{type(e).__name__}>"
    try:
        exe_deleted = os.readlink(f"/proc/{pid}/exe").endswith("(deleted)")
    except OSError:
        exe_deleted = None
    try:
        first = guard.read_text(encoding="utf-8").splitlines()[0].strip()
    except (OSError, IndexError):
        first = None
    print(f":{port} pid={pid} ppid+start=[{st}] cwd={cwd} exe_deleted={exe_deleted} guard_matches={first == pid}")
sys.exit(0)
