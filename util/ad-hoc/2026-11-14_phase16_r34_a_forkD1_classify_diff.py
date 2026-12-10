#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkD1/classify_diff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork D1 (Lane 16P-R34A): classify `git diff --name-status 36ef1019 4963cb52` (kept by the lane as
diff_names_36ef_4963.txt) into the classes round 33's pass's docstring and record give as inside or outside the pass.
Prints each class's count and any path that falls in no class."""
import collections
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


rows = [ln.rstrip("\n").split("\t") for ln in _p16_lines(sys.argv[1], encoding="utf-8") if ln.strip()]
cls = collections.Counter()
other = []
for st, path in rows:
    if st == "M":
        cls["M: the pass's ten files"] += 1
    elif re.fullmatch(r"util/ad-hoc/2026-11-09_phase16_r33_a_.*\.py", path):
        cls["A: lane a probes (.py)"] += 1
    elif re.fullmatch(r"util/ad-hoc/2026-11-09_phase16_r33_b_.*\.py", path):
        cls["A: lane b probes (.py)"] += 1
    elif re.fullmatch(r"util/ad-hoc/2026-11-09_phase16_r33_o_.*\.py", path):
        cls["A: lane o scripts (.py)"] += 1
    elif re.fullmatch(r"util/ad-hoc/2026-11-09_phase16_r33_o_.*\.bash", path):
        cls["A: lane o gate script (.bash)"] += 1
    elif path == "util/ad-hoc/2026-11-09_phase16_ledger_round33_corrections.py":
        cls["A: the pass"] += 1
    elif path == "prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-09_canopy-phase16-round33-reports-in-pass-next.md":
        cls["A: r33rp handoff"] += 1
    elif path == "reports/e2e-canopy-2026-09-02/consensus/2026-11-09_validator_reports_phase16_port_round33.md":
        cls["A: report archive"] += 1
    elif re.fullmatch(r"reports/e2e-canopy-2026-09-02/drafts/lane16PR33(A|B|)_?.*brief\.md", path):
        cls["A: briefs"] += 1
    else:
        other.append((st, path))
print(len(rows), "paths")
for k in sorted(cls):
    print(f"  {cls[k]:4d}  {k}")
print("unclassified:", other)
rd = [p for st, p in rows if re.fullmatch(r"util/ad-hoc/2026-11-09_phase16_r33_o_r33_rd_.*\.py", p)]
print("lane o r33_rd_* scripts:", len(rd))
af = [p for st, p in rows if re.search(r"_r33_a_f_", p)]
bf = [p for st, p in rows if re.search(r"_r33_b_f_", p)]
print("lane a forks' probes (a_f_*):", len(af), "; lane b forks' (b_f_*):", len(bf))
