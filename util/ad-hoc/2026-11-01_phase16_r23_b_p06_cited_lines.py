#!/usr/bin/env python3
# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23B (adversarial on round 22's changes: O13's pulls, the relaunch bar, the trio-stop copies' retention and who cites them, the legs' control stream, the outputs rule's new drivers, the banners, the demo copies, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p06_cited_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23B probe 06: find line-number citations that name a file round 22 changed, with paragraphs joined.

For each paragraph of each given file (between <first> and <last> line, optional), find a referent naming one of
round 22's changed files followed within 60 characters by a backticked `:N` or `:N-M`, and report the referent, the
cited span, whether a dating clause ("at `<sha>`" or "(at `") follows within 80 characters, and 100 characters of
context. Usage:
    python3 p06_cited_lines.py <file>[@<first>-<last>] ...
"""

import re
import sys

REF = re.compile(
    r"(h1025|the ledger|this ledger|ledger|the parent|parent|O13|PR body(?: draft)?|archive record|"
    r"HANDOFF_[0-9A-Za-z_.-]+?\.md|r1[3-9]f|r2[01]rp|round-1[3-9] (?:frozen )?handoff|round-2[0-2] handoff|"
    r"round-1[3-9] one|round-2[0-2] one|probe_archive_runs\.md|phase16_pr_body_draft\.md|"
    r"JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE\.md)"
)
CITE = re.compile(r"`:(\d+)(?:-(\d+))?`|\.md:(\d+)(?:-(\d+))?")
DATED = re.compile(r"\bat `[0-9a-f]{7,8}`|\(at `[0-9a-f]{7,8}`")
ITEM = re.compile(r"^\s*(?:[-*]|\d+\.)\s")


def paragraphs(lines, lo, hi):
    start, buf = None, []
    for i in range(lo, hi + 1):
        s = lines[i - 1].rstrip("\n")
        if not s.strip():
            if buf:
                yield start, i - 1, buf
            start, buf = None, []
            continue
        if buf and ITEM.match(s):
            yield start, i - 1, buf
            start, buf = None, []
        if start is None:
            start = i
        body = s.lstrip()
        if body.startswith("> "):
            body = body[2:]
        buf.append(body)
    if buf:
        yield start, hi, buf


def main():
    for arg in sys.argv[1:]:
        if "@" in arg:
            path, rng = arg.split("@")
            lo, hi = (int(x) for x in rng.split("-"))
        else:
            path, lo, hi = arg, 1, None
        with open(path, encoding="utf-8", errors="replace") as fh:
            lines = fh.readlines()
        hi = min(hi or len(lines), len(lines))
        for a, b, buf in paragraphs(lines, lo, hi):
            text = " ".join(buf)
            for m in REF.finditer(text):
                tail = text[m.end() : m.end() + 60]
                c = CITE.search(tail)
                if not c:
                    continue
                span_end = m.end() + c.end()
                dated = bool(DATED.search(text[m.end() : span_end + 80]))
                ctx = text[max(0, m.start() - 40) : span_end + 60]
                print(f"{path}:{a}-{b} | {m.group(1)} -> {c.group(0)} | dated={dated} | ...{ctx}...")


if __name__ == "__main__":
    main()
