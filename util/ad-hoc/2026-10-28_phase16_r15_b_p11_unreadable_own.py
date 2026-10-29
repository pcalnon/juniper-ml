#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15B (adversarial on round 14's changes: the baseline last under the armed auto-merge, the drivers' defaults, the trio's log copy, the ageing of the system temp directory, a restarted leg's log) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p11_unreadable_own.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; 2 empty except commented.
"""Lane 16P-R15B probe p11: which of this user's own processes have a /proc/<pid>/fd this user cannot read, and why.

Prints, for each such pid, its Name (comm), PPid and whether its ancestry reaches any trio pid -- never a command line.
A trio descendant there would be a log holder that a `/proc/*/fd` scan cannot see. Writes nothing.
"""

import os
import sys

TRIO = {2856834, 2857489, 2858037}


def status(pid):
    out = {}
    try:
        with open(f"/proc/{pid}/status") as fh:
            for line in fh:
                k, _, v = line.partition(":")
                if k in ("Name", "PPid", "Uid", "NSpid"):
                    out[k] = v.split()
    except OSError:
        pass  # deliberately ignored
    return out


def ancestors(pid):
    seen = []
    while pid > 1 and len(seen) < 64:
        pp = status(pid).get("PPid")
        if not pp:
            break
        pid = int(pp[0])
        seen.append(pid)
    return seen


def main():
    me = str(os.getuid())
    rows = []
    for name in os.listdir("/proc"):
        if not name.isdigit():
            continue
        pid = int(name)
        st = status(pid)
        if (st.get("Uid") or ["?"])[0] != me:
            continue
        try:
            os.listdir(f"/proc/{pid}/fd")
        except PermissionError:
            anc = ancestors(pid)
            rows.append((pid, (st.get("Name") or ["?"])[0], (st.get("PPid") or ["?"])[0], len(st.get("NSpid") or []) > 1, bool(TRIO & set(anc))))
        except FileNotFoundError:
            pass  # deliberately ignored
    for r in sorted(rows):
        print(f"pid {r[0]} name {r[1]} ppid {r[2]} other-pid-namespace {r[3]} trio-descendant {r[4]}")
    print("total", len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
