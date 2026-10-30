# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p20_exact_short_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17A probe 20: short lines in the texts round 16's EXACT blocks added (not rewrapped by the generator).

For each EXACT substitution of the pass whose new text is longer than its old (the record, the archive section and the
handoff lists), each line of the new text followed, in the same paragraph, by a line whose first token (a code span
taken whole) would have fitted within <width> is reported with both widths. Lines of the handoffs' one-name-per-line
lists are reported too, and judged by hand.

Usage: python3 p20_exact_short_lines.py <pass.py> <spec.txt> <width>
"""

import importlib.util
import re
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("pass_r16", Path(sys.argv[1]))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
heads = [ln[3:].partition(" | ")[0].split() for ln in Path(sys.argv[2]).read_text(encoding="utf-8").split("\n") if ln.startswith("@@ ")]
W = int(sys.argv[3])
OPEN = re.compile(r"^\s*([-*+] |\d+[.)] |#|>|\|)")
ITEM = re.compile(r"^(\s*)([-*+] |\d+[.)] )")


def first_token(s):
    s = s.lstrip(" ")
    if s.startswith("`"):
        close = s.find("`", 1)
        if close != -1:
            end = close + 1
            while end < len(s) and s[end] != " ":
                end += 1
            return s[:end]
    return s.split(" ", 1)[0]


for idx, ((path, old, new), head) in enumerate(zip(mod.SUBS, heads)):
    if head[0] != "EXACT":
        continue
    lines = new.split("\n")
    for k in range(len(lines) - 1):
        a, b = lines[k], lines[k + 1]
        if not a.strip() or not b.strip() or OPEN.match(b):
            continue
        m = ITEM.match(a)
        ci = len(m.group(1)) + len(m.group(2)) if m else len(a) - len(a.lstrip(" "))
        if len(b) - len(b.lstrip(" ")) != ci:
            continue
        tok = first_token(b)
        if len(a) + 1 + len(tok) <= W:
            print(f"[{idx:2d}] {Path(path).name[:40]} new-text line {k}: {len(a)} chars, next token {tok[:50]!r} ({len(tok)}) fits within {W}")
