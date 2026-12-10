# Archived 2026-11-01: Phase 16 review, round 21, The orchestrator of round 21 (its assembly of the round-21 common brief, its runs of the report and lane archives with their excludes, its re-derivation of round 21's findings at source, of #2360's conflicts with main, the branch's overlap with main and the stopping session's notice, its diff controls, its width gate, and its building of the round-21 pass from a span-safe spec with the builder's q wrap, # test and window ends fixed) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r21_replace_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Replace lines A..B (1-based, inclusive) of a file with a replacement file's lines, after checking that line A
starts with an expected prefix, for a banner written outside the pass. Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round21/o/r21_replace_lines.py <file> <A> <B> <replacement file> <expected prefix of line A>
"""

import sys
from pathlib import Path


def main():
    path, a, b, repl, want = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), Path(sys.argv[4]), sys.argv[5]
    lines = path.read_text(encoding="utf-8").split("\n")
    if not lines[a - 1].startswith(want):
        sys.exit(f"line {a} does not start with {want!r}: {lines[a - 1][:60]!r}")
    new = repl.read_text(encoding="utf-8").rstrip("\n").split("\n")
    path.write_text("\n".join(lines[: a - 1] + new + lines[b:]), encoding="utf-8")
    print(f"{path}: lines {a}-{b} ({b - a + 1}) replaced by {len(new)}")


if __name__ == "__main__":
    main()
