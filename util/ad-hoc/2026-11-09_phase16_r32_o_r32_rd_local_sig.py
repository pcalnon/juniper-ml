# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_rd_local_sig.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 32 (fork of session 6290230e): for each given commit in the shared object store, print whether its object
carries a ``gpgsig`` header, its parent count and its committer time, by ``git cat-file -p``, printing no name, email
or signature, so that the juniper-ml primary's local commit ``a6a5c5f2`` (2026-11-08 14:25:43Z, rebased away, absent
from GitHub) can be read as signed or not. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/orch/fork_rd/rd_local_sig.py <sha> [<sha> ...]
"""

import datetime
import subprocess  # nosec B404 - runs git cat-file with fixed argv
import sys


def main():
    for sha in sys.argv[1:]:
        r = subprocess.run(["git", "cat-file", "-p", sha], capture_output=True, text=True, check=False)  # nosec B603 B607 - fixed argv
        if r.returncode:
            print(f"{sha}: not in the object store")
            continue
        head = r.stdout.split("\n\n", 1)[0].splitlines()
        sig = any(ln.startswith("gpgsig") for ln in head)
        parents = sum(1 for ln in head if ln.startswith("parent "))
        ctime = next((ln.split()[-2] for ln in head if ln.startswith("committer ")), "")
        when = datetime.datetime.fromtimestamp(int(ctime), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if ctime else "-"
        print(f"{sha}: gpgsig={sig} parents={parents} committed={when}")


if __name__ == "__main__":
    main()
