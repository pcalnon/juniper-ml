#!/usr/bin/env python3
# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-C (records, consistency, conventions and hygiene) (lane 'c').
# Its own probe, copied from the lane's tmpfs scratch path 'check3_census_windows.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed, 0 unused import(s), 0 unread global(s) renamed.
"""Print per-window census totals from the archived census_totals_rerun.jsonl (non-JSON lines skipped)."""
import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


for line in _p16_lines(sys.argv[1], encoding="utf-8"):
    line = line.strip()
    if not line.startswith("{"):
        print("non-JSON line:", line[:120])
        continue
    d = json.loads(line)
    print(d["file"].rsplit("/", 1)[-1], "whole", d["whole"], "windows_sum", d["windows_sum"], "fires", d["fires"])
    for k, v in d["per_window"].items():
        print("    ", k, v)
    print("     verdicts", d["trigger_verdicts"], "baseline", d["baseline_verdict"])
