#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_cites/lists_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 4 open() closed.
"""Lane 16P-R33B fork f_cites: compare the round-handoff lists of h1025 (Supersedes, recipe, Changed list) and the PR
body draft's Files with the branch's added round handoffs, check each is bannered SUPERSEDED, and list the recipe's
round -> handoff mapping.

Usage: python3 lists_check.py <name_status.txt> <h1025.md> <prbody.md> <handoff_dir_at_tip>
"""
import os
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()

def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


ns, h1025, prbody, hdir = sys.argv[1:5]
added = sorted(
    os.path.basename(ln.split("\t")[1].strip())
    for ln in _p16_lines(ns, encoding="utf-8")
    if ln.startswith("A\t") and re.search(r"HANDOFF_[0-9-]+_canopy-phase16-round", ln)
)
print("branch adds round handoffs:", len(added))
H = _p16_read(h1025, encoding="utf-8").splitlines()
P = _p16_read(prbody, encoding="utf-8").splitlines()
pat = re.compile(r"HANDOFF_[0-9-]+_canopy-phase16-round[\w-]*?\.md")


def names(lines, a, b):
    out = []
    for ln in lines[a - 1:b]:
        out += pat.findall(ln)
    return out


sup = names(H, 10, 41)
recipe = names(H, 108, 156)
changed = names(H, 840, 880)
pr = names(P, 37, 53)
for label, lst in (("Supersedes", sup), ("recipe", recipe), ("Changed", changed), ("PR Files", pr)):
    s = set(lst)
    print(f"{label}: {len(lst)} names, {len(s)} distinct; missing {sorted(set(added) - s)}; extra {sorted(s - set(added))}")
    if label in ("Supersedes", "Changed", "PR Files"):
        print("   in date order:", lst == sorted(lst, key=lambda n: n) or "NOT sorted", "| duplicates:", sorted({n for n in lst if lst.count(n) > 1}))
print("banner check at tip:")
for n in added:
    t = _p16_read(os.path.join(hdir, n), encoding="utf-8").splitlines()
    head = "\n".join(t[:40])
    has = "SUPERSEDED" in head
    first = next((i + 1 for i, ln in enumerate(t) if "SUPERSEDED" in ln), None)
    print(f"  {n}: SUPERSEDED in first 40 lines: {has} (first at line {first})")
# recipe mapping
txt = " ".join(ln.strip() for ln in H[107:156])
print("recipe text mapping (round N ... from X / its pass from Y):")
for m in re.finditer(r"(rounds? [0-9]+(?: and [0-9]+)?) from (`[^`]+`|this step|that file too)(?:, its pass from (`[^`]+`)(?: and\s+(`[^`]+`))?)?", txt):
    print("  ", m.group(1), "<-", m.group(2), "| pass:", m.group(3), m.group(4) or "")
