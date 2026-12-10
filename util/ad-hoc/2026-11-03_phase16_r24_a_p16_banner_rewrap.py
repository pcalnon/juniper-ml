# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24A (replay and re-derivation of round 23's generated pass, its builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p16_banner_rewrap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24A probe: take each handoff's SUPERSEDED banner (its leading block of '>' lines), join it as the
builder joins a q window, rewrap it with round 23's builder's wrap() at a width with '> ' before every line, and
compare with the file's lines. Also reports any banner line with more than one space after '>'.

Usage: python3 p16_banner_rewrap.py <builder.py> <width> <handoff.md> [...]
"""

import importlib.util
import sys
from pathlib import Path


def main():
    spec = importlib.util.spec_from_file_location("b23", sys.argv[1])
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    width = int(sys.argv[2])
    for f in sys.argv[3:]:
        lines = Path(f).read_text(encoding="utf-8").split("\n")
        start = next(i for i, ln in enumerate(lines) if ln.startswith("> **SUPERSEDED**"))
        end = start
        while end < len(lines) and lines[end].startswith(">"):
            end += 1
        banner = lines[start:end]
        multi = [i + 1 + start for i, ln in enumerate(banner) if ln.startswith(">  ")]
        text = " ".join(ln[1:].strip() for ln in banner)
        out = b.wrap(text, width, "> ", "> ")
        same = out == banner
        print(f"{Path(f).name}: banner :{start + 1}-{end} ({len(banner)} lines, widest {max(map(len, banner))}); rewrap at {width} equal: {same}; lines with 2+ spaces after '>': {multi}")
        if not same:
            for i, (x, y) in enumerate(zip(banner, out)):
                if x != y:
                    print(f"   first difference at banner line {i + 1} (:{start + 1 + i}):\n     file : {x!r}\n     rewrap: {y!r}")
                    break


if __name__ == "__main__":
    main()
