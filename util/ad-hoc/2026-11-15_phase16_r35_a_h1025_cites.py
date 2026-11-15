# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'h1025_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 3 open() closed.
"""Lane 16P-R35A, item 18: cites of h1025 lines in living documents at 57ab577a, against h1025 at 1e5ac104 and at
57ab577a.

A cite is "h1025" (or "h1025's") followed, within the same sentence and 160 characters, by backticked `:N` or
`:N-M` tokens. For each, prints the citing file and line, whether a commit is named within 40 characters after the
token, and whether h1025's cited lines read the same at 1e5ac104 and at 57ab577a (text stripped). Lines in the
ledger's Consensus record entries of rounds before 34 are skipped (their cites are their own freezes').
Usage: python3 -B h1025_cites.py <h1025@1e5a> <h1025@57ab> <consensus-start line> <ledger> <other files...>
"""

import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


old = _p16_read(sys.argv[1], encoding="utf-8").split("\n")
new = _p16_read(sys.argv[2], encoding="utf-8").split("\n")
cons_start = int(sys.argv[3])
TOK = re.compile(r"`:(\d+)(?:-(\d+))?`")
COMMIT = re.compile(r"`[0-9a-f]{8}`")


def same(a, b):
    o = [x.strip() for x in old[a - 1:b]]
    n = [x.strip() for x in new[a - 1:b]]
    return o == n


for path in sys.argv[4:]:
    lines = _p16_read(path, encoding="utf-8").split("\n")
    is_ledger = "VALIDATION-EVIDENCE" in path
    # round 34's pre-launch record starts with this bullet; earlier record entries are skipped
    r34pre = next((i for i, l in enumerate(lines, 1) if l.startswith("- **Round 34's pre-launch pass (2026-11-13)**")), None)
    for n, ln in enumerate(lines, 1):
        if is_ledger and cons_start <= n < (r34pre or 10**9):
            continue
        for m in re.finditer(r"h1025(?:'s)?", ln):
            seg = ln[m.end():m.end() + 160]
            seg = re.split(r"(?<=[.;])\s", seg)[0]
            for t in TOK.finditer(seg):
                a, b = int(t.group(1)), int(t.group(2) or t.group(1))
                dated = COMMIT.search(seg[t.end():t.end() + 40])
                ok = same(a, b)
                if not ok:
                    print(f"{path.rsplit('/', 1)[-1]}:{n}: h1025 :{a}-{b} dated={dated.group(0) if dated else None} same-at-both={ok}")
print("done")
