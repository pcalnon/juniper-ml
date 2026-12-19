# Archived 2026-10-26: Phase 16 review, round 10, Lane 16P-R10B (adversarial on round 9's changes: the leg restart, what ends the /tmp writes, the reaper check, the G-TMP landing step and O13) (lane 'b').
# Its own probe, copied from the lane's scratch path 'probes/p11_citation_drift.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Where the lines Phase 16 cites (at f694a450, unchanged on the branch) land in juniper-ml#2360's versions of the
same files (Lane 16P-R10B, round 10 of Phase 16's review).

Usage: python3 -I p11_citation_drift.py <old file> <new file> <cited line> [<cited line> ...]
For each cited line number, prints the old line's text and every line number in the new file holding the same
text (stripped); an empty result means #2360 rewrote the line. Reads both files as data.
"""

import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def main():
    old = _p16_read(sys.argv[1], encoding="utf-8").split("\n")
    new = _p16_read(sys.argv[2], encoding="utf-8").split("\n")
    index = {}
    for i, ln in enumerate(new, 1):
        index.setdefault(ln.strip(), []).append(i)
    for arg in sys.argv[3:]:
        n = int(arg)
        text = old[n - 1].strip()
        hits = index.get(text, []) if text else []
        print(f":{n} -> {hits or 'REWRITTEN'}  | {text[:110]}")


if __name__ == "__main__":
    main()
