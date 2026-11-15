# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_untouched/u_legs_state.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B, fork "untouched": the state of the four legs, their guards and the files under /tmp/juniper-e2e.

Read-only and narrow, as the common brief allows: os.stat / os.listdir / os.readlink only under /tmp/juniper-e2e (no
file there is opened, so no file's age restarts), the guard files' first lines, ``ss -ltnpH`` for the trio's, the legs'
and the recurrence ports (address, process name and pid only, never a command line), and names, sizes and times of
the copies outside /tmp. Prints UTC times.

Usage: python3 -B u_legs_state.py > out/legs_and_logs_state.txt
"""

import os
import re
import subprocess  # nosec B404 - fixed argv, read-only ss
import time
from pathlib import Path

RUN = Path("/tmp/juniper-e2e")  # nosec B108 - stat only, the legs' own run directory; nothing is written
HOME = Path.home()
LEGS = HOME / ".local/state/juniper-experiments/e2e-legs-2026-10-10"
TRIO = HOME / ".local/state/juniper-experiments/e2e-trio-2026-09-22"
STOP = Path.home() / "Development/python/Juniper/juniper-ml/tmp/2026-10-30-trio-stop"
PORTS = ("8051", "8052", "8053", "8058", "8059", "8101", "8202", "8211")


def utc(t):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def st(p):
    try:
        s = os.stat(p)
    except OSError as e:
        return f"{p}: ABSENT ({e.strerror})"
    return f"{p}: size={s.st_size} mtime={utc(s.st_mtime)} atime={utc(s.st_atime)} ctime={utc(s.st_ctime)}"


def main():
    print("read at", utc(time.time()))
    print("# stat (no open) of the legs' logs and the run directory")
    for name in ("canopy-8052.log", "canopy-8053.log", "canopy-8058.log", "canopy-8059.log", "", "logs", "logs/juniper-cascor.log", "logs/juniper-canopy.log", "logs/juniper-data.log", ".venv-data"):
        print(st(RUN / name if name else RUN))
    print("# entries of the run directory:", sorted(os.listdir(RUN)))
    print("# entries of its logs/:", sorted(os.listdir(RUN / "logs")))
    n = sum(len(fs) for _, _, fs in os.walk(RUN / ".venv-data"))
    print("# files under .venv-data:", n)
    print("# listeners (address, process name, pid)")
    r = subprocess.run(["ss", "-ltnpH"], capture_output=True, text=True, check=False)  # nosec B603 B607
    seen = {}
    for ln in r.stdout.splitlines():
        parts = ln.split()
        if len(parts) < 4:
            continue
        addr = parts[3]
        port = addr.rsplit(":", 1)[-1]
        if port not in PORTS:
            continue
        m = re.search(r'users:\(\("([^"]*)",pid=(\d+)', ln)
        seen[port] = (addr, m.group(1) if m else "(no pid shown)", m.group(2) if m else "")
        print(" ", addr, *seen[port][1:])
    print("# ports with no listener:", [p for p in PORTS if p not in seen])
    print("# guards (first line), and whether each is its port's listener")
    for port in ("8052", "8053", "8058", "8059"):
        g = LEGS / f"canopy-{port}.pid"
        try:
            pid = g.read_text().splitlines()[0].strip()
        except OSError as e:
            pid = f"ABSENT ({e.strerror})"
        print(f"  {g.name}: {pid}  listener match: {seen.get(port, ('', '', ''))[2] == pid}")
        if pid.isdigit():
            try:
                print(f"    /proc/{pid}/fd/1 -> {os.readlink(f'/proc/{pid}/fd/1')}")
                print(f"    /proc/{pid}/cwd  -> {os.readlink(f'/proc/{pid}/cwd')}")
            except OSError as e:
                print(f"    readlink failed: {e.strerror}")
    print("# trio guard directory entries:", sorted(os.listdir(TRIO)) if TRIO.is_dir() else "ABSENT")
    print("# the demo legs' copies and guards (names, sizes, mtimes)")
    for p in sorted(LEGS.iterdir()):
        s = p.stat()
        print(f"  {p.name} size={s.st_size} mtime={utc(s.st_mtime)}")
    print("# the trio-stop copies (names, sizes, mtimes)")
    for p in sorted(STOP.iterdir()):
        s = p.stat()
        print(f"  {p.name} size={s.st_size} mtime={utc(s.st_mtime)}")


if __name__ == "__main__":
    main()
