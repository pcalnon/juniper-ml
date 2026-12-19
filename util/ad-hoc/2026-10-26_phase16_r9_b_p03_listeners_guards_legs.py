#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 9, Lane 16P-R9B (adversarial on round 8's changes: the guard check, O13 and the /tmp writes, item 35's guards, A9 and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03_listeners_guards_legs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R9B probe 03: listeners against their guards, and the four legs' two permitted variables, read-only.

Prints, per port: the listener pid(s) from `ss -ltnpH`, the guard file's first line, whether they match, the
process's ppid and start time (`ps -o pid=,ppid=,lstart=`), its cwd (`readlink /proc/<pid>/cwd`), and whether its
cmdline matches the reaper's candidate filter (python and JuniperC* or Juniper/worktrees/). For the four legs
only, prints booleans for JUNIPER_CANOPY_JUNIPER_DATA_URL (ends with :9 / :8101) and JUNIPER_CANOPY_DEMO_MODE
(== "1"), never the values. Also stats the log files the artifact says still grow (size, mtime), without reading
them. Writes nothing.
"""
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HOME = Path.home()
EXP = HOME / ".local/state/juniper-experiments"
GUARDS = {
    8101: EXP / "e2e-trio-2026-09-22/juniper-data.pid",
    8202: EXP / "e2e-trio-2026-09-22/juniper-cascor.pid",
    8051: EXP / "e2e-trio-2026-09-22/juniper-canopy.pid",
    8052: EXP / "e2e-legs-2026-10-10/canopy-8052.pid",
    8053: EXP / "e2e-legs-2026-10-10/canopy-8053.pid",
    8058: EXP / "e2e-legs-2026-10-10/canopy-8058.pid",
    8059: EXP / "e2e-legs-2026-10-10/canopy-8059.pid",
}
LEGS = (8052, 8053, 8058, 8059)
CAND = re.compile(r"JuniperC[a-z0-9]+|Juniper/worktrees/")


def listeners(port):
    out = subprocess.run(["ss", "-ltnpH", f"sport = :{port}"], capture_output=True, text=True).stdout
    return sorted(set(int(p) for p in re.findall(r"pid=(\d+)", out)))


def env_flags(pid):
    try:
        raw = Path(f"/proc/{pid}/environ").read_bytes()
    except OSError as exc:
        return f"environ unreadable ({type(exc).__name__})"
    url = demo = None
    for item in raw.split(b"\0"):
        if item.startswith(b"JUNIPER_CANOPY_JUNIPER_DATA_URL="):
            url = item.split(b"=", 1)[1].decode(errors="replace")
        elif item.startswith(b"JUNIPER_CANOPY_DEMO_MODE="):
            demo = item.split(b"=", 1)[1].decode(errors="replace")
    return (f"data_url_set={url is not None} ends_9={bool(url) and url.endswith(':9')} "
            f"ends_8101={bool(url) and url.endswith(':8101')} demo_is_1={demo == '1'}")


for port, guard in GUARDS.items():
    pids = listeners(port)
    try:
        first = guard.read_text(encoding="utf-8").splitlines()[0].strip()
    except (OSError, IndexError) as exc:
        first = f"<{type(exc).__name__}>"
    line = f":{port} listeners={pids} guard_first={first} match={[str(p) for p in pids] == [first]}"
    for pid in pids:
        ps = subprocess.run(["ps", "-o", "pid=,ppid=,lstart=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
        try:
            cwd = os.readlink(f"/proc/{pid}/cwd")
        except OSError as exc:
            cwd = f"<{type(exc).__name__}>"
        try:
            cmd = Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace")
            cand = ("python" in cmd) and bool(CAND.search(cmd))
        except OSError:
            cand = None
        line += f"\n    ps[{ps}] cwd={cwd} reaper_candidate={cand}"
        if port in LEGS:
            line += f"\n    {env_flags(pid)}"
    print(line)

print("--- logs (stat only)")
for p in ["/tmp/juniper-e2e/logs/juniper-cascor.log", "/tmp/juniper-e2e/logs/juniper-canopy.log",
          "/tmp/juniper-e2e/logs/juniper-data.log", "/tmp/juniper-e2e/canopy-8052.log", "/tmp/juniper-e2e/canopy-8053.log",
          "/tmp/juniper-e2e/canopy-8058.log", "/tmp/juniper-e2e/canopy-8059.log"]:
    try:
        st = os.stat(p)
        print(f"{p} size={st.st_size} mtime_utc={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(st.st_mtime))}")
    except OSError as exc:
        print(f"{p} <{type(exc).__name__}>")
print(f"now_utc={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}")
tmpdir = os.environ.get("TMPDIR", "")
print(f"this_process_TMPDIR_under_tmp={tmpdir.startswith('/tmp')} TMPDIR_set={bool(tmpdir)}")
sys.exit(0)
