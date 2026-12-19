#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'legs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Read-only: the listeners on the trio's and the legs' ports (ss -ltnpH, pids only), each leg guard's first line, each
listener's working directory (readlink /proc/<pid>/cwd) and start time, and the trio's guard directory's entries.
Prints no command line and no environment."""
import os
import re
import subprocess  # nosec B404
from pathlib import Path

PORTS = (8051, 8052, 8053, 8058, 8059, 8101, 8202)
ss = subprocess.run(["ss", "-ltnpH"], capture_output=True, text=True, check=False).stdout.splitlines()  # nosec B603 B607
state = Path.home() / ".local/state/juniper-experiments"
for port in PORTS:
    rows = [ln for ln in ss if re.search(rf":{port}\s", ln)]
    pids = sorted(set(re.findall(r"pid=(\d+)", " ".join(rows))))
    line = f":{port} listeners {len(rows)} pids {pids}"
    for pid in pids:
        try:
            cwd = os.readlink(f"/proc/{pid}/cwd")
        except OSError as exc:
            cwd = f"<{exc.__class__.__name__}>"
        lstart = subprocess.run(["ps", "-o", "lstart=", "-p", pid], capture_output=True, text=True, check=False,  # nosec B603 B607
                                env={"TZ": "UTC", "PATH": "/usr/bin:/bin"}).stdout.strip()
        line += f" | pid {pid} cwd {cwd} start(UTC) {lstart}"
    guard = state / "e2e-legs-2026-10-10" / f"canopy-{port}.pid"
    if guard.exists():
        first = guard.read_text(encoding="utf-8").split("\n")[0].strip()
        line += f" | guard {guard.name} first line {first} == listener: {first in pids}"
    print(line)
trio = state / "e2e-trio-2026-09-22"
print("trio guard dir exists:", trio.exists(), "entries:", sorted(p.name for p in trio.iterdir()) if trio.exists() else None)
