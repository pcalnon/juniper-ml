# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p19b_fixer_apply_diff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17A probe 19b: as p19, but print the unified diff between the fixer's in-memory output and the archived
file, with the fixer copy's own file name mapped back to the archived name it prints in the header line.

Usage: python3 p19b_fixer_apply_diff.py <fixer copy> <pre-fix file> <archived file> <line> <rule> <msg>
"""

import difflib
import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("fixer", sys.argv[1])
fixer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixer)
pre, archived = Path(sys.argv[2]), Path(sys.argv[3])
got = fixer.fix_file(pre, [(str(pre), int(sys.argv[4]), sys.argv[5], sys.argv[6])])
got = got.replace(Path(sys.argv[1]).name, "2026-10-24_phase16_probes_codeql_fixes.py")
want = archived.read_text(encoding="utf-8")
print("equal after mapping the fixer's name:", got == want)
for d in difflib.unified_diff(want.split("\n"), got.split("\n"), "archived", "fixer", n=0, lineterm=""):
    print("   ", d[:200])
