# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21A (replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p12_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: n -> _n.
"""Lane 16P-R21A probe 12: shape of round 20's added lines and of every table in the changed files.

From a ``git diff -U0`` and the frozen tree: for each file, every added line over 512 characters, over the file's
width limit (118 for the ledger, h1025 and the archive record; 140 for the parent; none for others), every added
line with an odd count of backticks, and, for every Markdown table in the file, rows whose cell count differs from
the header's (cells split on ``|`` outside code spans, ``\\|`` not splitting).

Usage: python3 p12_shape.py <u0 diff> <frozen root>
"""

import re
import sys
from pathlib import Path

LIMITS = {
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md": 118,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md": 118,
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md": 118,
    "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md": 140,
}


def cells(row):
    _n, in_span, i = 0, False, 0
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    count = 1
    while i < len(s):
        ch = s[i]
        if ch == "\\":
            i += 2
            continue
        if ch == "`":
            in_span = not in_span
        elif ch == "|" and not in_span:
            count += 1
        i += 1
    return count


def added(diff_path):
    out, cur, ln = {}, None, 0
    for line in Path(diff_path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("+++ b/"):
            cur = line[6:]
            out.setdefault(cur, [])
        elif line.startswith("@@"):
            m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", line)
            ln = int(m.group(1))
        elif line.startswith("+") and not line.startswith("+++") and cur:
            out[cur].append((ln, line[1:]))
            ln += 1
    return out


def main():
    adds = added(sys.argv[1])
    root = Path(sys.argv[2])
    for path, lines in adds.items():
        lim = LIMITS.get(path)
        over512 = [(n, len(t)) for n, t in lines if len(t) > 512]
        overlim = [(n, len(t)) for n, t in lines if lim and len(t) > lim]
        odd = [n for n, t in lines if t.count("`") % 2]
        print(f"{path}: {len(lines)} added; >512 {over512}; >{lim} {overlim}; odd-backtick {odd}")
        f = root / path
        if not f.exists():
            continue
        text = f.read_text(encoding="utf-8").split("\n")
        k, bad = 0, []
        while k < len(text):
            if text[k].lstrip().startswith("|") and k + 1 < len(text) and re.match(r"^\s*\|?\s*:?-{2,}", text[k + 1]):
                head = cells(text[k])
                j = k + 1
                while j < len(text) and text[j].lstrip().startswith("|"):
                    c = cells(text[j])
                    if c != head:
                        bad.append((j + 1, c, head))
                    j += 1
                k = j
            else:
                k += 1
        print(f"    table rows whose cells differ from the header: {bad[:10]}{' ...' if len(bad) > 10 else ''} ({len(bad)})")


if __name__ == "__main__":
    main()
