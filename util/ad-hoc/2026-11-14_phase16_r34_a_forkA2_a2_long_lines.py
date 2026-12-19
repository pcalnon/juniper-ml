#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA2/a2_long_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork A2: the longest lines of a file, and every line over a limit.

usage: a2_long_lines.py <file> [limit, default 512] [show top N, default 8]
"""
import sys
from pathlib import Path

path = sys.argv[1]
limit = int(sys.argv[2]) if len(sys.argv) > 2 else 512
top = int(sys.argv[3]) if len(sys.argv) > 3 else 8
lines = Path(path).read_text(encoding="utf-8").split("\n")
over = [(n, len(s)) for n, s in enumerate(lines, 1) if len(s) > limit]
print(f"{path}: {len(lines)} lines, over {limit}: {over}")
ranked = sorted(((len(s), n) for n, s in enumerate(lines, 1)), reverse=True)[:top]
for ln, n in ranked:
    print(f"  line {n}: {ln} chars: {lines[n - 1][:100]!r}")
