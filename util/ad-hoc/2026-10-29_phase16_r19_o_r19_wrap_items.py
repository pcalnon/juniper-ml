# Archived 2026-10-29: Phase 16 review, round 19, The orchestrator of round 19 (its assembly of the round-19 common brief and pass template, its span-safe wrapping of the pass's hand-written texts, and its runs of the report and lane archives with their excludes) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r19_wrap_items.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Wrap a Markdown list, one item per source line, at a width, never breaking inside a code span (r19_wrap_spans.py's
rule), for the record texts of a pass's template.

Each source line is ``<n>|<text>``: ``n`` spaces, then the item's text, which starts with its ``- `` marker; a
continuation line is indented ``n + 2``. A line ``=|<text>`` is copied as it is (a heading or a blank line). Usage:

    python3 r19_wrap_items.py <source file> <width> <out file>
"""

import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("wrap_spans", Path(__file__).with_name("r19_wrap_spans.py"))
ws = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ws)


def wrap(text, width, first, rest):
    lines, cur = [], first
    for tok in ws.tokens(text):
        if cur.strip() and len(cur) + 1 + len(tok) > width:
            lines.append(cur)
            cur = rest + tok
        else:
            cur = (cur + " " + tok) if cur.strip() else (cur + tok)
    lines.append(cur)
    return lines


def main() -> int:
    src, width, out = Path(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3])
    result = []
    for raw in src.read_text(encoding="utf-8").split("\n"):
        if not raw:
            continue
        key, _, text = raw.partition("|")
        if key == "=":
            result.append(text)
            continue
        n = int(key)
        result += wrap(text.strip(), width, " " * n, " " * (n + 2))
    out.write_text("\n".join(result) + "\n", encoding="utf-8")
    over = [i for i, ln in enumerate(result, 1) if len(ln) > width]
    odd = [i for i, ln in enumerate(result, 1) if ln.count("`") % 2]
    print(f"{len(result)} lines, widest {max(map(len, result))}, over {over}, odd {odd}")
    return 1 if (over or odd) else 0


if __name__ == "__main__":
    sys.exit(main())
