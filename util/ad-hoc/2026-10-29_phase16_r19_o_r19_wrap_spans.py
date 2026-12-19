# Archived 2026-10-29: Phase 16 review, round 19, The orchestrator of round 19 (its assembly of the round-19 common brief and pass template, its span-safe wrapping of the pass's hand-written texts, and its runs of the report and lane archives with their excludes) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r19_wrap_spans.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Wrap a paragraph greedily at a width without ever breaking inside a backtick code span, for a pass's EXACT blocks.

Each code span, with whatever punctuation touches it, is one token, so no output line holds an odd count of
backticks. A token wider than the width goes on a line of its own and is reported. Usage:

    python3 r19_wrap_spans.py <text file> <width> <first indent> <rest indent>
"""

import re
import sys
from pathlib import Path


def tokens(text: str) -> list:
    """Split on spaces that lie outside code spans."""
    out, cur, in_span = [], "", False
    for ch in text:
        if ch == "`":
            in_span = not in_span
        if ch == " " and not in_span:
            if cur:
                out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


def main() -> int:
    src, width, first, rest = Path(sys.argv[1]), int(sys.argv[2]), " " * int(sys.argv[3]), " " * int(sys.argv[4])
    text = re.sub(r"\s+", " ", src.read_text(encoding="utf-8")).strip()
    lines, cur = [], first
    for tok in tokens(text):
        lead = first if not lines else rest
        if cur.strip() and len(cur) + 1 + len(tok) > width:
            lines.append(cur)
            cur = rest + tok
        else:
            cur = (cur + " " + tok) if cur.strip() else (lead + tok)
    lines.append(cur)
    for ln in lines:
        print(ln)
    over = [len(ln) for ln in lines if len(ln) > width]
    odd = [i for i, ln in enumerate(lines, 1) if ln.count("`") % 2]
    print(f"# {len(lines)} lines, widest {max(len(ln) for ln in lines)}, over width {over}, odd-backtick lines {odd}", file=sys.stderr)
    return 1 if odd else 0


if __name__ == "__main__":
    sys.exit(main())
