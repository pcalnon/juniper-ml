#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'pair/unfix.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R2A: reconstruct a round-1 probe's pre-fix text by inverting the CodeQL fixer's rule
(_p16_lines(A) -> open(A); _p16_read(A) -> open(A).read(); json.loads(_p16_read(A)) -> json.load(open(A));
_p16_write(B, A) -> open(A).write(B)) and deleting the helper block and the fixer's header line.
Single-line, balanced-parenthesis rewrite; refuses anything it cannot invert.
Usage: unfix.py FIXED OUT
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()

def _p16_write(data, *args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.write(data)



def close_paren(s, i):
    depth = 0
    for j in range(i, len(s)):
        if s[j] == "(":
            depth += 1
        elif s[j] == ")":
            depth -= 1
            if depth == 0:
                return j
    raise ValueError("unbalanced")


src = _p16_read(sys.argv[1], encoding="utf-8")
# drop helper block
src = re.sub(r"\n# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes\.py[^\n]*\n(?:def _p16_\w+\(.*?\n(?:    .*\n)+\n?)+", "\n", src)
src = re.sub(r"^# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes\.py[^\n]*\n", "", src, flags=re.M)
out = []
for line in src.split("\n"):
    for name in ("json.loads(_p16_read(", "_p16_read(", "_p16_lines(", "_p16_write("):
        while name in line:
            k = line.index(name)
            lp = k + len(name) - 1
            rp = close_paren(line, lp)
            args = line[lp + 1:rp]
            if name == "json.loads(_p16_read(":
                # json.loads(_p16_read(A)) : outer paren closes after inner
                rp2 = close_paren(line, k + len("json.loads"))
                line = line[:k] + f"json.load(open({args}))" + line[rp2 + 1:]
            elif name == "_p16_read(":
                line = line[:k] + f"open({args}).read()" + line[rp + 1:]
            elif name == "_p16_lines(":
                line = line[:k] + f"open({args})" + line[rp + 1:]
            else:
                data, _, rest = args.partition(", ")
                line = line[:k] + f"open({rest}).write({data})" + line[rp + 1:]
    out.append(line)
_p16_write("\n".join(out), sys.argv[2], "w", encoding="utf-8")
