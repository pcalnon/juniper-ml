# Archived 2026-11-01: Phase 16 review, round 22, The orchestrator of round 22 (its round-22 common brief, its report and lane archives with their excludes, its re-derivation of round 22's findings and of #2360's conflicts and the branch's overlap with main, its width gate and compile check, and its building of the round-22 pass with the builder's window-start check, block openers and stop label fixed) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r22_replace_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Replace lines A..B (1-based, inclusive) of a file with a replacement file's lines, after checking that line A
starts with an expected prefix, for a banner written outside the pass. Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round22/o/r22_replace_lines.py <file> <A> <B> <replacement file> <expected prefix of line A>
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
