# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_replace_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Replace lines A..B (1-based, inclusive) of a file with a replacement file's lines, after checking that line A
starts with an expected prefix, for a banner written outside the pass. Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round32/o/r32_replace_lines.py <file> <A> <B> <replacement file> <expected prefix of line A>
"""

import sys
from pathlib import Path


def main():
    path, a, b, repl, want = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), Path(sys.argv[4]), sys.argv[5]
    lines = path.read_text(encoding="utf-8").split("\n")
    if not lines[a - 1].startswith(want):
        sys.exit(f"line {a} does not start with {want!r}: {lines[a - 1][:60]!r}")
    text = repl.read_text(encoding="utf-8")
    # Round 30: drop only the file's own last newline, so that a replacement ending in a blank line keeps it, where
    # round 29's ``.rstrip("\n")`` dropped r29rp's banner's (Lane 16P-R30A's NIT 2).
    new = (text[:-1] if text.endswith("\n") else text).split("\n")
    path.write_text("\n".join(lines[: a - 1] + new + lines[b:]), encoding="utf-8")
    print(f"{path}: lines {a}-{b} ({b - a + 1}) replaced by {len(new)}")


if __name__ == "__main__":
    main()
