# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'gh_prs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Read-only GitHub facts for the PRs and issues round 29's pass cites: for each juniper-ml PR, its state, created and
merged times, merge commit, head, file count and title; for canopy#778 and #788, whether each is a PR, its state and
times. Prints no email address or author line.

Usage: python3 -I gh_prs.py
"""

import json
import subprocess  # nosec B404 - fixed argv, gh read-only GETs
import sys

ML = [2360, 2467, 2468, 2473, 2474, 2482, 2497, 2498, 2506, 2454]
JQ_PR = "{n: .number, state: .state, created: .created_at, merged: .merged_at, merge: (.merge_commit_sha // \"\")[0:8], head: .head.sha[0:8], files: .changed_files, title: .title[0:90], draft: .draft}"


def gh(*args):
    r = subprocess.run(["gh", "api", *args], capture_output=True, text=True, check=False)  # nosec B603 B607
    if r.returncode:
        return f"ERROR {r.stderr.strip()[:200]}"
    return r.stdout.strip()


def main():
    for n in ML:
        print("ml", gh(f"repos/pcalnon/juniper-ml/pulls/{n}", "--jq", JQ_PR))
    for n in (778, 788):
        print("canopy issue-view", gh(f"repos/pcalnon/juniper-canopy/issues/{n}", "--jq", "{n: .number, is_pr: (.pull_request != null), state: .state, closed: .closed_at, title: .title[0:90]}"))
    print("canopy pr 788", gh("repos/pcalnon/juniper-canopy/pulls/788", "--jq", JQ_PR))
    for repo in ("juniper-ml", "juniper-canopy", "juniper-cascor", "juniper-data", "juniper-cascor-client"):
        print("main", repo, gh(f"repos/pcalnon/{repo}/commits/main", "--jq", "{sha: .sha[0:8], date: .commit.committer.date}"))
    sys.stdout.flush()
    print("2360 automerge", gh("graphql", "-f", "query=query { repository(owner: \"pcalnon\", name: \"juniper-ml\") { pullRequest(number: 2360) { state mergeable mergeStateStatus headRefOid autoMergeRequest { enabledAt mergeMethod } } } }", "--jq", ".data.repository.pullRequest | {state, mergeable, mergeStateStatus, head: .headRefOid[0:8], enabledAt: .autoMergeRequest.enabledAt, method: .autoMergeRequest.mergeMethod}"))
    print(json.dumps({"done": True}))


if __name__ == "__main__":
    main()
