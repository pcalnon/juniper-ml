#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13B (adversarial on round 12's changes: the trio's stop or restart with its own guard directory, C1 and A9's copy step, the G-TMP step now that #2360 is DIRTY, the leg restart's log copy) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03_gtmp_files.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13B probe p03: count gate G-TMP literal lines in given local files (downloads kept as .txt).

Uses juniper-ml#2360's checker at 96c54b9f (tools/), its literal_lines(). Prints per-file counts and the line
numbers only, never a line's text.
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gtmp", HERE / "tools" / "tmp_path_literal_check_96c54b9f.py")
gtmp = importlib.util.module_from_spec(spec)
sys.modules["gtmp"] = gtmp
spec.loader.exec_module(gtmp)

for arg in sys.argv[1:]:
    hits = gtmp.literal_lines(Path(arg).read_bytes())
    print(f"{arg}: {len(hits)} literal line(s) at {[n for n, _ in hits]}")
