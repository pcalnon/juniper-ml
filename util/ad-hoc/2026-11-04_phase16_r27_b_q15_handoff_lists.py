#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27B (adversarial on round 26's changes: C6 and O13, the archive record's Round 25 corrections, the gate scripts' hand archive, #2360's fetch before merge-tree, a stopped leg's .sha time, the bar's f008 step, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q15_handoff_lists.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27B probe: compare the round handoffs the branch adds (git diff --name-only
f694a450 bec1f529, saved to a file) with the names in h1025's Supersedes line, its recipe, its
Changed list and the PR body draft's Files (files extracted from git objects).

Usage: q15_handoff_lists.py <branch_names.txt> <h1025.md> <pr_body.md>
"""
import re
import sys
from pathlib import Path

RX = re.compile(r"HANDOFF_\d{4}-\d{2}-\d{2}_canopy-phase16-round[0-9a-z-]+\.md")


def section(text, start, end):
    i = text.find(start)
    if i < 0:
        return ""
    j = text.find(end, i + len(start)) if end else -1
    return text[i: j if j > 0 else len(text)]


def main():
    names = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
    added = sorted({Path(n.split("\t")[-1]).name for n in names if RX.search(n)})
    h = Path(sys.argv[2]).read_text(encoding="utf-8")
    pr = Path(sys.argv[3]).read_text(encoding="utf-8")
    print(f"branch adds {len(added)} round handoffs")
    sup = section(h, "**Supersedes**", "\n\n")
    if not sup:
        sup = section(h, "Supersedes", "\n\n")
    m = re.search(r"and the (\w+(?:-\w+)?) round\s+handoffs", sup)
    print("Supersedes word:", m.group(1) if m else None)
    lists = {
        "supersedes": set(RX.findall(sup)),
        "recipe": set(RX.findall(section(h, "round recipe", "\n\n"))) if "round recipe" in h else set(),
        "changed": set(RX.findall(section(h, "## Changed by this session", None))),
        "pr_files": set(RX.findall(section(pr, "## Files", "\n## "))),
    }
    for key, s in lists.items():
        print(f"{key}: {len(s)}; missing {sorted(set(added) - s)}; extra {sorted(s - set(added))}")


if __name__ == "__main__":
    main()
