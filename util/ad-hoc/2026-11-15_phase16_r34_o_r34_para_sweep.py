# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_para_sweep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Search joined paragraphs, never single lines, so that a phrase wrapped across a line break is found (round 22's
MAJOR 2: round 21's line-based sweep missed r16f's two-line "next / relaunch"). Each file's paragraphs are its runs
of non-blank lines, a blockquote's ``>`` markers and every line's leading spaces stripped, joined with one space; a
list item opening a new line also starts a new paragraph. Prints ``path:first-last: …context…`` for each match.
Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round34/o/r34_para_sweep.py <path list file> <regex> [exclude regex]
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
