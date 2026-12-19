#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11A (replay and re-derivation of round 10's pass, records, probes and docstring change) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p14_reaper_filter_bools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R11A probe 14: does each live listener's command line match the reaper's candidate filter?

The filter is ``util/reap_pytest_orphans.bash:161`` at f694a450: ``/python/ && (/JuniperC[a-z0-9]+/ ||
/Juniper\\/worktrees\\//)`` over ``ps``'s full command. Reads ``/proc/<pid>/cmdline`` for the seven listeners and prints
booleans only (the common brief: never a command line), plus whether the command line names the experiment root.
Contacts no service and signals nothing.
"""

import re
import subprocess
import sys
from pathlib import Path

PORTS = {8051: "trio canopy", 8101: "trio data", 8202: "trio cascor", 8052: "leg", 8053: "leg", 8058: "leg", 8059: "leg"}
ROOT = str(Path.home() / ".local" / "state" / "juniper-experiments")


def main():
    out = subprocess.run(["ss", "-ltnpH"], capture_output=True, text=True, check=False).stdout
    for port, role in PORTS.items():
        pids = set()
        for line in out.splitlines():
            parts = line.split()
            if len(parts) >= 4 and parts[3].endswith(f":{port}"):
                pids.update(int(p) for p in re.findall(r"pid=(\d+)", line))
        for pid in sorted(pids):
            cmd = Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace")
            has_py = "python" in cmd
            env_or_wt = bool(re.search(r"JuniperC[a-z0-9]+", cmd) or "Juniper/worktrees/" in cmd)
            print(f":{port} {role:12s} pid {pid}: candidate={has_py and env_or_wt} (python={has_py}, env-or-worktree={env_or_wt}), names-exp-root={ROOT in cmd}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
