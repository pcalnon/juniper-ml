# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p13_rebuild_archive.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23A probe 13: each of round 22's 50 archived files (util/ad-hoc/2026-11-01_phase16_r22_{a,b,o}_*.py at
7be65215, extracted to adhoc7/) against its scratch source, and each compiled.

For each: the scratch name from header line 2; the archived file's own lines minus the known header lines (archiver's
three, the G5 tool marker, a CodeQL fixer line, a hand-edit marker); the rest compared with the source line by line,
every differing line printed (home directory masked). Compiles each into p13_pyc/.
    python3 p13_rebuild_archive.py
"""

import difflib
import py_compile
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
AD = HERE / "adhoc7/util/ad-hoc"
R22 = HERE.parent.parent / "phase16-round22"
SRC = {"a": R22 / "lane16PR22A", "b": R22 / "lane16PR22B", "o": R22 / "o"}
HOME = str(Path.home())
HEAD = ("# Archived 2026-11-01: Phase 16 review, round 22", "# Its own probe, copied from the lane's scratch path", "# Paths and ports inside are the lane's own.", "# Rewritten 2026-10-24 for gate G5", "# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py", "# Edited 2026-11-01 by hand")
(HERE / "p13_pyc").mkdir(exist_ok=True)

files = sorted(AD.glob("2026-11-01_phase16_r22_[abo]_*.py"))
print(f"{len(files)} archived files")
ok_compile = 0
summary = {}
for p in files:
    lane = re.match(r"2026-11-01_phase16_r22_([abo])_", p.name).group(1)
    lines = p.read_text(encoding="utf-8").split("\n")
    name = lines[[k for k, ln in enumerate(lines[:6]) if ln.startswith(HEAD[1])][0]].split("scratch path '")[1].split("'")[0]
    src = (SRC[lane] / name).read_text(encoding="utf-8").split("\n")
    heads = [ln for ln in lines[:8] if ln.startswith(HEAD)]
    kept = [ln for k, ln in enumerate(lines) if not (k < 8 and ln.startswith(HEAD))]
    try:
        py_compile.compile(str(p), cfile=str(HERE / "p13_pyc" / (p.stem + ".pyc")), doraise=True)
        ok_compile += 1
        comp = "compiles"
    except py_compile.PyCompileError as exc:
        comp = f"COMPILE ERROR {exc}"
    kinds = [h.split(":")[0][2:40] for h in heads[3:]]
    if kept == src:
        summary[p.name] = f"== source under {len(heads)} header lines {kinds}"
        print(f"{p.name[19:]}: {comp}; body == source; header lines {len(heads)} {kinds}")
        continue
    diff = [d for d in difflib.unified_diff(src, kept, "source", "archived", lineterm="", n=0) if not d.startswith(("---", "+++"))]
    print(f"{p.name[19:]}: {comp}; body differs from source in {sum(1 for d in diff if d[:1] in '+-')} lines; header lines {len(heads)} {kinds}")
    for d in diff:
        print(f"      {d.replace(HOME, '<home>')[:170]}")
print(f"compiled: {ok_compile} of {len(files)}")
