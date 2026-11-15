#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_scripts/fs_cite_contexts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B, fork f_scripts: list the places where the artifact's living text cites a line of
the stack script, the reaper or the leg launcher.

For each file (read from the parent lane's extraction of 1e5ac104) and each line range given,
print every line that names one of the three scripts, or 'the launcher', 'the reaper', 'the stack',
together with every backticked `:N` / `:N-M` cite on it, so the cites can be attributed by eye.

usage: fs_cite_contexts.py <file> <first line> <last line> [<first> <last> ...]
"""
import re
import sys

NAMES = re.compile(
    r"isolated_stack\.bash|reap_pytest_orphans\.bash|canopy_verify_instance\.bash|"
    r"\bthe launcher|\bthe reaper|\bthe stack\b|\bits `--down`|\bits `--up`|`--down`|`--up`|\bthe `up`|\bthe `down`"
)
CITE = re.compile(r"`:(\d+)(?:-(\d+))?`|\.bash:(\d+)(?:-(\d+))?")


def main() -> int:
    path = sys.argv[1]
    spans = [(int(sys.argv[i]), int(sys.argv[i + 1])) for i in range(2, len(sys.argv), 2)]
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    for lo, hi in spans:
        print(f"## {path} :{lo}-{hi}")
        for n in range(lo, min(hi, len(lines)) + 1):
            text = lines[n - 1]
            cites = [m.group(0) for m in CITE.finditer(text)]
            if not cites:
                continue
            flag = "N" if NAMES.search(text) else " "
            print(f"{n:6d} {flag} {' '.join(cites)}")
            print(f"         | {text.strip()[:400]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
