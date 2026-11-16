# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_dead_paths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36 (orchestrator, session 5c37c94e): list every ``tmp/phase16-round<N>/…`` path named in round 36's tools
(``tmp/phase16-round36/o/*.py`` and ``*.bash``) that does not exist, with its file, line and the round-35 path it would
name if its round words were moved back one round (and whether that exists), so that the copy tool's moved docstring
paths can be checked one by one (Lane 16P-R36A's MINOR 5; Lane 16P-R36B's NIT 9, twelve such ``pre_hand/`` and
``pre_move/`` paths). A path holding a glob or brace pattern, or a ``<…>`` placeholder, is listed as PATTERN and not
tested. Read-only. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_dead_paths.py [<subdir glob filter>]
"""

import re
import sys
from pathlib import Path

PATH_RE = re.compile(r"tmp/phase16-round\d+/[A-Za-z0-9_./{},*<>@-]+")
ONLY = sys.argv[1] if len(sys.argv) > 1 else ""


def back_one(p):
    return p.replace("phase16-round36", "phase16-round35").replace("/r36_", "/r35_")


def main():
    dead = 0
    tools = sorted(list(Path("tmp/phase16-round36/o").glob("*.py")) + list(Path("tmp/phase16-round36/o").glob("*.bash")))
    for tool in tools:
        for n, line in enumerate(tool.read_text(encoding="utf-8").splitlines(), 1):
            for m in PATH_RE.finditer(line):
                p = m.group(0).rstrip(".,;:)")
                if ONLY and ONLY not in p:
                    continue
                if any(c in p for c in "{}*<>@"):
                    continue
                if Path(p).exists():
                    continue
                dead += 1
                back = back_one(p)
                print(f"DEAD  {tool.name}:{n}  {p}  (back one round: {back}, {'exists' if Path(back).exists() else 'absent'})")
    print(f"TOTAL dead={dead} in {len(tools)} tools")


if __name__ == "__main__":
    main()
