# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p09_banners.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23A probe 9: the eight banners round 22 wrote or changed.

1. The round-22 handoff's banner: wrap banner_r22_handoff.txt by the archived builder's wrap() at 117 with "> " and
   compare with banner_r22_handoff_q.txt, banner_r22_repl.txt and 7be65215's lines.
2. Every banner (the blockquote at the top of each file): each line starts "> " then a non-space, width <= 117; and the
   whole banner paragraph rewrapped greedily at 117 equals the file's lines (or where it differs).
Run from tmp/phase16-round23/lane16PR23A:
    python3 p09_banners.py
"""

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORCH = HERE.parent.parent / "phase16-round22/orch"
spec = importlib.util.spec_from_file_location("b22", HERE / "arch_spec_build.py")
b22 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b22)

D = "prompts/thread-handoff_automated-prompts/"
FILES = {
    "r22h": HERE / "r22h_frozen.md",
    "r13f": HERE / "frozen7" / (D + "HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md"),
    "r14f": HERE / "frozen7" / (D + "HANDOFF_2026-10-28_canopy-phase16-round14-frozen-round15-next.md"),
    "r15f": HERE / "frozen7" / (D + "HANDOFF_2026-10-28_canopy-phase16-round15-frozen-round16-next.md"),
    "r16f": HERE / "frozen7" / (D + "HANDOFF_2026-10-29_canopy-phase16-round16-frozen-round17-next.md"),
    "r18f": HERE / "frozen7" / (D + "HANDOFF_2026-10-29_canopy-phase16-round18-frozen-round19-next.md"),
    "r19f": HERE / "frozen7" / (D + "HANDOFF_2026-10-29_canopy-phase16-round19-frozen-round20-next.md"),
    "r21p": HERE / "frozen7" / (D + "HANDOFF_2026-10-30_canopy-phase16-round21-reports-in-pass-next.md"),
}

# 1
src = (ORCH / "banner_r22_handoff.txt").read_text(encoding="utf-8").strip()
mine = b22.wrap(src, 117, "> ", "> ")
q = (ORCH / "banner_r22_handoff_q.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
repl = (ORCH / "banner_r22_repl.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
fr = FILES["r22h"].read_text(encoding="utf-8").split("\n")
print(f"1. wrap(117) == banner_r22_handoff_q.txt: {mine == q}; == frozen :3-15: {mine == fr[2:15]}; lines {len(mine)}, widest {max(map(len, mine))}")
print(f"   banner_r22_repl.txt ({len(repl)} lines) == frozen :1-15: {repl == fr[0:15]}; == frozen :2-16: {repl == fr[1:16]}; == frozen :3-17: {repl == fr[2:17]}")

# 2
for key, path in FILES.items():
    lines = path.read_text(encoding="utf-8").split("\n")
    i = next(k for k, ln in enumerate(lines) if ln.startswith(">"))
    j = i
    while j < len(lines) and lines[j].startswith(">"):
        j += 1
    ban = lines[i:j]
    bad = [i + 1 + k for k, ln in enumerate(ban) if not ln.startswith("> ") or ln[2:3] in (" ", "")]
    over = [i + 1 + k for k, ln in enumerate(ban) if len(ln) > 117]
    text = " ".join(ln[2:].strip() for ln in ban)
    re = b22.wrap(text, 117, "> ", "> ")
    first_diff = next((k for k, (a, b) in enumerate(zip(re, ban)) if a != b), None)
    print(f"2. {key}: banner :{i + 1}-{j} ({len(ban)} lines); bad prefix {bad}; over 117 {over}; whole-paragraph greedy rewrap equal: {re == ban}" + ("" if re == ban else f" (first differs at :{i + 1 + first_diff}, file line {len(ban[first_diff])} chars)"))
