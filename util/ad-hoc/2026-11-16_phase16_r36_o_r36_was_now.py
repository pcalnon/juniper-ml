# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_was_now.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36 (orchestrator, session 5c37c94e): re-class, now, every path the copy tool moved and classed WAS or NEITHER
when it copied round 35's tools (``tmp/phase16-round36/orch/r36_copy_tools_check.txt``, lines ``moved
<tool>:<line>: <CLASS> <path>``), since a WAS path names a round-35 file through a round-36 path the round had not
made (Lane 16P-R36B's NIT 9). For each, prints ``STILL-DEAD`` (the moved path still does not exist), ``NOW-SINCE``
(it exists now: either this round has made the file the sentence means, or a different file now stands at that path,
which only reading the sentence can tell) or ``GONE`` (the tool's line no longer holds the path: a later rewrite or
move replaced it), with the path's round-35 form and whether that exists. A path not starting ``tmp/`` is taken
relative to ``tmp/phase16-round36/``. Read-only. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_was_now.py [--skip <tool>,<tool>,...]
"""

import re
import sys
from pathlib import Path

CHECK = Path("tmp/phase16-round36/orch/r36_copy_tools_check.txt")
O = Path("tmp/phase16-round36/o")
LINE_RE = re.compile(r"^\s+moved (\S+?):(\d+): (WAS|NEITHER) (\S+)")


def resolve(p):
    return Path(p) if p.startswith("tmp/") else Path("tmp/phase16-round36") / p


def back_one(p):
    return p.replace("phase16-round36", "phase16-round35").replace("r36_", "r35_")


def main():
    skip = set()
    if "--skip" in sys.argv:
        skip = set(sys.argv[sys.argv.index("--skip") + 1].split(","))
    counts = {}
    for raw in CHECK.read_text(encoding="utf-8").splitlines():
        m = LINE_RE.match(raw)
        if not m:
            continue
        tool, line_no, cls, path = m.group(1), int(m.group(2)), m.group(3), m.group(4).rstrip(".,;:)`'\"")
        if tool in skip:
            continue
        lines = (O / tool).read_text(encoding="utf-8").splitlines() if (O / tool).exists() else []
        held = 0 < line_no <= len(lines) and path in lines[line_no - 1]
        if not held:
            state = "GONE"
        elif resolve(path).exists():
            state = "NOW-SINCE"
        else:
            state = "STILL-DEAD"
        back = back_one(path)
        counts[state] = counts.get(state, 0) + 1
        print(f"{state:10} {cls:7} {tool}:{line_no}  {path}  (round 35's: {back}, {'exists' if resolve(back).exists() else 'absent'})")
    print("TOTAL " + " ".join(f"{k}={v}" for k, v in sorted(counts.items())))


if __name__ == "__main__":
    main()
