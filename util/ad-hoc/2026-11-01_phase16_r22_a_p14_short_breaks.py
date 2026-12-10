# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22A (replay and re-derivation of round 21's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p14_short_breaks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22A probe 14: added Markdown lines that break a paragraph short.

For every Markdown file round 21 changed or added (diff -U0 of 5c27a3a6..1b79662c), and for each added line L (or
the line just before an added line), with M the next line: if M continues L's paragraph (same continuation prefix,
non-blank, not opening a list item, heading, table row, quote or fence, and L not fenced), and L plus one space plus
M's first token (a code span with touching punctuation is one token) is no wider than the paragraph's widest line,
then L breaks short. The paragraph is the run of lines around L that share its continuation prefix. Verbatim report
archives are skipped (they are copies).

Usage: python3 p14_short_breaks.py <diff file> <frozen tree root>
"""

import re
import sys
from pathlib import Path

OPEN = re.compile(r"([-*+] |#{1,6}(?: |$)|\d+[.)] |\||>|```|~~~)")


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


def added(diff_text):
    out, path, n = {}, None, 0
    for ln in diff_text.split("\n"):
        if ln.startswith("+++ "):
            path = ln[6:] if ln.startswith("+++ b/") else None
            continue
        if ln.startswith("@@ "):
            n = int(re.match(r"@@ -\S+ \+(\d+)", ln).group(1))
            continue
        if path and ln.startswith("+") and not ln.startswith("+++"):
            out.setdefault(path, set()).add(n)
            n += 1
    return out


def prefix_of(line):
    """The continuation prefix a line's paragraph uses: '> ' runs for quotes, else its leading spaces."""
    m = re.match(r"((?:> ?)+)", line)
    if m:
        return m.group(1)
    return " " * (len(line) - len(line.lstrip(" ")))


def fenced(lines):
    inside, res = False, []
    for ln in lines:
        if re.match(r"\s*(```|~~~)", ln):
            res.append(True)
            inside = not inside
            continue
        res.append(inside)
    return res


def main():
    adds = added(Path(sys.argv[1]).read_text(encoding="utf-8"))
    root = Path(sys.argv[2])
    hits = 0
    for path in sorted(adds):
        if not path.endswith(".md") or "/consensus/" in path:
            continue
        lines = (root / path).read_text(encoding="utf-8").split("\n")
        fz = fenced(lines)
        cand = set()
        for n in adds[path]:
            cand.add(n)
            cand.add(n - 1)
        for n in sorted(cand):
            if n < 1 or n >= len(lines):
                continue
            L, M = lines[n - 1], lines[n]
            if fz[n - 1] or fz[n] or not L.strip() or not M.strip():
                continue
            if n not in adds[path] and (n + 1) not in adds[path]:
                continue
            # L's continuation prefix: for a list item's first line, its text indent
            mi = re.match(r"(\s*)([-*+] |\d+[.)] )", L)
            rest = (mi.group(1) + " " * len(mi.group(2))) if mi else prefix_of(L)
            if not M.startswith(rest):
                continue
            body = M[len(rest):]
            if not body or body[0] == " " or OPEN.match(body):
                continue
            if L.lstrip().startswith(("|", "#")):
                continue
            # the paragraph: lines around n sharing the prefix
            a = n - 1
            while a > 0 and lines[a - 1].strip() and lines[a - 1].startswith(rest) and not fz[a - 1]:
                a -= 1
            b = n
            while b < len(lines) and lines[b].strip() and lines[b].startswith(rest) and not fz[b] and not OPEN.match(lines[b][len(rest):] or " "):
                b += 1
            width = max(len(x) for x in lines[max(a - 1, 0):b])
            if len(sys.argv) > 3:
                # a fixed wrap width per file instead of the paragraph's widest line
                width = 135 if path.endswith("HANDOFF_2026-10-03_canopy-consolidated.md") else (117 if rest.startswith(">") else 118)
                if "phase16_pr_body_draft.md" in path:
                    continue
            t0 = tokens(body.strip())[0]
            if len(L) + 1 + len(t0) <= width:
                hits += 1
                tag = "added" if n in adds[path] else "before-added"
                print(f"SHORT {path}:{n} ({len(L)}, {tag}) could take {t0[:50]!r} within paragraph width {width}")
    print(f"{hits} short break(s)")


if __name__ == "__main__":
    main()
