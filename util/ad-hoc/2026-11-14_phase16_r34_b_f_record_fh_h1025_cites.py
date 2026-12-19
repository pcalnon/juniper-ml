#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_record/fh_h1025_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Item 6(h): sample sweep for cites of h1025's lines in the artifact's files at 1e5ac104.

For each file, join it to one string, find every mention of h1025 (its file name, "h1025", "this file",
"this handoff", "that handoff") and print the following 260 characters when they hold a backticked `:N` cite,
with the mention's line number and whether an "at `<sha>`" pin follows within the stretch. Reads the parent
lane's extractions only.
"""
import re
import sys
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


BASE = str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round34/lane16PR34B/art_1e5a/"
FILES = {"h1025": "h1025.md", "parent": "parent.md", "ledger": "ledger.md", "prbody": "prbody.md"}
NAMES = re.compile(r"h1025|HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next\.md|this file|this handoff|This file")
CITE = re.compile(r"`:(\d+)(?:-(\d+))?`")
PIN = re.compile(r"\bat\s+`[0-9a-f]{7,8}`")
LIVING_LEDGER = [(13370, 14330), (17847, 99999)]


def main():
    span = int(sys.argv[1]) if len(sys.argv) > 1 else 260
    for label, fn in FILES.items():
        text = _p16_read(BASE + fn, encoding="utf-8")
        starts = [0]
        for m in re.finditer("\n", text):
            starts.append(m.end())

        def line_of(pos):
            lo, hi = 0, len(starts) - 1
            while lo < hi:
                mid = (lo + hi + 1) // 2
                if starts[mid] <= pos:
                    lo = mid
                else:
                    hi = mid - 1
            return lo + 1

        n = 0
        for m in NAMES.finditer(text):
            ln = line_of(m.start())
            if label == "ledger" and not any(a <= ln <= b for a, b in LIVING_LEDGER):
                continue
            stretch = text[m.end():m.end() + span].replace("\n", " ")
            stretch = re.sub(r"\s+", " ", stretch)
            c = CITE.search(stretch)
            if not c:
                continue
            n += 1
            pinned = bool(PIN.search(stretch))
            print(f"{label}:{ln} [{m.group(0)[:20]}] pinned={pinned} :: {stretch[:span]}")
        print(f"## {label}: {n} stretch(es) with a cite after a mention")


if __name__ == "__main__":
    main()
