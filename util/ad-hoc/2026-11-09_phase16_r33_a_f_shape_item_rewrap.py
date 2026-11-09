# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/item_rewrap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Re-wrap one item of a filled record source the way the spec builder would (narrower while a continuation line opens a
block) and print the lines that differ from r19_wrap_items.py's 118 wrap (Lane 16P-R33A, shape fork, item 7).

Usage: python3 -B item_rewrap.py <archived spec builder> <r19_wrap_items.py> <filled source> <item number>
"""

import importlib.util
import sys
from pathlib import Path


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def main():
    bld = load("bld", sys.argv[1])
    wi = load("wi", sys.argv[2])
    want = int(sys.argv[4])
    k = 0
    for raw in Path(sys.argv[3]).read_text(encoding="utf-8").split("\n"):
        if not raw or raw.startswith("=|"):
            continue
        k += 1
        if k != want:
            continue
        key, _, text = raw.partition("|")
        n = int(key)
        first, rest = " " * n, " " * (n + 2)
        base = wi.wrap(text.strip(), 118, first, rest)
        for w in range(118, 107, -1):
            out = bld.wrap(text.strip(), w, first, rest)
            if not any(bld.opens(ln[len(rest):], rest) for ln in out[1:]):
                break
        print(f"item {k}: base {len(base)} lines; builder's rule wraps at {w}, {len(out)} lines")
        for i, (a, b) in enumerate(zip(base, out), 1):
            if a != b:
                print(f"  line {i}: was {len(a)} {a[-60:]!r}")
                print(f"  line {i}:  now {len(b)} {b[-60:]!r}")


if __name__ == "__main__":
    main()
