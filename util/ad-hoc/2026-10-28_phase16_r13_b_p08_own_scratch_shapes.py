#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13B (adversarial on round 12's changes: the trio's stop or restart with its own guard directory, C1 and A9's copy step, the G-TMP step now that #2360 is DIRTY, the leg restart's log copy) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p08_own_scratch_shapes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13B probe p08: housekeeping scan of this lane's own scratch directory.

Reports, by file name and count only, (a) files holding an email-address shape, and (b) for this lane's own
probes (p*.py at the top level), lines gate G-TMP or gate G5 would count. Prints no matched text.
"""
import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gtmp", HERE / "tools" / "tmp_path_literal_check_96c54b9f.py")
gtmp = importlib.util.module_from_spec(spec)
sys.modules["gtmp"] = gtmp
spec.loader.exec_module(gtmp)

EMAIL = re.compile(rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
HOME_LIT = re.compile(rb"/home/[a-z]")
with_email = []
for f in sorted(HERE.rglob("*")):
    if f.is_file() and f.stat().st_size < 64 * 1024 * 1024:
        n = len(EMAIL.findall(f.read_bytes()))
        if n:
            with_email.append((str(f.relative_to(HERE)), n))
print(f"files with an email-address shape: {len(with_email)}")
for name, n in with_email:
    print(f"   {name}: {n}")
for f in sorted(HERE.glob("p*.py")):
    data = f.read_bytes()
    print(f"{f.name}: G-TMP lines {len(gtmp.literal_lines(data))}, home-path lines {sum(1 for l in data.splitlines() if HOME_LIT.search(l))}")
