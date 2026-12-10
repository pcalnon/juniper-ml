# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'path_classes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A item 1: class round 32's 167 changed paths against the pass's "Not part of this pass" list.

Usage: python3 -B path_classes.py r32_changed_paths.txt pass_r32.py
"""

import ast
import re
import sys
from collections import Counter
from pathlib import Path


def main():
    paths = Path(sys.argv[1]).read_text(encoding="utf-8").split()
    src = Path(sys.argv[2]).read_text(encoding="utf-8")
    tree = ast.parse(src)
    consts = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            consts[node.targets[0].id] = node.value.value
    pass_files = {v for k, v in consts.items() if k in ("LEDGER", "H_1025", "PR_DRAFT", "ARCHIVE_RUNS", "H_PARENT", "H_R25F", "H_R28RP", "H_R30F", "H_R31RP")}
    cls = Counter()
    other = []
    for p in paths:
        if p in pass_files:
            cls["pass file"] += 1
        elif p == "util/ad-hoc/2026-11-09_phase16_ledger_round32_corrections.py":
            cls["the pass"] += 1
        elif re.match(r"util/ad-hoc/2026-11-09_phase16_r32_a_.*\.py$", p):
            cls["lane a probe"] += 1
        elif re.match(r"util/ad-hoc/2026-11-09_phase16_r32_b_.*\.py$", p):
            cls["lane b probe"] += 1
        elif re.match(r"util/ad-hoc/2026-11-09_phase16_r32_o_r32_rd_.*\.py$", p):
            cls["lane o fork rd"] += 1
        elif re.match(r"util/ad-hoc/2026-11-09_phase16_r32_o_.*\.py$", p):
            cls["lane o py (not rd)"] += 1
        elif p == "util/ad-hoc/2026-11-09_phase16_r32_o_r32_rebuild_and_gate.bash":
            cls["gate script"] += 1
        elif p.endswith("2026-11-09_validator_reports_phase16_port_round32.md"):
            cls["report archive"] += 1
        elif re.match(r"reports/e2e-canopy-2026-09-02/drafts/lane16PR32", p):
            cls["brief"] += 1
        elif p.endswith(("HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md", "HANDOFF_2026-11-09_canopy-phase16-round32-reports-in-pass-next.md")):
            cls["new handoff"] += 1
        else:
            other.append(p)
    for k, v in sorted(cls.items()):
        print(f"{v:4d} {k}")
    print(f"{sum(cls.values()):4d} total classed; other: {other}")
    print("pass files declared:", len(pass_files))


if __name__ == "__main__":
    main()
