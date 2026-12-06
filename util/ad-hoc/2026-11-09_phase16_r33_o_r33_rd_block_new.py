# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_rd_block_new.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 33 (fork of session 4d06bd18): print the new lines of the built spec's blocks whose header matches a pattern,
so that a grown window's rewrapped text is read whole before the orchestrator builds. Reads one spec; writes nothing.
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round33/orch/fork_rd/rd_block_new.py <spec> <header regex>
"""

import re
import sys
from pathlib import Path


def main():
    spec, rx = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n"), re.compile(sys.argv[2])
    show = mode = None
    for ln in spec:
        if ln.startswith("@@ "):
            show = bool(rx.search(ln))
            mode = None
            if show:
                print(ln[:160])
            continue
        if ln in ("<<<", ">>>"):
            mode = ln
            continue
        if show and mode == ">>>":
            print(ln)


if __name__ == "__main__":
    main()
