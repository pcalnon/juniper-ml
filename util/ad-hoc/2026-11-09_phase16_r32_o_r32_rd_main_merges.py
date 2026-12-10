# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_rd_main_merges.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 32 (fork of session 6290230e): list juniper-ml ``main``'s first-parent commits between two revisions by ``gh
api`` (compare), with each one's PR number taken from its subject's ``(#N)``, that PR's ``mergedAt`` and file count by
``gh pr view``, and the commit's own committer time, so that the record's "since the freeze" merges carry ``mergedAt``
(the class of round 31, Lane 16P-R31A's NIT 2). Prints no author, email or body. Usage, from the juniper-ml worktree
root:
    python3 -B tmp/phase16-round32/orch/fork_rd/rd_main_merges.py <base> <head>
"""

import json
import re
import subprocess  # nosec B404 - runs gh with fixed argv
import sys


def gh(*argv):
    return subprocess.run(["gh", *argv], capture_output=True, text=True, check=True).stdout  # nosec B603 B607 - fixed argv


def main():
    base, head = sys.argv[1], sys.argv[2]
    cmp = json.loads(gh("api", f"repos/pcalnon/juniper-ml/compare/{base}...{head}"))
    print(f"{base}...{head}: {cmp['total_commits']} commits, {len(cmp.get('files') or [])} files listed")
    for c in cmp["commits"]:
        subj = c["commit"]["message"].splitlines()[0]
        m = re.search(r"\(#(\d+)\)\s*$", subj)
        pr = m.group(1) if m else None
        info = ""
        if pr:
            j = json.loads(gh("pr", "view", pr, "--repo", "pcalnon/juniper-ml", "--json", "mergedAt,changedFiles,title"))
            info = f"#{pr} mergedAt {j['mergedAt']} files {j['changedFiles']} | {j['title'][:90]}"
        print(f"{c['sha'][:8]} committed {c['commit']['committer']['date']} parents {len(c['parents'])} {info}")


if __name__ == "__main__":
    main()
