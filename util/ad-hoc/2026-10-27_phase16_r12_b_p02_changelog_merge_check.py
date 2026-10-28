#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12B (adversarial on round 11's changes: the kill rule's narrowed exception, copy-first removals, the G-TMP step under a DIRTY #2360, the leg restart) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p02_changelog_merge_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12B probe 02: does #2360's merge commit 96c54b9f lose or duplicate a CHANGELOG entry?

Inputs are gh api downloads (saved as .txt) of CHANGELOG.md at the merge base a829804b, #2360's pre-merge head
edb1d0fe, main's ff6cc37d and the merge 96c54b9f. For every line, a clean union of both sides' changes would hold
ours + theirs - base copies; any line whose count in the merge differs is printed. Then the [Unreleased] section's
subsection headings and top-level bullets are listed for the merge, and each side's added top-level bullets are
checked to occur exactly once there.
"""

import re
import sys
from collections import Counter
from pathlib import Path

D = Path(sys.argv[1])
FILES = {
    "base": D / "CHANGELOG_a829804b_base.md.txt",
    "ours": D / "CHANGELOG_edb1d0fe.md.txt",
    "theirs": D / "CHANGELOG_ff6cc37d.md.txt",
    "merged": D / "CHANGELOG_96c54b9f.md.txt",
}
T = {k: v.read_text(encoding="utf-8").splitlines() for k, v in FILES.items()}
C = {k: Counter(v) for k, v in T.items()}

print("line counts:", {k: len(v) for k, v in T.items()})
diffs = []
for line in set(C["base"]) | set(C["ours"]) | set(C["theirs"]) | set(C["merged"]):
    want = C["ours"][line] + C["theirs"][line] - C["base"][line]
    got = C["merged"][line]
    if want != got:
        diffs.append((line, want, got))
print(f"lines whose merged count differs from ours+theirs-base: {len(diffs)}")
for line, want, got in sorted(diffs, key=lambda x: x[0]):
    print(f"  want={want} got={got} line={line[:120]!r}")


def unreleased(lines):
    start = next(i for i, l in enumerate(lines) if l.startswith("## [Unreleased]"))
    end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith("## ["))
    return lines[start:end]


def top_bullets(sec):
    return [l for l in sec if re.match(r"^- \*\*", l)]


for name in ("base", "ours", "theirs", "merged"):
    sec = unreleased(T[name])
    heads = [l for l in sec if l.startswith("### ")]
    print(f"{name}: [Unreleased] {len(sec)} lines, headings {heads}, top-level bullets {len(top_bullets(sec))}")

base_b = set(top_bullets(unreleased(T["base"])))
merged_sec = unreleased(T["merged"])
merged_b = Counter(top_bullets(merged_sec))
for side in ("ours", "theirs"):
    added = [b for b in top_bullets(unreleased(T[side])) if b not in base_b]
    for b in added:
        print(f"  {side} added bullet, in merge x{merged_b[b]}: {b[:100]!r}")
# The order of headings and bullets in the merged [Unreleased] section.
print("merged [Unreleased] outline:")
for l in merged_sec:
    if l.startswith("### ") or re.match(r"^- \*\*", l):
        print("   ", l[:110])
