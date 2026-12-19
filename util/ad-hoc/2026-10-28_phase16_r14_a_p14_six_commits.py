#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p14_six_commits.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14A p14: which of main's six commits since #2360's merge base ff6cc37d (up to c77b7be5) touch #2360's 43
files? Inputs: ``git log --name-only --format='COMMIT %h' ff6cc37d..c77b7be5`` and
``git diff --name-only ff6cc37d 96c54b9f``, both saved."""

from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    pr = {ln.strip() for ln in (HERE / "pr2360_files_mine.txt").read_text(encoding="utf-8").splitlines() if ln.strip()}
    cur, files = None, {}
    for ln in (HERE / "main_six_files.txt").read_text(encoding="utf-8").splitlines():
        if ln.startswith("COMMIT "):
            cur = ln.split()[1]
            files[cur] = set()
        elif ln.strip() and cur:
            files[cur].add(ln.strip())
    for c, fs in files.items():
        print(c, len(fs), "files; shared with #2360:", sorted(fs & pr))


if __name__ == "__main__":
    main()
