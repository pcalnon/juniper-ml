# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/split_apply.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32A fork f_windows: apply an alternative splitting of a GROW block to 36f40700's file (split_sim's
windows, applied last to first) and compare the resulting lines with what round 31's single window produced (the
block's old lines replaced by its new lines), so as to tell whether the long rewrap changed anything a split would not.

Usage: python3 -B split_apply.py <block number> "<a1>-<b1>,<a2>-<b2>,..."   (from this directory)
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_windows as cw  # noqa: E402
import split_sim as ss  # noqa: E402


def main():
    spec = cw.parse_spec(HERE / "r31_spec.txt")
    src = cw.parse_src(HERE / "r31_spec_src.txt")
    printed = cw.parse_stdout(HERE / "r31_build_stdout.txt")
    k = int(sys.argv[1])
    rb, sb, pr = src[k - 1], spec[k - 1], printed[k - 1]
    const = rb["head"][1]
    L = (cw.T36 / cw.FILES[const]).read_text(encoding="utf-8").split("\n")
    a = int(rb["head"][2])
    first, rest, width = cw.prefix(rb["head"][4]), cw.prefix(rb["head"][5]), int(rb["head"][6])
    pl = ss.pair_lines(L, a, int(rb["head"][3]), first, rest, rb["pairs"])
    built = L[: pr["a"] - 1] + sb["new"] + L[pr["end"]:]
    wins = [tuple(map(int, x.split("-"))) for x in sys.argv[2].split(",")]
    res = []
    for j, (wa, wb) in enumerate(wins):
        lim = wins[j + 1][0] - 1 if j + 1 < len(wins) else len(L)
        ps = [(o, n) for (lo, hi, o), (_o, n) in zip(pl, rb["pairs"]) if wa <= lo and hi <= wb]
        end, out, stop = ss.grow(L, wa, wb, first if wa == a else rest, rest, width, ps, lim)
        res.append((wa, end, out, stop))
    new = list(L)
    for wa, end, out, _stop in reversed(res):
        new[wa - 1:end] = out
    print(f"[{k}] split {sys.argv[2]}: windows {[(wa, end, stop) for wa, end, _o, stop in res]}")
    print(f"   file lines identical to the as-built result: {new == built} ({len(new)} vs {len(built)} lines)")


if __name__ == "__main__":
    main()
