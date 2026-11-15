#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkC/listeners.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A fork C: from `ss -ltnpH` output saved to a file, print for the trio's ports (8051, 8101, 8202), the
four legs' (8052, 8053, 8058, 8059) and the recurrence port (8211) only: the local address:port and the listener's
pid, or "no pid shown". Then, for each leg, the guard pid file's first line under the experiment root, and whether
it equals the listener's pid; and whether the trio's guard directory is empty. No command line, no environment.

usage: listeners.py <ss output file>
"""
import os
import re
import sys
from pathlib import Path

PORTS = {8051: "trio canopy", 8101: "trio data", 8202: "trio cascor", 8052: "leg", 8053: "leg", 8058: "leg", 8059: "leg", 8211: "recurrence"}
root = Path.home() / ".local/state/juniper-experiments"
seen = {}
for line in Path(sys.argv[1]).read_text().split("\n"):
    cols = line.split()
    if len(cols) < 4:
        continue
    local = cols[3]
    m = re.search(r":(\d+)$", local)
    if not m or int(m.group(1)) not in PORTS:
        continue
    pid = re.search(r"pid=(\d+)", line)
    seen.setdefault(int(m.group(1)), []).append((local, pid.group(1) if pid else None))
for port, what in sorted(PORTS.items()):
    if port in seen:
        for local, pid in seen[port]:
            print(f":{port} ({what}): listener at {local}, pid {pid or 'not shown'}")
    else:
        print(f":{port} ({what}): no listener")
print()
for d in sorted(p for p in root.iterdir() if p.is_dir() and p.name.startswith("e2e-")):
    names = sorted(os.listdir(d))
    print(f"{d.name}/: {len(names)} entries: {', '.join(names)[:300]}")
legs = root / "e2e-legs-2026-10-10"
if legs.is_dir():
    for f in sorted(legs.glob("*.pid")):
        with open(f, encoding="utf-8", errors="replace") as fh:
            first = fh.readline().strip()
        port = re.search(r"(\d{4})", f.name)
        lp = [pid for _l, pid in seen.get(int(port.group(1)), [])] if port else []
        print(f"guard {f.name}: first line {first}; listener pid matches: {first in lp}")
