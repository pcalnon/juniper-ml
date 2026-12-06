# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 4 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R4A.B86lgL/bin/show.py
# Written by Lane 12-R4A (measurement re-creation, on round 3's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round4.md
# Everything below this block is the lane's file, modified 2026-10-10 only for CodeQL (py/file-not-always-closed: it closes the files it opens),
# predicted before its PR by util/ad-hoc/2026-10-05_codeql_python_prescreen.py; what it computes is unchanged.
# The edits: util/ad-hoc/2026-10-10_phase12_probes_codeql_fixes.py.
# ---------------------------------------------------------------------------
"""Print numbered line ranges of files.

usage: python3 -B show.py <file> <a-b> [<a-b> ...] [-- <file> <a-b> ...]
"""
import sys

args = sys.argv[1:]
groups, cur = [], []
for a in args:
    if a == "--":
        groups.append(cur)
        cur = []
    else:
        cur.append(a)
if cur:
    groups.append(cur)
for g in groups:
    path, *ranges = g
    with open(path, encoding="utf-8", errors="replace") as fh:
        lines = fh.read().split("\n")
    print(f"== {path}")
    for r in ranges:
        a, _, b = r.partition("-")
        a = int(a)
        b = int(b) if b else a
        for i in range(a, b + 1):
            if 1 <= i <= len(lines):
                print(f"{i:6d}  {lines[i - 1]}")
        print("   ...")
