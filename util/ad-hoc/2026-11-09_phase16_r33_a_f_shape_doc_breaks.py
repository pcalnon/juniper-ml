# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/doc_breaks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Hand breaks in the module docstrings of round 32's archived scripts, against their round-31 predecessors (Lane
16P-R33A, shape fork, item 7).

For each ``2026-11-09_phase16_r32_<lane>_<name>.py`` in the directory, takes the module docstring's raw lines (by
``ast``), and flags a line whose next line continues the same paragraph (non-blank, opening no list item, and, for an
indented line, indented as it is) when the next line's first token (a ````code```` span with what touches it being one
token) would fit on it within ``--width`` (118). For a lane-``o`` script it also reads the round-31 predecessor,
``2026-11-08_phase16_r31_o_r31_<name>.py`` (``r32_`` replaced), when present, and marks each flagged line NEW when its
text is not among the predecessor's flagged lines' texts (round words moved).

Usage: python3 -B doc_breaks.py <dir> [--width N] [--lane o|a|b]
"""

import ast
import re
import sys
from pathlib import Path

OPEN = re.compile(r"([-*+] |\d+[.)] |#{1,6}( |$)|\||```|~~~|>|<[A-Za-z!/?]|\.\. |:\w+:)")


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


def doc_lines(path):
    src = path.read_text(encoding="utf-8")
    tree = ast.parse(src)
    if not tree.body or not isinstance(tree.body[0], ast.Expr) or not isinstance(getattr(tree.body[0], "value", None), ast.Constant):
        return 0, []
    node = tree.body[0]
    lines = src.split("\n")
    return node.lineno, lines[node.lineno - 1:node.end_lineno]


def continues(ln, nx):
    """Whether line nx continues the paragraph of line ln."""
    if not ln.strip() or not nx.strip():
        return False
    body = nx.lstrip(" ")
    ind_ln = len(ln) - len(ln.lstrip(" "))
    ind_nx = len(nx) - len(body)
    if body.startswith('"""') or OPEN.match(body):
        return False
    # a continuation line of a list item is indented past the item's marker; a deeper or shallower indent starts
    # something else (a usage line, a code block)
    item = re.match(r"^( *)(?:[-*+]|\d+[.)]) ", ln.lstrip('"'))
    if item:
        return ind_nx == len(item.group(0))
    return ind_nx == ind_ln


def flags(lines, width):
    # paragraphs: a line joins the paragraph of the line above when it continues it; a list item's continuation
    # lines join the item's paragraph
    pid, cur = [None] * len(lines), -1
    for i, ln in enumerate(lines):
        if not ln.strip():
            continue
        if i > 0 and pid[i - 1] is not None and (continues(lines[i - 1], ln) or _item_cont(lines, i)):
            pid[i] = pid[i - 1]
        else:
            cur += 1
            pid[i] = cur
    widest = {}
    for i, p in enumerate(pid):
        if p is not None:
            widest[p] = max(widest.get(p, 0), len(lines[i]))
    out = []
    for i in range(len(lines) - 1):
        if pid[i] is None or pid[i + 1] != pid[i]:
            continue
        ln, nx = lines[i], lines[i + 1]
        tok = tokens(nx.lstrip(" "))[0]
        need = len(ln) + 1 + len(tok)
        if need <= min(width, widest[pid[i]]):
            out.append((i, ln, tok, widest[pid[i]]))
    return out


def _item_cont(lines, i):
    """Whether line i continues a list item opened on an earlier line of the same run (its indent is the item's
    content column)."""
    nx = lines[i]
    body = nx.lstrip(" ")
    if not body or OPEN.match(body) or body.startswith('"""'):
        return False
    ind = len(nx) - len(body)
    for j in range(i - 1, -1, -1):
        ln = lines[j]
        if not ln.strip():
            return False
        item = re.match(r"^( *)(?:[-*+]|\d+[.)]) ", ln.lstrip('"'))
        if item:
            return ind == len(item.group(0))
        if len(ln) - len(ln.lstrip(" ")) != ind:
            return False
    return False


def norm(s):
    return re.sub(r"r3[12]|round 3[12]|2026-11-0[89]", "R", s)


def main():
    d = Path(sys.argv[1])
    width, lane = 118, None
    args = sys.argv[2:]
    while args:
        if args[0] == "--width":
            width = int(args[1])
            args = args[2:]
        elif args[0] == "--lane":
            lane = args[1]
            args = args[2:]
        else:
            args = args[1:]
    n_files = n_flags = n_new = 0
    for p in sorted(d.glob("2026-11-09_phase16_r32_*.py")):
        m = re.match(r"2026-11-09_phase16_r32_([abo])_(.*)\.py$", p.name)
        if not m or (lane and m.group(1) != lane):
            continue
        n_files += 1
        start, lines = doc_lines(p)
        fl = flags(lines, width)
        prev_texts = set()
        pred = None
        if m.group(1) == "o":
            pred = d / ("2026-11-08_phase16_r31_o_" + m.group(2).replace("r32_", "r31_", 1) + ".py")
            if pred.exists():
                _s, plines = doc_lines(pred)
                prev_texts = {norm(ln) for _i, ln, _t, _w in flags(plines, width)}
            else:
                pred = None
        for i, ln, tok, wid in fl:
            n_flags += 1
            new = norm(ln) not in prev_texts
            n_new += new
            tag = "NEW " if new else "old "
            tag += "(no predecessor)" if m.group(1) == "o" and pred is None else ""
            print(f"{tag} {p.name}:{start + i} len {len(ln)} + {tok[:30]!r} ({len(tok)}) para {wid}: {ln[-80:]!r}")
    print(f"# {n_files} files, {n_flags} flagged, {n_new} new")


if __name__ == "__main__":
    main()
