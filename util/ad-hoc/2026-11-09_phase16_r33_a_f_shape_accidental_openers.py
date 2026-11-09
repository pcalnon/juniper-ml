# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/accidental_openers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Candidate accidental block openers among the lines round 32 added to Markdown files (Lane 16P-R33A, shape fork):
a line, fences aside, whose text after its indent (and after one ``> `` when the line above is a quote line too)
begins with an ordered-list marker other than ``1.``/``1)`` of a list that line starts, or with ``+ `` / ``* ``, or
with a ``#`` heading marker, while the line above is non-blank text at the same indent that is not itself an item
of the same kind. Each candidate is printed for reading; most are real items.

Usage: python3 -B accidental_openers.py <diff file> <dir holding 36ef1019's files>
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from added_widths import fenced_lines, parse  # noqa: E402


def strip_q(line):
    return line[2:] if line.startswith("> ") else (line[1:] if line.startswith(">") else line)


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
            if t.startswith(">") and prev.startswith(">"):
                t, prev = strip_q(t), strip_q(prev)
            body = t.lstrip(" ")
            ind = len(t) - len(body)
            pbody = prev.lstrip(" ")
            pind = len(prev) - len(pbody)
            m = re.match(r"(\d+)[.)] ", body)
            if m and ind >= pind:
                pm = re.match(r"(\d+)[.)] ", pbody)
                if not (pm and pind == ind):
                    print(f"NUM {path}:{n}: prev {prev[-45:]!r} / {t[:60]!r}")
            if re.match(r"#{1,6}( |$)", body) and ind > 0:
                print(f"HASH {path}:{n}: {t[:70]!r}")


if __name__ == "__main__":
    main()
