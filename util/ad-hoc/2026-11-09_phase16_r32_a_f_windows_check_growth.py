# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/check_growth.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32A fork f_windows: an independent re-implementation of the spec builder's growth rule, as its docstring
states it, run on every GROW block of round 31's spec source against 36f40700's files (t36/), with a trace of each
growth step; plus a greedy-wrap check of every new line (no line could have taken the next line's first token at
the block's width) and the window-start check with the list-item rule.

Usage: python3 -B check_growth.py   (from this directory)
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_windows as cw  # noqa: E402  (this directory's own parser module)

ITEM = re.compile(r"^ *(?:[-*+]|\d+[.)]) ")


def my_wrap(text, width, first, rest):
    # greedy, a code span (with what touches it) one token
    lines, cur = [], None
    for tok in cw.tokens(text):
        if cur is None:
            cur = first + tok
        elif len(cur) + 1 + len(tok) > width:
            lines.append(cur)
            cur = rest + tok
        else:
            cur += " " + tok
    lines.append(cur)
    return lines


def opens(body, rest):
    return bool(cw.OPENS.match(body)) or (not rest and body.startswith("#"))


def main():
    spec = cw.parse_spec(HERE / "r31_spec.txt")
    src = cw.parse_src(HERE / "r31_spec_src.txt")
    printed = cw.parse_stdout(HERE / "r31_build_stdout.txt")
    texts = {c: (cw.T36 / p).read_text(encoding="utf-8").split("\n") for c, p in cw.FILES.items()}
    starts = {}
    for rb in src:
        if rb["head"][0] in ("GROW", "WIN", "SUBLINES"):
            starts.setdefault(rb["head"][1], []).append(int(rb["head"][2]))
    for k, (sb, rb, pr) in enumerate(zip(spec, src, printed), 1):
        if rb["head"][0] != "GROW":
            continue
        const = rb["head"][1]
        L = texts[const]
        a, b = int(rb["head"][2]), int(rb["head"][3])
        first, rest, width = cw.prefix(rb["head"][4]), cw.prefix(rb["head"][5]), int(rb["head"][6])
        nexts = [s for s in starts[const] if s > a]
        limit = min(nexts) - 1 if nexts else len(L)
        text = " ".join([L[a - 1][len(first):].strip()] + [ln[len(rest):].strip() for ln in L[a:b]])
        for o, n in rb["pairs"]:
            text = text.replace(o, n, 1)
        trace = []
        while True:
            for w in range(width, width - 11, -1):
                out = my_wrap(text, w, first, rest)
                if not any(opens(ln[len(rest):], rest) for ln in out[1:]):
                    break
            used_w = w
            nxt = b + 1
            if nxt > limit or nxt > len(L):
                stop = "next block" if nxt > limit else "end of file"
                break
            ln = L[nxt - 1]
            body = ln[len(rest):]
            if not ln.startswith(rest) or not body.strip() or body[0] == " " or opens(body, rest):
                stop = "paragraph end"
                break
            t0 = cw.tokens(body.strip())[0]
            last = len(out[-1])
            if last >= 0.8 * width and last + 1 + len(t0) > width:
                stop = "full"
                break
            why = "last<80%" if last < 0.8 * width else f"next token {t0!r} fits"
            trace.append(f"{b}->{nxt} (last {last}, {why})")
            text = text + " " + body.strip()
            b = nxt
        same_out = out == sb["new"]
        line = f"[{k:2d}] {const:12s} {a}-{b} stop {stop}; builder printed {pr['a']}-{pr['end']} stop {pr['stop']}; wrap width used {used_w}; my output == spec new: {same_out}"
        print(line)
        if trace:
            print("      growth: " + "; ".join(trace))
        # greedy check of the spec's new lines at the block's width
        for i in range(len(sb["new"]) - 1):
            cur, nx = sb["new"][i], sb["new"][i + 1]
            t0 = cw.tokens(nx[len(rest):].strip())[0]
            if len(cur) + 1 + len(t0) <= width:
                print(f"      INTERNAL: new line {i+1} ({len(cur)}) could take {t0!r} from line {i+2} (width {width})")
        # start seam, with the list-item rule (as the builder's warning)
        if a > 1 and first == rest:
            prev = L[a - 2]
            tok0 = cw.tokens(" ".join(x[len(rest):].strip() for x in sb["new"]))[0]
            item = ITEM.match(prev)
            same = (prev.startswith(rest) and prev[len(rest):].strip()) or (item and len(item.group(0)) == len(rest))
            fits = len(prev) + 1 + len(tok0) <= width
            print(f"      start: line {a-1} len {len(prev)} {'same-para' if same else 'other block'}; first token {tok0[:40]!r} ({len(tok0)}) {'FITS: SEAM' if (same and fits) else 'no seam'}")


if __name__ == "__main__":
    main()
