#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'wrap_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lines the round-2 pass added that are much longer, or much shorter, than their file's usual wrap.

Usage: wrap_check.py <pass.py> <tree_after>
"""
import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("p", sys.argv[1])
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
root = Path(sys.argv[2])
for path, _old, new in p.SUBS:
    text = (root / path).read_text(encoding="utf-8").split("\n")
    for ln in new.split("\n"):
        if len(ln) > 122 and not ln.lstrip().startswith("|") and "`" in ln or len(ln) > 122 and not ln.lstrip().startswith("|"):
            n = text.index(ln) + 1 if ln in text else "?"
            print(f"LONG  {len(ln):3d} {path.rsplit('/', 1)[-1][:40]}:{n}: {ln[:90]}...")
    lines = new.split("\n")
    for i, ln in enumerate(lines[:-1]):
        nxt = lines[i + 1]
        if 0 < len(ln) < 85 and nxt.strip() and not nxt.lstrip().startswith(("-", "|", "#", ">")) and not ln.rstrip().endswith((".", ":", ";")) and len(nxt) > 40:
            n = text.index(ln) + 1 if ln in text else "?"
            print(f"SHORT {len(ln):3d} {path.rsplit('/', 1)[-1][:40]}:{n}: {ln}")
