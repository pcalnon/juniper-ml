#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'cq/r2_fix_diffs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For each fixed round-2 probe: the lane's original (scratch) against the freeze's archived body, every changed line.

The archived file is: [shebang] + 3 archiver header lines + the fixer's header line + body. The fixer's helper block
is shown too. Prints every removed (-) and added (+) line, so each rewritten line can be read.

Usage: r2_fix_diffs.py <scratch_root> <freeze_adhoc_dir>
"""
import difflib
import re
import sys
from pathlib import Path

scratch, adhoc = Path(sys.argv[1]), Path(sys.argv[2])
LANES = {"a": scratch / "lane16PR2A", "b": scratch / "lane16PR2B"}
for f in sorted(adhoc.glob("2026-10-24_phase16_r2_*.py")):
    t = f.read_text(encoding="utf-8")
    if "# CodeQL fixes by" not in t:
        continue
    lane = re.search(r"\(lane '(\w)'\)", t).group(1)
    rel = re.search(r"tmpfs scratch path '([^']+)'", t).group(1)
    src = (LANES[lane] / rel).read_text(encoding="utf-8")
    a = src.splitlines()
    b = [ln for ln in t.splitlines() if not ln.startswith(("# Archived 2026-10-24: Phase 16 review", "# Its own probe, copied from", "# Paths and ports inside are the lane's own."))]
    print("=" * 8, f.name[len("2026-10-24_phase16_"):], "<-", f"{lane}:{rel}")
    for x in difflib.unified_diff(a, b, "orig", "fixed", lineterm="", n=0):
        if x.startswith(("---", "+++")):
            continue
        print("   ", x[:200])
