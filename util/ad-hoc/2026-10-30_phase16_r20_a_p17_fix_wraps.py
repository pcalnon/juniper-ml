# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20A (replay and re-derivation of round 19's generated pass, its template's assembly, its wrapped texts, records, probes and its archive redo) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p17_fix_wraps.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20A probe p17: candidate replacement texts, wrapped by round 19's span-safe rule (its archived
r19_wrap_spans.tokens), for h1025's Supersedes lines 10-13 at 118 (the one-name-per-line list from line 14 kept), and
the H_R12F / H_R12P banner tails at 117 with "> ". Prints each line with its width and odd-backtick flag.

Usage: python3 p17_fix_wraps.py <r19_wrap_spans.py copy> <h1025 at bc31fc3c> <H_R12F at bc31fc3c> <H_R12P at bc31fc3c>
"""

import importlib.util
import sys
from pathlib import Path

sp = importlib.util.spec_from_file_location("ws", sys.argv[1])
ws = importlib.util.module_from_spec(sp)
sp.loader.exec_module(ws)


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


def show(tag, lines):
    print(f"== {tag}")
    for ln in lines:
        print(f"  ({len(ln):3d}) odd={ln.count('`') % 2} {ln}")


h = Path(sys.argv[2]).read_text(encoding="utf-8").split("\n")
text = " ".join(x.strip() for x in h[9:13])
out = wrap(text, 118, "", "")
show("h1025 Supersedes lines 10-13 at 118", out)
show("h1025 with 'thirteen' (round 20)", wrap(text.replace("the twelve round", "the thirteen round"), 118, "", ""))
for tag, path, start, end in (("H_R12F 11-12", sys.argv[3], 11, 12), ("H_R12P 13-15", sys.argv[4], 13, 15)):
    ls = Path(path).read_text(encoding="utf-8").split("\n")
    t = " ".join(x[2:].strip() for x in ls[start - 1:end])
    show(tag + " at 117", ["> " + x for x in wrap(t, 117 - 2, "", "")])
