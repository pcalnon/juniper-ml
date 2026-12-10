# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork3/f3_supersedes_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F3 of Lane 16P-R35B: compare h1025's Supersedes line, its recipe's handoff list and its Changed list with the
Phase 16 round handoffs actually in the tree at 9645cbbc (the extraction tree_9645/), and report whether each carries
a SUPERSEDED banner in its first 40 lines and which handoff that banner names as its superseder. Prints no text
holding '@'. Usage: python3 -B f3_supersedes_check.py <lane_dir>
"""

import re
import sys
from pathlib import Path

lane = Path(sys.argv[1])
hdir = lane / "tree_9645" / "prompts" / "thread-handoff_automated-prompts"
h1025 = (lane / "src" / "h1025_9645.md").read_text(encoding="utf-8").split("\n")
pat = re.compile(r"HANDOFF_2026-1[01]-\d\d_canopy-phase16-[A-Za-z0-9-]+\.md")
in_tree = sorted(p.name for p in hdir.glob("HANDOFF_2026-1*_canopy-phase16-round*.md"))
print(f"round handoffs in the tree: {len(in_tree)}")


def names(lo, hi):
    return set(pat.findall("\n".join(h1025[lo - 1:hi])))


sup = names(10, 47)
recipe = names(117, 180)
changed = names(940, 1000)
for label, s in (("Supersedes :10-47", sup), ("recipe :117-180", recipe), ("Changed :940-1000", changed)):
    rnd = {n for n in s if "-round" in n}
    print(f"{label}: {len(rnd)} round handoffs named; not in tree: {sorted(rnd - set(in_tree))}; in tree, not named: {sorted(set(in_tree) - rnd)}")
for n in in_tree:
    head = (hdir / n).read_text(encoding="utf-8").split("\n")[:40]
    txt = "\n".join(head)
    has = "SUPERSEDED" in txt
    m = re.search(r"SUPERSEDED\*\*\s+by\s+`([^`]+)`", txt)
    by = m.group(1)[:60] if m else "-"
    print(f"  {'Y' if has else 'N'} {n[:80]} by {by}")
