#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'reloc/scan_case_nonvacuous.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Run the freeze's new scan known answer against both relocator versions: it must fail on the old one."""
import importlib.util
import sys

text = (
    "A claim (`dashboard_manager.py:11`, `:25`) holds.\n\n"
    "Another (`:30`) on `:8052`, and (`:40` at `4f69524b`).\n\n"
    "A ``double`` span, then (`dashboard_manager.py:50`).\n"
)
hunks = [(10, 0, 11, 2), (20, 3, 21, 0), (30, 2, 30, 4)]
for path in sys.argv[1:]:
    spec = importlib.util.spec_from_file_location("r", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    rows = m.scan(text, {"src/frontend/dashboard_manager.py": hunks}, "25c5c887")
    got = [(r["file"], r["old"], r["status"], r.get("new")) for r in rows]
    print(path.rsplit("/", 1)[-1], len(got), got[-1])
