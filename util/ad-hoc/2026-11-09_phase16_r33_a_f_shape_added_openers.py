# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/added_openers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Added Markdown lines (fences aside) that are paragraph continuations but begin with a block opener or a column-0
``#`` (Lane 16P-R33A, shape fork, item 7): a continuation line beginning ``- ``, ``1.``/``1)`` + space, ``>``, ``|``,
a fence or an HTML start would start a new block when rendered; ``#`` at column 0 with no space is MD018's shape.

Usage: python3 -B added_openers.py <diff file> <dir holding 36ef1019's files>
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from added_widths import fenced_lines, parse  # noqa: E402

OPEN = re.compile(r"([-*+] |\d+[.)] |#{1,6}( |$)|\||```|~~~|<[A-Za-z!/?])")


def main():
    added = parse(Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace"))
    root = Path(sys.argv[2])
    for path in sorted(added):
        if not path.endswith(".md"):
            continue
        lines = (root / path).read_text(encoding="utf-8").split("\n")
        fenced = fenced_lines("\n".join(lines))
        for n, t in added[path]:
            if n in fenced or n < 2:
                continue
            prev = lines[n - 2]
            if not prev.strip():
                continue
            if re.match(r"^#[^#\s]", t):
                print(f"COL0HASH {path}:{n}: {t[:90]!r}")
            body = t.lstrip(" ")
            ind = len(t) - len(body)
            pbody = prev.lstrip(" ")
            pind = len(prev) - len(pbody)
            # a continuation of the previous line's paragraph (same indent, or the previous line opened an item
            # whose content column this line's indent equals) that opens a block
            item = re.match(r"^ *(?:[-*+]|\d+[.)]) ", prev)
            cont = (ind == pind and not OPEN.match(pbody[:0])) or (item and ind == len(item.group(0)))
            if cont and re.match(r"(\d+[.)] |[-*+] |>)", body) and not re.match(r"[-*+] ", pbody) and ind == pind:
                print(f"OPENER? {path}:{n}: prev {prev[-50:]!r} / {t[:70]!r}")


if __name__ == "__main__":
    main()
