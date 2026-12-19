#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_r33/h1025_cites_wide.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B, fork f_r33: a wider probe than the pre-launch fork's 160-character one: every backticked line cite in a
text whose preceding 450 characters name h1025 (or its file name, or "this file"/"this handoff" inside h1025 itself),
with no filter. Each hit is then read by eye.

Usage: h1025_cites_wide.py <label> <file> [<first> <last>] [--self]
"""
import re
import sys
from pathlib import Path

CITE = re.compile(r"`:(\d+)(?:-(\d+))?`")


def main():
    args = [a for a in sys.argv[1:] if a != "--self"]
    self_mode = "--self" in sys.argv
    label, path = args[0], args[1]
    lines = Path(path).read_text(encoding="utf-8").split("\n")
    lo = int(args[2]) if len(args) > 2 else 1
    hi = int(args[3]) if len(args) > 3 else len(lines)
    starts, buf, pos = [], [], 0
    for i in range(lo, hi + 1):
        starts.append((pos, i))
        s = lines[i - 1].strip() + " "
        buf.append(s)
        pos += len(s)
    text = "".join(buf)
    names = ["h1025", "HANDOFF_2026-10-25_canopy-phase16-linux-host"] + (["this file", "this handoff", "this step", "above", "below"] if self_mode else [])

    def line_of(off):
        last = lo
        for p, i in starts:
            if p > off:
                break
            last = i
        return last

    n = 0
    for m in CITE.finditer(text):
        ctx = text[max(0, m.start() - 450):m.start()]
        hit = [nm for nm in names if nm in ctx]
        if not hit:
            continue
        k = max(ctx.rfind(nm) for nm in hit)
        n += 1
        print(f"{label}:{line_of(m.start())} {hit} ...{ctx[k:][:60]} [...] {ctx[-70:]}{m.group(0)}{text[m.end():m.end() + 30]}")
    print(f"# {label}: {n} hits, lines {lo}-{hi}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
