# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/compile_new.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compile each new archived .py (listed in a names file) from an extracted tree, pyc files under a scratch dir only.

Usage: python3 -B compile_new.py <tree root> <names file> <pyc dir>
"""

import py_compile
import sys
from pathlib import Path


def main():
    root, names, pyc = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    pyc.mkdir(parents=True, exist_ok=True)
    ok = bad = 0
    for rel in names.read_text(encoding="utf-8").split():
        if not rel.endswith(".py"):
            continue
        src = root / rel
        try:
            py_compile.compile(str(src), cfile=str(pyc / (Path(rel).name + "c")), doraise=True)
            ok += 1
        except py_compile.PyCompileError as e:
            bad += 1
            print("FAIL", rel, str(e)[:200])
    print(f"compiled {ok}, failed {bad}")


if __name__ == "__main__":
    main()
