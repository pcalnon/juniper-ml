# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28A (replay and re-derivation of round 27's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o archived twice, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'shortlines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R28A: find round 27's added Markdown lines that break a paragraph early: a line followed by a continuation
line of its own paragraph whose first token would still fit on it at the file's width. Also checks the seam between
an added line and the unchanged line before it.
Usage: python3 shortlines.py <diff file> name=path ...
"""

import re
import sys
from pathlib import Path

OPEN = re.compile(r"^([-*+] |#{1,6}( |$)|\d+[.)] |\||>|```|~~~|<[A-Za-z!/?])")
MARK = re.compile(r"^([-*+]|\d+[.)]) ")
WIDTH = {"prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md": 135}


def toks(text):
    out, cur, span = [], "", False
    for ch in text:
        if ch == "`":
            span = not span
        if ch == " " and not span:
            if cur:
                out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


def added(diff):
    out, cur, newno = {}, None, 0
    for line in Path(diff).read_text(encoding="utf-8").split("\n"):
        if line.startswith("+++ "):
            cur = line[6:] if line.startswith("+++ b/") else None
            continue
        if line.startswith("@@ "):
            newno = int(re.match(r"@@ -\S+ \+(\d+)", line).group(1))
            continue
        if cur and line.startswith("+") and not line.startswith("+++"):
            out.setdefault(cur, set()).add(newno)
            newno += 1
    return out


def cont(a, b):
    """Is b a continuation line of a's paragraph? Returns the continuation prefix length or None."""
    if not a.strip() or not b.strip():
        return None
    if a.startswith("> "):
        if b.startswith("> ") and not OPEN.match(b[2:]) and b[2:3] != " ":
            return 2
        return None
    ia = len(a) - len(a.lstrip(" "))
    body = a.lstrip(" ")
    if body.startswith(("#", "|", "```", "~~~", "<")) or a.endswith("  ") or a.endswith("\\"):
        return None
    m = MARK.match(body)
    want = ia + len(m.group(0)) if m else ia
    ib = len(b) - len(b.lstrip(" "))
    if ib != want or OPEN.match(b.lstrip(" ")):
        return None
    return want


def main():
    add = added(sys.argv[1])
    maps = dict(x.split("=", 1) for x in sys.argv[2:])
    for path, p in sorted(maps.items()):
        lines = Path(p).read_text(encoding="utf-8").split("\n")
        rows = add.get(path, set())
        w0 = WIDTH.get(path, 118)
        inside = False
        fence = []
        for ln in lines:
            s = ln.lstrip()
            if s.startswith(("```", "~~~")):
                fence.append(True)
                inside = not inside
            else:
                fence.append(inside)
        hits = []
        check = set()
        for n in rows:
            check.add(n)       # the added line and its successor
            check.add(n - 1)   # the seam before it
        for n in sorted(check):
            if n < 1 or n >= len(lines):
                continue
            a, b = lines[n - 1], lines[n]
            if fence[n - 1] or fence[n]:
                continue
            k = cont(a, b)
            if k is None:
                continue
            w = 117 if a.startswith("> ") else w0
            t = toks(b[k:].strip())[0]
            if len(a) + 1 + len(t) <= w:
                hits.append((n, len(a), t[:30], (n in rows), (n + 1 in rows)))
        print(f"{path}: {len(hits)} early breaks")
        for h in hits:
            print(f"   line {h[0]} ({h[1]}) could take {h[2]!r}; line added {h[3]}, next added {h[4]}")


if __name__ == "__main__":
    main()
