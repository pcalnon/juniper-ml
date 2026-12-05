# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p09_compile_all.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R17A probe 09: compile each given Python file (to memory only; no .pyc written) and print the result.

Usage: python3 p09_compile_all.py <file> [<file> ...]
"""

import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


bad = 0
for f in sys.argv[1:]:
    src = _p16_read(f, "rb")
    try:
        compile(src, f, "exec", dont_inherit=True)
        print("OK  ", f.rsplit("/", 1)[-1])
    except SyntaxError as exc:
        bad += 1
        print("FAIL", f.rsplit("/", 1)[-1], exc)
print(f"compiled {len(sys.argv) - 1 - bad} of {len(sys.argv) - 1}")
sys.exit(1 if bad else 0)
