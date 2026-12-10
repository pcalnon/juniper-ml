# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_rd_verify_flags.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 32 (fork of session 6290230e): for each given juniper-ml commit, print only GitHub's verification flags
(``verified``, ``reason``), whether its committer is ``web-flow``, its parent count and its committer date, by ``gh
api`` GETs, so that Lane 16P-R32B's MINOR 1 evidence (the 2026-11-08 commits signed with a user key) is re-read at
source without printing a name, an email or a signature. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/orch/fork_rd/rd_verify_flags.py <sha> [<sha> ...]
"""

import json
import subprocess  # nosec B404 - runs gh api GETs with fixed argv
import sys


def main():
    for sha in sys.argv[1:]:
        r = subprocess.run(["gh", "api", f"repos/pcalnon/juniper-ml/commits/{sha}"], capture_output=True, text=True, check=False)  # nosec B603 B607 - fixed argv
        if r.returncode:
            print(f"{sha}: gh exit {r.returncode}")
            continue
        j = json.loads(r.stdout)
        v = j["commit"].get("verification") or {}
        committer = (j.get("committer") or {}).get("login")
        print(f"{sha}: verified={v.get('verified')} reason={v.get('reason')} committer_is_web_flow={committer == 'web-flow'} parents={len(j.get('parents') or [])} committed={j['commit']['committer']['date']}")


if __name__ == "__main__":
    main()
