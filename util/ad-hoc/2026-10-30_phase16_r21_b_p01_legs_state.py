# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21B (adversarial on round 20's changes: the trio's stop as recorded, O13 and the owner's menu, the service legs without a backend and the drivers' canopy and log, the f039 bar, option 3, #2360 since juniper-ml#2391, the primaries' pulls, the records, the banners and the G5 account) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p01_legs_state.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21B probe p01: the four verify legs' state, read-only.

For each leg pid (from its guard file), prints: whether the pid is alive, its ppid and start time, its cwd,
its stdout/stderr link targets (fd 1 and 2), and ONLY the two environment variables the common brief allows
(JUNIPER_CANOPY_JUNIPER_DATA_URL and JUNIPER_CANOPY_DEMO_MODE). Prints no command line and no other variable.
"""
import os
import subprocess  # nosec B404 - runs ps with fixed argv
import sys
from pathlib import Path

GUARD_DIR = Path.home() / ".local/state/juniper-experiments/e2e-legs-2026-10-10"
ALLOWED = ("JUNIPER_CANOPY_JUNIPER_DATA_URL", "JUNIPER_CANOPY_DEMO_MODE")


def env_two(pid):
    out = {}
    try:
        raw = Path(f"/proc/{pid}/environ").read_bytes()
    except OSError as exc:
        return {"error": type(exc).__name__}
    for item in raw.split(b"\0"):
        if b"=" not in item:
            continue
        k, _, v = item.partition(b"=")
        k = k.decode("utf-8", "replace")
        if k in ALLOWED:
            out[k] = v.decode("utf-8", "replace")
    return out


def main():
    for guard in sorted(GUARD_DIR.glob("canopy-*.pid")):
        port = guard.stem.split("-")[1]
        pid = guard.read_text().splitlines()[0].strip()
        alive = Path(f"/proc/{pid}").exists()
        print(f"port {port} guard pid {pid} alive={alive}")
        if not alive:
            continue
        ps = subprocess.run(["ps", "-o", "pid=,ppid=,lstart=", "-p", pid], capture_output=True, text=True, check=False)  # nosec B603 B607
        print("  ps:", ps.stdout.strip())
        print("  cwd:", os.readlink(f"/proc/{pid}/cwd"))
        for fd in ("1", "2"):
            try:
                print(f"  fd{fd}:", os.readlink(f"/proc/{pid}/fd/{fd}"))
            except OSError as exc:
                print(f"  fd{fd}: {type(exc).__name__}")
        for k, v in sorted(env_two(pid).items()):
            print(f"  {k}={v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
