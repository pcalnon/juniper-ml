# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'banner_rewrap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rewrap each file's banner (its first run of lines beginning '>') by the archived spec builder's wrap() at a width,
with '> ' before every line, and say whether the result equals the file's banner lines; also report any banner line
not of the form '> ' + text (one space after '>'), and the widest line.

Usage: python3 -I banner_rewrap.py <archived r29_spec_build.py> <width> <file> [<file> ...]
"""

import importlib.util
import re
import sys
from pathlib import Path


def main():
    spec = importlib.util.spec_from_file_location("b29", sys.argv[1])
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    width = int(sys.argv[2])
    for f in sys.argv[3:]:
        lines = Path(f).read_text(encoding="utf-8").split("\n")
        start = next(i for i, ln in enumerate(lines) if ln.startswith(">"))
        end = start
        while end < len(lines) and lines[end].startswith(">"):
            end += 1
        banner = lines[start:end]
        bad = [start + 1 + k for k, ln in enumerate(banner) if not (ln.startswith("> ") and not ln.startswith(">  "))]
        text = re.sub(r"\s+", " ", " ".join(ln[2:] for ln in banner)).strip()
        out = b.wrap(text, width, "> ", "> ")
        same = out == banner
        print(f"{Path(f).name}: banner lines {start + 1}-{end} ({len(banner)}), widest {max(map(len, banner))}, rewrap at {width} equal: {same}, lines not '> '+text: {bad}")
        if not same:
            for k, (x, y) in enumerate(zip(out, banner)):
                if x != y:
                    print(f"   first difference at banner line {k + 1} (file line {start + k + 1}):\n     rewrap: {x[:150]!r}\n     file  : {y[:150]!r}")
                    break
            if len(out) != len(banner):
                print(f"   rewrap has {len(out)} lines, file {len(banner)}")


if __name__ == "__main__":
    main()
