# Archived 2026-10-28: Phase 16 review, round 14, The orchestrator of round 14 (its indent check on a round pass's old strings, its re-indent of the round-14 pass's h1025 texts, and its CodeQL prescreen of the PR's Python files; archived in round 15, as the round-14 handoff owes) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r14_pass_reindent.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Re-indent the text of the h1025 substitutions that target its 5-space-indented sub-bullets, in round 14's pass source:
between two section comments, a text line indented exactly 3 spaces (and the first line of a triple-quoted string,
after its quotes) gains 2 spaces. Prints each line it changes that is then over 120 characters.

Usage: python3 r14_pass_reindent.py <pass file> <first section comment> <section comment after the last>
"""

import re
import sys
from pathlib import Path

path, first, after = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
start = next(i for i, ln in enumerate(lines) if first in ln)
end = next(i for i, ln in enumerate(lines) if i > start and after in ln)
changed = 0
for i in range(start, end):
    new = re.sub(r'^(""")?   (?=\S)', lambda m: (m.group(1) or "") + "     ", lines[i])
    if new == lines[i]:
        new = re.sub(r'^(\s+""")   (?=\S)', lambda m: m.group(1) + "     ", lines[i])
    if new != lines[i]:
        changed += 1
        lines[i] = new
        body = new.rstrip("\n")
        text = body.split('"""', 1)[1] if body.lstrip().startswith('"""') else body
        if len(text) > 120:
            print(f"over 120 ({len(text)}): line {i + 1}: {text[:70]!r}")
path.write_text("".join(lines), encoding="utf-8")
print(f"re-indented {changed} lines between lines {start + 1} and {end}")
