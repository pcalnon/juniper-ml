#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32B (adversarial on round 31's changes: the bounding and the dating, the count #2360 owes, O13 and the 14:25Z pull, the trio route, the G5 account, the banners and r31f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'lists_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R32B: compare h1025's Supersedes line, its Remaining step 1 recipe, its Changed list and the PR body
draft's Files with the branch's round handoffs (git diff --name-only f694a450 1067347f), and check each round handoff
at 1067347f opens with a SUPERSEDED banner naming h1025.

Usage: python3 lists_check.py <ext_dir> <branch_paths_file> <banner_dir>
<banner_dir> holds `git show 1067347f:<handoff>` copies named by the handoff's basename.
"""
import re
import sys
from pathlib import Path


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()


ext, paths_file, bdir = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
h = (ext / "h1025_1067.md").read_text(encoding="utf-8")
pr = (ext / "prbody_1067.md").read_text(encoding="utf-8")
rx = re.compile(r"HANDOFF_2026-1[01]-\d\d_canopy-phase16-round[^`\s]*?\.md")
branch = sorted({Path(p.strip()).name for p in _p16_lines(paths_file, encoding="utf-8")
                 if "thread-handoff_automated-prompts/HANDOFF_" in p and "canopy-phase16-round" in p})
print("branch round handoffs:", len(branch))


def section(text, start, end):
    i = text.find(start)
    j = text.find(end, i + len(start)) if end else len(text)
    return text[i:j]


sup = section(h, "**Supersedes**", "**Runs beside**")
rec = section(h, "1. **Land the PR**", "- Find it with")
chg = section(h, "## Changed by this session", "- PORTED banners")
prf = pr
for name, seg in (("Supersedes", sup), ("recipe", rec), ("Changed", chg), ("PR body", prf)):
    s = sorted(set(rx.findall(seg)))
    print(f"{name}: {len(s)} distinct; missing {sorted(set(branch) - set(s))}; extra {sorted(set(s) - set(branch))}")
m = re.search(r"and the (\S+) round\s+handoffs", sup)
print("Supersedes word:", m.group(1) if m else None)
bad = []
for b in branch:
    f = bdir / b
    if not f.exists():
        bad.append((b, "no copy"))
        continue
    head = f.read_text(encoding="utf-8").splitlines()[:6]
    blob = "\n".join(head)
    if "**SUPERSEDED**" not in blob or "HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md" not in blob:
        bad.append((b, "banner?"))
print("banner problems:", bad)
