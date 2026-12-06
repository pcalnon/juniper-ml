#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12A (replay and re-derivation of round 11's pass, records, probes and archived orchestrator scripts) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p07_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12A probe p07: table shape in the 7 pass files at 4dcd0cd7, and the length of every line the pass added.

Tables: a run of lines starting with ``|`` whose second line is a delimiter row. Cells are counted as GFM does, on
every ``|`` not escaped by a backslash (GFM splits inside code spans too). Each row's count is compared with its
header's. Lines added: ``difflib`` over each file's 6a098df8 copy (orig6a/ for four of them, git show) and its
4dcd0cd7 copy (want/); reports any over 512 characters, and those over the 120-character wrap the files use.

Usage: python3 p07_shape.py
"""

import difflib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = {
    "ledger": "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "h1025": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "parent": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md",
    "h1021": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-21_canopy-items-34-20-done-canopy762-763-phase16-owed.md",
    "r10next": "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-26_canopy-phase16-round10-next.md",
    "prdraft": "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "archruns": "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
}
DELIM = re.compile(r"^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")


def cells(row):
    s = row.strip()
    parts = re.split(r"(?<!\\)\|", s)
    if s.startswith("|"):
        parts = parts[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        parts = parts[:-1]
    return len(parts)


def tables(lines):
    out = []
    i = 0
    while i < len(lines) - 1:
        if lines[i].lstrip().startswith("|") and DELIM.match(lines[i + 1].strip()):
            start = i
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                j += 1
            out.append((start, j))
            i = j
        else:
            i += 1
    return out


def main():
    orig_dir = {k: f"orig6a/{k}.md" for k in FILES}
    tot_tables = tot_rows = 0
    for key, rel in FILES.items():
        new = (HERE / "want" / rel).read_text(encoding="utf-8").split("\n")
        tbs = tables(new)
        bad = []
        for s, e in tbs:
            h = cells(new[s])
            for k in range(s + 1, e):
                n = cells(new[k])
                tot_rows += 1
                if n != h:
                    bad.append((k + 1, h, n))
        tot_tables += len(tbs)
        print(f"{key}: {len(tbs)} tables; rows whose cell count differs from the header: {bad}")
        if key in orig_dir:
            old = (HERE / orig_dir[key]).read_text(encoding="utf-8").split("\n")
        else:
            old = None
        if old is None:
            continue
        sm = difflib.SequenceMatcher(None, old, new, autojunk=False)
        added = []
        for tag, _i1, _i2, j1, j2 in sm.get_opcodes():
            if tag in ("insert", "replace"):
                added.extend(range(j1, j2))
        over512 = [(n + 1, len(new[n])) for n in added if len(new[n]) > 512]
        over120 = [(n + 1, len(new[n])) for n in added if len(new[n]) > 120]
        print(f"   added/changed lines: {len(added)}; longest {max((len(new[n]) for n in added), default=0)}; over 512: {over512}; over 120: {over120}")
    print(f"total tables {tot_tables}, rows {tot_rows}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
