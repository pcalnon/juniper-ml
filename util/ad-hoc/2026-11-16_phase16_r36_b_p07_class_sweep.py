#!/usr/bin/env python3
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p07_class_sweep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R36B probe 07: sweep a document for claim classes and print each hit's line and a context window.

Usage: p07_class_sweep.py <file> <label> [--from N] [--to M]
Classes: model / agents at a time; the pre-launch pass's standing; repository counts; round-handoff counts; merge
approval; "this round's session"/"this session"; Fable; weekly limit.  '@' is masked in the output.
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


CLASSES = {
    "model": r"\b(Opus|opus|Fable|Sonnet|model)\b",
    "atatime": r"(\b(two|2|three|3|one|1) at a time\b|at most (two|2|three) (forks|agents|lanes)|agents at once|forks? running at once)",
    "prelaunch": r"(pre-launch pass(es)?\b[^.;]{0,60}(optional|if any|when|whenever|may)|optional[^.;]{0,40}pre-launch|Every round)",
    "repos": r"\b(eleven|twelve|ten|nine|\d+) repositor(y|ies)\b",
    "handoffs": r"\b(\d+|thirty-\w+|forty-\w+) (round )?handoffs?\b",
    "merge": r"merge approval|approval granted|approves? the merge",
    "session": r"this (round's )?session",
    "weekly": r"weekly limit|limit (is|was|being) spent|until 2026-11-19",
}


def main():
    path, label = sys.argv[1], sys.argv[2]
    lo = int(sys.argv[sys.argv.index("--from") + 1]) if "--from" in sys.argv else 1
    hi = int(sys.argv[sys.argv.index("--to") + 1]) if "--to" in sys.argv else 10 ** 9
    lines = _p16_read(path, encoding="utf-8").split("\n")
    for i, line in enumerate(lines, 1):
        if i < lo or i > hi:
            continue
        for cls, rx in CLASSES.items():
            for m in re.finditer(rx, line):
                ctx = line[max(0, m.start() - 70):m.end() + 70].replace("@", "<at>")
                print(f"{label}:{i}\t{cls}\t{ctx.strip()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
