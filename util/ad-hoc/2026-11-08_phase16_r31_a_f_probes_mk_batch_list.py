# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/mk_batch_list.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Write the cat-file batch input for every path round 30 added (A in the diff), at 36f40700, and the 7 modified at both
63129d40 and 36f40700. Usage: python3 mk_batch_list.py <diff_ns.txt> <out batch list>"""
import sys
from pathlib import Path

rows = [ln.split("\t") for ln in Path(sys.argv[1]).read_text().splitlines() if ln.strip()]
out = []
for st, path in rows:
    if st == "A":
        out.append(f"36f40700:{path}")
    elif st == "M":
        out.append(f"63129d40:{path}")
        out.append(f"36f40700:{path}")
Path(sys.argv[2]).write_text("\n".join(out) + "\n")
print(len(out), "objects;", sum(1 for r in rows if r[0] == "A"), "added;", sum(1 for r in rows if r[0] == "M"), "modified")
