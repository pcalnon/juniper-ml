# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/short_added.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Short lines among the lines round 31 added (Lane 16P-R32A fork, item 7 (3)).

Usage: python3 -B short_added.py <git diff -U0 file> <new tree root> <path> <width> [<path> <width> ...]

For each named file (path relative to the tree root), applies round 31's ``r31_short_lines.py`` rule with the given
width (and width - 1 for a ``> `` banner line) and reports each SHORT line that round 31 added, or that sits right
before an added run (a seam at a window's start), plus the width histogram of the file's non-fenced lines (to show
its wrap). Also prints, per file, the widest added line.
"""

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

OPENER = re.compile(r"^(?:[-*+] |\d+\. |#|\||>|```|<!--|\*\*[^*]+\*\*:)")
ITEM = re.compile(r"^(\s*)(?:[-*+] |\d+\. )")
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")


def added_lines(diff_path):
    out = defaultdict(set)
    cur = None
    ln = None
    for line in Path(diff_path).read_text(encoding="utf-8").splitlines():
        if line.startswith("+++ "):
            cur = line[4:]
            cur = None if cur == "/dev/null" else cur[2:]
            continue
        if line.startswith("--- "):
            continue
        m = HUNK.match(line)
        if m:
            ln = int(m.group(1))
            continue
        if cur is None or ln is None:
            continue
        if line.startswith("+"):
            out[cur].add(ln)
            ln += 1
    return out


def shorts(lines, width):
    res = []
    fence = False
    cont = None
    for k, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            fence = not fence
            cont = None
            continue
        if fence:
            continue
        if not line.strip():
            cont = None
            continue
        quoted = line.startswith(">")
        body = line[2:] if line.startswith("> ") else line
        item = ITEM.match(body)
        indent = len(body) - len(body.lstrip(" "))
        if item:
            cont = len(item.group(0))
        elif cont is None:
            cont = indent
        if k + 1 >= len(lines):
            break
        nxt = lines[k + 1]
        if not nxt.strip() or nxt.lstrip().startswith("```") or nxt.startswith(">") != quoted:
            continue
        nbody = nxt[2:] if nxt.startswith("> ") else nxt
        nind = len(nbody) - len(nbody.lstrip(" "))
        if OPENER.match(nbody.lstrip(" ")) or nind != cont:
            continue
        tok = nbody.split()[0]
        rest = nbody.lstrip(" ")
        if rest.startswith("`") and rest.count("`") >= 2:
            end = rest.index("`", 1)
            tail = rest[end + 1:].split(" ", 1)[0]
            tok = rest[: end + 1] + tail
        w = width - 1 if quoted else width
        if len(line) + 1 + len(tok) <= w:
            res.append((k + 1, len(line), tok))
    return res


def main():
    added = added_lines(sys.argv[1])
    root = Path(sys.argv[2])
    args = sys.argv[3:]
    for i in range(0, len(args), 2):
        path, width = args[i], int(args[i + 1])
        lines = (root / path).read_text(encoding="utf-8").split("\n")
        add = added.get(path, set())
        hist = Counter()
        for ln in lines:
            if len(ln) > width - 6:
                hist[len(ln)] += 1
        top = sorted(hist.items(), reverse=True)[:6]
        print(f"== {path} (width {width}; {len(add)} added; widest lines {top})")
        for n, ln, tok in shorts(lines, width):
            if n in add:
                print(f"   SHORT-ADDED line {n} ({ln}) could take {tok!r}")
            elif (n + 1) in add:
                print(f"   SHORT-BEFORE-ADDED line {n} ({ln}) could take {tok!r}")


if __name__ == "__main__":
    main()
