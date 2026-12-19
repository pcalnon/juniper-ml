# Archived 2026-10-26: Phase 16 review, round 10, Lane 16P-R10B (adversarial on round 9's changes: the leg restart, what ends the /tmp writes, the reaper check, the G-TMP landing step and O13) (lane 'b').
# Its own probe, copied from the lane's scratch path 'probes/p05_live_guards.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Read-only check of the seven live servers against their guards (Lane 16P-R10B, round 10 of Phase 16's review).

Prints, per port: the listener's pid from `ss -ltnpH`, the guard file's first line, ppid and start time, the working
directory, and two booleans for the reaper's candidate filter (util/reap_pytest_orphans.bash:161 at f694a450: the ps
line holds "python" and matches /JuniperC[a-z0-9]+/ or /Juniper\\/worktrees\\//). For the four legs only, it prints the
two permitted variables, JUNIPER_CANOPY_JUNIPER_DATA_URL and JUNIPER_CANOPY_DEMO_MODE. It prints no command line and
no other variable. Starts, stops, signals and contacts nothing.
"""

import re
import subprocess  # nosec B404 -- fixed argv, read-only
from pathlib import Path

STATE = Path.home() / ".local/state/juniper-experiments"
GUARDS = {
    8101: STATE / "e2e-trio-2026-09-22/juniper-data.pid",
    8202: STATE / "e2e-trio-2026-09-22/juniper-cascor.pid",
    8051: STATE / "e2e-trio-2026-09-22/juniper-canopy.pid",
    8052: STATE / "e2e-legs-2026-10-10/canopy-8052.pid",
    8053: STATE / "e2e-legs-2026-10-10/canopy-8053.pid",
    8058: STATE / "e2e-legs-2026-10-10/canopy-8058.pid",
    8059: STATE / "e2e-legs-2026-10-10/canopy-8059.pid",
}
LEGS = {8052, 8053, 8058, 8059}
ALLOWED_VARS = ("JUNIPER_CANOPY_JUNIPER_DATA_URL", "JUNIPER_CANOPY_DEMO_MODE")
FILTER = re.compile(r"JuniperC[a-z0-9]+|Juniper/worktrees/")


def listeners():
    out = subprocess.run(["ss", "-ltnpH"], capture_output=True, text=True, check=False).stdout  # nosec B603 B607
    found = {}
    for line in out.splitlines():
        cols = line.split()
        if len(cols) < 4:
            continue
        m = re.search(r":(\d+)$", cols[3])
        if not m:
            continue
        port = int(m.group(1))
        if port in GUARDS:
            pids = sorted(set(re.findall(r"pid=(\d+)", line)))
            found.setdefault(port, set()).update(pids)
    return found


def main():
    live = listeners()
    for port in sorted(GUARDS):
        pids = sorted(live.get(port, set()))
        guard = GUARDS[port]
        first = guard.read_text(encoding="utf-8").splitlines()[0].strip() if guard.is_file() else "<absent>"
        print(f":{port} listener pids {pids or '<none>'}; guard {guard.parent.name}/{guard.name} first line {first}; match {pids == [first]}")
        for pid in pids:
            ps = subprocess.run(["ps", "-o", "pid=,ppid=,lstart=", "-p", pid], capture_output=True, text=True, check=False).stdout.strip()  # nosec B603 B607
            try:
                cwd = str(Path(f"/proc/{pid}/cwd").readlink())
            except OSError as exc:
                cwd = f"<{exc.__class__.__name__}>"
            raw = Path(f"/proc/{pid}/cmdline").read_bytes()
            line = raw.replace(b"\0", b" ").decode("utf-8", "replace")
            has_python = "python" in line
            has_root = bool(FILTER.search(line))
            print(f"    ps: {ps}")
            print(f"    cwd: {cwd}")
            print(f"    reaper filter: python={has_python} env-or-worktree={has_root} -> candidate={has_python and has_root}")
            if port in LEGS:
                env = Path(f"/proc/{pid}/environ").read_bytes().split(b"\0")
                for item in env:
                    key, _, value = item.partition(b"=")
                    if key.decode("utf-8", "replace") in ALLOWED_VARS:
                        print(f"    {key.decode()}={value.decode('utf-8', 'replace')}")


if __name__ == "__main__":
    main()
