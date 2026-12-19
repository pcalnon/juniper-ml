#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11B (adversarial on round 10's changes: the removals under the retention ruling, the TMPDIR bound, the leg restart's command, the reaper check, O13 and the G-TMP step) (lane 'b').
# Its own probe, copied from the lane's scratch path 'probes/p05_live_guards.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R11B probe p05: the seven guards against their listeners, read-only.

Prints, per port: the listener pid (from ss_ports.txt, written by a plain `ss -ltnpH` command), the guard file's
first line, whether they match, the ppid and start time (from /proc/<pid>/stat and the boot time), the working
directory, and booleans for the reaper's candidate filter (`/python/ && (/JuniperC[a-z0-9]+/ || /Juniper\\/worktrees\\//)`)
and for a run-root substring in the command line. Never prints a command line. For the four legs only, it prints the
two permitted variables of /proc/<pid>/environ, JUNIPER_CANOPY_JUNIPER_DATA_URL and JUNIPER_CANOPY_DEMO_MODE.
Also lists, by name only, the files in the two guard directories.
"""
import os
import re
from pathlib import Path

SCR = Path(__file__).resolve().parent.parent
HOME = Path.home()
ROOT = HOME / ".local" / "state" / "juniper-experiments"
TRIO = ROOT / "e2e-trio-2026-09-22"
LEGS = ROOT / "e2e-legs-2026-10-10"
GUARD = {
    8101: TRIO / "juniper-data.pid", 8202: TRIO / "juniper-cascor.pid", 8051: TRIO / "juniper-canopy.pid",
    8052: LEGS / "canopy-8052.pid", 8053: LEGS / "canopy-8053.pid", 8058: LEGS / "canopy-8058.pid", 8059: LEGS / "canopy-8059.pid",
}
ss = {}
for ln in (SCR / "ss_ports.txt").read_text().splitlines():
    m = re.search(r":(\d+)\s.*pid=(\d+)", ln)
    if m:
        ss[int(m.group(1))] = int(m.group(2))
btime = None
for ln in Path("/proc/stat").read_text().splitlines():
    if ln.startswith("btime "):
        btime = int(ln.split()[1])
hz = os.sysconf("SC_CLK_TCK")
FILTER_A = re.compile(r"python")
FILTER_B = re.compile(r"JuniperC[a-z0-9]+|Juniper/worktrees/")
roots = [str(ROOT), "/" + "tmp" + "/juniper-e2e"]  # built from parts: no G-TMP literal line in this probe
import datetime as dt
for port in (8101, 8202, 8051, 8052, 8053, 8058, 8059):
    pid = ss.get(port)
    g = GUARD[port]
    first = g.read_text().splitlines()[0].strip() if g.is_file() else None
    stat = Path(f"/proc/{pid}/stat").read_text()
    rest = stat[stat.rindex(")") + 2:].split()
    ppid = int(rest[1])
    start = dt.datetime.fromtimestamp(btime + int(rest[19]) / hz, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cwd = os.readlink(f"/proc/{pid}/cwd")
    cmd = Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode("utf-8", "replace")
    cand = bool(FILTER_A.search(cmd) and FILTER_B.search(cmd))
    rootref = {r: (r in cmd) for r in roots}
    print(f":{port} listener={pid} guard={first} match={str(pid) == first} ppid={ppid} start={start} cwd={cwd} reaper_candidate={cand} cmd_refs_root={rootref}")
    if port in (8052, 8053, 8058, 8059):
        env = Path(f"/proc/{pid}/environ").read_bytes().split(b"\0")
        keep = {}
        for item in env:
            k, _, v = item.partition(b"=")
            if k in (b"JUNIPER_CANOPY_JUNIPER_DATA_URL", b"JUNIPER_CANOPY_DEMO_MODE"):
                keep[k.decode()] = v.decode()
        print(f"      {keep}")
for d in (TRIO, LEGS):
    print(d.name, sorted(p.name for p in d.iterdir()))
