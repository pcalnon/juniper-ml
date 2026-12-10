#!/usr/bin/env python
# Archived 2026-10-28: Phase 16 review, round 15, Lane 16P-R15A (replay and re-derivation of round 14's pass, records, probes, the G5 tool's fourth refusal and the lane-o re-archive) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p16_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R15A probe p16: shape checks on the 5 files round 14's pass touched, at 216b4985 (gitobj/216/...).

1. Tables: every row's cell count against its table's header, by GFM's rule (split on unescaped ``|``; a pipe in a code
   span still splits), and by a code-span-aware count; mismatches reported with whether the pass added the row.
2. Widths: every line the pass added (pass_diff_U0.txt, ``git diff -U0 c5bb0300 216b4985``) over 512 characters, or
   over 120 in the files wrapped at 120 (the ledger, h1025, the archive record); the parent's added lines over 141.
3. Short breaks: an added line followed, in the same paragraph, by a continuation line whose first word would have fit
   on it within the file's wrap (120; the parent 140), i.e. a sentence broken over a line shorter than its wrap.
Writes nothing.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE / "gitobj" / "216"
FILES = {
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md": 120,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md": 120,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md": 140,
    "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md": 512,
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md": 120,
}


def added_lines():
    out = {}
    cur = None
    new_no = 0
    for line in (HERE / "pass_diff_U0.txt").read_text(encoding="utf-8").split("\n"):
        if line.startswith("+++ b/"):
            cur = line[6:]
            out.setdefault(cur, set())
        elif line.startswith("@@"):
            m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", line)
            new_no = int(m.group(1))
        elif line.startswith("+") and not line.startswith("+++"):
            out[cur].add(new_no)
            new_no += 1
    return out


def gfm_cells(row):
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return len(re.split(r"(?<!\\)\|", s))


def span_cells(row):
    s = re.sub(r"`[^`]*`", "X", row.strip())
    return gfm_cells(s)


def main():
    added = added_lines()
    for rel, wrap in FILES.items():
        lines = (BASE / rel).read_text(encoding="utf-8").split("\n")
        add = added.get(rel, set())
        print(f"== {rel.split('/')[-1]}  (added lines: {len(add)}, wrap {wrap})")
        # 1. tables
        i = 0
        in_code = False
        mism = []
        while i < len(lines):
            if lines[i].lstrip().startswith("```"):
                in_code = not in_code
            if not in_code and lines[i].lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?\s*:?-{3,}", lines[i + 1]):
                head = gfm_cells(lines[i])
                j = i + 2
                while j < len(lines) and lines[j].lstrip().startswith("|"):
                    g, sp = gfm_cells(lines[j]), span_cells(lines[j])
                    if g != head or sp != head:
                        mism.append((j + 1, head, g, sp, (j + 1) in add))
                    j += 1
                i = j
                continue
            i += 1
        print(f"   table rows mismatched (line, header, gfm, span-aware, added-by-pass): {mism}")
        # 2. widths
        over512 = [(n, len(lines[n - 1])) for n in sorted(add) if len(lines[n - 1]) > 512]
        overwrap = [(n, len(lines[n - 1])) for n in sorted(add) if wrap < 512 and len(lines[n - 1]) > (141 if wrap == 140 else wrap)]
        widest = max((len(lines[n - 1]) for n in add), default=0)
        print(f"   added lines over 512: {over512}; over the wrap: {overwrap}; widest added: {widest}")
        # 3. short breaks
        shorts = []
        if wrap < 512:
            for n in sorted(add):
                ln = lines[n - 1]
                if not ln.strip() or n >= len(lines):
                    continue
                nxt = lines[n]
                if not nxt.strip() or re.match(r"^\s*([-*+] |\d+\. |#|\||```|>)", nxt):
                    continue
                if ln.lstrip().startswith(("|", "```", "#")):
                    continue
                first_word = nxt.strip().split(" ", 1)[0]
                if len(ln.rstrip()) + 1 + len(first_word) <= wrap:
                    shorts.append((n, len(ln), first_word[:30]))
        print(f"   added lines whose next line's first word would fit (line, len, word): {shorts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
