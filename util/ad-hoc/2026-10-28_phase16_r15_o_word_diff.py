# Archived 2026-10-28: Phase 16 review, round 15, The orchestrator of round 15 (its line display, its generator of the round-15 pass from a spec and a template, and its word-level diff of the files that pass changes) (lane 'o').
# Its own probe, copied from the lane's scratch path 'word_diff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Word-level difference of a file between a commit and the working tree, ignoring how lines are broken: prints each
inserted, deleted or replaced run of words, so a rewrap that changed a word shows up.

Usage (from the worktree root): python3 word_diff.py <commit> <path> [<path> ...]
"""

import difflib
import subprocess  # nosec B404 - runs git show with fixed argv
import sys
from pathlib import Path

rev = sys.argv[1]
for path in sys.argv[2:]:
    old = subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True, text=True, check=True).stdout.split()  # nosec B603 B607
    new = Path(path).read_text(encoding="utf-8").split()
    sm = difflib.SequenceMatcher(None, old, new, autojunk=False)
    print(f"== {path}")
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        a, b = " ".join(old[i1:i2]), " ".join(new[j1:j2])
        print(f"  {tag}: [{a[:300]}] -> [{b[:300]}]" if len(b) < 400 else f"  {tag}: [{a[:300]}] -> [{len(b)} chars of new text]")
