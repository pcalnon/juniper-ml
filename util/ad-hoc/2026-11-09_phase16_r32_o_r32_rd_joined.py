# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_rd_joined.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Round 32 (fork of session 6290230e): print a window of a file joined as the round's builder joins a GROW window (each
line's text after its prefix, stripped, one space between; the prefix a number of spaces or ``q`` for ``> ``), with
the window's lines and each line's length first, so that every ``<<<`` phrase of round 32's sources is copied from the
joined text it must match exactly once. Writes nothing. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/orch/fork_rd/rd_joined.py <path> <first> <last> [<phrase> ...]
Each phrase given is counted in the joined text.
"""

import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def main():
    path, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    lines = _p16_read(path, encoding="utf-8").split("\n")
    win = lines[a - 1:b]
    for k, ln in enumerate(win, a):
        print(f"{k:>6} {len(ln):>4} {ln[:60]}")
    joined = " ".join((ln[2:] if ln.startswith("> ") else ln).strip() for ln in win)
    print("JOINED:", joined)
    for ph in sys.argv[4:]:
        print(f"COUNT {joined.count(ph)}: {ph[:80]}")


if __name__ == "__main__":
    main()
