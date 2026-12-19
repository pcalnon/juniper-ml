#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p12_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: n -> _n.
"""Lane 16P-R14A p12: shape checks on round 13's seven pass files, cc2bd0ba -> c5bb0300 (ext/ extractions).

1. Widths: every line the pass added (difflib on the two copies), its length in characters, against 512 and against
   the file's own wrap width, inferred as the 98th percentile of its non-table, non-code prose lines at cc2bd0ba.
2. Tables: every markdown table in each file at c5bb0300; each row's cell count against its header's, splitting on
   '|' outside backtick spans and not escaped as '\\|'.
"""

import difflib
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = HERE / "ext" / "cc2bd0ba"
B = HERE / "ext" / "c5bb0300"
FILES = [
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-26_canopy-phase16-round10-next.md",
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md",
    "reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
]


def prose(lines):
    out, code = [], False
    for ln in lines:
        if ln.lstrip().startswith("```"):
            code = not code
            continue
        if code or ln.lstrip().startswith("|") or not ln.strip():
            continue
        out.append(len(ln))
    return out


def cells(row):
    _n, tick, i = 0, False, 0
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    count = 1
    while i < len(s):
        c = s[i]
        if c == "`":
            tick = not tick
        elif c == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            i += 2
            continue
        elif c == "|" and not tick:
            count += 1
        i += 1
    return count


def tables(lines):
    out, i = [], 0
    while i < len(lines) - 1:
        if lines[i].lstrip().startswith("|") and set(lines[i + 1].replace("|", "").replace(":", "").replace("-", "").strip()) == set() and "-" in lines[i + 1]:
            start = i
            rows = [lines[i]]
            i += 2
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(lines[i])
                i += 1
            out.append((start + 1, rows))
        else:
            i += 1
    return out


def main():
    for rel in FILES:
        a = (A / rel).read_text(encoding="utf-8").splitlines()
        b = (B / rel).read_text(encoding="utf-8").splitlines()
        p = sorted(prose(a))
        wrap = p[int(len(p) * 0.98)] if p else 0
        added = []
        for tag, _i1, _i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if tag in ("insert", "replace"):
                added.extend(range(j1, j2))
        over512 = [(j + 1, len(b[j])) for j in added if len(b[j]) > 512]
        over120 = [(j + 1, len(b[j])) for j in added if len(b[j]) > 120 and not b[j].lstrip().startswith("|")]
        over140 = [(j + 1, len(b[j])) for j in added if len(b[j]) > 140 and not b[j].lstrip().startswith("|")]
        bad_rows = []
        for start, rows in tables(b):
            h = cells(rows[0])
            for k, r in enumerate(rows[1:], 1):
                if cells(r) != h:
                    bad_rows.append((start + k + (1 if k >= 1 else 0), cells(r), h))
        print(f"== {rel.rsplit('/', 1)[-1]}: added lines {len(added)}; prose p98 width at cc2bd0ba {wrap}; max added {max((len(b[j]) for j in added), default=0)}")
        print(f"   over 512: {over512}")
        print(f"   over 120 (prose): {over120[:20]}{' …' if len(over120) > 20 else ''}")
        print(f"   over 140 (prose): {over140}")
        print(f"   tables {len(tables(b))}; rows whose cell count differs from the header: {bad_rows[:10]}")


if __name__ == "__main__":
    main()
