#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'count_adhoc.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Count, in a util/ad-hoc tree: Phase 12's probes (2026-10-10_phase12_r*_*.py), Phase 16's archived files (a
"# Archived ... Phase 16 review" line in the first four), by extension and round, and the G5 markers: the tool's
("# Rewritten 2026-10-24 for gate G5" anywhere in the first five lines) and the hand edits ("# Edited ... by hand for
gate G5" in the first ten), with any file that carries either marker text elsewhere.

    python3 count_adhoc.py <util/ad-hoc dir>
"""
import re
import sys
from collections import Counter
from pathlib import Path

d = Path(sys.argv[1])
files = sorted(p for p in d.iterdir() if p.is_file())
p12 = [f for f in files if re.fullmatch(r"2026-10-10_phase12_r.*_.*\.py", f.name)]
p16, tool, hand, tool_any, hand_any = [], [], [], [], []
for f in files:
    lines = f.read_text(encoding="utf-8", errors="replace").split("\n")
    if any(ln.startswith("# Archived ") and "Phase 16 review" in ln for ln in lines[:4]):
        p16.append(f)
    if f.suffix != ".py":
        continue
    if any(ln.startswith("# Rewritten 2026-10-24 for gate G5") for ln in lines[:5]):
        tool.append(f.name)
    elif any("Rewritten 2026-10-24 for gate G5" in ln for ln in lines):
        tool_any.append(f.name)
    if any(ln.startswith("# Edited ") and "by hand for gate G5" in ln for ln in lines[:10]):
        hand.append(f.name)
    elif any("by hand for gate G5" in ln for ln in lines):
        hand_any.append(f.name)
by_ext = Counter(f.suffix for f in p16)
by_round = Counter()
for f in p16:
    m = re.search(r"_phase16_r(\d+)_", f.name)
    by_round[int(m.group(1)) if m else -1] += 1
print(f"all files {len(files)}; .py {sum(1 for f in files if f.suffix == '.py')}")
print(f"Phase 12 probes: {len(p12)}")
print(f"Phase 16 archived: {len(p16)} {dict(by_ext)}; by round {dict(sorted(by_round.items()))}")
print(f"Phase 12 + Phase 16 .py: {len(p12) + by_ext['.py']}")
print(f"G5 tool markers: {len(tool)}; hand markers: {len(hand)}; total {len(tool) + len(hand)}")
print(f"  marker text later in a file: tool {tool_any}, hand {hand_any}")
rounds = Counter()
for n in tool:
    m = re.match(r"\d{4}-\d\d-\d\d_phase(\d+)_r(\d+)_", n)
    rounds[f"p{m.group(1)}r{m.group(2)}" if m else "other"] += 1
print("  tool markers by phase/round:", dict(sorted(rounds.items())))
for n in hand:
    print("  hand:", n)
for f in p16:
    if f.suffix != ".py":
        print("  non-.py:", f.name)
