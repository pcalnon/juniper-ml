# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/gate_cmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare the archived gate script with its source: shebang equal, three header lines, body below them byte-equal.
Usage: python3 -B gate_cmp.py <archived .bash> <source .bash>"""
import hashlib
import sys
from pathlib import Path

arch = Path(sys.argv[1]).read_bytes()
src = Path(sys.argv[2]).read_bytes()
a_lines = arch.split(b"\n")
s_first, _, s_body = src.partition(b"\n")
print("shebang equal:", a_lines[0] == s_first, a_lines[0][:40])
hdr = a_lines[1:4]
for i, h in enumerate(hdr, 1):
    print(f"header {i}: {len(h)} chars, starts {h[:60]!r}")
print("header 3 names round 30:", b"in round 30 " in hdr[2])
a_body = b"\n".join(a_lines[4:])
print("body equal:", a_body == s_body, "| sha256 src body", hashlib.sha256(s_body).hexdigest()[:16], "archived body", hashlib.sha256(a_body).hexdigest()[:16])
print("archived sha256", hashlib.sha256(arch).hexdigest()[:16], "source sha256", hashlib.sha256(src).hexdigest()[:16])
print("archived lines", arch.count(b"\n"), "source lines", src.count(b"\n"), "trailing newline archived/source:", arch.endswith(b"\n"), src.endswith(b"\n"))
