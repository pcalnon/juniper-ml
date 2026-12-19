#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27B (adversarial on round 26's changes: C6 and O13, the archive record's Round 25 corrections, the gate scripts' hand archive, #2360's fetch before merge-tree, a stopped leg's .sha time, the bar's f008 step, the banners, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'q14_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27B probe: find line-number citations into the eight files round 26 changed, in
the given files (extracted from git objects), with paragraphs joined. A citation is a reference to
one of those files (by name or role) followed within 120 characters by a backticked `:N` or
`:N-M`, before any other file reference. Prints file, line, the target, the numbers, whether the
window names a commit (dated) and the context.

Usage: q14_cites.py <extract-dir> <file> [...]
"""
import re
import sys
from pathlib import Path

TARGETS = {
    "ledger": r"(?:the ledger|ledger(?:'s)?|JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE\.md|item 29)",
    "parent": r"(?:the parent(?:'s)?|parent|canopy-consolidated\.md|C6|O13)",
    "h1025": r"(?:h1025(?:'s)?|items-35-37-next\.md)",
    "r24f": r"(?:r24f(?:'s)?|round-24 frozen handoff(?:'s)?|round24-frozen-round25-next\.md)",
    "r24rp": r"(?:r24rp(?:'s)?|round-24 reports-in handoff(?:'s)?|round24-reports-in-pass-next\.md)",
    "r25rp": r"(?:r25rp(?:'s)?|round-25 reports-in handoff(?:'s)?|round25-reports-in-pass-next\.md)",
    "pr_body": r"(?:PR body draft(?:'s)?|phase16_pr_body_draft\.md)",
    "archive": r"(?:archive record(?:'s)?|probe_archive_runs\.md|Round 2[0-9] section)",
}
CITE = re.compile(r"`:(\d+)(?:-(\d+))?`")
DATED = re.compile(r"\bat `?[0-9a-f]{8}`?|`[0-9a-f]{8}`'s|as at `[0-9a-f]{8}`|\bdated\b")


def joined(text):
    lines = text.split("\n")
    out = []
    offsets = []
    for i, line in enumerate(lines, 1):
        out.append(line.strip())
        offsets.append(i)
    return out, offsets


def main():
    root = Path(sys.argv[1])
    for name in sys.argv[2:]:
        text = (root / name).read_text(encoding="utf-8")
        lines = text.split("\n")
        flat = ""
        starts = []
        for i, line in enumerate(lines, 1):
            starts.append((len(flat), i))
            flat += line.strip() + " "

        def lineof(pos):
            lo = 1
            for off, ln in starts:
                if off > pos:
                    break
                lo = ln
            return lo

        for key, pat in TARGETS.items():
            for m in re.finditer(pat, flat):
                window = flat[m.end(): m.end() + 120]
                c = CITE.search(window)
                if not c:
                    continue
                pre = window[: c.start()]
                # stop if another file is named before the citation
                if re.search(r"\.(py|bash|md|yml|yaml|toml)\b", pre) and key not in ("ledger", "archive", "pr_body"):
                    continue
                ctx = flat[max(0, m.start() - 60): m.end() + 200]
                dated = bool(DATED.search(flat[m.start(): m.end() + 260]))
                print(f"{name}:{lineof(m.start())} -> {key} {c.group(0)} dated={dated} | {ctx}")


if __name__ == "__main__":
    main()
