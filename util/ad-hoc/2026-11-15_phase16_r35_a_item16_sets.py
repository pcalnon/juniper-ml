# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'item16_sets.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A, item 16: the files the prescreen flags in the pre-fix copies against the files that changed.

Usage: python3 -B item16_sets.py <worktree root> <arch root> <prescreen lanes out> <prescreen o out>
Prints counts and names of the set differences only.
"""

import re
import sys
from collections import Counter
from pathlib import Path

W, A = Path(sys.argv[1]), Path(sys.argv[2]) / "util/ad-hoc"
R34 = W / "tmp/phase16-round34"


def flagged(out):
    files, kinds = Counter(), Counter()
    for ln in Path(out).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\S*/(2026-11-1[45]_phase16_r34_[abo]_\w+\.py):\d+: ([\w-]+):", ln)
        if m:
            files[m.group(1)] += 1
            kinds[m.group(2)] += 1
    return files, kinds


fl, kl = flagged(sys.argv[3])
fo, ko = flagged(sys.argv[4])
print(f"lanes: {sum(fl.values())} alerts in {len(fl)} files; kinds {dict(kl)}")
print(f"o: {sum(fo.values())} alerts in {len(fo)} files; kinds {dict(ko)}; files {sorted(fo)}")
changed = set()
for x in A.iterdir():
    m = re.search(r"_r34_([abo])_", x.name)
    if x.suffix != ".py" or not m:
        continue
    pre = R34 / ("orch/pre_codeql_o" if m.group(1) == "o" else "orch/pre_codeql") / x.name
    if pre.is_file() and pre.read_bytes() != x.read_bytes():
        changed.add(x.name)
g5_tool = {p.name for p in (R34 / "g5_before").iterdir()}
g5_hand = {p.name for p in (R34 / "g5_before_hand").iterdir() if p.suffix == ".py"}
g5_hand_o = {p.name for p in (R34 / "g5_before_hand_o").iterdir() if p.suffix == ".py"}
cq_hand = {"2026-11-14_phase16_r34_a_forkA1_a1_builder_features.py", "2026-11-14_phase16_r34_a_forkA2_a2_minimal_windows.py"}
fixer_lanes = set(fl) - cq_hand
print(f"cq hand files flagged: {sorted(cq_hand & set(fl))}; their alerts: {[fl[c] for c in sorted(cq_hand & set(fl))]}")
print(f"fixer (lanes) = flagged - cq hand: {len(fixer_lanes)} files, {sum(fl[f] for f in fixer_lanes)} alerts")
lanes_changed = {c for c in changed if "_r34_o_" not in c}
o_changed = changed - lanes_changed
expect_lanes = fixer_lanes | g5_tool | g5_hand | cq_hand
expect_o = set(fo) | g5_hand_o
print(f"lanes changed {len(lanes_changed)}, expected {len(expect_lanes)}: changed-not-expected {sorted(lanes_changed - expect_lanes)}; expected-not-changed {sorted(expect_lanes - lanes_changed)}")
print(f"o changed {len(o_changed)}, expected {len(expect_o)}: changed-not-expected {sorted(o_changed - expect_o)}; expected-not-changed {sorted(expect_o - o_changed)}")
print(f"overlaps: fixer & g5 tool {len(fixer_lanes & g5_tool)}, fixer & g5 hand {len(fixer_lanes & g5_hand)}, g5 tool & g5 hand {len(g5_tool & g5_hand)}")
print("g5 tool files:", sorted(g5_tool))
print("g5 hand files:", sorted(g5_hand), sorted(g5_hand_o))
