# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_rd_blobs_map.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34's fork: print the blob ids of the stack script, its sourced helper, the reaper, the leg launcher and the
recurrence preflight at the commits named, and map line numbers of a file at one commit to another by difflib's
equal blocks. Reads git objects only; writes nothing. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/orch/fork_rd/rd_blobs_map.py blobs <commit> [<commit> ...]
    python3 -B tmp/phase16-round34/orch/fork_rd/rd_blobs_map.py map <path> <old commit> <new commit> <a-b> [<a-b> ...]
"""

import difflib
import subprocess  # nosec B404 - fixed git read commands
import sys

PATHS = (
    "util/isolated_stack.bash",
    "util/juniper_repo_tmp.bash",
    "util/reap_pytest_orphans.bash",
    "util/ad-hoc/2026-09-04_canopy_verify_instance.bash",
    "util/recurrence_env_preflight.bash",
    "util/tmp_path_literal_check.py",
    "conf/tmp_path_literal_baseline.json",
    "util/safe_merge.py",
    "util/push_signed_commit.py",
    "util/ad-hoc/2026-09-24_push_phase9_signed_groups.py",
    ".github/workflows/ci.yml",
)


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True, check=False)  # nosec B603 B607 - fixed argv
    return r.stdout


def blobs(commits):
    for c in commits:
        out = git("ls-tree", c, "--", *PATHS)
        ids = {ln.split("\t")[1]: ln.split()[2][:8] for ln in out.splitlines()}
        print(c, " ".join(f"{p.rsplit('/', 1)[-1]}={ids.get(p, '-')}" for p in PATHS))


def mapping(path, old, new, ranges):
    a = git("show", f"{old}:{path}").splitlines()
    b = git("show", f"{new}:{path}").splitlines()
    m = {}
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            m[blk.a + k + 1] = blk.b + k + 1
    for r in ranges:
        lo, _, hi = r.partition("-")
        lo, hi = int(lo), int(hi or lo)
        got = [m.get(n) for n in range(lo, hi + 1)]
        text = a[lo - 1][:70] if lo <= len(a) else ""
        print(f"{path} {old}:{lo}-{hi} -> {new}:{got[0]}-{got[-1]} (all mapped: {None not in got}) | {text!r}")


def main():
    if sys.argv[1] == "blobs":
        blobs(sys.argv[2:])
    else:
        mapping(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:])


if __name__ == "__main__":
    main()
