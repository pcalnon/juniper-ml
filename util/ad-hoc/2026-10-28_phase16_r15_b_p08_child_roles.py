#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15B (adversarial on round 14's changes: the baseline last under the armed auto-merge, the drivers' defaults, the trio's log copy, the ageing of the system temp directory, a restarted leg's log) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p08_child_roles.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R15B probe p08: booleans only -- does each named pid's cmdline match a multiprocessing role pattern?

Prints, per pid, whether /proc/<pid>/cmdline contains 'resource_tracker', 'forkserver', 'uvicorn' or
'juniper_data', its start time (ps lstart via /proc/<pid>/stat is not parsed; ps is not run here), its PPid and
its threads count from /proc/<pid>/status. Never prints a command line. Writes nothing.
"""

import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()

def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


PIDS = [2856834, 2857489, 2858037, 2904570, 2904571, 2902773, 2913427, 2913613, 2913899]
PATTERNS = ["resource_tracker", "forkserver", "uvicorn", "juniper_data", "main.py"]


def main():
    for pid in PIDS:
        try:
            raw = _p16_read(f"/proc/{pid}/cmdline", "rb").replace(b"\0", b" ").decode("utf-8", "replace")
        except OSError as exc:
            print(pid, "unreadable", type(exc).__name__)
            continue
        flags = {p: (p in raw) for p in PATTERNS}
        st = {}
        for line in _p16_lines(f"/proc/{pid}/status"):
            k, _, v = line.partition(":")
            if k in ("PPid", "Threads"):
                st[k] = v.strip()
        print(pid, st, {k: v for k, v in flags.items() if v} or "none")
    return 0


if __name__ == "__main__":
    sys.exit(main())
