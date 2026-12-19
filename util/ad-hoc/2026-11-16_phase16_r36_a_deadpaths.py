# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'deadpaths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36A probe: list path-like strings naming round 36's tmp tree, in round 36's tools, that do not exist.

Usage, from the juniper-ml worktree root: python3 -B deadpaths.py <tools dir> <round dir prefix, e.g. tmp/phase16-round36>
For each file in <tools dir>, each ``tmp/phase16-round36/...`` path (and each ``orch/...`` or ``o/...`` short path in a
docstring or comment that names a round-36 file, as ``orch/pre_move/...``) is resolved against the round directory and
printed if absent. Braces, globs and placeholders are skipped. Writes nothing.
"""

import re
import sys
from pathlib import Path

PAT = re.compile(r"(tmp/phase16-round36/[A-Za-z0-9_./{}*,<>-]+|(?<![\w/])(?:orch|o)/[A-Za-z0-9_./-]+\.(?:py|txt|md|json|bash))")


def main():
    tools, rdir = Path(sys.argv[1]), Path(sys.argv[2])
    seen = 0
    for f in sorted(tools.glob("*")):
        if not f.is_file() or f.suffix not in (".py", ".bash"):
            continue
        for n, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for m in PAT.finditer(line):
                p = m.group(1).rstrip(".,;:)`'\"")
                if any(c in p for c in "{}*<>"):
                    continue
                full = Path(p) if p.startswith("tmp/") else rdir / p
                seen += 1
                if not full.exists():
                    print(f"{f.name}:{n}: {p}")
    print(f"{seen} path strings checked")


if __name__ == "__main__":
    main()
