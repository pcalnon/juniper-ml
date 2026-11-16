# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_ft_templates.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36's tools fork (session 5c37c94e): write round 36's ``template_head.txt`` and ``template_mid_consts.txt``
from round 35's, byte for byte but for one replacement each, each required to occur exactly once: the head's
``Created`` date (2026-11-15 to 2026-11-16, the pass's creation date) and the constants' sixth file (round 35's
``H_R34RP``, the round-34 reports-in handoff, to round 36's ``H_R34F``, the round-34 frozen handoff). Refuses to
overwrite an existing output. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/orch/fork_tools/ft_templates.py
"""

import sys
from pathlib import Path

R35 = Path("tmp/phase16-round35/orch")
R36 = Path("tmp/phase16-round36/orch")
D = "prompts/thread-handoff_automated-prompts"
JOBS = [
    ("template_head.txt", "# Created     : 2026-11-15\n", "# Created     : 2026-11-16\n"),
    ("template_mid_consts.txt",
     f'H_R34RP = "{D}/HANDOFF_2026-11-15_canopy-phase16-round34-reports-in-pass-next.md"\n',
     f'H_R34F = "{D}/HANDOFF_2026-11-15_canopy-phase16-round34-frozen-round35-next.md"\n'),
]


def main():
    out = {}
    for name, old, new in JOBS:
        text = (R35 / name).read_text(encoding="utf-8")
        n = text.count(old)
        if n != 1:
            sys.exit(f"{name}: old text occurs {n} times")
        if (R36 / name).exists():
            sys.exit(f"{name}: round 36's already exists")
        out[name] = text.replace(old, new, 1)
    for name, text in out.items():
        (R36 / name).write_text(text, encoding="utf-8")
        print(f"wrote {R36 / name} ({len(text.encode('utf-8'))} bytes)")


if __name__ == "__main__":
    main()
