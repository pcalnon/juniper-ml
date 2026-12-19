# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_rd_long_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 33 (fork of session 4d06bd18): print every line longer than a limit (default 512) in the given files, as
``path:line: length``, and a total, so that the round's report archive, briefs and archived probes are checked for
the lines the record must name as over 512 as archived. Reads files; writes nothing. Usage:
    python3 -B tmp/phase16-round33/orch/fork_rd/rd_long_lines.py [--limit N] <file> [<file> ...]
"""

import sys
from pathlib import Path


def main():
    args = sys.argv[1:]
    limit = 512
    if args[:1] == ["--limit"]:
        limit, args = int(args[1]), args[2:]
    total = 0
    for p in args:
        for n, ln in enumerate(Path(p).read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if len(ln) > limit:
                total += 1
                print(f"{p}:{n}: {len(ln)}")
    print(f"TOTAL {total} lines over {limit} in {len(args)} files")


if __name__ == "__main__":
    main()
