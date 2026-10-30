# Archived 2026-10-29: Phase 16 review, round 17, The orchestrator of round 17 (its assembly of the round-17 common brief and pass template, its run of the lane archive with its excludes, its count of the primaries' reflog entries, and its diagnosis of a pass window's wrap) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r17_wrap_debug.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Say why a spec window finds no clean width: for each width the generator tries, print the continuation lines that
would open a block and the lines with an odd number of backticks. Usage, from the worktree root:
python3 r17_wrap_debug.py <spec> <file> <first line of the window>"""

import importlib.util
import re
import sys
from pathlib import Path

spec_path, file_path, start = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
gen_spec = importlib.util.spec_from_file_location("gen", "util/ad-hoc/2026-10-28_phase16_r15_o_gen_pass_r15.py")
gen = importlib.util.module_from_spec(gen_spec)
gen_spec.loader.exec_module(gen)
lines = file_path.read_text(encoding="utf-8").split("\n")
for blk in gen.parse(spec_path):
    head = blk["head"]
    if head[0] != "WIN" or int(head[2]) != start:
        continue
    a, b, first, rest, width = int(head[2]), int(head[3]), gen.prefix(head[4]), gen.prefix(head[5]), int(head[6])
    parts = [lines[a - 1][len(first):]] + [ln[len(rest):] for ln in lines[a:b]]
    text = " ".join(p.strip() for p in parts)
    for old, new in gen.win_pairs(blk["body"]):
        print("pair occurs", text.count(old), repr(old[:60]))
        text = text.replace(old, new, 1)
    old_odd = any(ln.count("`") % 2 for ln in lines[a - 1:b])
    print("old window has odd-backtick lines:", old_odd)
    for w in range(width, width - 11, -1):
        out = gen.wrap(text, first, rest, w)
        opens = [ln for ln in out[1:] if re.match(r"([-*+] |#|\d+[.)] |>)", ln[len(rest):])]
        odd = [ln for ln in out if ln.count("`") % 2]
        print(f"width {w}: opens {len(opens)}, odd {len(odd)}")
        for ln in opens + odd[:3]:
            print("    ", ln[:150])
