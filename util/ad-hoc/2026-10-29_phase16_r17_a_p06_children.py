# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p06_children.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R17A probe 06: cascor's two children, read-only, printing booleans, pids and file names only.

For each pid given: whether /proc/<pid>/cmdline matches 'resource_tracker' or 'forkserver' (booleans only; the
command line is never printed), the base names of the files its fds link to that end in '.log', and its PPid from
/proc/<pid>/status.

Usage: python3 p06_children.py <pid> [<pid> ...]
"""

import os
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()

def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


for pid in sys.argv[1:]:
    base = f"/proc/{pid}"
    try:
        cmd = _p16_read(f"{base}/cmdline", "rb")
    except OSError as exc:
        print(pid, "unreadable:", type(exc).__name__)
        continue
    rt = b"resource_tracker" in cmd
    fs = b"forkserver" in cmd
    ppid = next((ln.split()[1] for ln in _p16_lines(f"{base}/status", encoding="utf-8") if ln.startswith("PPid:")), "?")
    logs = []
    try:
        for fd in sorted(os.listdir(f"{base}/fd"), key=int):
            try:
                target = os.readlink(f"{base}/fd/{fd}")
            except OSError:
                continue
            if ".log" in target:
                logs.append((fd, os.path.basename(target.replace(" (deleted)", "")) + (" (deleted)" if target.endswith(" (deleted)") else "")))
    except OSError as exc:
        logs.append(("?", type(exc).__name__))
    print(f"pid {pid} ppid {ppid} resource_tracker={rt} forkserver={fs} log fds={logs}")
