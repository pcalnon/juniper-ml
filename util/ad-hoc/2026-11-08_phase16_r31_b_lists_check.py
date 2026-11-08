#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31B (adversarial on round 30's changes: the G5 account, the G-TMP step and the count #2360 owes, the sweep's selection, item 29, the primaries since the freeze, the banners and r30f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'lists_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Check h1025's Supersedes line, recipe and Changed list, and the PR body draft's Files, against the new handoffs.

Lane 16P-R31B probe. Inputs are extractions in this directory: h1025_36f4.md, pr_body_36f4.md, new_handoffs.txt.
"""

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAME = re.compile(r"HANDOFF_\d{4}-\d{2}-\d{2}_canopy-phase1[26]-[A-Za-z0-9-]+?\.md")


def names_in(text):
    return NAME.findall(text)


def main():
    new = [ln.strip() for ln in (HERE / "new_handoffs.txt").read_text().splitlines() if ln.strip()]
    rounds = sorted(n for n in new if "phase16-round" in n)
    oct10 = sorted(n for n in new if "phase12-round" in n)
    print(f"new handoffs: {len(new)}; round handoffs: {len(rounds)}; 2026-10-10: {len(oct10)}")
    h = (HERE / "h1025_36f4.md").read_text(encoding="utf-8").splitlines()

    def span(a, b):
        return "\n".join(h[a - 1 : b])

    sections = {
        "supersedes (:10-37)": span(10, 37),
        "recipe (:118-148)": span(118, 148),
        "changed list (:808-837)": span(808, 837),
    }
    pr = (HERE / "pr_body_36f4.md").read_text(encoding="utf-8")
    m = re.search(r"(?ms)^## Files.*?(?=^## |\Z)", pr)
    sections["PR body Files"] = m.group(0) if m else pr
    for label, text in sections.items():
        found = names_in(text)
        uniq = sorted(set(found))
        r = sorted(n for n in uniq if "phase16-round" in n)
        missing = [n for n in rounds if n not in r]
        extra = [n for n in r if n not in rounds]
        dup = sorted({n for n in found if found.count(n) > 1})
        o = sorted(n for n in uniq if "phase12-round" in n)
        print(f"{label}: round handoffs named {len(r)}; missing {missing}; extra {extra}; repeated {dup}; 10-10 {len(o)}")
    sup = sections["supersedes (:10-37)"]
    w = re.search(r"the ([a-z-]+) round\s+handoffs", sup)
    print("supersedes count word:", w.group(1) if w else None)


if __name__ == "__main__":
    main()
