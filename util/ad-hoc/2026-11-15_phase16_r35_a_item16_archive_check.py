# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'item16_archive_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A, item 16: round 34's archived probes and lane o's scripts against their sources and recorded edits.

For each archived .py extracted at 57ab577a (arch57/util/ad-hoc/), lane a / b / o:
  1. its pre-fix copy (orch/pre_codeql/ or orch/pre_codeql_o/) with the archiver's three header lines removed must
     equal its source (lane16PR34A/<path>, lane16PR34B/<path>, o/<path>) - the archiver's step;
  2. it differs from its pre-fix copy only if it is in a recorded edit set (the fixer's, the G5 tool's, the hand
     edits); prints the sets and any file outside them that differs, or inside them that does not.
Prints names and counts only. Usage: python3 -B item16_archive_check.py <worktree root> <arch root>
"""

import re
import sys
from pathlib import Path

W, A = Path(sys.argv[1]), Path(sys.argv[2]) / "util/ad-hoc"
R34 = W / "tmp/phase16-round34"
H1 = re.compile(r"^# Archived 2026-11-1[45]: Phase 16 review, round 34, ")
H2 = re.compile(r"^# Its own probe, copied from the lane's scratch path '([^']+)'; content unchanged below this header\.$")
H3 = re.compile(r"^# Paths and ports inside are the lane's own\. Archived by ")


def strip(text):
    lines = text.split("\n")
    for i in range(len(lines) - 2):
        if H1.match(lines[i]) and H2.match(lines[i + 1]) and H3.match(lines[i + 2]):
            return "\n".join(lines[:i] + lines[i + 3:]), H2.match(lines[i + 1]).group(1), i
    return None, None, None


def names_in(path, pat):
    return set(re.findall(pat, Path(path).read_text(encoding="utf-8"))) if Path(path).is_file() else set()


files = sorted(p for p in A.iterdir() if p.suffix == ".py" and re.search(r"_r34_[abo]_", p.name))
print(f"archived .py with _r34_[abo]_: {len(files)}")
bad_arch, header_pos, changed, noprefix = [], {}, set(), []
for x in files:
    kind = re.search(r"_r34_([abo])_", x.name).group(1)
    pre = R34 / ("orch/pre_codeql_o" if kind == "o" else "orch/pre_codeql") / x.name
    if not pre.is_file():
        noprefix.append(x.name)
        continue
    pt = pre.read_text(encoding="utf-8")
    body, sp, pos = strip(pt)
    header_pos[pos] = header_pos.get(pos, 0) + 1
    src = R34 / {"a": "lane16PR34A", "b": "lane16PR34B", "o": "o"}[kind] / sp if sp else None
    if body is None or not src.is_file() or src.read_text(encoding="utf-8") != body:
        bad_arch.append((x.name, sp, None if body is None else src.is_file()))
    if x.read_text(encoding="utf-8") != pt:
        changed.add(x.name)
print(f"no pre-fix copy (archived otherwise): {len(noprefix)} {noprefix}")
print(f"archiver step: {len(files) - len(noprefix) - len(bad_arch)} equal to source, {len(bad_arch)} not: {bad_arch[:8]}")
print(f"header line index in pre-fix copies: {header_pos}")
# recorded edit sets
fix_lanes = names_in(R34 / "r34_codeql_fix.txt", r"(2026-11-14_phase16_r34_[ab]_\w+\.py)")
fix_o = names_in(R34 / "orch/r34_o_codeql_fix.txt", r"(2026-11-15_phase16_r34_o_\w+\.py)")
g5_tool = {p.name for p in (R34 / "g5_before").iterdir()}
g5_hand = {p.name for p in (R34 / "g5_before_hand").iterdir() if p.suffix == ".py"}
g5_hand_o = {p.name for p in (R34 / "g5_before_hand_o").iterdir() if p.suffix == ".py"}
cq_hand = {"2026-11-14_phase16_r34_a_forkA1_a1_builder_features.py", "2026-11-14_phase16_r34_a_forkA2_a2_minimal_windows.py"}
print(f"sets: fixer(lanes) named in r34_codeql_fix.txt {len(fix_lanes)}, fixer(o) named in r34_o_codeql_fix.txt {len(fix_o)}, g5 tool {len(g5_tool)}, g5 hand {len(g5_hand)}, g5 hand o {len(g5_hand_o)}")
recorded = fix_lanes | fix_o | g5_tool | g5_hand | g5_hand_o | cq_hand
print(f"changed vs pre-fix copy: {len(changed)} (lanes {len([c for c in changed if '_r34_o_' not in c])}, o {len([c for c in changed if '_r34_o_' in c])})")
print(f"changed but in no recorded set: {sorted(changed - recorded)}")
print(f"recorded but unchanged: {sorted(recorded - changed)[:20]}")
print(f"cq hand files present: {[c for c in cq_hand if (A / c).is_file()]}")
