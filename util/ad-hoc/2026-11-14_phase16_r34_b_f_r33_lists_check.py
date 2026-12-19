#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_r33/lists_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B, fork f_r33: h1025's Supersedes line, recipe and Changed list, and the PR body draft's Files,
against the tree at 1e5ac104 (out/lstree_1e5a.txt, out/ns_1e5a.txt) and scratch copies of the two documents.

Prints: the round handoffs each list names, against the 33 in the tree; which of the tree's round handoffs each list
lacks; the recipe's round -> handoff pairs for rounds 30 to 34; and counts the Changed list and the Files give
against the tree's.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ART = HERE.parent / "art_1e5a"
RH = re.compile(r"HANDOFF_\d{4}-\d{2}-\d{2}_canopy-phase16-round\d+[a-z0-9-]*\.md")


def tree_round_handoffs():
    out = []
    for ln in (HERE / "out" / "lstree_1e5a.txt").read_text().splitlines():
        p = ln.split("\t", 1)[1]
        if p.startswith("prompts/thread-handoff_automated-prompts/") and RH.search(p):
            out.append(p.rsplit("/", 1)[1])
    return sorted(out)


def span(lines, start_pat, end_pat):
    a = next(i for i, ln in enumerate(lines) if re.search(start_pat, ln))
    b = next(i for i, ln in enumerate(lines[a + 1:], a + 1) if re.search(end_pat, ln))
    return a, b


def main():
    tree = tree_round_handoffs()
    print(f"tree at 1e5ac104: {len(tree)} round handoffs")
    h = (ART / "h1025.md").read_text().split("\n")
    # Supersedes: from the line that starts **Supersedes** to the line that starts **Runs beside**
    a, b = span(h, r"^\*\*Supersedes\*\*", r"^\*\*Runs beside\*\*")
    sup = RH.findall(" ".join(h[a:b]))
    print(f"h1025 Supersedes (:{a + 1}-{b}): names {len(sup)} round handoffs, {len(set(sup))} distinct; not in tree: {sorted(set(sup) - set(tree))}; tree's not named: {sorted(set(tree) - set(sup))}")
    # the recipe parenthesis: step 1 up to the first sub-bullet '   - Find it with'
    a2 = next(i for i, ln in enumerate(h) if ln.startswith("1. **Land the PR**"))
    b2 = next(i for i, ln in enumerate(h[a2:], a2) if ln.startswith("   - Find it with"))
    rec = " ".join(x.strip() for x in h[a2:b2])
    names = RH.findall(rec)
    print(f"h1025 recipe (:{a2 + 1}-{b2}): names {len(names)} handoff mentions, {len(set(names))} distinct; not in tree: {sorted(set(names) - set(tree))}; tree's not named: {sorted(set(tree) - set(names))}")
    k = rec.find("and round 30 from")
    print("   recipe, rounds 30 on: " + rec[k:k + 1500])
    # Changed list
    a3 = next(i for i, ln in enumerate(h) if ln.startswith("## Changed by this session"))
    ch = " ".join(h[a3:])
    names3 = RH.findall(ch)
    print(f"h1025 Changed list (:{a3 + 1}-end): names {len(names3)} round handoffs, {len(set(names3))} distinct; not in tree: {sorted(set(names3) - set(tree))}; tree's not named: {sorted(set(tree) - set(names3))}")
    pr = (ART / "prbody.md").read_text()
    names4 = RH.findall(pr)
    print(f"PR body draft: names {len(names4)} round handoffs, {len(set(names4))} distinct; not in tree: {sorted(set(names4) - set(tree))}; tree's not named: {sorted(set(tree) - set(names4))}")
    # every round handoff carries a SUPERSEDED banner? (first 12 lines of each, from extracted copies if present)
    hd = HERE / "handoffs_1e5a"
    if hd.is_dir():
        missing = []
        for n in tree:
            f = hd / n
            if not f.exists():
                missing.append(n + " (no copy)")
                continue
            head = "\n".join(f.read_text().split("\n")[:14])
            if "SUPERSEDED" not in head:
                missing.append(n)
        print(f"round handoffs without SUPERSEDED in their first 14 lines: {missing}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
