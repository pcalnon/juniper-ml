# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'b_shift_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35B item 7: in the artifact's files at 9645cbbc, list every backticked line cite (`:N` or `:N-M`) whose
number falls where round 35's pre-launch pass moved the ledger (+6 from 57ab577a's :17764, +128 from its :18182) or
h1025 (+1 from its :402), with the cite's line, the commit that last wrote that line (from blame) and 90 characters of
context before it, so that each can be judged as a living cite or a dated one. Prints no text holding '@'.

Usage: python3 -B b_shift_cites.py <lane_dir>
"""

import re
import sys
from pathlib import Path

LANE = Path(sys.argv[1])
FILES = {
    "ledger": LANE / "blame_ledger.txt",
    "h1025": LANE / "blame_h1025.txt",
    "parent": LANE / "blame_parent.txt",
    "prbody": LANE / "blame_prbody.txt",
    "archive": LANE / "blame_probe_archive.txt",
}
CITE = re.compile(r"`:(\d+)(?:-(\d+))?`")
HDR = re.compile(r"^([0-9a-f]{40}) (\d+) (\d+)(?: (\d+))?$")


def rows(p):
    out, cur = [], None
    lines = p.read_text(encoding="utf-8", errors="replace").split("\n")
    i = 0
    while i < len(lines):
        m = HDR.match(lines[i])
        if m:
            cur = m.group(1)[:8]
            i += 1
            while i < len(lines) and not lines[i].startswith("\t"):
                i += 1
            if i < len(lines):
                out.append((cur, lines[i][1:]))
        i += 1
    return out


for name, bp in FILES.items():
    rs = rows(bp)
    text = "\n".join(t for _, t in rs)
    starts = [0]
    for _, t in rs:
        starts.append(starts[-1] + len(t) + 1)
    for m in CITE.finditer(text):
        a = int(m.group(1))
        b = int(m.group(2)) if m.group(2) else a
        led = a >= 17759 or b >= 17759
        h = 402 <= a <= 1100 or 402 <= b <= 1100
        if not (led or h):
            continue
        # line index
        lo, hi = 0, len(starts) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if starts[mid + 1] <= m.start():
                lo = mid + 1
            else:
                hi = mid
        ln = lo + 1
        sha = rs[lo][0]
        ctx = text[max(0, m.start() - 90): m.start()].replace("\n", " ")
        if "@" in ctx:
            ctx = "(context holds @)"
        tag = ("L" if led else "") + ("H" if h else "")
        print(f"{name}:{ln} [{sha}] {m.group(0)} {tag} ...{ctx}")
