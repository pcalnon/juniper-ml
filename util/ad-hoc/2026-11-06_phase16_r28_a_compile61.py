# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28A (replay and re-derivation of round 27's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o archived twice, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'compile61.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R28A: compile round 27's 61 new archived .py files (lane probes and lane o), each .pyc under this lane's
scratch, and list them for the prescreen.
Usage: python3 compile61.py <arch61 dir> <pyc dir> <list out>
"""

import py_compile
import sys
from pathlib import Path

src = Path(sys.argv[1]) / "util" / "ad-hoc"
pyc = Path(sys.argv[2])
pyc.mkdir(parents=True, exist_ok=True)
files = sorted(p for p in src.glob("*.py") if "_r27_" in p.name)
ok = 0
for p in files:
    try:
        py_compile.compile(str(p), cfile=str(pyc / (p.name + "c")), doraise=True)
        ok += 1
    except py_compile.PyCompileError as exc:
        print(f"FAIL {p.name}: {exc}")
lanea = [p for p in files if "_r27_a_" in p.name]
laneb = [p for p in files if "_r27_b_" in p.name]
laneo = [p for p in files if "_r27_o_" in p.name]
print(f"{len(files)} files ({len(lanea)} a, {len(laneb)} b, {len(laneo)} o); {ok} compile")
Path(sys.argv[3]).write_text("\n".join(str(p) for p in files) + "\n", encoding="utf-8")
