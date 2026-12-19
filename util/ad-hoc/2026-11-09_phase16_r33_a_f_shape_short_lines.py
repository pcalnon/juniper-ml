# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/short_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: ind -> _ind.
"""Find hand breaks in Markdown text, blockquotes and list items included (Lane 16P-R33A, shape fork, item 7).

A hand break is a line followed by a line of the same paragraph whose first token (a code span with whatever touches
it being one token, as the spec builder reads one) would fit on it within the paragraph's wrap. A line continues the
paragraph above when it is non-blank, has the same blockquote depth, and its text opens no list item, heading, table
row, fence, quote or HTML block. Fenced code is skipped. Each flagged line is printed with:
- ``para``: the widest line of its paragraph (the paragraph's own wrap);
- ``file``: the given default width (118 unless ``--width``).
A line is flagged when it would take the next token within the narrower of the two (strict), or only within ``file``
(loose).

Usage: python3 -B short_lines.py [--width N] [--only a-b,c-d] <file>
``--only`` limits the report to flagged lines in those ranges (the added lines, say).
"""

import re
import sys
from pathlib import Path

OPEN = re.compile(r"([-*+] |\d+[.)] |#{1,6}( |$)|\||```|~~~|<[A-Za-z!/?])")


def split_prefix(line):
    """Return (blockquote depth, indent, text)."""
    depth, s = 0, line
    while True:
        t = s.lstrip(" ")
        if t.startswith(">") and len(s) - len(t) < 4:
            depth += 1
            s = t[1:]
            if s.startswith(" "):
                s = s[1:]
            continue
        break
    t = s.lstrip(" ")
    return depth, len(s) - len(t), t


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


def main():
    args = sys.argv[1:]
    width, only = 118, None
    while args and args[0].startswith("--"):
        if args[0] == "--width":
            width = int(args[1])
            args = args[2:]
        elif args[0] == "--only":
            only = []
            for r in args[1].split(","):
                a, _, b = r.partition("-")
                only.append((int(a), int(b or a)))
            args = args[2:]
    path = args[0]
    lines = Path(path).read_text(encoding="utf-8").split("\n")
    # paragraphs: runs of lines, each continuing the one above
    fence = False
    para_id, cur_id, cont = [None] * len(lines), -1, [False] * len(lines)
    for i, ln in enumerate(lines):
        depth, _ind, text = split_prefix(ln)
        if text.startswith(("```", "~~~")):
            fence = not fence
            continue
        if fence or not text:
            continue
        if i > 0 and para_id[i - 1] is not None:
            pd, _pi, _pt = split_prefix(lines[i - 1])
            if pd == depth and not OPEN.match(text) and not (text.startswith(">")):
                para_id[i] = para_id[i - 1]
                cont[i] = True
                continue
        if re.match(r"^#{1,6}( |$)", text) or text.startswith("|"):
            continue
        cur_id += 1
        para_id[i] = cur_id
    widest = {}
    for i, pid in enumerate(para_id):
        if pid is not None:
            widest[pid] = max(widest.get(pid, 0), len(lines[i]))
    n_strict = n_loose = 0
    for i in range(len(lines) - 1):
        if para_id[i] is None or not cont[i + 1] or para_id[i + 1] != para_id[i]:
            continue
        ln = lines[i]
        if ln.endswith("  ") or ln.endswith("\\"):
            continue
        _d, _ind, text = split_prefix(lines[i + 1])
        tok = tokens(text)[0]
        need = len(ln) + 1 + len(tok)
        w_para = widest[para_id[i]]
        kind = "strict" if need <= min(w_para, width) else ("loose" if need <= width else None)
        if not kind:
            continue
        n = i + 1
        if only and not any(a <= n <= b for a, b in only):
            continue
        if kind == "strict":
            n_strict += 1
        else:
            n_loose += 1
        print(f"{kind:6s} :{n} len {len(ln)} + next {tok[:40]!r} ({len(tok)}) = {need} <= para {w_para} / file {width}: {ln[-70:]!r}")
    print(f"# {path}: strict {n_strict}, loose-only {n_loose}")


if __name__ == "__main__":
    main()
