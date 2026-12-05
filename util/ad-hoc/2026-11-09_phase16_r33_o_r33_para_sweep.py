# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_para_sweep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Search joined paragraphs, never single lines, so that a phrase wrapped across a line break is found (round 22's
MAJOR 2: round 21's line-based sweep missed r16f's two-line "next / relaunch"). Each file's paragraphs are its runs
of non-blank lines, a blockquote's ``>`` markers and every line's leading spaces stripped, joined with one space; a
list item opening a new line also starts a new paragraph. Prints ``path:first-last: …context…`` for each match.
Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round33/o/r33_para_sweep.py <path list file> <regex> [exclude regex]
"""

import re
import sys
from pathlib import Path

ITEM = re.compile(r"^\s*(?:>\s*)*(?:[-*+]|\d+[.)])\s")


def paragraphs(lines):
    start, buf = None, []
    for k, ln in enumerate(lines, 1):
        body = re.sub(r"^\s*(?:>\s?)*", "", ln).strip()
        if not body or ITEM.match(ln):
            if buf:
                yield start, k - 1, " ".join(buf)
            start, buf = (k, [body]) if body else (None, [])
            continue
        if start is None:
            start = k
        buf.append(body)
    if buf:
        yield start, len(lines), " ".join(buf)


def main():
    paths = Path(sys.argv[1]).read_text(encoding="utf-8").split()
    pat = re.compile(sys.argv[2], re.I)
    excl = re.compile(sys.argv[3]) if len(sys.argv) > 3 else None
    hits = 0
    for p in paths:
        if excl and excl.search(p):
            continue
        try:
            lines = Path(p).read_text(encoding="utf-8").split("\n")
        except (OSError, UnicodeDecodeError):
            continue
        for a, b, text in paragraphs(lines):
            for m in pat.finditer(text):
                hits += 1
                lo, hi = max(0, m.start() - 90), min(len(text), m.end() + 90)
                print(f"{p}:{a}-{b}: …{text[lo:hi]}…")
    print(f"# {hits} matches", file=sys.stderr)


if __name__ == "__main__":
    main()
