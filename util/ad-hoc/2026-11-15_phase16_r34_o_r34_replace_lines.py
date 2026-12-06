# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_replace_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Replace lines A..B (1-based, inclusive) of a file with a replacement file's lines, after checking that line A
starts with an expected prefix, for a banner written outside the pass. Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round34/o/r34_replace_lines.py <file> <A> <B> <replacement file> <expected prefix of line A>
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
