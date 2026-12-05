#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31B (adversarial on round 30's changes: the G5 account, the G-TMP step and the count #2360 owes, the sweep's selection, item 29, the primaries since the freeze, the banners and r30f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'sweep_sets.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare the question sets of kept ask-sweep outputs (rounds 25 to 30), printing only ids, times and sessions.

Lane 16P-R31B probe. Each output block starts "=== <ts> session <id8> (<dir>) line <n>". Prints, per file, the
(ts, session, line) keys, and for each pair of files whether the earlier one's keys equal the later one's keys
restricted to times up to the earlier file's run. Prints no question or answer text.
Usage: sweep_sets.py <file>... (each "path@runtimeISO")
"""

import re
import sys
from pathlib import Path

HDR = re.compile(r"^=== (\S+) session (\S+) \((.*)\) line (\d+)")


def keys(path):
    out = []
    for ln in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        m = HDR.match(ln)
        if m:
            out.append((m.group(1), m.group(2), int(m.group(4))))
    return out


def main():
    items = []
    for arg in sys.argv[1:]:
        path, _, run = arg.partition("@")
        k = keys(path)
        items.append((path, run, k))
        print(f"{Path(path).parent.parent.name}/{Path(path).name} run {run}: {len(k)} questions, last {k[-1][0] if k else None}")
    print()
    last_path, _last_run, last_keys = items[-1]
    for path, run, k in items[:-1]:
        upto = [x for x in last_keys if x[0] <= run]
        same = [(a[0], a[1]) for a in k] == [(b[0], b[1]) for b in upto]
        print(f"{Path(path).name} vs {Path(last_path).name} up to {run}: equal={same} ({len(k)} vs {len(upto)})")
        if not same:
            sa = {(a[0], a[1]) for a in k}
            sb = {(b[0], b[1]) for b in upto}
            print("   only earlier:", sorted(sa - sb))
            print("   only later  :", sorted(sb - sa))
    print()
    for ts, sess, line in last_keys:
        print(f"  {ts} {sess} line {line}")


if __name__ == "__main__":
    main()
