# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/gate_cmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare the archived gate script with its source below the archiver's header, and the source with its pre-move
copy (Lane 16P-R32A fork, item 6). Prints the header lines' shapes (not their full text beyond 160 chars).

Usage: python3 -B gate_cmp.py <archived .bash> <source .bash> <pre-move .bash>
"""

import difflib
import sys
from pathlib import Path


def main():
    arch, src, pre = (Path(a).read_text(encoding="utf-8") for a in sys.argv[1:4])
    a_lines = arch.split("\n")
    s_first, _, s_body = src.partition("\n")
    print("shebang equal:", a_lines[0] == s_first, repr(a_lines[0]))
    for i in (1, 2, 3):
        print(f"header {i}: {a_lines[i][:160]}{'...' if len(a_lines[i]) > 160 else ''}")
    a_body = "\n".join(a_lines[4:])
    print("archived body (below shebang + 3 header lines) == source body:", a_body == s_body)
    print("line 3 names round 31:", "round 31" in a_lines[3], "| line 1 names round 31:", "round 31," in a_lines[1])
    print("source == pre-move copy:", src == pre)
    if src != pre:
        for ln in difflib.unified_diff(pre.splitlines(), src.splitlines(), "pre_move", "o", n=0, lineterm=""):
            print("   ", ln[:220])


if __name__ == "__main__":
    main()
