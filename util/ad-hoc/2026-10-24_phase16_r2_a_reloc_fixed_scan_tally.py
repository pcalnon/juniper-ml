#!/usr/bin/env python
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'reloc/fixed_scan_tally.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A (reloc fork): the tally the relocator would print if its scan normalised a double-backticked code
span (``x``) to a single one before pairing spans, and a check that every existing row survives unchanged."""
import importlib.util
import re
import sys
from collections import Counter
from pathlib import Path

D = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("reloc486", D / "relocator_486.py")
mod = importlib.util.module_from_spec(spec)
sys.modules["reloc486"] = mod
spec.loader.exec_module(mod)

text = (D / "port" / "port_source_2026-10-10_text.md").read_text(encoding="utf-8")
hunks = mod.parse_diff((D / "port" / "canopy_diff_U0_25c5c887_afed03f0.txt").read_text(encoding="utf-8"))
print("double-backtick spans in the port source:", re.findall(r"``[^`]+``", text))
orig = mod.scan(text, hunks, "25c5c887")
fixed = mod.scan(re.sub(r"``([^`]+)``", r"`\1`", text), hunks, "25c5c887")
print("original:", len(orig), dict(sorted(Counter(r["status"] for r in orig).items())))
print("fixed:   ", len(fixed), dict(sorted(Counter(r["status"] for r in fixed).items())))
it = iter(fixed)
missing = [r for r in orig if not any(r == x for x in it)]
print("original rows not found, in order, in the fixed output:", missing)
