# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_short_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List a markdown file's hand-wrapped short lines and its lines with an odd number of backticks (a code span split
across two lines), for the record's "Recorded, not changed" item on the round-29 reports-in handoff as bannered. A line
is short when the next line continues its paragraph (both non-blank, the next neither a fence nor opening a list item,
heading, table row, block quote, comment or ``**Label**:`` field, and indented as a continuation) and the next line's
first word, or its first code span whole with what is attached to it, would fit on it within the width: 117 for a
``> `` banner line, 118 otherwise. Prints ``SHORT line N (len) could take 'word'``
and ``ODD line N``, then a count. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/o/r32_short_lines.py <file>
"""

import re
import sys
from pathlib import Path

OPENER = re.compile(r"^(?:[-*+] |\d+\. |#|\||>|```|<!--|\*\*[^*]+\*\*:)")
ITEM = re.compile(r"^(\s*)(?:[-*+] |\d+\. )")


def main():
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
    short, odd = [], []
    fence = False
    cont = None
    for k, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            fence = not fence
            cont = None
            continue
        if fence:
            continue
        if line.count("`") % 2:
            odd.append(k + 1)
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
            # the builder keeps a code span whole, so the unit is the span and what is attached to it
            end = rest.index("`", 1)
            tail = rest[end + 1:].split(" ", 1)[0]
            tok = rest[: end + 1] + tail
        width = 117 if quoted else 118
        if len(line) + 1 + len(tok) <= width:
            short.append((k + 1, len(line), tok))
    for n, ln, tok in short:
        print(f"SHORT line {n} ({ln}) could take {tok!r}")
    for n in odd:
        print(f"ODD line {n}")
    print(f"{len(short)} short line(s); {len(odd)} odd-backtick line(s)")


if __name__ == "__main__":
    main()
