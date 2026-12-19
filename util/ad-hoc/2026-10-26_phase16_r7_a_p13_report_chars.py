#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 7, Lane 16P-R7A (replay and re-derivation of round 6's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p13_report_chars.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R7A probe: for each lane section of a report archive written by
2026-09-23_archive_consensus_reports_by_round.py, compare the meta line's '<n> chars' with len() of the archived
(stripped) text between the meta line and the archiver's closing '\\n\\n---\\n' (the one followed by the next
'## ' lane heading, or by the end of the file).

usage: p13_report_chars.py <archive.md>
"""

import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def main():
    text = _p16_read(sys.argv[1], encoding="utf-8")
    metas = list(re.finditer(r"^\*agent `(\w+)` · round (\d+) · .* · (\d+) chars\*$", text, re.M))
    for k, m in enumerate(metas):
        start = m.end() + 2  # "\n\n"
        nxt = metas[k + 1].start() if k + 1 < len(metas) else len(text)
        seg = text[start:nxt]
        # the separator is the LAST "\n\n---\n" before the next meta (or EOF)
        end = seg.rfind("\n\n---\n")
        body = seg[:end]
        print(f"agent {m.group(1)}: meta={m.group(3)} archived_stripped_len={len(body)} diff={int(m.group(3)) - len(body)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
