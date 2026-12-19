# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21B (adversarial on round 20's changes: the trio's stop as recorded, O13 and the owner's menu, the service legs without a backend and the drivers' canopy and log, the f039 bar, option 3, #2360 since juniper-ml#2391, the primaries' pulls, the records, the banners and the G5 account) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03_pr_overlap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R21B probe p03: does any open PR's file list share a path with the branch, or with #2360's conflict files?

Usage: python3 -I p03_pr_overlap.py <branch path list> <pr json> [<pr json> ...]
Each pr json is the output of `gh pr view N --json files,... --jq '{...,files:[.files[].path]}'`.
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


CONFLICT_FILES = {".github/workflows/ci.yml", "AGENTS.md", "docs/REFERENCE.md", "CHANGELOG.md"}


def main():
    branch = {ln.strip() for ln in _p16_lines(sys.argv[1], encoding="utf-8") if ln.strip()}
    print(f"branch paths: {len(branch)}")
    for p in sys.argv[2:]:
        data = json.loads(_p16_read(p, encoding="utf-8"))
        files = set(data["files"])
        print(f"{p}: {len(files)} files, shared with branch: {sorted(files & branch)}, with #2360's files of interest: {sorted(files & CONFLICT_FILES)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
