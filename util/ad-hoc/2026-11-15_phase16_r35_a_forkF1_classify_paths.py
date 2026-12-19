#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF1/classify_paths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Classify the name-status list of 1e5ac104..57ab577a into the groups the pass's docstring and the record name.

Usage: classify_paths.py <name-status file>. Prints each class's count and, for small classes, its members.
"""
import re
import sys
from collections import OrderedDict


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


classes = OrderedDict(
    [
        ("M: the pass's eight files", lambda s, p: s == "M"),
        ("A: lane a probes (2026-11-14_phase16_r34_a_*.py)", lambda s, p: re.fullmatch(r"util/ad-hoc/2026-11-14_phase16_r34_a_.*\.py", p)),
        ("A: lane b probes (2026-11-14_phase16_r34_b_*.py)", lambda s, p: re.fullmatch(r"util/ad-hoc/2026-11-14_phase16_r34_b_.*\.py", p)),
        ("A: orchestrator fc probes (_r34_o_r34_fc_*.py)", lambda s, p: re.fullmatch(r"util/ad-hoc/2026-11-15_phase16_r34_o_r34_fc_.*\.py", p)),
        ("A: orchestrator rd probes (_r34_o_r34_rd_*.py)", lambda s, p: re.fullmatch(r"util/ad-hoc/2026-11-15_phase16_r34_o_r34_rd_.*\.py", p)),
        ("A: orchestrator rl probes (_r34_o_r34_rl_*.py)", lambda s, p: re.fullmatch(r"util/ad-hoc/2026-11-15_phase16_r34_o_r34_rl_.*\.py", p)),
        ("A: orchestrator other .py (_r34_o_*.py)", lambda s, p: re.fullmatch(r"util/ad-hoc/2026-11-15_phase16_r34_o_.*\.py", p)),
        ("A: orchestrator .bash (_r34_o_*.bash)", lambda s, p: re.fullmatch(r"util/ad-hoc/2026-11-15_phase16_r34_o_.*\.bash", p)),
        ("A: the pass", lambda s, p: p == "util/ad-hoc/2026-11-15_phase16_ledger_round34_corrections.py"),
        ("A: handoffs", lambda s, p: p.startswith("prompts/")),
        ("A: report archive", lambda s, p: p.startswith("reports/e2e-canopy-2026-09-02/consensus/")),
        ("A: briefs", lambda s, p: p.startswith("reports/e2e-canopy-2026-09-02/drafts/")),
        ("other", lambda s, p: True),
    ]
)


def main():
    rows = [l.rstrip("\n").split("\t") for l in _p16_lines(sys.argv[1], encoding="utf-8") if l.strip()]
    got = OrderedDict((k, []) for k in classes)
    for st, p in rows:
        for k, f in classes.items():
            if f(st, p):
                got[k].append(p)
                break
    total = 0
    for k, v in got.items():
        total += len(v)
        print(f"{len(v):>4}  {k}")
        if 0 < len(v) <= 10:
            for p in v:
                print(f"        {p}")
    print(f"{total:>4}  total")


if __name__ == "__main__":
    main()
