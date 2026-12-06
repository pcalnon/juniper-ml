# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21A (replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p16_window_end_seams.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21A probe 16: at each GROW window's end, old and new: the last line's width, and whether the file's next
line continues the paragraph and its first span-safe token would fit on the last line (a seam).

Usage: python3 p16_window_end_seams.py <spec src> <spec out> <base root> FILECONST=path ...
"""

import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("p01", HERE / "p01_block_checks.py")
p01 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p01)
OPENS = re.compile(r"([-*+] |#{1,6} |\d+[.)] |\||> )")


def seam(last, nxt, rest, width):
    if nxt is None or not nxt.startswith(rest):
        return None
    body = nxt[len(rest):]
    if not body.strip() or body[0] == " " or OPENS.match(body):
        return None
    tok = p01.tokens(body)[0]
    return tok if len(last) + 1 + len(tok) <= width else None


src, out = sys.argv[1], sys.argv[2]
root = Path(sys.argv[3])
files = dict(a.split("=", 1) for a in sys.argv[4:])
texts = {c: (root / p).read_text(encoding="utf-8").split("\n") for c, p in files.items()}
for k, (sb, ob) in enumerate(zip(p01.parse(src), p01.parse(out))):
    if sb["head"][0] != "GROW":
        continue
    const = sb["head"][1]
    old, new, _t = p01.exact_parts(ob["body"])
    a = int(sb["head"][2])
    end = a + len(old) - 1
    rest, width = p01.prefix(sb["head"][5]), int(sb["head"][6])
    lines = texts[const]
    nxt = lines[end] if end < len(lines) else None
    s_old = seam(old[-1], nxt, rest, width)
    s_new = seam(new[-1], nxt, rest, width)
    if s_old or s_new:
        print(f"[{k:2d}] {const} {a}-{end} w{width}: old last {len(old[-1])} seam {s_old!r}; new last {len(new[-1])} seam {s_new!r}")
