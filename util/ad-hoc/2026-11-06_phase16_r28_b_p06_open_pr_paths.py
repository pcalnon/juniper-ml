#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28B (adversarial on round 27's changes: O13 and C6 with the owner's answer of 2026-11-06, round 26's record as corrected, item 29's .sha time, the G5 account at 97, the banners, the records, the pre-freeze HEAD move and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p06_open_pr_paths.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 3 open() closed.
"""Lane 16P-R28B probe p06: count the open PRs' paths (by PR and distinct), those among the branch's paths, and
the PRs sharing a path with #2360 (excluding #2360 itself), from `gh pr list --json number,files` output.

Note: `gh pr list --json files` returns at most 100 files per PR; a PR at 100 is flagged.

Usage: python3 -I p06_open_pr_paths.py <open_pr_files.json.txt> <pr2360_files.json.txt> <branch_names.txt>
"""
import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()

def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def main():
    prs = json.loads(_p16_read(sys.argv[1], encoding="utf-8"))
    p2360 = set(json.loads(_p16_read(sys.argv[2], encoding="utf-8")))
    branch = set(ln.rstrip("\n").split("\t", 1)[1] for ln in _p16_lines(sys.argv[3], encoding="utf-8") if ln.strip())
    by_pr = 0
    distinct = set()
    sharing = {}
    capped = []
    in_branch = []
    for pr in prs:
        paths = [f["path"] for f in pr.get("files", [])]
        if len(paths) >= 100:
            capped.append(pr["number"])
        if pr["number"] == 2360:
            continue
        by_pr += len(paths)
        distinct |= set(paths)
        s = p2360 & set(paths)
        if s:
            sharing[pr["number"]] = sorted(s)
        b = branch & set(paths)
        if b:
            in_branch.append((pr["number"], sorted(b)[:3]))
    n = len([p for p in prs if p["number"] != 2360])
    print(f"open PRs {len(prs)} (excluding #2360: {n}); paths by PR {by_pr}; distinct {len(distinct)}")
    print(f"PRs sharing a path with #2360: {len(sharing)}; the shared paths: {sorted(set(x for v in sharing.values() for x in v))}")
    print(f"PRs touching a branch path: {in_branch}")
    print(f"PRs at the 100-file cap: {capped}")


if __name__ == "__main__":
    main()
