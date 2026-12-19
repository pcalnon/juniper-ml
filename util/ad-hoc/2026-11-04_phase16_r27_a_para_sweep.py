# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27A (replay and re-derivation of round 26's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o, its two hand-archived gate scripts and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'para_sweep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27A: search paragraphs (runs of non-blank lines; a list item starts a new one; '>' markers and indents
stripped; joined with one space) for a regex, printing file:first-last and context.
Usage: python3 para_sweep.py <regex> <file> ...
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
    pat = re.compile(sys.argv[1], re.I)
    hits = 0
    for p in sys.argv[2:]:
        lines = Path(p).read_text(encoding="utf-8").split("\n")
        for a, b, text in paragraphs(lines):
            for m in pat.finditer(text):
                hits += 1
                lo, hi = max(0, m.start() - 110), min(len(text), m.end() + 110)
                print(f"{Path(p).name[:30]}:{a}-{b}: …{text[lo:hi]}…")
    print(f"# {hits} matches", file=sys.stderr)


if __name__ == "__main__":
    main()
