#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28B (adversarial on round 27's changes: O13 and C6 with the owner's answer of 2026-11-06, round 26's record as corrected, item 29's .sha time, the G5 account at 97, the banners, the records, the pre-freeze HEAD move and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p09_handoff_lists.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 3 open() closed.
"""Lane 16P-R28B probe p09: the round handoffs named in h1025's Supersedes line, its round recipe and its Changed
list, and in the PR body draft's Files, against the branch's added round handoffs (git diff --name-status
f694a450 c5e1a1bb) and the SUPERSEDED banner each carries at the freeze (read from an extracted prompts dir).

Usage: python3 -I p09_handoff_lists.py <h1025.md> <prbody.md> <branch_names.txt> <extracted prompts dir>
"""
import re
import sys
from pathlib import Path


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()

def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


PAT = re.compile(r"HANDOFF_2026-1[01]-\d\d_canopy-phase16-round[0-9a-z-]+?\.md")


def names_between(text, start, end):
    i = text.find(start)
    j = text.find(end, i + len(start))
    return PAT.findall(text[i:j]) if i >= 0 and j >= 0 else None


def main():
    h = _p16_read(sys.argv[1], encoding="utf-8")
    pr = _p16_read(sys.argv[2], encoding="utf-8")
    branch = [ln.split("\t", 1)[1].strip() for ln in _p16_lines(sys.argv[3], encoding="utf-8") if ln.strip()]
    pdir = Path(sys.argv[4])
    rounds = sorted(Path(p).name for p in branch if PAT.search(Path(p).name) and p.startswith("prompts/"))
    print("branch round handoffs:", len(rounds))
    sup = names_between(h, "**Supersedes**:", "**Runs beside**")
    recipe = names_between(h, "1. **Land the PR**", "Find it with")
    changed = names_between(h, "## Changed by this session", "PORTED banners on")
    files = names_between(pr, "## Files", "the two 2026-10-10 handoffs")
    for label, lst in (("Supersedes", sup), ("recipe", recipe), ("Changed", changed), ("PR Files", files)):
        s = set(lst or [])
        print(f"{label}: {len(lst or [])} names, {len(s)} distinct; missing {sorted(set(rounds) - s)}; extra {sorted(s - set(rounds))}")
    # the count word in the Supersedes line
    m = re.search(r"and the ([a-z-]+) round\s+handoffs", h)
    print("Supersedes count word:", m.group(1) if m else None)
    # banners
    nob = []
    for r in rounds:
        t = (pdir / r).read_text(encoding="utf-8")
        if "**SUPERSEDED**" not in t[:600]:
            nob.append(r)
    print("round handoffs without a SUPERSEDED banner in their first 600 chars:", nob)


if __name__ == "__main__":
    main()
