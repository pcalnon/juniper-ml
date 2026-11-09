# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_rd_blob_ids.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 33 (fork of session 4d06bd18): print the blob ids of given paths at given commits (``git ls-tree``), so that
h1025's Git state (Lane 16P-R33B's MINOR 4, Lane 16P-R33A's NIT 17) is checked at every commit the juniper-ml primary
stood on: ``util/isolated_stack.bash`` and ``util/recurrence_env_preflight.bash`` by default. Reads git; writes nothing.
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round33/orch/fork_rd/rd_blob_ids.py <commit> [<commit> ...] [-- path ...]
"""

import subprocess  # nosec B404 - read-only git with fixed argv
import sys


def main():
    args = sys.argv[1:]
    paths = ["util/isolated_stack.bash", "util/recurrence_env_preflight.bash"]
    if "--" in args:
        i = args.index("--")
        args, paths = args[:i], args[i + 1:]
    for commit in args:
        out = subprocess.run(["git", "ls-tree", commit, "--", *paths], capture_output=True, text=True, check=False).stdout  # nosec B603 B607
        got = {ln.split("\t")[1]: ln.split()[2][:8] for ln in out.splitlines() if "\t" in ln}
        print(commit, " ".join(f"{p}={got.get(p, '-')}" for p in paths))


if __name__ == "__main__":
    main()
