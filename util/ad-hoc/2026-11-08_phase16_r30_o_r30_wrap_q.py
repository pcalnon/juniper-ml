# Archived 2026-11-08: Phase 16 review, round 30, The orchestrator of round 30 (its report and lane archives with their excludes, the excluded files' byte comparison, its re-derivation of round 30's findings and of which round-29 tools ran, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on with the banner tool's fix, its citation sweep, its short-line check, its building of the round-30 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r30_wrap_q.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Wrap paragraphs by round 24's spec builder's own rule (its ``wrap()``, greedy, code spans unbroken), for text written
outside the pass's spec: a banner, or the pass template's docstring, so that no line is filled after it was wrapped
(Lane 16P-R21A's NIT 4). Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round30/o/r30_wrap_q.py <text file> <width>
wraps the whole file as one blockquote paragraph (``> `` before every line), and
    python3 tmp/phase16-round30/o/r30_wrap_q.py --paras <source file> <width>
wraps a source of one paragraph per line, each ``FIRST|REST|text`` with FIRST and REST a number of spaces or ``q``
(``=|text`` copies a line as it is), and prints each output line; the summary goes to stderr.
"""

import importlib.util
import re
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("b24", Path(__file__).with_name("r30_spec_build.py"))
b24 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b24)


def main():
    if sys.argv[1] == "--paras":
        width, lines = int(sys.argv[3]), []
        for raw in Path(sys.argv[2]).read_text(encoding="utf-8").split("\n"):
            if raw.startswith("=|"):
                lines.append(raw[2:])
            elif raw:
                first, rest, text = raw.split("|", 2)
                lines += b24.wrap(text.strip(), width, b24.prefix(first), b24.prefix(rest))
    else:
        text = re.sub(r"\s+", " ", Path(sys.argv[1]).read_text(encoding="utf-8")).strip()
        width = int(sys.argv[2])
        lines = b24.wrap(text, width, "> ", "> ")
    for ln in lines:
        print(ln)
    over = [i for i, ln in enumerate(lines, 1) if len(ln) > width]
    print(f"# {len(lines)} lines, widest {max(map(len, lines))}, over {over}", file=sys.stderr)


if __name__ == "__main__":
    main()
