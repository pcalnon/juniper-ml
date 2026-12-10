#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25B (adversarial on round 24's changes: the demo copies' records, a restarted leg's copy and the restart recipe, item 35, the bar on the trio's ports, O13, the banners, #2360's new head, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p06_lists.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25B probe: compare the HANDOFF_*.md names in h1025's Supersedes line, its Changed list and the PR body
draft's Files with the branch's handoff paths.

Usage: p06_lists.py <branch_paths.txt> <h1025.md> <pr_draft.md>
"""
import re
import sys
from pathlib import Path

NAME = re.compile(r"HANDOFF_[0-9]{4}-[0-9]{2}-[0-9]{2}_[A-Za-z0-9._-]+?\.md")


def section(lines, start_pat, stop_pat):
    out, on = [], False
    for ln in lines:
        if re.search(start_pat, ln):
            on = True
        elif on and re.search(stop_pat, ln):
            break
        if on:
            out.append(ln)
    return "\n".join(out)


def main():
    branch = {p.rsplit("/", 1)[-1] for p in Path(sys.argv[1]).read_text().split() if "/HANDOFF_" in p}
    h = Path(sys.argv[2]).read_text(encoding="utf-8").splitlines()
    pr = Path(sys.argv[3]).read_text(encoding="utf-8").splitlines()
    sup = section(h, r"^\*\*Supersedes\*\*", r"^\*\*[A-Z][a-z]+\*\*:|^## ")
    chg = section(h, r"^## Changed by this session", r"^## (?!Changed)")
    files = section(pr, r"^## Files|^### Files|\*\*Files", r"^## (?!Files)")
    for label, text in (("Supersedes", sup), ("Changed list", chg), ("PR Files", files)):
        names = set(NAME.findall(text))
        rounds = {n for n in names if "phase16-round" in n}
        print(f"== {label}: {len(names)} names, {len(rounds)} round handoffs")
        print("   in branch, not named:", sorted(branch - names))
        print("   named, not in branch:", sorted(names - branch))


if __name__ == "__main__":
    main()
