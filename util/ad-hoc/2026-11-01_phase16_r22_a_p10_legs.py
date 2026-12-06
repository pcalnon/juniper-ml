# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22A (replay and re-derivation of round 21's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p10_legs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22A probe 10: the four legs, read-only: each pid's start time, cwd, fd 1 and fd 2 targets, whether its
cmdline names ``main.py``, and only the two environment variables the common brief allows
(``JUNIPER_CANOPY_JUNIPER_DATA_URL``, ``JUNIPER_CANOPY_DEMO_MODE``). Prints no command line and no other variable.

Usage: python3 p10_legs.py <port>=<pid> [...]
"""

import os
import subprocess  # nosec B404 - ps with a fixed argv
import sys

ALLOWED = (b"JUNIPER_CANOPY_JUNIPER_DATA_URL", b"JUNIPER_CANOPY_DEMO_MODE")


def main():
    for arg in sys.argv[1:]:
        port, pid = arg.split("=")
        start = subprocess.run(["ps", "-o", "lstart=", "-p", pid], capture_output=True, text=True, check=False).stdout.strip()  # nosec B603 B607
        cwd = os.readlink(f"/proc/{pid}/cwd")
        fd1 = os.readlink(f"/proc/{pid}/fd/1")
        fd2 = os.readlink(f"/proc/{pid}/fd/2")
        with open(f"/proc/{pid}/cmdline", "rb") as fh:
            has_main = b"main.py" in fh.read()
        with open(f"/proc/{pid}/environ", "rb") as fh:
            env = {}
            for item in fh.read().split(b"\0"):
                k, _, v = item.partition(b"=")
                if k in ALLOWED:
                    env[k.decode()] = v.decode()
        print(f":{port} pid {pid} start {start!r}")
        print(f"   cwd {cwd}")
        print(f"   fd1 {fd1} | fd2 {fd2} | cmdline names main.py: {has_main}")
        print(f"   {env}")


if __name__ == "__main__":
    main()
