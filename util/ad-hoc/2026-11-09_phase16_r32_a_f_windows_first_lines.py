# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/first_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32A fork f_windows: print each window's first old line and the lines just outside it (36f40700), flagging
a heading, table row, fence or quote opener among them, and the window's last new line.

Usage: python3 -B first_lines.py   (from this directory)
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_windows as cw  # noqa: E402

BLOCKY = re.compile(r"^\s*(#{1,6} |\||```|~~~)")


def main():
    spec = cw.parse_spec(HERE / "r31_spec.txt")
    printed = cw.parse_stdout(HERE / "r31_build_stdout.txt")
    texts = {c: (cw.T36 / p).read_text(encoding="utf-8").split("\n") for c, p in cw.FILES.items()}
    for k, (sb, pr) in enumerate(zip(spec, printed), 1):
        const = pr["const"]
        L = texts[const]
        if pr["kind"] == "EXACT":
            continue
        a, end = pr["a"], pr["end"]
        flag = [n for n in (a - 1, a, end, end + 1) if 1 <= n <= len(L) and BLOCKY.match(L[n - 1])]
        print(f"[{k:2d}] {const:12s} {a}-{end} first {L[a - 1][:60]!r}")
        print(f"      before {L[a - 2][:60]!r} | after {L[end][:60]!r}{' | BLOCKY ' + str(flag) if flag else ''}")


if __name__ == "__main__":
    main()
