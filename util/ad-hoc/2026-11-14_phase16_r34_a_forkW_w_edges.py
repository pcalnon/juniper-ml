#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkW/w_edges.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork W of Lane 16P-R34A: print the edges of each round-33 window in 4963cb52's files with the archived show tool
(tools/r15_show.py, a scratch copy of util/ad-hoc/2026-10-28_phase16_r15_o_show.py): two lines before the window, its
first two lines, its last two lines and two lines after it. The ranges are read from w_windows_out.txt's table.

usage: w_edges.py <lane scratch> [full]     (with "full", whole windows are printed instead of edges)
"""
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LANE = Path(sys.argv[1])
FULL = len(sys.argv) > 2 and sys.argv[2] == "full"
FILES = {
    "LEDGER": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "H_1025": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    "H_PARENT": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md",
    "H_R30RP": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",
    "H_R30F": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    "H_R31RP": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",
    "H_R31F": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md",
    "H_R32RP": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-09_canopy-phase16-round32-reports-in-pass-next.md",
}
rows = []
for ln in (HERE / "w_windows_out.txt").read_text(encoding="utf-8").split("\n"):
    m = re.match(r"\| (\d+) \| (\w+) \| (\w+) \| :(\d+)-(\d+) \| :(\d+)-(\d+) \|", ln)
    if m:
        rows.append((int(m.group(1)), m.group(2), m.group(3), int(m.group(6)), int(m.group(7))))
only = {int(x) for x in sys.argv[3:]} if len(sys.argv) > 3 else None
for k, const, kind, s, e in rows:
    if only and k not in only:
        continue
    path = LANE / "ref_4963" / FILES[const]
    n = len(path.read_text(encoding="utf-8").split("\n"))
    if FULL:
        ranges = [f"{max(1, s - 2)}-{min(n, e + 2)}"]
    else:
        ranges = [f"{max(1, s - 2)}-{min(e, s + 1)}", f"{max(s, e - 1)}-{min(n, e + 2)}"]
    print(f"=== [{k}] {const} {kind} 4963cb52 :{s}-{e}")
    out = subprocess.run([sys.executable, "-B", str(HERE / "tools" / "r15_show.py"), str(path), *ranges], capture_output=True, text=True, check=True).stdout
    sys.stdout.write(out)
