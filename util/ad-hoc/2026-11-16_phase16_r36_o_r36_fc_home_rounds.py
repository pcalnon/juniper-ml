# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_home_rounds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 36 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 36's lane-o archive had run.
"""Round 36's check fork (session 5c37c94e): for each ``o/`` tool that the given tools-run output calls NEVER (a tool
round 36 copied and did not run), find its home round, the round of its OLDEST archived lane-o copy
(``util/ad-hoc/*_phase16_r<N>_o_r<N>_<base>.py``, ``<base>`` its name without ``r36_``), and list every scratch path it
names under ``tmp/phase16-round<M>/`` (but its own usage path), with M, whether the path exists, and whether M is the
home round: a path of another round than home that exists names a file the tool never read. Read-only. Usage, from the
juniper-ml worktree root:
    python3 -B tmp/phase16-round36/orch/fork_check/fc_home_rounds.py <tools-run output>
"""

import re
import sys
from pathlib import Path

O = Path("tmp/phase16-round36/o")
AD = Path("util/ad-hoc")
PATH_RE = re.compile(r"tmp/phase16-round(\d+)/[A-Za-z0-9_./-]+")


def main():
    never = []
    for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        if line.startswith("NEVER"):
            never.append(line.split()[1])
    off_total = 0
    for name in never:
        base = name[len("r36_"):] if name.startswith("r36_") else name
        copies = sorted(AD.glob(f"*_phase16_r[0-9][0-9]_o_r[0-9][0-9]_{base}"), key=lambda p: int(re.search(r"_phase16_r(\d+)_o_", p.name).group(1)))
        home = int(re.search(r"_phase16_r(\d+)_o_", copies[0].name).group(1)) if copies else None
        tool = O / name
        if not tool.exists():
            continue
        lines = tool.read_text(encoding="utf-8").splitlines()
        off = []
        for n, ln in enumerate(lines, 1):
            for m in PATH_RE.finditer(ln):
                p = m.group(0).rstrip(".,;:)`'\"")
                if p == f"tmp/phase16-round36/o/{name}":
                    continue
                r = int(m.group(1))
                if home is not None and r != home and r >= home:
                    off.append((n, r, p, Path(p.rstrip("/")).exists()))
        if off:
            off_total += len(off)
            print(f"{name}: home round {home} ({copies[0].name if copies else 'no archived copy'})")
            for n, r, p, ex in off:
                print(f"    :{n} round {r} {'EXISTS' if ex else 'dead'}  {p}")
    print(f"TOTAL never-run tools {len(never)}; paths of a later round than home: {off_total}")


if __name__ == "__main__":
    main()
