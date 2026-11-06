# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27A (replay and re-derivation of round 26's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o, its two hand-archived gate scripts and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: text -> _text.
"""Lane 16P-R27A: list every line-number citation in the lines a unified -U0 diff adds, with its file, new line and
some context, and whether 'at `<sha>`' or 'at <sha>' dates it in the same added paragraph (joined added lines of one
hunk). Usage: python3 cites.py <diff -U0 file> [width of context]
"""
import re
import sys
from pathlib import Path

CITE = re.compile(r"(?:`[^`\s]*:(\d+(?:-\d+)?)`|`:(\d+(?:-\d+)?)`|\bline (\d+)\b|\blines (\d+)(?: to |-)(\d+)\b|\b(\d{2,5})-(\d{2,5})\b(?=`?\)))")
DATED = re.compile(r"at `?([0-9a-f]{8})`?'?s?|`([0-9a-f]{8})`'s")


def hunks(path):
    cur_file, new_no, hunk = None, 0, None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("+++ "):
            cur_file = line[6:] if line.startswith("+++ b/") else line[4:]
            continue
        m = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", line)
        if m:
            if hunk:
                yield hunk
            new_no = int(m.group(1))
            hunk = {"file": cur_file, "start": new_no, "lines": []}
            continue
        if line.startswith("+") and not line.startswith("+++") and hunk is not None:
            hunk["lines"].append((new_no, line[1:]))
            new_no += 1
    if hunk:
        yield hunk


def main():
    width = int(sys.argv[2]) if len(sys.argv) > 2 else 70
    for h in hunks(sys.argv[1]):
        _text = " ".join(t for _n, t in h["lines"])
        for n, t in h["lines"]:
            for m in CITE.finditer(t):
                lo, hi = max(0, m.start() - width), min(len(t), m.end() + 20)
                print(f"{Path(h['file']).name[:40]}:{n}: [{m.group(0)}] …{t[lo:hi]}…")


if __name__ == "__main__":
    main()
