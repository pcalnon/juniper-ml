# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_rd_header_lens.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 33 (fork of session 4d06bd18): for each drafted source, print every block header's comment length and the
length of the pass line the generator makes of it (``    # ==== `` and the comment), flagging any over 512, since a
block comment alone can make a pass line over the hooks' limit (round 32's trial gate). Reads files; writes nothing.
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round33/orch/fork_rd/rd_header_lens.py <source> [<source> ...]
"""

import sys
from pathlib import Path


def main():
    over = 0
    for p in sys.argv[1:]:
        for n, ln in enumerate(Path(p).read_text(encoding="utf-8").splitlines(), 1):
            if ln.startswith("@@ ") and " | " in ln:
                comment = ln.split(" | ", 1)[1]
                line = len("    # ==== ") + len(comment)
                flag = "OVER " if line > 512 else ""
                over += bool(flag)
                if flag or line > 440:
                    print(f"{flag}{Path(p).name}:{n}: comment {len(comment)}, pass line {line}")
    print(f"over 512: {over}")


if __name__ == "__main__":
    main()
