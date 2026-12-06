#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkW/w_sublines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork W of Lane 16P-R34A: round 33's four SUBLINES blocks in detail.

For each: the phrase pairs as the source gives them (old -> new, a two-character \\n shown as it is), then a
word-level diff of the block's old and new text taken as one paragraph (the rendered text), so that a clause moved
across a line end shows as no change, and the handoff names counted where the block is a list of them.
usage: w_sublines.py <lane scratch>
"""
import difflib
import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LANE = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("sb", HERE / "tools" / "r33_spec_build.py")
sb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sb)
FILES = {
    "H_1025": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
}
for blk in sb.parse(HERE / "in" / "r33_spec_src.txt"):
    if blk["head"][0] != "SUBLINES":
        continue
    const, a, b = blk["head"][1], int(blk["head"][2]), int(blk["head"][3])
    lines = (LANE / "ref_36ef" / FILES[const]).read_text(encoding="utf-8").split("\n")
    old = lines[a - 1:b]
    pairs = []
    for line in blk["body"]:
        if line.startswith("<<< "):
            pairs.append([line[4:], None])
        elif line.startswith(">>> "):
            pairs[-1][1] = line[4:]
    new_text = "\n".join(old)
    print(f"=== {const} SUBLINES {a}-{b} | {blk['comment'][:150]}")
    for p_old, p_new in pairs:
        print(f"   pair: {p_old[:150]!r}\n     ->  {p_new[:230]!r}")
        new_text = new_text.replace(p_old, p_new.replace("\\n", "\n"), 1)
    new = new_text.split("\n")
    wo, wn = " ".join(x.strip() for x in old).split(), " ".join(x.strip() for x in new).split()
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, wo, wn, autojunk=False).get_opcodes():
        if op != "equal":
            print(f"   rendered {op}: …{' '.join(wo[max(0, i1 - 5):i1])} [-{' '.join(wo[i1:i2])}-] {{+{' '.join(wn[j1:j2])}+}} {' '.join(wo[i2:i2 + 5])}…")
    names_old = re.findall(r"`HANDOFF_[^`]+`", "\n".join(old))
    names_new = re.findall(r"`HANDOFF_[^`]+`", "\n".join(new))
    if names_new:
        print(f"   handoff names in the block: {len(names_old)} -> {len(names_new)}; distinct {len(set(names_new))}")
    print(f"   line lengths: old {[len(x) for x in old] if len(old) < 5 else '…'} -> new {[len(x) for x in new] if len(new) < 5 else '…'}; indents new {[len(x) - len(x.lstrip(' ')) for x in new][-4:]}")
