# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/remake/repl_cmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Check banner_<k>_repl.txt == banner_<k>_q.txt + one blank line. Usage: python3 -B repl_cmp.py <q file> <repl file>"""
import sys
from pathlib import Path

q = Path(sys.argv[1]).read_bytes()
r = Path(sys.argv[2]).read_bytes()
print(f"repl == q + newline: {r == q + b'\n'}; q ends with one newline: {q.endswith(b'\n') and not q.endswith(b'\n\n')}")
