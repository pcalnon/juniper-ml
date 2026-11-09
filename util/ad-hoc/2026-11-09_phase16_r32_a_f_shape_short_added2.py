# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/short_added2.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): re (from `import re`).
"""Short lines among round 31's added lines, judged with the builder's own token rule (Lane 16P-R32A fork, item 7 (3)).

Usage: python3 -B short_added2.py <git diff -U0 file> <new tree root> <builder copy> <path> <width> [<path> <width> ...]

As short_added.py (round 31's ``r31_short_lines.py`` continuation rule, width - 1 for a ``> `` line), but the next
line's first token is taken by the archived builder's ``tokens()`` (a code span with whatever touches it, spaces inside
the span included, is one token), so an unbreakable code span is not reported as a word that would fit.
"""

import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from short_added import ITEM, OPENER, added_lines  # noqa: E402


def load(path):
    spec = importlib.util.spec_from_file_location("b31", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    added = added_lines(sys.argv[1])
    root = Path(sys.argv[2])
    b = load(sys.argv[3])
    args = sys.argv[4:]
    for i in range(0, len(args), 2):
        path, width = args[i], int(args[i + 1])
        lines = (root / path).read_text(encoding="utf-8").split("\n")
        add = added.get(path, set())
        print(f"== {path} (width {width}; {len(add)} added)")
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
            tok = b.tokens(nbody.strip())[0]
            w = width - 1 if quoted else width
            if len(line) + 1 + len(tok) <= w and ((k + 1) in add or (k + 2) in add):
                where = "ADDED" if (k + 1) in add else "BEFORE-ADDED"
                print(f"   SHORT-{where} line {k + 1} ({len(line)}) could take {tok!r}")


if __name__ == "__main__":
    main()
