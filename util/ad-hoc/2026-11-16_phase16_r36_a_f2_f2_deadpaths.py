# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f2/f2_deadpaths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F2 of Lane 16P-R36A (round 36): find round-35 paths named in round 35's o/ tools that do not exist.

For every file in tmp/phase16-round35/o/ (r35_*.py and r35_*.bash), collect tokens that look like a path under
round 35's tmp directory: ``tmp/phase16-round35/<...>`` or a bare ``orch/<...>`` (read as round 35's orch/), and
``o/r35_<...>`` (round 35's o/). Brace patterns and glob characters are skipped. Print each token that does not
exist, with the file and line. Read-only; prints paths only.

Usage: python3 -B f2_deadpaths.py <worktree root>
"""

import re
import sys
from pathlib import Path

TOK = re.compile(r"(?<![\w/.-])((?:tmp/phase16-round35/)?(?:orch|o)/[A-Za-z0-9_./-]+)")


def main():
    root = Path(sys.argv[1])
    r35 = root / "tmp/phase16-round35"
    files = sorted(list((r35 / "o").glob("r35_*.py")) + list((r35 / "o").glob("r35_*.bash")))
    dead = 0
    for f in files:
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            for m in TOK.finditer(line):
                tok = m.group(1).rstrip(".,;:)`'\"")
                if any(c in tok for c in "{}*?[]<>$"):
                    continue
                rel = tok[len("tmp/phase16-round35/"):] if tok.startswith("tmp/phase16-round35/") else tok
                if not rel.startswith(("orch/", "o/")):
                    continue
                p = r35 / rel
                if rel.endswith("/"):
                    ok = p.is_dir()
                else:
                    ok = p.exists()
                if not ok:
                    dead += 1
                    print(f"ABSENT {f.name}:{i}: {tok}")
    print(f"{dead} absent path token(s) in {len(files)} files")


if __name__ == "__main__":
    main()
