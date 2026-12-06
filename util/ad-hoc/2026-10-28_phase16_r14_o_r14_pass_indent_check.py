# Archived 2026-10-28: Phase 16 review, round 14, The orchestrator of round 14 (its indent check on a round pass's old strings, its re-indent of the round-14 pass's h1025 texts, and its CodeQL prescreen of the PR's Python files; archived in round 15, as the round-14 handoff owes) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r14_pass_indent_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For each substitution of a Phase 16 round pass whose old text starts with a space, check that the match begins at a
line start, so the old text's indentation is the line's whole indentation and the new text's continuation lines
carry the same; report each one that does not, with the line's real indentation.

Usage: python3 r14_pass_indent_check.py <pass file>   (run from the worktree root, on the unapplied tree)
"""

import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("the_pass", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
bad = 0
for k, (path, old, _new) in enumerate(mod.SUBS):
    text = Path(path).read_text(encoding="utf-8")
    at = text.find(old)
    if at < 0:
        print(f"{k:2d} {Path(path).name[:40]}: NO MATCH")
        bad += 1
        continue
    if old.startswith(" ") and at > 0 and text[at - 1] != "\n":
        line_start = text.rfind("\n", 0, at) + 1
        real = len(text[line_start:at]) + len(old) - len(old.lstrip(" "))
        print(f"{k:2d} {Path(path).name[:40]}: starts mid-line; the line's indentation is {real}")
        bad += 1
print(f"{len(mod.SUBS)} substitutions, {bad} to fix")
