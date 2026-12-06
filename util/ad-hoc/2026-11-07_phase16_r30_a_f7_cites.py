# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f7/cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List every line-number cite in round 29's new text: the pass's docstring, its '# ====' comments, R29_RECORD and
R29_ARCHIVE, and the inserted words of each spec block (the {+...+} runs of block_words' output). A cite is a
backticked `:N` or `:N-M` (any list of them), or 'line N' / 'lines N and M' / "line N". Prints each with ~90 characters
of context, its source part, and whether a dating phrase ("at `<sha>`", "at <sha>'s", "with its banner") follows within
60 characters.

Usage: python3 -I cites.py <pass.py> <block_words output>
"""

import ast
import re
import sys
from pathlib import Path

CITE = re.compile(r"`:\d+(?:-\d+)?`|\blines? \d+(?:(?:,| and|–|-) ?\d+)*|`[A-Za-z0-9_./-]+:\d+(?:-\d+)?`")
DATED = re.compile(r"at `[0-9a-f]{7,8}`|`[0-9a-f]{8}`'s|with its banner|as archived|at 2c433c1b|at c5e1a1bb")


def show(part, text):
    flat = " ".join(text.split())
    for m in CITE.finditer(flat):
        a, b = max(0, m.start() - 70), min(len(flat), m.end() + 60)
        after = flat[m.end():m.end() + 60]
        print(f"[{part}] {m.group(0)} | dated={bool(DATED.search(after))} | …{flat[a:b]}…")


def main():
    src = Path(sys.argv[1]).read_text(encoding="utf-8")
    tree = ast.parse(src)
    show("docstring", ast.get_docstring(tree))
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") in ("R29_RECORD", "R29_ARCHIVE"):
            show(node.targets[0].id, ast.literal_eval(node.value))
    for ln in src.splitlines():
        if ln.strip().startswith("# ===="):
            show("comment", ln.strip())
    bw = Path(sys.argv[2]).read_text(encoding="utf-8")
    block = None
    for ln in bw.splitlines():
        m = re.match(r"\[(\d+)\] @@ EXACT (\S+)", ln)
        if m:
            block = f"block {m.group(1)} {m.group(2)}"
            continue
        for ins in re.findall(r"\{\+(.*?)\+\}", ln):
            show(block or "?", ins)


if __name__ == "__main__":
    main()
