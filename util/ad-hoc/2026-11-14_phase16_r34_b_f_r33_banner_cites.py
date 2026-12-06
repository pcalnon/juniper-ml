#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_r33/banner_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B, fork f_r33: list the backticked line cites inside each bannered handoff's banner (its leading `> ` lines),
with 90 characters of context before each, from scratch copies at 1e5ac104 (handoffs_1e5a/*.md)."""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CITE = re.compile(r"`:(\d+)(?:-(\d+))?`")


def main():
    for f in sorted((HERE / "handoffs_1e5a").glob("*.md")):
        lines = f.read_text().split("\n")
        ban = [(i, ln[2:]) for i, ln in enumerate(lines, 1) if ln.startswith("> ")]
        text = " ".join(t for _, t in ban)
        n = 0
        for m in CITE.finditer(text):
            n += 1
            print(f"{f.name}: ...{text[max(0, m.start() - 90):m.start()]}{m.group(0)}{text[m.end():m.end() + 40]}")
        print(f"# {f.name}: banner lines {ban[0][0]}-{ban[-1][0]} ({len(ban)}), {n} cites")
    return 0


if __name__ == "__main__":
    sys.exit(main())
