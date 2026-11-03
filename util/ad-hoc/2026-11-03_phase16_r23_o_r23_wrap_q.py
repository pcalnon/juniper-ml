# Archived 2026-11-03: Phase 16 review, round 23, The orchestrator of round 23 (its round-23 common brief, its report and lane archives with their excludes, its re-derivation of round 23's findings, of the open PRs' paths and of #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, and its building of the round-23 pass with any > opening a block quote) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r23_wrap_q.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Wrap paragraphs by round 23's spec builder's own rule (its ``wrap()``, greedy, code spans unbroken), for text written
outside the pass's spec: a banner, or the pass template's docstring, so that no line is filled after it was wrapped
(Lane 16P-R21A's NIT 4). Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round23/o/r23_wrap_q.py <text file> <width>
wraps the whole file as one blockquote paragraph (``> `` before every line), and
    python3 tmp/phase16-round23/o/r23_wrap_q.py --paras <source file> <width>
wraps a source of one paragraph per line, each ``FIRST|REST|text`` with FIRST and REST a number of spaces or ``q``
(``=|text`` copies a line as it is), and prints each output line; the summary goes to stderr.
"""

import importlib.util
import re
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("b23", Path(__file__).with_name("r23_spec_build.py"))
b23 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b23)


def main():
    if sys.argv[1] == "--paras":
        width, lines = int(sys.argv[3]), []
        for raw in Path(sys.argv[2]).read_text(encoding="utf-8").split("\n"):
            if raw.startswith("=|"):
                lines.append(raw[2:])
            elif raw:
                first, rest, text = raw.split("|", 2)
                lines += b23.wrap(text.strip(), width, b23.prefix(first), b23.prefix(rest))
    else:
        text = re.sub(r"\s+", " ", Path(sys.argv[1]).read_text(encoding="utf-8")).strip()
        width = int(sys.argv[2])
        lines = b23.wrap(text, width, "> ", "> ")
    for ln in lines:
        print(ln)
    over = [i for i, ln in enumerate(lines, 1) if len(ln) > width]
    print(f"# {len(lines)} lines, widest {max(map(len, lines))}, over {over}", file=sys.stderr)


if __name__ == "__main__":
    main()
