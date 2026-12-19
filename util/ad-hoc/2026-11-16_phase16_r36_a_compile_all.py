# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'compile_all.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36A probe: compile every .py file under the given directories, each .pyc written into a scratch dir.

Usage: python3 -B compile_all.py <pyc dir> <dir> [<dir> ...]
Prints the count compiled and each failure. Writes only under <pyc dir>.
"""

import py_compile
import sys
from pathlib import Path


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    files = sorted(p for d in sys.argv[2:] for p in Path(d).glob("*.py"))
    bad = []
    for k, f in enumerate(files):
        try:
            py_compile.compile(str(f), cfile=str(out / f"{k:04d}.pyc"), doraise=True)
        except py_compile.PyCompileError as e:
            bad.append((f.name, str(e)[:200]))
    print(f"{len(files) - len(bad)} of {len(files)} compiled")
    for name, err in bad:
        print(f"FAIL {name}: {err}")


if __name__ == "__main__":
    main()
