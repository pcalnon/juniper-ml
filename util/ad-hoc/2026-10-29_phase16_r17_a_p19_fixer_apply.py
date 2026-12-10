# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p19_fixer_apply.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17A probe 19: apply the CodeQL fixer's fix_file (a2c5572e) to the pre-fix p01 with its one alert, in
memory, and compare the result with the archived p01 at a2c5572e. Writes nothing.

Usage: python3 p19_fixer_apply.py <fixer copy> <pre-fix file> <archived file> <line> <rule> <msg>
"""

import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("fixer", sys.argv[1])
fixer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixer)
pre, archived = Path(sys.argv[2]), Path(sys.argv[3])
got = fixer.fix_file(pre, [(str(pre), int(sys.argv[4]), sys.argv[5], sys.argv[6])])
print("fixer output equals the archived file:", got == archived.read_text(encoding="utf-8"))
