# ---------------------------------------------------------------------------
# ARCHIVED VERBATIM, 2026-10-10: a probe from round 10 of the canopy E2E ledger's Phase 12 validation.
# Source: a tmpfs scratch directory, lane12R10A.q2NCDN/src/own_reader.py
# Written by Lane 12-R10A (measurement re-creation, on round 9's corrections), a review lane (a subagent), not by the orchestrator.
# Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon
# Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
# Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;
#   reports/e2e-canopy-2026-09-02/consensus/2026-10-10_validator_reports_phase12_round10.md
# Everything below this block is the lane's file, unmodified.
# ---------------------------------------------------------------------------
"""Lane 12-R10A's own finding-header reader, independent of e2e_finding_triage.py's pattern.

Usage: python3 -B own_reader.py <ledger.md> [<ledger2.md> ...]

For each file: every line that STARTS with a bold run whose first token is an F-<AREA>-<N> id (any separator after
the id), every '#'-heading carrying an F-id, and every bullet line whose first bold run is an F-id; then the set
the triage pattern matches; then the difference both ways.
"""

import re
import sys
from pathlib import Path

TRIAGE = re.compile(r"^\*\*(F-[A-Z0-9]+-\d+[a-z]?) — (.*?)\*\*", re.M | re.S)
ANY_BOLD_START = re.compile(r"^\*\*(F-[A-Z0-9]+-\d+[a-z]?)(\S*)(.{0,40})", re.M)
HEADING = re.compile(r"^#+ .*?\b(F-[A-Z0-9]+-\d+[a-z]?)\b", re.M)
BULLET_BOLD = re.compile(r"^\s*[-*] \*\*(F-[A-Z0-9]+-\d+[a-z]?)\b", re.M)
ANY_ID = re.compile(r"\bF-[A-Z0-9]+-\d+[a-z]?\b")


def main():
    for p in sys.argv[1:]:
        text = Path(p).read_text(encoding="utf-8")
        tri = []
        for m in TRIAGE.finditer(text):
            if m.group(1) not in tri:
                tri.append(m.group(1))
        anyb = {}
        for m in ANY_BOLD_START.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            anyb.setdefault(m.group(1), []).append((line, (m.group(2) + m.group(3))[:40]))
        heads = sorted({m.group(1) for m in HEADING.finditer(text)})
        bullets = sorted({m.group(1) for m in BULLET_BOLD.finditer(text)})
        ids = sorted(set(ANY_ID.findall(text)))
        print(f"== {p}")
        print(f"triage-pattern headers: {len(tri)}; bold-at-line-start ids: {len(anyb)}; heading ids: {len(heads)}; bullet-bold ids: {len(bullets)}; distinct ids anywhere: {len(ids)}")
        missed = sorted(set(anyb) - set(tri))
        print("bold-at-line-start but NOT matched by triage:", missed)
        for fid in missed:
            print("   ", fid, anyb[fid])
        print("heading ids not in triage:", sorted(set(heads) - set(tri)))
        print("bullet-bold ids not in triage:", sorted(set(bullets) - set(tri)))
        noheader = sorted(set(ids) - set(tri) - set(anyb))
        print("ids mentioned anywhere with no line-start bold header:", noheader)
        # F-CANOPY numbering gaps
        nums = sorted(int(i.split("-")[2].rstrip("abcdefghijklmnopqrstuvwxyz")) for i in set(tri) | set(anyb) if i.startswith("F-CANOPY-"))
        allnums = set(nums)
        gaps = [n for n in range(1, max(nums) + 1) if n not in allnums]
        print("F-CANOPY numbers with a line-start bold header:", len(allnums), "max", max(nums), "gaps:", gaps)


if __name__ == "__main__":
    main()
