#!/usr/bin/env python3
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p04_line_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R36B probe 04: find backticked line cites (`:N` or `:N-M`) in the artifact's documents whose preceding
context names h1025, the ledger or the probe-archive record, and whose numbers fall in the ranges round 36's
pre-launch pass moved (h1025 from f89a60a2's :431, the ledger from :18576, the probe-archive record from :2065).

Usage: p04_line_cites.py <file> <label> [<file> <label> ...]
Prints: label, line, the cite, a 150-character context before it (with '@' masked), and which document the context
names last.  Nothing else.
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


NAMES = {
    "h1025": re.compile(r"h1025|HANDOFF_2026-10-25_canopy-phase16|this file|this handoff", re.I),
    "ledger": re.compile(r"the ledger|E2E-VALIDATION-EVIDENCE|Consensus record|Phase 16's record|the record", re.I),
    "archive": re.compile(r"probe-archive record|probe_archive_runs", re.I),
}
CITE = re.compile(r"`:(\d+)(?:-(\d+))?`")


def which(ctx):
    best, pos = None, -1
    for name, rx in NAMES.items():
        for m in rx.finditer(ctx):
            if m.start() > pos:
                best, pos = name, m.start()
    return best


def main():
    args = sys.argv[1:]
    for path, label in zip(args[::2], args[1::2]):
        text = _p16_read(path, encoding="utf-8")
        lines = text.split("\n")
        starts = [0]
        for ln in lines:
            starts.append(starts[-1] + len(ln) + 1)
        for m in CITE.finditer(text):
            a = int(m.group(1))
            lo = max(0, m.start() - 150)
            ctx = text[lo:m.start()].replace("\n", " ")
            doc = which(ctx)
            hit = (doc == "h1025" and a >= 400) or (doc == "ledger" and a >= 18000) or (doc == "archive" and a >= 2000) or a >= 18000
            if not hit:
                continue
            line_no = next(i for i, s in enumerate(starts) if s > m.start())
            ctx = ctx.replace("@", "<at>")
            print(f"{label}:{line_no}\t{m.group(0)}\t[{doc}]\t...{ctx[-150:]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
