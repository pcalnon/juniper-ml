#!/usr/bin/env python3
# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30B (adversarial on round 29's changes: O13 and h1025's step 7 with v1.15.13 merged, canopy#788 and the pulls, item 37, the records as corrected, the one-off and the archive record, the banners and r29f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p05_body_cmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare an archived file (header of N lines, after an optional shebang) with its source, byte for byte.

Usage: p05_body_cmp.py ARCHIVED SOURCE [HEADER_LINES=3]
Prints the header line count found, whether the body equals the source, and on a mismatch the first differing
line number (no content).
"""
import sys

arch, src = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 3
with open(arch, "rb") as fh:
    a = fh.read().split(b"\n")
with open(src, "rb") as fh:
    s = fh.read().split(b"\n")
start = 0
shebang = a[0].startswith(b"#!")
if shebang:
    start = 1
hdr = a[start:start + n]
ok_hdr = all(h.startswith(b"# ") for h in hdr)
body = ([a[0]] if shebang else []) + a[start + n:]
src_body = s
eq = body == src_body
print(f"shebang={shebang} header_ok={ok_hdr} body_lines={len(body)} src_lines={len(src_body)} equal={eq}")
if not eq:
    for i, (x, y) in enumerate(zip(body, src_body), 1):
        if x != y:
            print("first differing body line:", i, "lens", len(x), len(y))
            break
    else:
        print("prefix equal; lengths differ")
