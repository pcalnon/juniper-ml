# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'banner_window_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rewrap a banner window by the builder's full GROW rule (widths 117 down to 107, the first that opens no block on a
continuation line) and compare with the frozen lines; also list any banner continuation line that opens a block
(Lane 16P-R32A item 3).

Usage: python3 -B banner_window_check.py <archived r31 spec builder> <file> <a> <b> [<a> <b> ...]
"""

import importlib.util
import sys
from pathlib import Path


def load(path):
    spec = importlib.util.spec_from_file_location("b31", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    b = load(sys.argv[1])
    lines = Path(sys.argv[2]).read_text(encoding="utf-8").split("\n")
    args = [int(x) for x in sys.argv[3:]]
    for a, z in zip(args[::2], args[1::2]):
        block = lines[a - 1 : z]
        text = " ".join(ln[2:].strip() for ln in block)
        chosen = None
        for w in range(117, 106, -1):
            out = b.wrap(text, w, "> ", "> ")
            if not any(b.opens(ln[2:], "> ") for ln in out[1:]):
                chosen = w
                break
        same = out == block
        openers = [a + i for i, ln in enumerate(block) if i and b.opens(ln[2:], "> ")]
        print(f"{Path(sys.argv[2]).name[:60]} lines {a}-{z}: builder rule picks width {chosen}; reproduces: {same}; continuation lines opening a block: {openers}")
        if not same:
            for i, (x, y) in enumerate(zip(block, out)):
                if x != y:
                    print(f"   first difference at line {a + i}:\n     frozen : {x!r}\n     rewrap : {y!r}")
                    break


if __name__ == "__main__":
    main()
