#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkW/w_appends.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork W of Lane 16P-R34A: how round 33's two appended texts sit among their neighbours at 4963cb52.

Ledger: every line of Phase 16's Consensus record that opens a round's record ("- **Round N**" at column 0), with
the line before it (blank or not, its indent) -- so that round 33's record can be compared with its neighbours --
and the lines after round 33's record's last line. Archive record: every "## Round N (archived …)" heading with the
two lines before and after it, the file's last lines, and whether the file ends with exactly one newline.
Also compares the appended constants in the pass (R33_RECORD, R33_ARCHIVE) with the wrapped texts kept in
tmp/phase16-round33/orch/, and reports their first and last characters.

usage: w_appends.py <lane scratch> <round 33 orch dir>
"""
import ast
import re
import sys
from pathlib import Path

LANE, ORCH = Path(sys.argv[1]), Path(sys.argv[2])
LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"
ARCH = "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md"
PASS = "util/ad-hoc/2026-11-09_phase16_ledger_round33_corrections.py"


def show(lines, n):
    s = lines[n - 1]
    return f"{n:6d} [{len(s) - len(s.lstrip(' ')):2d}] ({len(s):3d}) {s.lstrip(' ')[:92]}"


for rev in ("ref_36ef", "ref_4963"):
    raw = (LANE / rev / LEDGER).read_text(encoding="utf-8")
    led = raw.split("\n")
    print(f"== ledger at {rev}: {len(led) - 1} lines; ends with one newline: {raw.endswith(chr(10)) and not raw.endswith(chr(10) * 2)}")
    heads = [i for i, ln in enumerate(led, 1) if re.match(r"^- \*\*Round \d+\*\* \(launched", ln)]
    p16 = [i for i in heads if i > 13000]
    print(f"   round-record openers at column 0 past :13000: {len(p16)}; last five: {p16[-5:]}")
    for i in p16[-3:]:
        print("   before:", show(led, i - 1))
        print("   opener:", show(led, i))
    # the end of the last record: the first blank line after the last opener
    j = p16[-1]
    while led[j - 1].strip():
        j += 1
    print("   last record's last line:", show(led, j - 1))
    print("   then:", repr(led[j - 1]), "|", show(led, j + 1), "|", repr(led[j + 1][:40]))
    trail = [i for i in range(p16[-1], j) if led[i - 1] != led[i - 1].rstrip()]
    print(f"   lines with trailing whitespace in the last record: {trail}")

for rev in ("ref_36ef", "ref_4963"):
    raw = (LANE / rev / ARCH).read_text(encoding="utf-8")
    a = raw.split("\n")
    print(f"== archive record at {rev}: {len(a) - 1} lines; ends with one newline: {raw.endswith(chr(10)) and not raw.endswith(chr(10) * 2)}")
    hs = [i for i, ln in enumerate(a, 1) if re.match(r"^## Round \d+", ln)]
    print(f"   '## Round' headings: {len(hs)}; last four at {hs[-4:]}")
    for i in hs[-3:]:
        for k in (i - 2, i - 1, i, i + 1, i + 2):
            print("   ", show(a, k))
        print("    --")
    print("    last lines:")
    for k in range(len(a) - 3, len(a)):
        print("   ", show(a, k) if a[k - 1] or k < len(a) else f"{k:6d} (empty)")

# the appended constants in the pass
src = (LANE / "ref_4963" / PASS).read_text(encoding="utf-8")
tree = ast.parse(src)
consts = {}
for node in tree.body:
    if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
        consts[node.targets[0].id] = node.value.value
for name, kept in (("R33_RECORD", "r33_record_wrapped.txt"), ("R33_ARCHIVE", "r33_archive_wrapped.txt")):
    val = consts[name]
    wrapped = (ORCH / kept).read_text(encoding="utf-8").rstrip("\n")
    print(f"== {name}: {len(val)} chars, {val.count(chr(10))} newlines; starts {val[:2]!r}; ends {val[-30:]!r}; == '\\n' + kept wrapped text: {val == chr(10) + wrapped}")
    lines = val.split("\n")
    print(f"   lines {len(lines) - 1} after the leading newline; widest {max(len(x) for x in lines)}; over 118: {[i for i, x in enumerate(lines) if len(x) > 118]}; odd backticks: {[i for i, x in enumerate(lines) if x.count('`') % 2]}; trailing whitespace: {[i for i, x in enumerate(lines) if x != x.rstrip()]}")
