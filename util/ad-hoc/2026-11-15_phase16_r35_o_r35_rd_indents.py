# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_rd_indents.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Round 35's pass (drafting fork of session 74ae8526): for each ``a-b`` line range of a file, print every line's
number, its count of leading spaces (or ``q`` for a ``> `` quote line), its length and its first 60 characters, so that
each spec block's ``GROW`` indents and width are read from the file, not guessed. Read-only. Usage, from the juniper-ml
worktree root:
    python3 -B tmp/phase16-round35/orch/fork_rd/rd_indents.py <file> <a-b> [<a-b> ...]
"""

import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


lines = _p16_read(sys.argv[1], encoding="utf-8").split("\n")
for spec in sys.argv[2:]:
    a, b = (int(x) for x in spec.split("-"))
    print(f"--- {a}-{b}")
    for n in range(a, b + 1):
        ln = lines[n - 1]
        ind = "q" if ln.startswith("> ") else str(len(ln) - len(ln.lstrip(" ")))
        print(f"{n:6d} {ind:>2} {len(ln):4d} {ln.lstrip()[:60]}")
