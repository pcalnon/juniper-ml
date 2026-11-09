# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/split_sim.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32A fork f_windows: were round 31's three long rewraps needed? For a GROW block, locate each phrase pair's
lines in 36f40700's file, then simulate the builder's rule (check_growth's independent re-implementation) on
alternative splittings of the block into smaller windows, each window taking only the pairs inside it, limited by the
next window's first line; report each window's end, stop, rewrapped old lines, and any start seam (the old line before
it could take its first token) or a stop at the next block (a possible end seam).

Usage: python3 -B split_sim.py <block number> "<a1>-<b1>,<a2>-<b2>,..." [more splittings ...]   (from this directory)
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_growth as cg  # noqa: E402
import check_windows as cw  # noqa: E402


def grow(L, a, b, first, rest, width, pairs, limit):
    text = " ".join([L[a - 1][len(first):].strip()] + [ln[len(rest):].strip() for ln in L[a:b]])
    for o, n in pairs:
        if text.count(o) != 1:
            return None, None, f"pair occurs {text.count(o)}: {o[:40]!r}"
        text = text.replace(o, n, 1)
    while True:
        for w in range(width, width - 11, -1):
            out = cg.my_wrap(text, w, first, rest)
            if not any(cg.opens(ln[len(rest):], rest) for ln in out[1:]):
                break
        nxt = b + 1
        if nxt > limit or nxt > len(L):
            return b, out, ("NEXT BLOCK" if nxt > limit else "end of file")
        ln = L[nxt - 1]
        body = ln[len(rest):]
        if not ln.startswith(rest) or not body.strip() or body[0] == " " or cg.opens(body, rest):
            return b, out, "paragraph end"
        t0 = cw.tokens(body.strip())[0]
        if len(out[-1]) >= 0.8 * width and len(out[-1]) + 1 + len(t0) > width:
            return b, out, "full"
        text = text + " " + body.strip()
        b = nxt


def pair_lines(L, a, b, first, rest, pairs):
    # map each pair's old phrase to the old lines it spans
    parts, offs, pos = [], [], 0
    for i in range(a, b + 1):
        s = L[i - 1][len(first if i == a else rest):].strip()
        offs.append((pos, pos + len(s), i))
        parts.append(s)
        pos += len(s) + 1
    text = " ".join(parts)
    out = []
    for o, _n in pairs:
        p = text.find(o)
        lo = next(i for s, e, i in offs if s <= p <= e)
        hi = next(i for s, e, i in offs if s <= p + len(o) - 1 <= e)
        out.append((lo, hi, o))
    return out


def main():
    spec = cw.parse_spec(HERE / "r31_spec.txt")
    src = cw.parse_src(HERE / "r31_spec_src.txt")
    k = int(sys.argv[1])
    rb = src[k - 1]
    const = rb["head"][1]
    L = (cw.T36 / cw.FILES[const]).read_text(encoding="utf-8").split("\n")
    a, b = int(rb["head"][2]), int(rb["head"][3])
    first, rest, width = cw.prefix(rb["head"][4]), cw.prefix(rb["head"][5]), int(rb["head"][6])
    pl = pair_lines(L, a, b, first, rest, rb["pairs"])
    print(f"[{k}] {const} asked {a}-{b}, width {width}; pairs at:")
    for lo, hi, o in pl:
        print(f"   {lo}-{hi}: {o[:70]!r}")
    print(f"   as built: {len(spec[k - 1]['old'])} old lines -> {len(spec[k - 1]['new'])} new")
    for conf in sys.argv[2:]:
        wins = [tuple(map(int, x.split("-"))) for x in conf.split(",")]
        total_old, total_new, flags = 0, 0, []
        print(f"  splitting {conf}:")
        for j, (wa, wb) in enumerate(wins):
            lim = wins[j + 1][0] - 1 if j + 1 < len(wins) else len(L)
            ps = [(o, n) for (lo, hi, o), (_o, n) in zip(pl, rb["pairs"]) if wa <= lo and hi <= wb]
            straddle = [o for (lo, hi, o) in pl if (lo < wa <= hi) or (lo <= wb < hi)]
            if straddle:
                flags.append(f"pair straddles window {wa}-{wb}")
            f1 = first if wa == a else rest
            end, out, stop = grow(L, wa, wb, f1, rest, width, ps, lim)
            if end is None:
                print(f"     {wa}-{wb}: FAILED {stop}")
                flags.append("failed")
                continue
            seam = ""
            if wa > a:
                prev = L[wa - 2]
                t0 = cw.tokens(" ".join(x[len(f1 if i == 0 else rest):].strip() for i, x in enumerate(out)))[0]
                if len(prev) + 1 + len(t0) <= width:
                    seam = f" START SEAM (line {wa - 1} {len(prev)} could take {t0!r})"
                    flags.append("start seam")
            if stop == "NEXT BLOCK":
                flags.append("stopped at next block")
            total_old += end - wa + 1
            total_new += len(out)
            print(f"     {wa}-{wb} -> {wa}-{end} ({end - wa + 1} -> {len(out)} lines, {len(ps)} pairs), stop {stop}, last {len(out[-1])}{seam}")
        print(f"     total {total_old} old lines rewrapped -> {total_new}; {'; '.join(flags) if flags else 'clean'}")


if __name__ == "__main__":
    main()
