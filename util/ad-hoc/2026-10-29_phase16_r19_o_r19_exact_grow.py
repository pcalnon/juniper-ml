# Archived 2026-10-29: Phase 16 review, round 19, The orchestrator of round 19 (its assembly of the round-19 common brief and pass template, its span-safe wrapping of the pass's hand-written texts, and its runs of the report and lane archives with their excludes) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r19_exact_grow.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For an EXACT block that replaces lines first..last of a file with new text, find how many of the paragraph's next
lines to take in so that the span-safe wrap's last line is at least 80% of the width, as the generator's windows do.

Prints the old block (the file's lines first..end) and the new block (the new text plus those lines' text, wrapped by
r19_wrap_spans.py's rule) to two files. The new text file is either the text that replaces lines first..last, or,
when its first line starts with ``<<< ``, ``<<< old`` / ``>>> new`` phrase pairs applied, each exactly once, to those
lines joined as the generator joins a window. Usage:

    python3 r19_exact_grow.py <file> <first> <last> <new text file> <width> <indent> <out old> <out new>
"""

import importlib.util
import re
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("wrap_spans", Path(__file__).with_name("r19_wrap_spans.py"))
ws = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ws)


def wrap(text, width, indent):
    lines, cur = [], indent
    for tok in ws.tokens(text):
        if cur.strip() and len(cur) + 1 + len(tok) > width:
            lines.append(cur)
            cur = indent + tok
        else:
            cur = (cur + " " + tok) if cur.strip() else (indent + tok)
    lines.append(cur)
    return lines


def main() -> int:
    path, first, last = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    new_text, width, indent = Path(sys.argv[4]).read_text(encoding="utf-8"), int(sys.argv[5]), " " * int(sys.argv[6])
    lines = path.read_text(encoding="utf-8").split("\n")
    if new_text.startswith("<<< "):
        text = " ".join(ln.strip() for ln in lines[first - 1:last])
        pairs = []
        for ln in new_text.split("\n"):
            if ln.startswith("<<< "):
                pairs.append([ln[4:], None])
            elif ln.startswith(">>> "):
                pairs[-1][1] = ln[4:]
        for old, new in pairs:
            if text.count(old) != 1:
                sys.exit(f"phrase occurs {text.count(old)} times: {old[:80]!r}")
            text = text.replace(old, new, 1)
        new_text = text
    text = re.sub(r"\s+", " ", new_text).strip()
    end = last
    while True:
        out = wrap(text, width, indent)
        nxt = lines[end] if end < len(lines) else ""
        if len(out[-1]) >= 0.8 * width or not nxt.startswith(indent) or nxt[len(indent):len(indent) + 1] in ("", " ", "-"):
            break
        text = text + " " + nxt.strip()
        end += 1
    Path(sys.argv[7]).write_text("\n".join(lines[first - 1:end]) + "\n", encoding="utf-8")
    Path(sys.argv[8]).write_text("\n".join(out) + "\n", encoding="utf-8")
    odd = [i for i, ln in enumerate(out, 1) if ln.count("`") % 2]
    print(f"old {first}-{end} ({end - first + 1} lines) -> new {len(out)} lines, widest {max(map(len, out))}, last {len(out[-1])}, odd {odd}")
    return 1 if odd else 0


if __name__ == "__main__":
    sys.exit(main())
