# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'banner_chain.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A, item 17: the two new banners' chain. For each of h1113 and h1115: the source's '@' lines are only
@@NAME@@ placeholders (names printed); the filled text equals the source with those names filled by the given values
file; the wrapped (_q) text equals my greedy span-safe wrap of the filled text at 117 with '> '; and the banner as
inserted in the handoff (lines 3..k) equals the _q text.
Usage: python3 -B banner_chain.py <orch dir> <values json> <h1113.md> <h1115.md>
"""

import json
import re
import sys
from pathlib import Path


def toks(s):
    out, cur, span = [], "", False
    for ch in s:
        if ch == "`":
            span = not span
        if ch == " " and not span:
            if cur:
                out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


def wrap(text, width, pre="> "):
    lines, cur, started = [], pre, False
    for t in toks(text):
        if started and len(cur) + 1 + len(t) > width:
            lines.append(cur)
            cur = pre + t
        else:
            cur = (cur + " " + t) if started else (cur + t)
        started = True
    lines.append(cur)
    return lines


orch, vals = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
for tag, hp in (("h1113", sys.argv[3]), ("h1115", sys.argv[4])):
    src = (orch / f"banner_{tag}_src.txt").read_text(encoding="utf-8")
    filled = (orch / f"banner_{tag}_filled.txt").read_text(encoding="utf-8")
    q = (orch / f"banner_{tag}_q.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
    names = sorted(set(re.findall(r"@@([A-Z][A-Z0-9_]*)@@", src)))
    at_lines = [ln for ln in src.split("\n") if "@" in ln]
    only_ph = all(re.sub(r"@@[A-Z][A-Z0-9_]*@@", "", ln).count("@") == 0 for ln in at_lines)
    f2 = src
    for k in names:
        f2 = f2.replace(f"@@{k}@@", vals.get(k, f"<missing {k}>"))
    mine = wrap(" ".join(filled.split()), 117)
    h = Path(hp).read_text(encoding="utf-8").split("\n")
    i = 2
    while h[i].startswith(">"):
        i += 1
    print(f"{tag}: placeholders {names}; '@' only in placeholders: {only_ph}; filled == src with values: {f2 == filled}; "
          f"q == my wrap(filled): {mine == q}; banner in handoff == q: {h[2:i] == q}")
