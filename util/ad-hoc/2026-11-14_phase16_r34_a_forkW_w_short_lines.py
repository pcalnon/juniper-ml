#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkW/w_short_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork W of Lane 16P-R34A: run the archived short-lines tool (a scratch copy, tools/r33_short_lines.py) on each
superseded handoff at the commits the records date their short-line cites to, and print only the line numbers.

usage: w_short_lines.py <lane scratch>
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LANE = Path(sys.argv[1])
D = "prompts/thread-handoff_automated-prompts"
NAMES = {
    "r30f": f"{D}/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    "r31rp": f"{D}/HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",
    "r31f": f"{D}/HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md",
    "r32rp": f"{D}/HANDOFF_2026-11-09_canopy-phase16-round32-reports-in-pass-next.md",
    "r33rp": f"{D}/HANDOFF_2026-11-09_canopy-phase16-round33-reports-in-pass-next.md",
    "r30rp": f"{D}/HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",
}
RUNS = [
    ("r30f", "1067347f", HERE / "in" / "r30f_at_1067347f.md"),
    ("r30f", "36ef1019", LANE / "ref_36ef" / NAMES["r30f"]),
    ("r30f", "4963cb52", LANE / "ref_4963" / NAMES["r30f"]),
    ("r31rp", "1067347f", HERE / "in" / "r31rp_at_1067347f.md"),
    ("r31rp", "36ef1019", LANE / "ref_36ef" / NAMES["r31rp"]),
    ("r31rp", "4963cb52", LANE / "ref_4963" / NAMES["r31rp"]),
    ("r31f", "36ef1019", LANE / "ref_36ef" / NAMES["r31f"]),
    ("r31f", "4963cb52", LANE / "ref_4963" / NAMES["r31f"]),
    ("r32rp", "36ef1019", LANE / "ref_36ef" / NAMES["r32rp"]),
    ("r32rp", "4963cb52", LANE / "ref_4963" / NAMES["r32rp"]),
    ("r30rp", "36ef1019", LANE / "ref_36ef" / NAMES["r30rp"]),
    ("r30rp", "4963cb52", LANE / "ref_4963" / NAMES["r30rp"]),
    ("r33rp", "4963cb52", LANE / "ref_4963" / NAMES["r33rp"]),
]
for name, rev, path in RUNS:
    out = subprocess.run([sys.executable, "-B", str(HERE / "tools" / "r33_short_lines.py"), str(path)], capture_output=True, text=True, check=True).stdout
    shorts = [int(m.group(1)) for m in re.finditer(r"^SHORT line (\d+)", out, re.M)]
    odd = [int(m.group(1)) for m in re.finditer(r"^ODD line (\d+)", out, re.M)]
    n = len(path.read_text(encoding="utf-8").split("\n")) - 1
    print(f"{name} at {rev} ({n} lines): {len(shorts)} short {shorts}; odd {odd}")
