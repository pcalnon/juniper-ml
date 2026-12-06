#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkE2/e2_fix_classes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork E2 of Lane 16P-R34A: which of round 33's archived files changed after archiving, by the kept copies.

usage: e2_fix_classes.py <tmp/phase16-round33> <ref_4963 root>
Compares each of the 107 lane probes at 4963cb52 with its pre-CodeQL copy (orch/pre_codeql/), its G5 before copy
(g5_before/) and the hand edit's pre-edit copy (g5_before_hand/); and each of the 74 lane-o files with its
pre-fix copy (orch/pre_codeql_o/). Also compares g5_before/ copies with pre_codeql/ copies, to show which probes
the CodeQL fixer changed before the G5 tool ran. Prints counts and names only.
"""
import filecmp
import os
import re
import sys

r33, ref = sys.argv[1], sys.argv[2]
adhoc = os.path.join(ref, "util", "ad-hoc")


def short(n):
    return re.sub(r"^2026-11-09_phase16_r33_", "", n)[:-3]


def find(dirpath):
    out = {}
    for dp, _dn, files in os.walk(dirpath):
        for f in files:
            out[f] = os.path.join(dp, f)
    return out


pre = find(os.path.join(r33, "orch", "pre_codeql"))
g5b = find(os.path.join(r33, "g5_before"))
g5h = find(os.path.join(r33, "g5_before_hand"))
preo = find(os.path.join(r33, "orch", "pre_codeql_o"))
print(f"pre_codeql: {len(pre)} files; g5_before: {len(g5b)}; g5_before_hand: {len(g5h)} {sorted(g5h)}; pre_codeql_o: {len(preo)}")
lane = sorted(f for f in os.listdir(adhoc) if re.match(r"2026-11-09_phase16_r33_[ab]_.*\.py$", f))
olane = sorted(f for f in os.listdir(adhoc) if re.match(r"2026-11-09_phase16_r33_o_.*\.py$", f))
print(f"lane probes at 4963cb52: {len(lane)}; with a pre_codeql copy: {sum(1 for f in lane if f in pre)}")
changed = [f for f in lane if f in pre and not filecmp.cmp(os.path.join(adhoc, f), pre[f], shallow=False)]
print(f"lane probes differing from their pre_codeql copy: {len(changed)}")
g5names = sorted(g5b)
fixed_by_codeql = [f for f in g5names if f in pre and not filecmp.cmp(g5b[f], pre[f], shallow=False)]
print(f"g5_before copies: {[short(f) for f in g5names]}")
print(f"g5_before copies that differ from pre_codeql (CodeQL-fixed before the G5 tool ran): {[short(f) for f in fixed_by_codeql]}")
g5changed = [f for f in g5names if not filecmp.cmp(os.path.join(adhoc, f), g5b[f], shallow=False)]
print(f"probes differing from their g5_before copy: {len(g5changed)} of {len(g5names)}")
for f in g5h:
    print(f"hand: {short(f)} differs from its pre-edit copy: {not filecmp.cmp(os.path.join(adhoc, f), g5h[f], shallow=False)}; pre-edit copy == pre_codeql copy: {filecmp.cmp(g5h[f], pre[f], shallow=False)}; in g5_before: {f in g5b}")
only_codeql = [f for f in changed if f not in g5b and f not in g5h]
both = [f for f in changed if (f in g5b or f in g5h) and f in fixed_by_codeql]
print(f"changed and not a G5 file (the CodeQL fixer's alone): {len(only_codeql)}; G5 files that the CodeQL fixer also changed: {len(both)}")
print(f"so the CodeQL fixer changed {len(only_codeql) + len(fixed_by_codeql)} lane probes")
print(f"lane-o files at 4963cb52: {len(olane)}; with a pre-fix copy: {sum(1 for f in olane if f in preo)}")
ochanged = [f for f in olane if f in preo and not filecmp.cmp(os.path.join(adhoc, f), preo[f], shallow=False)]
print(f"lane-o files differing from their pre-fix copy: {len(ochanged)} {[short(f) for f in ochanged]}")
