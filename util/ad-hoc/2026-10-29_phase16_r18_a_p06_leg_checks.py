# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p06_leg_checks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Whether the canopy listener on each of the trio's and the legs' canopy ports passes e2e_canopy_leg_restart.bash's
two checks (:52, the pid's owner is this user; :56, `main.py` in its command line). Prints ports, pids and booleans
only, never a command line. Read-only: `ss -ltnpH` and /proc reads.

Usage: python3 p06_leg_checks.py
"""

import os
import re
import subprocess  # nosec B404 - fixed argv, no shell

PORTS = {8051: "trio canopy", 8052: "leg", 8053: "leg", 8058: "leg", 8059: "leg", 8101: "trio data", 8202: "trio cascor"}
out = subprocess.run(["ss", "-ltnpH"], capture_output=True, text=True, check=False).stdout  # nosec B603 B607
uid = os.getuid()
for port, role in PORTS.items():
    pids = []
    for line in out.splitlines():
        cols = line.split()
        if len(cols) >= 4 and cols[3].endswith(f":{port}"):
            pids += [int(p) for p in re.findall(r"pid=(\d+)", line)]
    first = pids[0] if pids else None
    if first is None:
        print(f":{port} ({role}): no pid shown")
        continue
    st = os.stat(f"/proc/{first}")
    owner_ok = st.st_uid == uid
    with open(f"/proc/{first}/cmdline", "rb") as fh:
        cmd = fh.read().replace(b"\0", b" ")
    has_main = b"main.py" in cmd
    print(f":{port} ({role}): first pid {first}; owner is this user: {owner_ok}; main.py in command line: {has_main}; pids shown {sorted(set(pids))}")
