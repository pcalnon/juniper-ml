# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24A (replay and re-derivation of round 23's generated pass, its builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p10_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: ind -> _ind.
"""Lane 16P-R24A probe: shape of round 23's added lines and of every table in the nine Markdown files.

1. From a `git diff -U0` file, collect each added line with its new line number; report widths over 512, over 118
   (ledger, h1025, archive record and the two new handoffs) or over 140 (the parent), odd backtick counts outside
   fences, and lines ending a sentence fragment short of the paragraph's wrap (an added line shorter than 70% of
   the paragraph's widest line, not the paragraph's last line, whose next line's first token would fit on it).
2. For each file at the new commit (a directory holding them), every table: rows whose cell count (GFM: split on
   unescaped pipes) differs from the header row's.

Usage: python3 p10_shape.py <diff file> <new tree root>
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


def tokens(text):
    out, cur, in_span = [], "", False
    for ch in text:
        if ch == "`":
            in_span = not in_span
        if ch == " " and not in_span:
            if cur:
                out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


def cells(row):
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return len(re.split(r"(?<!\\)\|", s))


def fenced_lines(lines):
    inside, out = False, set()
    for i, ln in enumerate(lines, 1):
        st = ln.lstrip()
        if st.startswith("```") or st.startswith("~~~"):
            out.add(i)
            inside = not inside
            continue
        if inside:
            out.add(i)
    return out


def main():
    diff = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
    root = Path(sys.argv[2])
    added = {}
    cur = None
    n = 0
    for ln in diff:
        if ln.startswith("+++ b/"):
            cur = ln[6:]
            added.setdefault(cur, [])
        elif ln.startswith("@@"):
            m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", ln)
            n = int(m.group(1))
        elif ln.startswith("+") and not ln.startswith("+++") and cur:
            added[cur].append((n, ln[1:]))
            n += 1
    for path, rows in added.items():
        lines = (root / path).read_text(encoding="utf-8").split("\n")
        fences = fenced_lines(lines)
        limit = LIMITS.get(path, 118 if "round23" in path else 512)
        print(f"== {path}: {len(rows)} added lines, limit {limit}")
        for k, text in rows:
            assert lines[k - 1] == text, (path, k)
            w = len(text)
            if w > 512:
                print(f"   OVER512 :{k} ({w})")
            elif w > limit:
                print(f"   OVER{limit} :{k} ({w}) {text[:80]!r}")
            if k not in fences and text.count("`") % 2:
                print(f"   ODD-BACKTICKS :{k} {text[:100]!r}")
        # short-line breaks: an added line, inside a paragraph, whose next line's first token would fit
        ks = {k for k, _t in rows}
        for k in sorted(ks):
            text = lines[k - 1]
            if not text.strip() or k >= len(lines):
                continue
            nxt = lines[k]
            if not nxt.strip():
                continue
            _ind = len(nxt) - len(nxt.lstrip(" "))
            body = nxt.lstrip(" ")
            if re.match(r"([-*+] |\d+[.)] |#|\||>|```|~~~)", body) and not text.startswith(">"):
                continue
            if text.startswith(">") and nxt.startswith(">"):
                body = nxt[1:].lstrip(" ")
                if not body or re.match(r"([-*+] |\d+[.)] |#|\|)", body):
                    continue
            toks = tokens(body)
            if not toks:
                continue
            para_w = 118 if limit <= 118 else 140 if limit == 140 else 512
            if "round2" in path and "HANDOFF_2026-1" in path and text.startswith(">"):
                para_w = 117
            if len(text) + 1 + len(toks[0]) <= para_w:
                print(f"   SHORT :{k} ({len(text)}) next first token {toks[0][:40]!r} ({len(toks[0])}) fits under {para_w}")
        # tables
        tbl = []
        for i, ln in enumerate(lines + [""], 1):
            if ln.lstrip().startswith("|") and i not in fences:
                tbl.append((i, ln))
                continue
            if len(tbl) >= 2:
                head = cells(tbl[0][1])
                bad = [(j, cells(r)) for j, r in tbl if cells(r) != head]
                if bad:
                    print(f"   TABLE at :{tbl[0][0]} header {head} cells; mismatched rows {bad[:8]}")
            tbl = []


if __name__ == "__main__":
    main()
