# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_sessions/classes_from_recount.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Parse an ``rd_tools_run_fixed*.txt`` output (the fork's recount with a word boundary) and print, for a cut-off time,
which tools were first invoked by name before it, after it, and never (Lane 16P-R33A, sessions fork).

Usage: python3 -B classes_from_recount.py <rd_tools_run_fixed output> <cut-off ISO time, e.g. 2026-11-08T15:31:33Z>
"""

import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def main():
    path, cut = sys.argv[1], sys.argv[2].rstrip("Z")
    tools, cur = {}, None
    for line in _p16_read(path, encoding="utf-8").split("\n"):
        m = re.match(r"^(RAN  |NEVER) (\S+)$", line)
        if m:
            cur = m.group(2)
            tools[cur] = []
            continue
        m = re.match(r"^\s+invoked (\S+) ~?(\S+)$", line)
        if m and cur:
            tools[cur].append((m.group(2).rstrip("Z"), m.group(1)))
    before, after, never = [], [], []
    for t, inv in sorted(tools.items()):
        if not inv:
            never.append(t)
            continue
        first = min(inv)
        (before if first[0] <= cut else after).append((t, first))
    print(f"tools {len(tools)}; invoked by name by {cut}Z: {len(before)}; first invoked after: {len(after)}; never invoked by name: {len(never)}")
    for t, f in before:
        print(f"  BEFORE {t} {f[1]} {f[0]}")
    for t, f in after:
        print(f"  AFTER  {t} {f[1]} {f[0]}")
    print("  NEVER  " + " ".join(never))


if __name__ == "__main__":
    main()
