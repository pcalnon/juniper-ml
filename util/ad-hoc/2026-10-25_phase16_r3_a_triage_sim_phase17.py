#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'triage/sim_phase17.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Simulate Phase 17 recording item 20: append ' FIXED' just inside the end of F-CANOPY-065's bold header.

Usage: sim_phase17.py <ledger_in> <ledger_out>
"""
import re
import sys
from pathlib import Path

text = Path(sys.argv[1]).read_text(encoding="utf-8")
m = re.search(r"^\*\*F-CANOPY-065 — (.*?)\*\*", text, re.M | re.S)
assert m, "header not found"
end = m.end() - 2  # position of the closing **
tail = text[m.start():m.end()][-200:]
print("header tail before:", tail.replace("\n", " ")[-200:])
new = text[:end] + "; FIXED by canopy#763 (simulated)" + text[end:]
Path(sys.argv[2]).write_text(new, encoding="utf-8")
