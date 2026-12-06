#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF/f_gtmp_step_len.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork F (Lane 16P-R34A): measure h1025's G-TMP step (from its "- **Gate G-TMP.**" bullet to the line before
"- **If no PR exists**") in two extracted copies of the file, and the whole file's line counts.

usage: f_gtmp_step_len.py <h1025 at 4963cb52> <h1025 at 1e5ac104> [<more copies> ...]
"""
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


for path in sys.argv[1:]:
    lines = _p16_read(path, encoding="utf-8").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    start = next(i for i, ln in enumerate(lines, 1) if ln.lstrip().startswith("- **Gate G-TMP.**"))
    end = next(i for i, ln in enumerate(lines, 1) if ln.lstrip().startswith("- **If no PR exists**")) - 1
    print(f"{path.split('/')[-4] if '/' in path else path}: file {len(lines)} lines; G-TMP step :{start}-{end}, {end - start + 1} lines")
