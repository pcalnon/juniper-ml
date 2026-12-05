#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28B (adversarial on round 27's changes: O13 and C6 with the owner's answer of 2026-11-06, round 26's record as corrected, item 29's .sha time, the G5 account at 97, the banners, the records, the pre-freeze HEAD move and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p07_claim_sweep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R28B probe p07: search living documents, paragraphs joined, for claims about O13's pull ruling.

Patterns (case-insensitive), each a claim not a phrasing:
  A  the plan / #2415 / v1.15.11 "records" a ruling (any of those within 120 chars of "record")
  B  any pull of / who pulls the canopy primary near "ruled" / "ruling" / "open" / "O13"
  C  "2026-11-06" or "kept open" near a pull
  D  any "who" within 40 chars of a pull and any pull within 30 of a primary (round 26's form)
Paragraphs are blank-line separated blocks, list items split at lines beginning "- " or "N. ".
Only paragraphs outside a Consensus record's round entries are reported for the ledger (Phase 16's
record lines are given by number range on the command line).

Usage: python3 -I p07_claim_sweep.py <file> [<skip_from> <skip_to>] ...
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


PATS = {
    "A": re.compile(r"(#2415|v1\.15\.11|consolidated plan|the plan)[^.]{0,120}record|record[^.]{0,60}(#2415|v1\.15\.11)", re.I),
    "B": re.compile(r"(canopy primary|canopy's primary)[^.]{0,160}(ruled|ruling|open|O13)|(ruled|ruling)[^.]{0,80}canopy primary", re.I),
    "C": re.compile(r"(2026-11-06|kept open|kept it open|stays open)[^.]{0,160}pull|pull[^.]{0,160}(2026-11-06|kept open|stays open)", re.I),
    "D": re.compile(r"who.{0,40}pull.{0,30}primar|who.{0,40}primar", re.I),
}


def paragraphs(lines, skips):
    cur, start = [], None
    for i, ln in enumerate(lines, 1):
        if any(a <= i <= b for a, b in skips):
            if cur:
                yield start, " ".join(cur)
                cur, start = [], None
            continue
        s = ln.strip()
        newitem = bool(re.match(r"^(\s*)(- |\d+\. |> )", ln)) and not ln.startswith(">  ")
        if not s:
            if cur:
                yield start, " ".join(cur)
            cur, start = [], None
            continue
        if newitem and cur and not ln.startswith(">"):
            yield start, " ".join(cur)
            cur, start = [], None
        if start is None:
            start = i
        cur.append(s.lstrip("> ").strip())
    if cur:
        yield start, " ".join(cur)


def main():
    path = sys.argv[1]
    nums = [int(x) for x in sys.argv[2:]]
    skips = list(zip(nums[0::2], nums[1::2]))
    lines = _p16_read(path, encoding="utf-8").splitlines()
    for start, para in paragraphs(lines, skips):
        hits = [k for k, p in PATS.items() if p.search(para)]
        if hits:
            m = None
            for k in hits:
                m = PATS[k].search(para)
                lo = max(0, m.start() - 90)
                print(f"{path.split('/')[-1]}:{start} [{k}] ...{para[lo:m.end() + 60]}...")


if __name__ == "__main__":
    main()
