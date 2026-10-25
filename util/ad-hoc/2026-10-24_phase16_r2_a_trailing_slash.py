#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'trailing_slash.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A: does str(Path.home() / "x/y/") keep the literal's trailing slash? Prints only booleans and the
last characters, never the home path."""
from pathlib import Path

lit_tail = ".claude/projects/P/afdd/subagents/"
lit = str(Path.home()) + "/" + lit_tail
rew = str(Path.home() / lit_tail)
print("literal ends with '/':", lit.endswith("/"))
print("rewritten ends with '/':", rew.endswith("/"))
print("equal:", lit == rew)
print("rewritten tail:", rew[-12:])
