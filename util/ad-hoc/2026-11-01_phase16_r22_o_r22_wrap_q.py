# Archived 2026-11-01: Phase 16 review, round 22, The orchestrator of round 22 (its round-22 common brief, its report and lane archives with their excludes, its re-derivation of round 22's findings and of #2360's conflicts and the branch's overlap with main, its width gate and compile check, and its building of the round-22 pass with the builder's window-start check, block openers and stop label fixed) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r22_wrap_q.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Wrap paragraphs by round 22's spec builder's own rule (its ``wrap()``, greedy, code spans unbroken), for text written
outside the pass's spec: a banner, or the pass template's docstring, so that no line is filled after it was wrapped
(Lane 16P-R21A's NIT 4). Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round22/o/r22_wrap_q.py <text file> <width>
wraps the whole file as one blockquote paragraph (``> `` before every line), and
    python3 tmp/phase16-round22/o/r22_wrap_q.py --paras <source file> <width>
wraps a source of one paragraph per line, each ``FIRST|REST|text`` with FIRST and REST a number of spaces or ``q``
(``=|text`` copies a line as it is), and prints each output line; the summary goes to stderr.
"""

import importlib.util
import re
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("b22", Path(__file__).with_name("r22_spec_build.py"))
b22 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b22)


def main():
    if sys.argv[1] == "--paras":
        width, lines = int(sys.argv[3]), []
        for raw in Path(sys.argv[2]).read_text(encoding="utf-8").split("\n"):
            if raw.startswith("=|"):
                lines.append(raw[2:])
            elif raw:
                first, rest, text = raw.split("|", 2)
                lines += b22.wrap(text.strip(), width, b22.prefix(first), b22.prefix(rest))
    else:
        text = re.sub(r"\s+", " ", Path(sys.argv[1]).read_text(encoding="utf-8")).strip()
        width = int(sys.argv[2])
        lines = b22.wrap(text, width, "> ", "> ")
    for ln in lines:
        print(ln)
    over = [i for i, ln in enumerate(lines, 1) if len(ln) > width]
    print(f"# {len(lines)} lines, widest {max(map(len, lines))}, over {over}", file=sys.stderr)


if __name__ == "__main__":
    main()
