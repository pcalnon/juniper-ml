# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'seams.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36A probe: window-end seams a frozen pass left in its files.

Usage: python3 -B seams.py <pass.py> <after root> <width or CONST=width,...> <block index> [<block index> ...]
For each named block (SUBS index), find its new text in the file as the pass left it (the after root), take the
window's last line and the line after it, and print both lengths, the next line's first token (code spans whole) and
whether that token would fit on the last line at the block's width (a seam: the reflow would have pulled it up). Also
prints the window's first line and the line before it, and whether the window's first token would fit there. Writes
nothing.
"""

import importlib.util
import sys
from pathlib import Path


def toks(text):
    out, cur, span = [], "", False
    for ch in text:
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


def main():
    spec = importlib.util.spec_from_file_location("p", sys.argv[1])
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    root = Path(sys.argv[2])
    widths = {}
    for part in sys.argv[3].split(","):
        if "=" in part:
            k, v = part.split("=")
            widths[k] = int(v)
        else:
            widths["*"] = int(part)
    consts = {v: k for k, v in vars(mod).items() if k.isupper() and isinstance(v, str) and "/" in v}
    for idx in map(int, sys.argv[4:]):
        path, _old, new = mod.SUBS[idx]
        const = consts.get(path, "?")
        width = widths.get(const, widths.get("*", 118))
        lines = (root / path).read_text(encoding="utf-8").split("\n")
        whole = "\n".join(lines)
        start = whole[: whole.index(new)].count("\n")
        end = start + new.count("\n")
        last, nxt = lines[end], lines[end + 1] if end + 1 < len(lines) else ""
        tok = toks(nxt.strip())[0] if nxt.strip() else ""
        fits = bool(tok) and len(last) + 1 + len(tok) <= width
        prev, first = lines[start - 1], lines[start]
        t0 = toks(first.strip())[0]
        fits0 = bool(prev.strip()) and len(prev) + 1 + len(t0) <= width
        print(f"[{idx}] {const} lines {start + 1}-{end + 1}: last {len(last)}, next :{end + 2} ({len(nxt)}) token {tok[:40]!r} fits: {fits}; "
              f"before :{start} ({len(prev)}) could take {t0[:30]!r}: {fits0}")


if __name__ == "__main__":
    main()
