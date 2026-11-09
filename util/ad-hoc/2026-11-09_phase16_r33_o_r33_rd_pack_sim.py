# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_rd_pack_sim.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 33 (fork of session 4d06bd18): size the landing at a commit, as Lane 16P-R33B's MINOR 3 does with its
``pack_sim36.py``: the paths ``git diff --name-status f694a450 <commit>`` gives, their modes at both ends, the groups
``util/ad-hoc/2026-09-24_push_phase9_signed_groups.py``'s ``pack()`` makes of them at its default 250,000 bytes (sizes
read from the commit's blobs, the ledger alone and last), and the REST calls a full landing makes: per group
``util/push_signed_commit.py``'s ``default_branch`` and ``branch_head`` reads, its ``read_back``'s ref and commit reads
and one contents read per path, and the group script's ``branch_head`` and ``parents_of`` after each group; once its
first ``branch_head``; and at the end one contents read per path (its ``:142-151``). The GraphQL
``createCommitOnBranch`` calls are counted apart (they spend the GraphQL budget, not the REST one). Also the ledger's
size at the commit and its base64 length. Reads git only; writes nothing. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round33/orch/fork_rd/rd_pack_sim.py <commit>
"""

import subprocess  # nosec B404 - read-only git with fixed argv
import sys

BASE = "f694a450"
LEDGER = "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md"


def git(*argv):
    return subprocess.run(["git", *argv], capture_output=True, text=True, check=True).stdout  # nosec B603 B607 - fixed argv


def tree(commit):
    out = {}
    for line in git("ls-tree", "-r", "-l", commit).splitlines():
        meta, path = line.split("\t", 1)
        mode, _typ, _sha, size = meta.split()
        out[path] = (mode, int(size) if size != "-" else 0)
    return out


def main():
    commit = sys.argv[1]
    status = [ln.split("\t") for ln in git("diff", "--name-status", BASE, commit).splitlines() if ln]
    kinds = {}
    for s in status:
        kinds[s[0]] = kinds.get(s[0], 0) + 1
    files = [s[-1] for s in status]
    at = tree(commit)
    base = tree(BASE)
    modes_at = {}
    for f in files:
        modes_at[at[f][0]] = modes_at.get(at[f][0], 0) + 1
    modes_base = {}
    for f in files:
        if f in base:
            modes_base[base[f][0]] = modes_base.get(base[f][0], 0) + 1
    rest = sorted(f for f in files if f != LEDGER)
    groups, cur, size = [], [], 0
    for f in rest:
        n = at[f][1]
        if cur and size + n > 250_000:
            groups.append(cur)
            cur, size = [], 0
        cur.append(f)
        size += n
    if cur:
        groups.append(cur)
    if LEDGER in files:
        groups.append([LEDGER])
    paths = len(files)
    per_group = 6  # default_branch, branch_head, read_back's ref and commit; the group script's branch_head and parents_of
    rest_calls = 1 + sum(len(g) + per_group for g in groups) + paths
    ledger = at.get(LEDGER, ("-", 0))[1]
    print(f"commit {commit}: {paths} paths {kinds}; modes at {commit} {modes_at}; modes at {BASE} of those present there {modes_base}")
    print(f"groups {len(groups)} (the ledger alone and last: {groups[-1] == [LEDGER]})")
    print(f"REST calls for a full landing: {rest_calls} = 1 + {paths} read-backs + {per_group} x {len(groups)} + {paths} at the end; GraphQL createCommitOnBranch calls: {len(groups)}")
    print(f"ledger at {commit}: {ledger:,} bytes, base64 {4 * ((ledger + 2) // 3):,}")


if __name__ == "__main__":
    main()
