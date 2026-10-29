# Archived 2026-10-29: Phase 16 review, round 16, Lane 16P-R16B (adversarial on round 15's changes: the drivers' defaults at the next relaunch, the re-arm with an explicit body, the figures from the regeneration, the trio's log copy, a restarted leg's copy) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03_short_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A NIT 1's listed short lines at 216b4985, and where each stands at cb1186d2 (by text lookup)."""
from pathlib import Path

X = Path(__file__).resolve().parent / "x"
LISTED = {"ledger216.md": [13504, 15212, 15225, 15242, 15292, 15298, 15438], "h1025_216.md": [127, 280, 294, 310, 384, 440]}
NEW = {"ledger216.md": "ledger.md", "h1025_216.md": "h1025.md"}
for old, nums in LISTED.items():
    o = (X / old).read_text().splitlines()
    n = (X / NEW[old]).read_text().splitlines()
    for k in nums:
        line = o[k - 1]
        nxt = o[k] if k < len(o) else ""
        hits = [i + 1 for i, l in enumerate(n) if l == line]
        still_short = any(i < len(n) and n[i] == nxt for i in hits)
        print(f"{old}:{k} len={len(line)} next_len={len(nxt)} same line at cb1186d2: {hits[:3]} followed by same next: {still_short} | {line.strip()[:60]!r}")
