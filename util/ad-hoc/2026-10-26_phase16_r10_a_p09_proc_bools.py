#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 10, Lane 16P-R10A (replay and re-derivation of round 9's pass, records, probes and docstring changes) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p09_proc_bools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R10A probe: booleans only, for the seven guarded listeners and the trio cascor's children: does the
cmdline match the reaper's candidate filter (`util/reap_pytest_orphans.bash:161`: /python/ and (/JuniperC[a-z0-9]+/ or
/Juniper\\/worktrees\\//)), does it contain the experiment root or /tmp/juniper-e2e (the `:113-117` key), and, for the
cascor's children, does it name multiprocessing's forkserver. Prints pids, ppids and booleans, never a command line."""
import os
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()

def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


PIDS = {"data": 2856834, "cascor": 2857489, "canopy": 2858037, "8052": 2902773, "8053": 2913427, "8058": 2913613, "8059": 2913899}
EXP_ROOT = os.path.expanduser("~/.local/state/juniper-experiments")
FILTER = re.compile(r"python")
FILTER2 = re.compile(r"JuniperC[a-z0-9]+|Juniper/worktrees/")


def cmdline(pid):
    try:
        return _p16_read(f"/proc/{pid}/cmdline", "rb").replace(b"\0", b" ").decode("utf-8", "replace")
    except OSError:
        return None


def ppid(pid):
    try:
        for ln in _p16_lines(f"/proc/{pid}/status"):
            if ln.startswith("PPid:"):
                return int(ln.split()[1])
    except OSError:
        return None


def main():
    for name, pid in PIDS.items():
        c = cmdline(pid)
        if c is None:
            print(name, pid, "GONE")
            continue
        cand = bool(FILTER.search(c) and FILTER2.search(c))
        print(f"{name:7s} pid={pid} ppid={ppid(pid)} candidate(:161)={cand} has_exp_root={EXP_ROOT in c} has_tmp_e2e={'/tmp/juniper-e2e' in c}")
    kids = []
    for d in os.listdir("/proc"):
        if d.isdigit() and ppid(int(d)) == PIDS["cascor"]:
            kids.append(int(d))
    for k in sorted(kids):
        c = cmdline(k) or ""
        print(f"cascor child pid={k} forkserver={'multiprocessing.forkserver' in c} resource_tracker={'resource_tracker' in c} "
              f"candidate(:161)={bool(FILTER.search(c) and FILTER2.search(c))}")
    print(f"cascor children: {len(kids)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
