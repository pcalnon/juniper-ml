# Archived 2026-10-28: Phase 16 review, round 15, The orchestrator of round 15 (its line display, its generator of the round-15 pass from a spec and a template, and its word-level diff of the files that pass changes) (lane 'o').
# Its own probe, copied from the lane's scratch path 'gen_pass_r15.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Generate a Phase 16 round's correction pass from a text spec and a template, so that every old text is copied from
its file byte for byte and every rewrapped paragraph keeps its indentation and width.

Spec blocks start with a header line ``@@ KIND FILECONST [args] | comment`` (the comment becomes the pass's section
comment):

- ``WIN FILECONST first last indent rest width``: lines ``first``..``last`` (1-based) of the file, joined into one
  paragraph (each line break and the next line's indentation become one space), then each ``<<< old`` / ``>>> new``
  phrase pair below the header is replaced, each phrase having to occur exactly once, and the result is rewrapped at
  ``width`` with ``indent`` before the first line and ``rest`` before the others (a number of spaces, or ``q`` for
  ``> ``). While the last line is under 80% of ``width``, the window takes the paragraph's next line, if it has the
  ``rest`` indentation, does not open a list item and is not the next window's first line. A rewrap that leaves a line
  with an odd number of backticks where the old text had none is retried 1 to 10 characters narrower.
- ``EXACT FILECONST``: the old text is the lines between ``<<<`` and ``>>>``, the new text the lines after ``>>>``; a
  last new line ``{{+ NAME}}`` appends ``+ NAME``, a constant the template defines.

The template is the pass's source with ``#@@SUBS@@`` where the list's entries go. Usage, from the worktree root:

    python3 gen_pass_r15.py <spec.txt> <template.py.txt> <out.py> FILECONST=path [FILECONST=path ...]
"""

import re
import sys
import textwrap
from pathlib import Path


def prefix(tok):
    return "> " if tok == "q" else " " * int(tok)


def parse(spec):
    blocks, cur = [], None
    for line in spec.read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            head, _, comment = line[3:].partition(" | ")
            cur = {"head": head.split(), "comment": comment.strip(), "body": []}
            blocks.append(cur)
        elif cur is not None:
            cur["body"].append(line)
    return blocks


def win_pairs(body):
    pairs = []
    for line in body:
        if line.startswith("<<< "):
            pairs.append([line[4:], None])
        elif line.startswith(">>> "):
            pairs[-1][1] = line[4:]
        elif line.strip():
            raise SystemExit(f"stray spec line: {line!r}")
    return pairs


def wrap(text, first, rest, width):
    return textwrap.wrap(text, width=width, initial_indent=first, subsequent_indent=rest, break_long_words=False, break_on_hyphens=False)


def window(lines, a, b, first, rest, width, pairs, limit):
    def joined(lo, hi):
        parts = [lines[lo - 1][len(first):]] + [ln[len(rest):] for ln in lines[lo:hi]]
        return " ".join(p.strip() for p in parts)

    for k in range(a, b + 1):
        want = first if k == a else rest
        if not lines[k - 1].startswith(want) or (len(lines[k - 1]) > len(want) and lines[k - 1][len(want)] == " "):
            raise SystemExit(f"line {k}: not indented as {want!r}")
    text = joined(a, b)
    for old, new in pairs:
        if text.count(old) != 1:
            raise SystemExit(f"lines {a}-{b}: phrase occurs {text.count(old)} times: {old[:80]!r}")
        text = text.replace(old, new, 1)
    while True:
        old_odd = any(ln.count("`") % 2 for ln in lines[a - 1:b])
        for w in range(width, width - 11, -1):
            out = wrap(text, first, rest, w)
            # A continuation line must not open a block (a list item, a heading, a quote) when rendered.
            opens = any(re.match(r"([-*+] |#|\d+[.)] |>)", ln[len(rest):]) for ln in out[1:])
            if not opens and (old_odd or not any(ln.count("`") % 2 for ln in out)):
                break
        else:
            raise SystemExit(f"lines {a}-{b}: no width from {width} down to {width - 10} wraps cleanly")
        nxt = b + 1
        can_grow = (
            len(out[-1]) < 0.8 * width
            and nxt <= limit
            and nxt <= len(lines)
            and lines[nxt - 1].startswith(rest)
            and lines[nxt - 1].strip()
            and lines[nxt - 1][len(rest)] != " "
            and not re.match(r"(- |\d+\. |#|\||> )", lines[nxt - 1][len(rest):])
        )
        if not can_grow:
            return "\n".join(lines[a - 1:b]), "\n".join(out), b
        text = text + " " + lines[nxt - 1][len(rest):].strip()
        b = nxt


def emit(s):
    if '"""' in s or "\\" in s:
        return repr(s)
    return '"""' + s + '"""'


def main():
    spec, template, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    files = dict(arg.split("=", 1) for arg in sys.argv[4:])
    blocks = parse(spec)
    texts = {c: Path(p).read_text(encoding="utf-8") for c, p in files.items()}
    # Each window may grow only up to the next window's first line in the same file.
    starts = {}
    for blk in blocks:
        if blk["head"][0] == "WIN":
            starts.setdefault(blk["head"][1], []).append(int(blk["head"][2]))
    entries = []
    for blk in blocks:
        kind, const = blk["head"][0], blk["head"][1]
        lines = texts[const].split("\n")
        if kind == "WIN":
            a, b, first, rest, width = (int(blk["head"][2]), int(blk["head"][3]), prefix(blk["head"][4]), prefix(blk["head"][5]), int(blk["head"][6]))
            nexts = [s for s in starts[const] if s > a]
            limit = min(nexts) - 1 if nexts else len(lines)
            old, new, b2 = window(lines, a, b, first, rest, width, win_pairs(blk["body"]), limit)
            if texts[const].count(old) != 1:
                raise SystemExit(f"{const} {a}-{b2}: old text not unique")
            widest = max(len(x) for x in new.split("\n"))
            print(f"{const:12s} {a}-{b2} (asked {b}): {len(new.split(chr(10)))} lines, widest {widest}")
            entries.append((blk["comment"], const, emit(old), emit(new)))
        elif kind == "EXACT":
            body = blk["body"]
            while body and not body[-1].strip():
                body.pop()
            i, j = body.index("<<<"), body.index(">>>")
            old, new_lines = "\n".join(body[i + 1:j]), body[j + 1:]
            tail = ""
            if new_lines and new_lines[-1].startswith("{{+ "):
                tail = " + " + new_lines.pop()[4:-2]
            new = "\n".join(new_lines)
            if texts[const].count(old) != 1:
                raise SystemExit(f"{const} EXACT: old text occurs {texts[const].count(old)} times: {old[:80]!r}")
            print(f"{const:12s} EXACT: {old.count(chr(10)) + 1} -> {new.count(chr(10)) + 1} lines{tail}")
            entries.append((blk["comment"], const, emit(old), emit(new) + tail))
        else:
            raise SystemExit(f"unknown kind {kind}")
    src = []
    for comment, const, old, new in entries:
        src.append(f"    # ==== {comment}\n    (\n        {const},\n        {old},\n        {new},\n    ),")
    body = template.read_text(encoding="utf-8").replace("#@@SUBS@@", "\n".join(src))
    out.write_text(body, encoding="utf-8")
    print(f"wrote {out} with {len(entries)} substitutions")


if __name__ == "__main__":
    main()
