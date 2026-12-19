#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26B (adversarial on round 25's changes: O13's ruling, a restarted leg's start and copy, the restart recipe, the classes and their greps, #2360's step, item 35, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p16_handoff_lists.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26B probe p16: the round handoffs named in h1025's Supersedes line, its recipe (Remaining step 1's
parenthetical), its Changed list's handoff bullet, and the PR body draft's Files' handoff bullet, against the round
handoffs among the branch's paths (branch_paths.txt). Prints each list's size and its differences from the branch's."""
import re
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
RX = re.compile(r"HANDOFF_2026-1[01]-\d\d_canopy-phase16-round[0-9a-z-]+?-next\.md")


def names(text):
    return set(RX.findall(text))


def section(text, start_pat, end_pat):
    i = re.search(start_pat, text, re.M)
    j = re.search(end_pat, text[i.end():], re.M)
    return text[i.start(): i.end() + (j.start() if j else len(text))]


def main():
    branch = {p.rsplit("/", 1)[-1] for p in (D / "branch_paths.txt").read_text(encoding="utf-8").split() if "canopy-phase16-round" in p}
    h = (D / "x/h1025.md").read_text(encoding="utf-8")
    pr = (D / "x/pr_body.md").read_text(encoding="utf-8")
    lists = {
        "Supersedes": names(section(h, r"^\*\*Supersedes\*\*", r"^\*\*Runs beside\*\*")),
        "recipe": names(section(h, r"rounds 4 and 5 ran from", r"\(rounds 10 and 12, Lanes 16P-R10B and\s+16P-R12B\)")),
        "Changed": names(section(h, r"^- \*\*Handoffs in `prompts", r"^  - PORTED banners")),
        "PR Files": names(section(pr, r"^- Handoffs:", r"^  - the two 2026-10-10 handoffs")),
    }
    print(f"branch round handoffs: {len(branch)}")
    for k, v in lists.items():
        print(f"{k}: {len(v)}; missing {sorted(branch - v)}; extra {sorted(v - branch)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
