#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3A (replay and re-derivation of round 2's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'cq/r1_header_compare.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 1's probes: 486e05ba (first fixer) against the freeze (second fixer), line by line.

Usage: r1_header_compare.py <adhoc_486e> <adhoc_5b6f>
"""
import difflib
import re
import sys
from pathlib import Path

d48, d5 = Path(sys.argv[1]), Path(sys.argv[2])
OLD = re.compile(r"^# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes\.py: (\d+) open\(\) closed, (\d+) unused import\(s\), (\d+) unread global\(s\) renamed\.$")
NEW = re.compile(r"^# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes\.py: (\d+) open\(\) closed(?:; dropped import\(s\): ([^;]+?))?(?:; renamed: (.+?))?\.$")
same = changed = 0
issues = []
for f5 in sorted(d5.glob("2026-10-24_phase16_r1_*.py")):
    f4 = d48 / f5.name
    if not f4.exists():
        issues.append((f5.name, "absent at 486e05ba"))
        continue
    a = f4.read_text(encoding="utf-8").splitlines()
    b = f5.read_text(encoding="utf-8").splitlines()
    if a == b:
        same += 1
        continue
    changed += 1
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    ops = [op for op in sm.get_opcodes() if op[0] != "equal"]
    if len(ops) != 1 or ops[0][0] != "replace" or ops[0][2] - ops[0][1] != 1 or ops[0][4] - ops[0][3] != 1:
        issues.append((f5.name, "more than the header line changed", ops))
        continue
    old_line, new_line = a[ops[0][1]], b[ops[0][3]]
    mo, mn = OLD.match(old_line), NEW.match(new_line)
    if not (mo and mn):
        issues.append((f5.name, "unparsed", old_line, new_line))
        continue
    o_open, o_imp, o_glob = map(int, mo.groups())
    n_open = int(mn.group(1))
    n_imp = [x.strip() for x in mn.group(2).split(",")] if mn.group(2) else []
    n_ren = [x.strip() for x in mn.group(3).split(",")] if mn.group(3) else []
    ok = o_open == n_open and o_imp == len(n_imp) and o_glob == len(n_ren)
    print(f"{'ok ' if ok else 'BAD'} {f5.name[len('2026-10-24_phase16_'):]:<42} old {o_open}/{o_imp}/{o_glob}  new open {n_open} imports {n_imp} renamed {n_ren}")
    if not ok:
        issues.append((f5.name, "counts disagree"))
print("identical:", same, "header line only:", changed)
print("ISSUES:", issues if issues else "none")
